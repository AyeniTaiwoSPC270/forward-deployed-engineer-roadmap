"""policy.py — read an allow-list as a sentence, with deny always winning."""

from __future__ import annotations

import re


def _wildcard(pattern: str, value: str) -> bool:
    escaped = re.escape(pattern).replace(r"\*", ".*").replace(r"\?", ".")
    return re.fullmatch(escaped, value, flags=re.IGNORECASE if False else 0) is not None


def matches(pattern, value: str) -> bool:
    if not isinstance(value, str):
        raise ValueError("value must be a string")
    if isinstance(pattern, (list, tuple)):
        return any(matches(item, value) for item in pattern)
    if not isinstance(pattern, str) or not pattern:
        raise ValueError("pattern must be a non-empty string or a list of them")
    return _wildcard(pattern, value)


def matches_action(pattern, action: str) -> bool:
    if not isinstance(action, str) or ":" not in action:
        raise ValueError("action must look like 'service:Verb'")
    if isinstance(pattern, (list, tuple)):
        return any(matches_action(item, action) for item in pattern)
    if not isinstance(pattern, str):
        raise ValueError("pattern must be a string or a list of them")
    return _wildcard(pattern.lower(), action.lower())


def validate_statement(statement) -> dict:
    if not isinstance(statement, dict):
        raise ValueError("statement must be a dict")
    effect = statement.get("effect", statement.get("Effect"))
    if not isinstance(effect, str) or effect.lower() not in ("allow", "deny"):
        raise ValueError("statement needs an effect of 'Allow' or 'Deny'")
    for key in ("action", "Action", "resource", "Resource"):
        if key in statement:
            value = statement[key]
            if isinstance(value, (list, tuple)):
                if not value:
                    raise ValueError(f"{key} must not be empty")
            elif not isinstance(value, str) or not value:
                raise ValueError(f"{key} must be a non-empty string or list")
            else:
                continue
            for item in value:
                if not isinstance(item, str) or not item:
                    raise ValueError(f"{key} entries must be non-empty strings")
    if "action" not in statement and "Action" not in statement:
        raise ValueError("statement needs an action")
    if "resource" not in statement and "Resource" not in statement:
        raise ValueError("statement needs a resource")
    return statement


def _get(statement: dict, name: str):
    return statement.get(name, statement.get(name.capitalize()))


def evaluate(statements, action: str, resource: str) -> str:
    """Return 'deny', 'allow' or 'implicit-deny'."""
    if not isinstance(action, str) or not isinstance(resource, str):
        raise ValueError("action and resource must be strings")
    if not isinstance(statements, (list, tuple)):
        raise ValueError("statements must be a list")
    allowed = False
    for statement in statements:
        validate_statement(statement)
        if not matches_action(_get(statement, "action"), action):
            continue
        if not matches(_get(statement, "resource"), resource):
            continue
        effect = _get(statement, "effect").lower()
        if effect == "deny":
            return "deny"
        allowed = True
    return "allow" if allowed else "implicit-deny"


def explain(statements, action: str, resource: str) -> str:
    verdict = evaluate(statements, action, resource)
    for index, statement in enumerate(statements, start=1):
        if not matches_action(_get(statement, "action"), action):
            continue
        if not matches(_get(statement, "resource"), resource):
            continue
        effect = _get(statement, "effect").lower()
        if effect == "deny" and verdict == "deny":
            return f"denied by statement {index}"
        if effect == "allow" and verdict == "allow":
            return f"allowed by statement {index}"
    return "no statement matched: implicit deny"


def is_public_principal(statement: dict) -> bool:
    principal = statement.get("principal", statement.get("Principal"))
    if principal is None:
        return False
    if principal == "*":
        return True
    if isinstance(principal, dict):
        for value in principal.values():
            if value == "*":
                return True
            if isinstance(value, list) and "*" in value:
                return True
    return False


def risk_flags(statements) -> list:
    flags = []
    for index, statement in enumerate(statements, start=1):
        validate_statement(statement)
        effect = _get(statement, "effect").lower()
        actions = _get(statement, "action")
        resources = _get(statement, "resource")
        action_list = actions if isinstance(actions, (list, tuple)) else [actions]
        resource_list = resources if isinstance(resources, (list, tuple)) else [resources]
        if effect == "allow" and "*" in action_list:
            flags.append(f"statement {index}: allows every action")
        if effect == "allow" and "*" in resource_list:
            flags.append(f"statement {index}: allows every resource")
        if is_public_principal(statement):
            flags.append(f"statement {index}: public principal")
    return flags
