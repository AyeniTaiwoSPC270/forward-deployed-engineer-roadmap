import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import policy  # noqa: E402


def allow(action, resource, **extra):
    return {"effect": "Allow", "action": action, "resource": resource, **extra}


def deny(action, resource, **extra):
    return {"effect": "Deny", "action": action, "resource": resource, **extra}


def test_matches_exact():
    assert policy.matches("bucket/uploads/*", "bucket/uploads/a.png") is True


def test_matches_no_match():
    assert policy.matches("bucket/uploads/*", "bucket/tmp/a.png") is False


def test_matches_question_mark():
    assert policy.matches("a/?.txt", "a/b.txt") is True


def test_matches_list():
    assert policy.matches(["x", "y"], "y") is True


def test_matches_rejects_empty_pattern():
    with pytest.raises(ValueError):
        policy.matches("", "y")


def test_matches_action_wildcard():
    assert policy.matches_action("s3:*", "s3:GetObject") is True


def test_matches_action_is_case_insensitive():
    assert policy.matches_action("s3:getobject", "s3:GetObject") is True


def test_matches_action_rejects_bad_action():
    with pytest.raises(ValueError):
        policy.matches_action("s3:*", "GetObject")


def test_evaluate_allow():
    statements = [allow("s3:GetObject", "arn:aws:s3:::uploads/*")]
    assert policy.evaluate(statements, "s3:GetObject", "arn:aws:s3:::uploads/a.png") == "allow"


def test_evaluate_implicit_deny():
    statements = [allow("s3:PutObject", "arn:aws:s3:::uploads/*")]
    assert policy.evaluate(statements, "s3:GetObject", "arn:aws:s3:::uploads/a.png") == "implicit-deny"


def test_evaluate_resource_mismatch_is_implicit_deny():
    statements = [allow("s3:GetObject", "arn:aws:s3:::uploads/*")]
    assert policy.evaluate(statements, "s3:GetObject", "arn:aws:s3:::restricted/a.png") == "implicit-deny"


def test_deny_beats_allow():
    statements = [
        allow("s3:*", "arn:aws:s3:::uploads/*"),
        deny("s3:*", "arn:aws:s3:::uploads/secret/*"),
    ]
    assert policy.evaluate(statements, "s3:GetObject", "arn:aws:s3:::uploads/secret/x") == "deny"


def test_deny_wins_even_after_allow():
    statements = [
        allow("s3:*", "*"),
        deny("s3:DeleteObject", "*"),
    ]
    assert policy.evaluate(statements, "s3:DeleteObject", "arn:aws:s3:::x") == "deny"


def test_evaluate_rejects_non_list():
    with pytest.raises(ValueError):
        policy.evaluate("nope", "s3:GetObject", "x")


def test_validate_rejects_missing_effect():
    with pytest.raises(ValueError):
        policy.validate_statement({"action": "s3:*", "resource": "*"})


def test_validate_rejects_bad_effect():
    with pytest.raises(ValueError):
        policy.validate_statement({"effect": "Maybe", "action": "s3:*", "resource": "*"})


def test_validate_accepts_aws_capitalised_keys():
    statement = {"Effect": "Allow", "Action": "s3:GetObject", "Resource": "*"}
    assert policy.validate_statement(statement) is statement


def test_validate_rejects_empty_action():
    with pytest.raises(ValueError):
        policy.validate_statement({"effect": "Allow", "action": "", "resource": "*"})


def test_validate_rejects_missing_resource():
    with pytest.raises(ValueError):
        policy.validate_statement({"effect": "Allow", "action": "s3:GetObject"})


def test_explain_names_the_deny_statement():
    statements = [
        allow("s3:*", "arn:aws:s3:::uploads/*"),
        deny("s3:*", "arn:aws:s3:::uploads/secret/*"),
    ]
    assert policy.explain(statements, "s3:GetObject", "arn:aws:s3:::uploads/secret/a") == "denied by statement 2"


def test_explain_names_the_allow_statement():
    statements = [allow("s3:GetObject", "*")]
    assert policy.explain(statements, "s3:GetObject", "arn:aws:s3:::x") == "allowed by statement 1"


def test_explain_implicit_deny():
    statements = [allow("s3:PutObject", "*")]
    assert "implicit deny" in policy.explain(statements, "s3:GetObject", "x")


def test_public_principal_detected():
    statement = {**allow("s3:GetObject", "*"), "principal": "*"}
    assert policy.is_public_principal(statement) is True


def test_named_principal_is_not_public():
    statement = {**allow("s3:GetObject", "*"), "principal": {"AWS": "arn:aws:iam::1:root"}}
    assert policy.is_public_principal(statement) is False


def test_risk_flags_admin_policy():
    statements = [allow("*", "*")]
    flags = policy.risk_flags(statements)
    assert any("every action" in flag for flag in flags)
    assert any("every resource" in flag for flag in flags)


def test_risk_flags_public():
    statements = [{**allow("s3:GetObject", "arn:aws:s3:::x/*"), "principal": "*"}]
    assert any("public" in flag for flag in policy.risk_flags(statements))


def test_risk_flags_clean_policy():
    statements = [allow("s3:GetObject", "arn:aws:s3:::uploads/*")]
    assert policy.risk_flags(statements) == []
