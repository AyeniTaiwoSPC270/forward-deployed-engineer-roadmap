import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import netcalc  # noqa: E402


def test_prefix_to_mask_24():
    assert netcalc.prefix_to_mask(24) == "255.255.255.0"


def test_prefix_to_mask_16():
    assert netcalc.prefix_to_mask(16) == "255.255.0.0"


def test_prefix_to_mask_31():
    assert netcalc.prefix_to_mask(31) == "255.255.255.254"


def test_prefix_to_mask_rejects_33():
    with pytest.raises(ValueError):
        netcalc.prefix_to_mask(33)


def test_ip_to_int_and_back():
    assert netcalc.ip_to_int("10.42.7.19") == (10 << 24) + (42 << 16) + (7 << 8) + 19
    assert netcalc.int_to_ip(netcalc.ip_to_int("203.0.113.10")) == "203.0.113.10"


def test_ip_rejects_bad_octet():
    with pytest.raises(ValueError):
        netcalc.ip_to_int("10.0.0.256")


def test_ip_rejects_short_address():
    with pytest.raises(ValueError):
        netcalc.ip_to_int("10.0.1")


def test_valid_ipv4_boolean():
    assert netcalc.valid_ipv4("192.168.0.1") is True
    assert netcalc.valid_ipv4("192.168.0") is False


def test_mask_to_prefix():
    assert netcalc.mask_to_prefix("255.255.255.0") == 24


def test_mask_to_prefix_rejects_non_contiguous():
    with pytest.raises(ValueError):
        netcalc.mask_to_prefix("255.0.255.0")


def test_network_address():
    assert netcalc.network_address("10.42.7.19", 16) == "10.42.0.0"


def test_broadcast_address():
    assert netcalc.broadcast_address("10.42.7.19", 24) == "10.42.7.255"


def test_usable_hosts_24():
    assert netcalc.usable_hosts(24) == 254


def test_usable_hosts_point_to_point():
    assert netcalc.usable_hosts(31) == 2
    assert netcalc.usable_hosts(32) == 1


def test_parse_cidr_rejects_host_bits():
    with pytest.raises(ValueError):
        netcalc.parse_cidr("10.42.7.19/24")


def test_parse_cidr_returns_network():
    assert netcalc.parse_cidr("10.42.0.0/16") == ("10.42.0.0", 16)


def test_in_subnet_true():
    assert netcalc.in_subnet("10.42.7.19", "10.42.0.0/16") is True


def test_in_subnet_false():
    assert netcalc.in_subnet("10.60.4.8", "10.42.0.0/16") is False


def test_overlaps_true():
    assert netcalc.overlaps("10.42.0.0/16", "10.42.7.0/24") is True


def test_overlaps_false():
    assert netcalc.overlaps("10.42.0.0/16", "10.60.0.0/16") is False


def test_longest_prefix_wins():
    routes = ["10.0.0.0/8", "10.42.0.0/16", "0.0.0.0/0"]
    assert netcalc.longest_prefix_route("10.42.7.19", routes) == "10.42.0.0/16"


def test_longest_prefix_default_route():
    assert netcalc.longest_prefix_route("8.8.8.8", ["10.42.0.0/16", "0.0.0.0/0"]) == "0.0.0.0/0"


def test_longest_prefix_no_route():
    assert netcalc.longest_prefix_route("8.8.8.8", ["10.42.0.0/16"]) is None


def test_longest_prefix_rejects_bad_routes_type():
    with pytest.raises(ValueError):
        netcalc.longest_prefix_route("8.8.8.8", "10.0.0.0/8")


def test_next_free_address_skips_reserved():
    assert netcalc.next_free_address("10.0.0.0/29", []) == "10.0.0.1"


def test_next_free_address_skips_used():
    assert netcalc.next_free_address("10.0.0.0/29", ["10.0.0.1", "10.0.0.2"]) == "10.0.0.3"


def test_next_free_address_exhausted():
    used = [f"10.0.0.{i}" for i in range(1, 7)]
    with pytest.raises(ValueError):
        netcalc.next_free_address("10.0.0.0/29", used)
