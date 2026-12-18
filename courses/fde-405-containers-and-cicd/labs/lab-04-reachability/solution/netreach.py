"""netreach.py — read published ports and networks, and find the step where it stops."""

from __future__ import annotations

_LOOPBACK = ("127.0.0.1", "::1", "localhost")
_WILD = ("0.0.0.0", "::", "[::]")


def parse_publish(spec: str) -> dict:
    """Parse '127.0.0.1:8080:80/tcp', '8080:80', or '80' into its parts."""
    if not isinstance(spec, str) or not spec.strip():
        raise ValueError("spec must be a non-empty string")
    body = spec.strip()
    protocol = "tcp"
    if "/" in body:
        body, protocol = body.rsplit("/", 1)
        if protocol not in ("tcp", "udp"):
            raise ValueError(f"unsupported protocol {protocol!r}")
    parts = body.split(":")
    if len(parts) == 1:
        host_ip, host_port, container_port = "0.0.0.0", None, parts[0]
    elif len(parts) == 2:
        host_ip, host_port, container_port = "0.0.0.0", parts[0], parts[1]
    elif len(parts) == 3:
        host_ip, host_port, container_port = parts
    else:
        raise ValueError(f"cannot parse publish spec {spec!r}")
    try:
        container = int(container_port)
        host = int(host_port) if host_port else None
    except ValueError:
        raise ValueError(f"ports must be numbers in {spec!r}")
    if not 1 <= container <= 65535:
        raise ValueError("container port out of range")
    if host is not None and not (1 <= host <= 65535):
        raise ValueError("host port out of range")
    return {"host_ip": host_ip, "host_port": host, "container_port": container, "protocol": protocol}


def published_to_world(spec: str) -> bool:
    """True when the mapping is reachable from outside the host."""
    return parse_publish(spec)["host_ip"] not in _LOOPBACK


def listener_ok(bind: str) -> bool:
    """True when an application listening on `bind` accepts connections from outside its namespace."""
    if not isinstance(bind, str) or not bind:
        raise ValueError("bind must be a non-empty string")
    return bind in _WILD


def share_network(left: list[str], right: list[str]) -> bool:
    """True when two sets of network names intersect."""
    for name in (left, right):
        if not isinstance(name, list):
            raise ValueError("networks must be lists of names")
    return bool(set(left) & set(right))


def egress_allowed(host: str, port: int, allow: list[str]) -> bool:
    """Match 'host:port' against an allow-list that supports '*.example.com'."""
    if not isinstance(host, str) or not host:
        raise ValueError("host must be a non-empty string")
    if not isinstance(port, int) or isinstance(port, bool) or not 1 <= port <= 65535:
        raise ValueError("port must be 1..65535")
    for entry in allow:
        entry_host, _, entry_port = entry.rpartition(":")
        if entry_port != "*" and entry_port != str(port):
            continue
        if entry_host == host:
            return True
        if entry_host.startswith("*.") and host.endswith(entry_host[1:]):
            return True
    return False


def diagnose(facts: dict) -> int:
    """Return the first failing step, 1 to 6, from the six-step method; 0 when all pass."""
    keys = ("running", "listening", "self_ok", "sibling_ok", "host_ok", "external_ok")
    for key in keys:
        if key not in facts:
            raise ValueError(f"missing fact {key!r}")
        if not isinstance(facts[key], bool):
            raise ValueError(f"fact {key!r} must be a boolean")
    for step, key in enumerate(keys, start=1):
        if not facts[key]:
            return step
    return 0


def explain(step: int) -> str:
    """The sentence a runbook would print for that step."""
    messages = {
        0: "reachable from every layer tested",
        1: "the container is not running",
        2: "nothing is listening inside the container on that port",
        3: "the container cannot reach itself: wrong port or wrong interface",
        4: "a sibling container on the same network cannot reach it: check membership",
        5: "the host cannot reach the published port: check the publish spec",
        6: "the outside world cannot reach it: firewall, security group, or NAT",
    }
    if step not in messages:
        raise ValueError("step must be 0..6")
    return messages[step]
