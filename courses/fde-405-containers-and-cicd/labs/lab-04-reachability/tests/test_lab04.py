import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import netreach  # noqa: E402


def test_parse_publish_short_form_gets_wildcard():
    parts = netreach.parse_publish("80")
    assert parts["host_ip"] == "0.0.0.0"
    assert parts["host_port"] is None
    assert parts["container_port"] == 80


def test_parse_publish_two_parts():
    parts = netreach.parse_publish("8080:80")
    assert parts["host_port"] == 8080
    assert parts["container_port"] == 80
    assert parts["protocol"] == "tcp"


def test_parse_publish_full_form():
    parts = netreach.parse_publish("127.0.0.1:8080:8000/udp")
    assert parts["host_ip"] == "127.0.0.1"
    assert parts["host_port"] == 8080
    assert parts["container_port"] == 8000
    assert parts["protocol"] == "udp"


def test_parse_publish_rejects_empty():
    with pytest.raises(ValueError):
        netreach.parse_publish("")


def test_parse_publish_rejects_bad_protocol():
    with pytest.raises(ValueError):
        netreach.parse_publish("8080:80/sctp")


def test_parse_publish_rejects_port_out_of_range():
    with pytest.raises(ValueError):
        netreach.parse_publish("8080:70000")


def test_parse_publish_rejects_non_numeric():
    with pytest.raises(ValueError):
        netreach.parse_publish("http:80")


def test_published_to_world_true_for_wildcard():
    assert netreach.published_to_world("8080:80") is True


def test_published_to_world_false_for_loopback():
    assert netreach.published_to_world("127.0.0.1:8080:80") is False


def test_listener_ok_wildcard():
    assert netreach.listener_ok("0.0.0.0") is True


def test_listener_ok_ipv6_wildcard():
    assert netreach.listener_ok("::") is True


def test_listener_not_ok_loopback():
    assert netreach.listener_ok("127.0.0.1") is False


def test_listener_rejects_empty():
    with pytest.raises(ValueError):
        netreach.listener_ok("")


def test_share_network_intersection():
    assert netreach.share_network(["app-net", "default"], ["default"]) is True


def test_share_network_disjoint():
    assert netreach.share_network(["app-net"], ["other"]) is False


def test_share_network_rejects_non_list():
    with pytest.raises(ValueError):
        netreach.share_network("app-net", ["x"])


def test_egress_exact_match():
    assert netreach.egress_allowed("api.partner.com", 443, ["api.partner.com:443"]) is True


def test_egress_wildcard_subdomain():
    assert netreach.egress_allowed("smtp.provider.com", 587, ["*.provider.com:587"]) is True


def test_egress_wrong_port():
    assert netreach.egress_allowed("api.partner.com", 80, ["api.partner.com:443"]) is False


def test_egress_port_wildcard():
    assert netreach.egress_allowed("api.partner.com", 8443, ["api.partner.com:*"]) is True


def test_egress_wildcard_does_not_match_bare_domain():
    assert netreach.egress_allowed("provider.com", 443, ["*.provider.com:443"]) is False


def test_diagnose_all_good_is_zero():
    facts = dict(running=True, listening=True, self_ok=True, sibling_ok=True, host_ok=True, external_ok=True)
    assert netreach.diagnose(facts) == 0


def test_diagnose_stops_at_the_publish_spec():
    facts = dict(running=True, listening=True, self_ok=True, sibling_ok=True, host_ok=False, external_ok=False)
    assert netreach.diagnose(facts) == 5


def test_diagnose_first_failure_wins():
    facts = dict(running=True, listening=False, self_ok=False, sibling_ok=False, host_ok=False, external_ok=False)
    assert netreach.diagnose(facts) == 2


def test_diagnose_rejects_missing_fact():
    with pytest.raises(ValueError):
        netreach.diagnose({"running": True})


def test_explain_rejects_out_of_range():
    with pytest.raises(ValueError):
        netreach.explain(7)


def test_explain_names_the_interface_problem():
    assert "same network" in netreach.explain(4)
