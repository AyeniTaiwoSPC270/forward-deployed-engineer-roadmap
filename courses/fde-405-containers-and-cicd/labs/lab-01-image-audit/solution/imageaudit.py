"""imageaudit.py — read a Dockerfile and a layer listing, and say what is wrong."""

from __future__ import annotations

_UNITS = {"b": 1, "kb": 1000, "mb": 1000**2, "gb": 1000**3}
_SECRET_MARKERS = (".env", "id_rsa", "credentials", "secret", "password", "api_key", "token")
_DEP_INSTALL = ("pip install", "npm install", "npm ci", "yarn install", "apt-get install",
                "apt install", "go mod download", "bundle install")


def parse_size(text: str) -> int:
    """Parse '1.2GB', '45.3 MB', '512kB', '0B' into bytes. Base 1000."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("size must be a non-empty string")
    body = text.strip().replace(" ", "").lower()
    index = 0
    while index < len(body) and (body[index].isdigit() or body[index] == "."):
        index += 1
    number, unit = body[:index], body[index:]
    if not number or unit not in _UNITS:
        raise ValueError(f"cannot parse size {text!r}")
    try:
        value = float(number)
    except ValueError:
        raise ValueError(f"cannot parse size {text!r}")
    return int(round(value * _UNITS[unit]))


def format_size(value: int) -> str:
    """Render bytes the way `docker history` does, in base 1000."""
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError("value must be a non-negative integer")
    for unit, factor in (("GB", 1000**3), ("MB", 1000**2), ("kB", 1000)):
        if value >= factor:
            return f"{value / factor:.1f} {unit}"
    return f"{value} B"


def parse_history(text: str) -> list[dict]:
    """Parse 'SIZE<TAB>COMMAND' lines into layer dicts, in file order."""
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    layers = []
    for line in text.splitlines():
        line = line.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if "\t" not in line:
            raise ValueError(f"line has no tab: {line!r}")
        size, command = line.split("\t", 1)
        layers.append({"size": parse_size(size.strip()), "command": command.strip()})
    return layers


def total_size(layers: list[dict]) -> int:
    return sum(layer["size"] for layer in layers)


def largest_layers(layers: list[dict], n: int = 3) -> list[dict]:
    """Largest first; ties keep file order."""
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("n must be a positive integer")
    indexed = list(enumerate(layers))
    indexed.sort(key=lambda pair: (-pair[1]["size"], pair[0]))
    return [layer for _, layer in indexed[:n]]


def find_secrets(layers: list[dict]) -> list[str]:
    """Commands that would bake a secret into the image, in file order."""
    found = []
    for layer in layers:
        command = layer["command"].lower()
        if any(marker in command for marker in _SECRET_MARKERS):
            found.append(layer["command"])
    return found


def cache_order_ok(layers: list[dict]) -> bool:
    """False when source is copied before dependencies are installed."""
    dep_seen = False
    for layer in layers:
        command = layer["command"]
        lowered = command.lower()
        if any(install in lowered for install in _DEP_INSTALL):
            dep_seen = True
        copies_source = lowered.startswith(("copy . ", "copy . .", "add . "))
        if copies_source and not dep_seen:
            return False
    return True


def budget_report(layers: list[dict], budget: int) -> dict:
    """Total, budget and what is over. `over_by` is 0 when within budget."""
    if not isinstance(budget, int) or isinstance(budget, bool) or budget < 0:
        raise ValueError("budget must be a non-negative integer")
    total = total_size(layers)
    biggest = largest_layers(layers, 1)
    return {
        "total": total,
        "budget": budget,
        "over_by": max(0, total - budget),
        "within": total <= budget,
        "largest": biggest[0] if biggest else None,
        "share_of_largest": (biggest[0]["size"] / total) if total and biggest else 0.0,
    }


def audit(layers: list[dict], budget: int) -> list[str]:
    """The findings a reviewer would write, worst first, as short sentences."""
    findings = []
    secrets = find_secrets(layers)
    if secrets:
        findings.append(f"secret in a layer: {secrets[0]}")
    if not cache_order_ok(layers):
        findings.append("source copied before dependencies were installed")
    report = budget_report(layers, budget)
    if not report["within"]:
        findings.append(f"image is {format_size(report['over_by'])} over budget")
    if report["share_of_largest"] >= 0.5 and report["largest"]:
        findings.append(f"one layer is {report['share_of_largest']:.0%} of the image")
    return findings
