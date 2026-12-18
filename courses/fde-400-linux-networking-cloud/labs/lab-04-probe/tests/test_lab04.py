import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import probe  # noqa: E402


def test_parse_curl_metrics():
    result = probe.parse_curl_metrics("connect=0.120 tls=0.310 first=0.500 total=0.620")
    assert result == {"connect": 0.12, "tls": 0.31, "first": 0.5, "total": 0.62}


def test_parse_curl_metrics_handles_newline():
    result = probe.parse_curl_metrics("\nconnect=0.1 total=0.2\n")
    assert result["total"] == 0.2


def test_parse_curl_metrics_rejects_empty():
    with pytest.raises(ValueError):
        probe.parse_curl_metrics("   ")


def test_parse_curl_metrics_rejects_malformed():
    with pytest.raises(ValueError):
        probe.parse_curl_metrics("connect=abc")


def test_parse_curl_metrics_rejects_missing_value():
    with pytest.raises(ValueError):
        probe.parse_curl_metrics("connect=")


def test_classify_ok():
    assert probe.classify_failure(0, 200) == "ok"


def test_classify_redirect_is_ok():
    assert probe.classify_failure(0, 304) == "ok"


def test_classify_dns():
    assert probe.classify_failure(6, None) == "dns"


def test_classify_connect():
    assert probe.classify_failure(7, None) == "connect"


def test_classify_timeout():
    assert probe.classify_failure(28, None) == "timeout"


def test_classify_tls():
    assert probe.classify_failure(60, None) == "tls"


def test_classify_http_error():
    assert probe.classify_failure(0, 503) == "http"


def test_classify_unknown_when_no_status():
    assert probe.classify_failure(0, None) == "unknown"


def test_classify_rejects_bool_exit_code():
    with pytest.raises(ValueError):
        probe.classify_failure(True, 200)


def test_retryable_429_and_503():
    assert probe.is_retryable(429) is True
    assert probe.is_retryable(503) is True


def test_not_retryable_401_and_404():
    assert probe.is_retryable(401) is False
    assert probe.is_retryable(404) is False


def test_no_status_is_not_retryable():
    assert probe.is_retryable(None) is False


def test_backoff_first_attempt():
    assert probe.backoff_delay(1, base=0.5) == 0.5


def test_backoff_grows():
    assert [probe.backoff_delay(n) for n in (1, 2, 3)] == [0.5, 1.0, 2.0]


def test_backoff_respects_cap():
    assert probe.backoff_delay(20, base=0.5, cap=30.0) == 30.0


def test_backoff_with_jitter():
    assert probe.backoff_delay(2, base=0.5, jitter=0.2) == 1.2


def test_backoff_rejects_zero_attempt():
    with pytest.raises(ValueError):
        probe.backoff_delay(0)


def test_retry_budget_fits_three():
    assert probe.retry_budget(2.0, [0.5, 1.0, 2.0, 4.0]) == 2


def test_retry_budget_zero_deadline():
    assert probe.retry_budget(0, [0.5]) == 0


def test_retry_budget_accepts_exact_fit():
    assert probe.retry_budget(1.5, [0.5, 1.0]) == 2


def test_summarise_percentiles():
    result = probe.summarise([100, 200, 300, 400, 500])
    assert result["count"] == 5
    assert result["p50"] == 300
    assert result["p95"] == 500


def test_summarise_counts_slow():
    result = probe.summarise([10, 20, 3000], slow_ms=1000)
    assert result["slow"] == 1


def test_summarise_empty():
    assert probe.summarise([]) == {"count": 0, "p50": None, "p95": None, "slow": 0}


def test_slo_breached_true():
    assert probe.slo_breached([100, 100, 100, 5000], 1000, 0.1) is True


def test_slo_not_breached_within_allowance():
    assert probe.slo_breached([100, 100, 100, 5000], 1000, 0.25) is False


def test_slo_empty_is_not_breached():
    assert probe.slo_breached([], 1000) is False


def test_worst_stage_picks_most_common():
    results = [(7, None), (7, None), (0, 200), (6, None)]
    assert probe.worst_stage(results) == "connect"


def test_worst_stage_empty():
    assert probe.worst_stage([]) == "unknown"
