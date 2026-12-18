import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import pipeline  # noqa: E402


def test_parse_runs_basic():
    runs = pipeline.parse_runs("r1,120,success,\nr2,300,failed,assertion in test_api\n")
    assert len(runs) == 2
    assert runs[0]["duration"] == 120.0
    assert runs[1]["status"] == "failed"


def test_parse_runs_skips_comments():
    assert len(pipeline.parse_runs("# header\nr1,10,success,\n")) == 1


def test_parse_runs_rejects_field_count():
    with pytest.raises(ValueError):
        pipeline.parse_runs("r1,10,success\n")


def test_parse_runs_rejects_unknown_status():
    with pytest.raises(ValueError):
        pipeline.parse_runs("r1,10,maybe,\n")


def test_parse_runs_rejects_negative_duration():
    with pytest.raises(ValueError):
        pipeline.parse_runs("r1,-5,success,\n")


def test_percentile_95_of_ten():
    values = [10, 20, 20, 40, 50, 60, 60, 60, 90, 100]
    assert pipeline.percentile(values, 95) == 100


def test_percentile_50_of_odd():
    assert pipeline.percentile([5, 1, 3], 50) == 3


def test_percentile_small_sample():
    assert pipeline.percentile([42], 95) == 42


def test_percentile_rejects_empty():
    with pytest.raises(ValueError):
        pipeline.percentile([], 95)


def test_percentile_rejects_out_of_range():
    with pytest.raises(ValueError):
        pipeline.percentile([1, 2], 0)


def test_median_odd():
    assert pipeline.median([3, 1, 2]) == 2


def test_median_even():
    assert pipeline.median([1, 2, 3, 4]) == 2.5


def test_classify_code():
    assert pipeline.classify("assertion failed in test_checkout") == "code"


def test_classify_flake():
    assert pipeline.classify("flaky test: passed on retry") == "flake"


def test_classify_infra():
    assert pipeline.classify("runner lost connection") == "infra"


def test_classify_drift():
    assert pipeline.classify("dependency version changed upstream") == "drift"


def test_classify_config():
    assert pipeline.classify("secret not found") == "config"


def test_classify_unknown():
    assert pipeline.classify("something else entirely") == "unknown"


def test_classify_rejects_empty():
    with pytest.raises(ValueError):
        pipeline.classify("  ")


def test_cost_rounds_to_cents():
    assert pipeline.cost(1234.5, 0.008) == 9.88


def test_cost_rejects_negative():
    with pytest.raises(ValueError):
        pipeline.cost(-1, 0.008)


def test_failure_rate_all_runs():
    runs = [{"status": "failed", "cause": "assertion"}, {"status": "success", "cause": ""}]
    assert pipeline.failure_rate(runs) == 0.5


def test_failure_rate_by_category():
    runs = [
        {"status": "failed", "cause": "flaky test"},
        {"status": "failed", "cause": "assertion"},
        {"status": "success", "cause": ""},
        {"status": "success", "cause": ""},
    ]
    assert pipeline.failure_rate(runs, "flake") == 0.25


def test_promotion_ok_when_everything_matches():
    staging = {"digest": "sha256:aaa", "commit": "9f21c4e"}
    production = {"digest": "sha256:bbb"}
    assert pipeline.promotion_ok(staging, production, True, "9f21c4e") == (True, "promote")


def test_promotion_refused_without_verification():
    staging = {"digest": "sha256:aaa", "commit": "9f21c4e"}
    ok, reason = pipeline.promotion_ok(staging, {"digest": "sha256:bbb"}, False, "9f21c4e")
    assert ok is False and "verification" in reason


def test_promotion_refused_on_commit_mismatch():
    staging = {"digest": "sha256:aaa", "commit": "9f21c4e"}
    ok, reason = pipeline.promotion_ok(staging, {"digest": "sha256:bbb"}, True, "deadbee")
    assert ok is False and "commit" in reason


def test_promotion_refused_without_digest():
    ok, reason = pipeline.promotion_ok({"commit": "9f21c4e"}, {}, True, "9f21c4e")
    assert ok is False and "pinned" in reason


def test_promotion_refused_when_already_deployed():
    staging = {"digest": "sha256:aaa", "commit": "9f21c4e"}
    ok, reason = pipeline.promotion_ok(staging, {"digest": "sha256:aaa"}, True, "9f21c4e")
    assert ok is False and "already" in reason


def test_required_checks_pass():
    checks = {"test / unit": "success", "image / build": "success"}
    assert pipeline.required_checks_status(checks, ["test / unit", "image / build"]) == (True, [])


def test_required_checks_block_on_missing():
    checks = {"test / unit": "success"}
    ok, blocking = pipeline.required_checks_status(checks, ["test / unit", "deploy / staging"])
    assert ok is False and blocking == ["deploy / staging"]


def test_required_checks_block_on_failure():
    checks = {"test / unit": "failure"}
    ok, blocking = pipeline.required_checks_status(checks, ["test / unit"])
    assert ok is False and blocking == ["test / unit"]


def test_summary_numbers():
    runs = [
        {"id": "1", "duration": 60, "status": "success", "cause": ""},
        {"id": "2", "duration": 120, "status": "failed", "cause": "flaky test"},
        {"id": "3", "duration": 90, "status": "success", "cause": ""},
        {"id": "4", "duration": 300, "status": "success", "cause": ""},
    ]
    report = pipeline.summary(runs)
    assert report["runs"] == 4
    assert report["median"] == 105
    assert report["failures"] == 1
    assert report["flake_share"] == 0.25
