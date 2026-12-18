"""contrast.py — WCAG contrast ratios, computed rather than guessed."""

from __future__ import annotations


def parse_hex(color: str) -> tuple[int, int, int]:
    if not isinstance(color, str):
        raise ValueError("colour must be a string")
    text = color.strip().lstrip("#")
    if len(text) == 3:
        text = "".join(char * 2 for char in text)
    if len(text) != 6:
        raise ValueError("colour must be #rgb or #rrggbb")
    try:
        return tuple(int(text[index:index + 2], 16) for index in (0, 2, 4))
    except ValueError as exc:
        raise ValueError("colour contains non-hex characters") from exc


def _channel(value: int) -> float:
    c = value / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(color: str) -> float:
    r, g, b = parse_hex(color)
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def ratio(foreground: str, background: str) -> float:
    light = luminance(foreground)
    dark = luminance(background)
    if light < dark:
        light, dark = dark, light
    return (light + 0.05) / (dark + 0.05)


def passes(foreground: str, background: str, large: bool = False, level: str = "AA") -> bool:
    if not isinstance(large, bool):
        raise ValueError("large must be a boolean")
    if level not in {"AA", "AAA"}:
        raise ValueError("level must be AA or AAA")
    if level == "AAA":
        threshold = 4.5 if large else 7.0
    else:
        threshold = 3.0 if large else 4.5
    return ratio(foreground, background) >= threshold


def blend(foreground: str, background: str, alpha: float) -> str:
    if isinstance(alpha, bool) or not isinstance(alpha, (int, float)) or not 0 <= alpha <= 1:
        raise ValueError("alpha must be between 0 and 1")
    fg = parse_hex(foreground)
    bg = parse_hex(background)
    mixed = [round(alpha * f + (1 - alpha) * b) for f, b in zip(fg, bg)]
    return "#" + "".join(f"{value:02x}" for value in mixed)


def audit(pairs: list[tuple[str, str]], large: bool = False) -> list[dict]:
    if not isinstance(pairs, list):
        raise ValueError("pairs must be a list")
    report = []
    for foreground, background in pairs:
        value = ratio(foreground, background)
        report.append(
            {
                "foreground": foreground,
                "background": background,
                "ratio": round(value, 2),
                "pass": value >= (3.0 if large else 4.5),
            }
        )
    return report
