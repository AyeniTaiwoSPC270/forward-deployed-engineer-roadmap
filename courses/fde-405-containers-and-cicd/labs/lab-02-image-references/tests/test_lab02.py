import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import refs  # noqa: E402

DIGEST = "sha256:" + "a" * 64
OTHER = "sha256:" + "b" * 64


def test_parse_short_name_gets_docker_hub_and_library():
    parts = refs.parse_reference("nginx")
    assert parts["registry"] == "docker.io"
    assert parts["repository"] == "library/nginx"
    assert parts["tag"] == "latest"


def test_parse_tag():
    parts = refs.parse_reference("nginx:1.25-alpine")
    assert parts["tag"] == "1.25-alpine"


def test_parse_registry_with_dot():
    parts = refs.parse_reference("registry.example.com/team/app:1.4.2")
    assert parts["registry"] == "registry.example.com"
    assert parts["repository"] == "team/app"
    assert parts["tag"] == "1.4.2"


def test_parse_localhost_registry():
    parts = refs.parse_reference("localhost:5000/app:dev")
    assert parts["registry"] == "localhost:5000"
    assert parts["tag"] == "dev"


def test_parse_digest_only():
    parts = refs.parse_reference(f"team/app@{DIGEST}")
    assert parts["digest"] == DIGEST
    assert parts["tag"] == ""


def test_parse_tag_and_digest():
    parts = refs.parse_reference(f"team/app:1.4.2@{DIGEST}")
    assert parts["tag"] == "1.4.2"
    assert parts["digest"] == DIGEST


def test_parse_rejects_empty():
    with pytest.raises(ValueError):
        refs.parse_reference("")


def test_parse_rejects_bad_digest():
    with pytest.raises(ValueError):
        refs.parse_reference("team/app@sha256:abc")


def test_normalise_short_name():
    assert refs.normalise("nginx") == "docker.io/library/nginx:latest"


def test_normalise_pinned():
    assert refs.normalise(f"team/app:1.0@{DIGEST}") == f"docker.io/team/app:1.0@{DIGEST}"


def test_is_pinned_true():
    assert refs.is_pinned(f"team/app@{DIGEST}") is True


def test_is_pinned_false_for_tag():
    assert refs.is_pinned("team/app:1.4.2") is False


def test_same_image_by_digest_ignores_tag():
    assert refs.same_image(f"team/app:1.0@{DIGEST}", f"team/app:2.0@{DIGEST}") is True


def test_same_image_different_digests():
    assert refs.same_image(f"team/app@{DIGEST}", f"team/app@{OTHER}") is False


def test_same_image_by_name_when_unpinned():
    assert refs.same_image("team/app:1.0", "docker.io/team/app:1.0") is True


def test_mutable_tag_violations_lists_latest_and_prod():
    bad = refs.mutable_tag_violations(["app:latest", "app:1.4.2", "app:prod", f"app@{DIGEST}"])
    assert bad == ["app:latest", "app:prod"]


def test_mutable_tag_violations_default_tag_is_latest():
    assert refs.mutable_tag_violations(["team/app"]) == ["team/app"]


def test_deploy_reference_returns_digest_form():
    assert refs.deploy_reference(f"registry.example.com/team/app:1.0@{DIGEST}") == \
        f"registry.example.com/team/app@{DIGEST}"


def test_deploy_reference_rejects_unpinned():
    with pytest.raises(ValueError):
        refs.deploy_reference("team/app:1.4.2")


def test_tag_report_counts():
    report = refs.tag_report(["app:latest", f"app@{DIGEST}", "other:1.0", f"app:2.0@{OTHER}"])
    assert report["total"] == 4
    assert report["pinned"] == 2
    assert report["mutable"] == 1
    assert report["repositories"] == 2
