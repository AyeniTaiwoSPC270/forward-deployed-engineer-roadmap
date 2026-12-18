import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import imageaudit  # noqa: E402


def test_parse_size_megabytes():
    assert imageaudit.parse_size("45.3 MB") == 45_300_000


def test_parse_size_gigabytes():
    assert imageaudit.parse_size("1.2GB") == 1_200_000_000


def test_parse_size_zero():
    assert imageaudit.parse_size("0B") == 0


def test_parse_size_kilobytes():
    assert imageaudit.parse_size("512kB") == 512_000


def test_parse_size_rejects_empty():
    with pytest.raises(ValueError):
        imageaudit.parse_size("")


def test_parse_size_rejects_unknown_unit():
    with pytest.raises(ValueError):
        imageaudit.parse_size("12 parsecs")


def test_format_size_bytes():
    assert imageaudit.format_size(512) == "512 B"


def test_format_size_megabytes():
    assert imageaudit.format_size(45_300_000) == "45.3 MB"


def test_format_size_rejects_negative():
    with pytest.raises(ValueError):
        imageaudit.format_size(-1)


def test_parse_history_basic():
    text = "120MB\tRUN apt-get install -y curl\n0B\tCMD [\"app\"]\n"
    layers = imageaudit.parse_history(text)
    assert len(layers) == 2
    assert layers[0]["size"] == 120_000_000
    assert layers[1]["command"] == 'CMD ["app"]'


def test_parse_history_skips_comments_and_blanks():
    text = "# header\n\n10MB\tCOPY . .\n"
    assert len(imageaudit.parse_history(text)) == 1


def test_parse_history_rejects_tabless_line():
    with pytest.raises(ValueError):
        imageaudit.parse_history("10MB COPY . .\n")


def test_total_size():
    layers = [{"size": 10, "command": "a"}, {"size": 32, "command": "b"}]
    assert imageaudit.total_size(layers) == 42


def test_largest_layers_order_and_limit():
    layers = [{"size": 5, "command": "a"}, {"size": 50, "command": "b"}, {"size": 20, "command": "c"}]
    top = imageaudit.largest_layers(layers, 2)
    assert [layer["command"] for layer in top] == ["b", "c"]


def test_largest_layers_ties_keep_file_order():
    layers = [{"size": 5, "command": "first"}, {"size": 5, "command": "second"}]
    assert imageaudit.largest_layers(layers, 1)[0]["command"] == "first"


def test_largest_layers_rejects_zero():
    with pytest.raises(ValueError):
        imageaudit.largest_layers([], 0)


def test_find_secrets_finds_env_copy():
    layers = [{"size": 1, "command": "COPY .env /app/.env"}]
    assert imageaudit.find_secrets(layers) == ["COPY .env /app/.env"]


def test_find_secrets_finds_arg_password():
    layers = [{"size": 1, "command": "ARG DB_PASSWORD"}]
    assert len(imageaudit.find_secrets(layers)) == 1


def test_find_secrets_clean():
    layers = [{"size": 1, "command": "RUN pip install -r requirements.txt"}]
    assert imageaudit.find_secrets(layers) == []


def test_cache_order_good():
    layers = [
        {"size": 1, "command": "COPY requirements.txt ."},
        {"size": 1, "command": "RUN pip install -r requirements.txt"},
        {"size": 1, "command": "COPY . ."},
    ]
    assert imageaudit.cache_order_ok(layers) is True


def test_cache_order_bad():
    layers = [
        {"size": 1, "command": "COPY . ."},
        {"size": 1, "command": "RUN npm ci"},
    ]
    assert imageaudit.cache_order_ok(layers) is False


def test_cache_order_no_copies_is_fine():
    assert imageaudit.cache_order_ok([{"size": 1, "command": "FROM base"}]) is True


def test_budget_report_within():
    layers = [{"size": 100, "command": "a"}, {"size": 50, "command": "b"}]
    report = imageaudit.budget_report(layers, 200)
    assert report["within"] is True
    assert report["over_by"] == 0
    assert report["total"] == 150


def test_budget_report_over():
    layers = [{"size": 300, "command": "a"}]
    report = imageaudit.budget_report(layers, 200)
    assert report["within"] is False
    assert report["over_by"] == 100


def test_budget_report_share_of_largest():
    layers = [{"size": 90, "command": "a"}, {"size": 10, "command": "b"}]
    report = imageaudit.budget_report(layers, 1000)
    assert report["share_of_largest"] == pytest.approx(0.9)


def test_budget_report_rejects_bad_budget():
    with pytest.raises(ValueError):
        imageaudit.budget_report([], -1)


def test_budget_report_empty_layers():
    report = imageaudit.budget_report([], 100)
    assert report["largest"] is None


def test_audit_orders_secrets_first():
    layers = [
        {"size": 900, "command": "COPY . ."},
        {"size": 100, "command": "COPY .env /app/.env"},
    ]
    findings = imageaudit.audit(layers, 1000)
    assert findings[0].startswith("secret in a layer")
    assert any("copied before dependencies" in finding for finding in findings)


def test_audit_clean_image_has_no_findings():
    layers = [
        {"size": 10, "command": "COPY requirements.txt ."},
        {"size": 20, "command": "RUN pip install -r requirements.txt"},
        {"size": 15, "command": "COPY . ."},
    ]
    assert imageaudit.audit(layers, 1000) == []
