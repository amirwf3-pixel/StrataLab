"""Contrast regression tests for the interface's colours.

The ratios are computed with the WCAG 2.2 relative-luminance formula from the
hex values in the stylesheet and in the chart, so an edit that lowers a colour
below its threshold fails here instead of in an audit nobody ran. The thresholds
are the standards' own: 3:1 for the boundary of a user-interface component and
for a meaningful graphic (SC 1.4.11), 4.5:1 for normal text (SC 1.4.3).

What this file deliberately does not do: it does not claim conformance, it does
not measure rendered pixels, and it does not test anything a browser computes.
It tests the declared colours, which is the part a change can break silently.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STYLESHEET = ROOT / "src" / "stratalab" / "web" / "static" / "app.css"
CHART = ROOT / "src" / "stratalab" / "web" / "chart.py"

#: Minimum ratio for a component boundary or a meaningful graphic (SC 1.4.11).
NON_TEXT_MINIMUM = 3.0

#: Minimum ratio for normal-size text (SC 1.4.3).
TEXT_MINIMUM = 4.5


def _channels(colour: str) -> tuple[int, int, int]:
    """Return the red, green and blue channels of a hex colour.

    Args:
        colour: CSS hex colour, ``#rgb`` or ``#rrggbb``.

    Returns:
        Three integers in 0-255.

    Raises:
        ValueError: If the value is not a six- or three-digit hex colour.
    """
    digits = colour.strip().lstrip("#")
    if len(digits) == 3:
        digits = "".join(character * 2 for character in digits)
    if len(digits) != 6:
        raise ValueError(f"not a hex colour: {colour!r}")
    return int(digits[0:2], 16), int(digits[2:4], 16), int(digits[4:6], 16)


def _linear(channel: int) -> float:
    """Linearise one 8-bit sRGB channel.

    Args:
        channel: Channel value in 0-255.

    Returns:
        The linear-light value defined by WCAG 2.2.
    """
    value = channel / 255
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def relative_luminance(colour: str) -> float:
    """Return the WCAG 2.2 relative luminance of a colour.

    Args:
        colour: CSS hex colour.

    Returns:
        The luminance, 0 for black and 1 for white.
    """
    red, green, blue = (_linear(channel) for channel in _channels(colour))
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast_ratio(first: str, second: str) -> float:
    """Return the WCAG 2.2 contrast ratio between two colours.

    Args:
        first: CSS hex colour.
        second: CSS hex colour.

    Returns:
        The ratio, between 1 and 21.
    """
    lighter, darker = sorted((relative_luminance(first), relative_luminance(second)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def stylesheet() -> str:
    """Return the stylesheet's text.

    Returns:
        The contents of ``app.css``.
    """
    return STYLESHEET.read_text(encoding="utf-8")


def variables() -> dict[str, str]:
    """Return the custom properties the stylesheet declares.

    Returns:
        Property name without its leading dashes, mapped to its hex value.
    """
    return {
        name: value
        for name, value in re.findall(r"--([a-z-]+):\s*(#[0-9a-fA-F]{3,6})\s*;", stylesheet())
    }


def figure_background() -> str:
    """Return the hex colour behind the chart.

    Returns:
        The resolved colour of the rule that draws the chart's frame.

    Raises:
        AssertionError: If the figure's background is not a custom property.
    """
    rule = re.search(r"\.figure\s*\{([^}]*)\}", stylesheet())
    assert rule is not None, "the .figure rule is missing from the stylesheet"
    background = re.search(r"background:\s*var\(--([a-z-]+)\)", rule.group(1))
    assert background is not None, "the .figure rule does not set a custom-property background"
    return variables()[background.group(1)]


def chart_stroke(class_name: str) -> str:
    """Return the stroke colour the chart's inline stylesheet gives a class.

    Args:
        class_name: Class name without the leading dot, for example ``axis``.

    Returns:
        The hex colour.

    Raises:
        AssertionError: If the class has no stroke rule.
    """
    text = CHART.read_text(encoding="utf-8")
    found = re.search(rf"\.band \.{class_name}\{{stroke:(#[0-9a-fA-F]{{6}})", text)
    assert found is not None, f"the chart has no stroke for .{class_name}"
    return found.group(1)


def assert_ratio(colour: str, background: str, minimum: float, what: str) -> None:
    """Assert one colour against one background.

    Args:
        colour: Foreground colour.
        background: Background colour.
        minimum: Required ratio.
        what: Description used in the failure message.
    """
    ratio = contrast_ratio(colour, background)
    assert ratio >= minimum, f"{what}: {colour} on {background} is {ratio:.2f}:1, needs {minimum}"
    # Print the measurement so a failing run shows what changed.
    print(f"{what}: {colour} on {background} = {ratio:.2f}:1 (minimum {minimum})")


def test_control_boundary_reaches_the_non_text_minimum() -> None:
    """The border of an input, a select and a secondary button reaches 3:1."""
    palette = variables()
    boundary = palette["control-line"]
    for background in ("surface", "surface-alt", "bg"):
        assert_ratio(boundary, palette[background], NON_TEXT_MINIMUM, "control boundary")


def test_control_rules_use_the_control_colour() -> None:
    """The rules that draw a control's boundary use the colour measured above."""
    text = stylesheet()
    controls = re.search(r'input\[type="text"\][^{]*\{([^}]*)\}', text)
    assert controls is not None, "the input/select rule is missing"
    assert "var(--control-line)" in controls.group(1), (
        "the input and select border no longer uses --control-line"
    )
    secondary = re.search(r"button\.secondary\s*\{([^}]*)\}", text)
    assert secondary is not None, "the secondary-button rule is missing"
    assert "var(--control-line)" in secondary.group(1), (
        "the secondary-button border no longer uses --control-line"
    )


def test_chart_axis_and_ticks_reach_the_non_text_minimum() -> None:
    """The chart's axis and tick marks reach 3:1 against the chart's background."""
    palette = variables()
    backgrounds = (figure_background(), palette["surface"])
    for class_name in ("axis", "tick"):
        stroke = chart_stroke(class_name)
        for background in backgrounds:
            assert_ratio(stroke, background, NON_TEXT_MINIMUM, f"chart {class_name}")


def test_chart_axis_is_darker_than_its_ticks() -> None:
    """The axis stays more prominent than the ticks, so the scale still reads."""
    background = figure_background()
    assert contrast_ratio(chart_stroke("axis"), background) > contrast_ratio(
        chart_stroke("tick"), background
    )


def test_muted_text_reaches_the_text_minimum() -> None:
    """Supporting text reaches 4.5:1 on every background it is drawn on."""
    palette = variables()
    for background in ("surface", "surface-alt", "bg"):
        assert_ratio(palette["muted"], palette[background], TEXT_MINIMUM, "muted text")


def test_body_and_label_text_stay_above_the_text_minimum() -> None:
    """The text colours that already passed keep their margin."""
    palette = variables()
    for name in ("ink", "ink-soft", "err"):
        for background in ("surface", "bg"):
            assert_ratio(palette[name], palette[background], TEXT_MINIMUM, f"{name} text")


def test_the_skip_link_text_reaches_the_text_minimum() -> None:
    """The skip link is legible on the surface it appears on when focused."""
    palette = variables()
    rule = re.search(r"\.skip\s*\{([^}]*)\}", stylesheet())
    assert rule is not None, "the skip link has no styling"
    assert "var(--accent)" in rule.group(1), "the skip link no longer uses the accent colour"
    assert_ratio(palette["accent"], palette["surface"], TEXT_MINIMUM, "skip link text")
