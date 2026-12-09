"""WCAG 2.1 AA colour contrast for every text/background pair the stylesheet uses, in light and dark mode."""
import re
from pathlib import Path

import pytest

CSS = (Path(__file__).resolve().parents[1] / "glucocare" / "static" / "style.css").read_text(encoding="utf-8")


def _tokens(block: str) -> dict:
    return dict(re.findall(r"--([\w-]+):\s*(#[0-9a-fA-F]{6})", block))


def _themes():
    root = re.search(r":root\s*\{(.*?)\}", CSS, re.S).group(1)
    dark = re.search(r"prefers-color-scheme: dark\)\s*\{\s*:root\s*\{(.*?)\}", CSS, re.S).group(1)
    light = _tokens(root)
    return {"light": light, "dark": {**light, **_tokens(dark)}}


def _lum(hex_):
    rgb = [int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


PAIRS = [
    ("text", "bg"), ("text", "card"), ("muted", "card"), ("muted", "bot"),
    ("brand", "card"), ("brand-ink", "brand"), ("bot-ink", "bot"), ("user-ink", "user"),
    ("low", "card"), ("medium", "card"), ("high", "card"),
    ("warn-ink", "warn-bg"), ("danger-ink", "danger-bg"), ("text", "brand-soft"), ("brand", "brand-soft"),
]


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("fg,bg", PAIRS)
def test_contrast_is_at_least_aa(theme, fg, bg):
    t = _themes()[theme]
    assert contrast(t[fg], t[bg]) >= 4.5, f"{theme}: {fg} on {bg} = {contrast(t[fg], t[bg]):.2f}"


def test_css_respects_user_preferences_and_targets():
    assert "prefers-reduced-motion: reduce" in CSS and "prefers-color-scheme: dark" in CSS
    assert ":focus-visible" in CSS and "min-height: 44px" in CSS and "@media print" in CSS
