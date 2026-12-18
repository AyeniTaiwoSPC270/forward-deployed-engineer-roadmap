import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import contrast  # noqa: E402


def close(a, b, tol=0.01):
    return abs(a - b) <= tol


def test_parse_hex_long():
    assert contrast.parse_hex("#1a2b3c") == (26, 43, 60)


def test_parse_hex_short():
    assert contrast.parse_hex("#fff") == (255, 255, 255)


def test_parse_hex_without_hash():
    assert contrast.parse_hex("000000") == (0, 0, 0)


def test_parse_rejects_bad_length():
    with pytest.raises(ValueError):
        contrast.parse_hex("#12345")


def test_parse_rejects_non_hex():
    with pytest.raises(ValueError):
        contrast.parse_hex("#gggggg")


def test_luminance_black():
    assert contrast.luminance("#000000") == 0.0


def test_luminance_white():
    assert close(contrast.luminance("#ffffff"), 1.0, 1e-9)


def test_ratio_black_white_is_21():
    assert close(contrast.ratio("#000", "#fff"), 21.0)


def test_ratio_is_symmetric():
    assert contrast.ratio("#123456", "#abcdef") == contrast.ratio("#abcdef", "#123456")


def test_ratio_identical_is_one():
    assert close(contrast.ratio("#777777", "#777777"), 1.0)


def test_ratio_known_grey():
    # #767676 on white is the classic 4.54:1 AA boundary.
    assert close(contrast.ratio("#767676", "#ffffff"), 4.54, 0.02)


def test_passes_normal_text():
    assert contrast.passes("#000", "#fff") is True
    assert contrast.passes("#999", "#fff") is False


def test_passes_large_text_uses_three():
    assert contrast.passes("#949494", "#fff", large=True) is True


def test_passes_aaa_threshold():
    assert contrast.passes("#595959", "#fff", level="AAA") is True
    assert contrast.passes("#767676", "#fff", level="AAA") is False


def test_passes_rejects_bad_level():
    with pytest.raises(ValueError):
        contrast.passes("#000", "#fff", level="A")


def test_passes_rejects_non_bool_large():
    with pytest.raises(ValueError):
        contrast.passes("#000", "#fff", large=1)


def test_blend_halfway():
    assert contrast.blend("#000000", "#ffffff", 0.5) == "#808080"


def test_blend_full_foreground():
    assert contrast.blend("#123456", "#ffffff", 1.0) == "#123456"


def test_blend_rejects_bad_alpha():
    with pytest.raises(ValueError):
        contrast.blend("#000", "#fff", 1.5)


def test_audit_reports_each_pair():
    report = contrast.audit([("#000", "#fff"), ("#999", "#fff")])
    assert len(report) == 2
    assert report[0]["pass"] is True
    assert report[1]["pass"] is False


def test_audit_large_mode():
    report = contrast.audit([("#949494", "#fff")], large=True)
    assert report[0]["pass"] is True


def test_audit_rejects_non_list():
    with pytest.raises(ValueError):
        contrast.audit("#000")
