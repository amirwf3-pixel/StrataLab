"""The passing band, as geometry and as an SVG plot.

A sieve analysis cannot say where the mass that was not recovered would have
gone, so the engine reports two passing bounds at every opening whose distance
apart is exactly the unrecovered percentage. This module draws those two
bounds. It never averages them, never fits one curve through them, and never
invents a middle value: the band *is* the missing-mass uncertainty and removing
it would remove the reason the engine reports it.

Everything here is a pure function of the engine's result document. It reads
``result.curve`` (the per-sieve bounds) and draws; it computes no soil
mechanics and changes no number.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any
from xml.sax.saxutils import escape

#: Plot area, in SVG user units, for the default figure.
DEFAULT_WIDTH = 760
DEFAULT_HEIGHT = 380
_PAD_LEFT = 62
_PAD_RIGHT = 18
_PAD_TOP = 16
_PAD_BOTTOM = 54

#: Percentage grid lines drawn across the plot.
_PERCENT_GRID = (0.0, 20.0, 40.0, 60.0, 80.0, 100.0)


@dataclass(frozen=True)
class BandPoint:
    """Both passing bounds at one sieve opening."""

    sieve: str
    """Recorded or generated sieve label."""

    opening_mm: float
    """Nominal opening, in millimetres."""

    lower_percent: float
    """Passing percentage if only recovered material is counted."""

    upper_percent: float
    """Passing percentage if the unrecovered mass is counted as passing."""

    @property
    def width_percent(self) -> float:
        """Return the distance between the two bounds, in percentage points.

        Returns:
            ``upper_percent - lower_percent``, which is the unrecovered
            percentage at this opening.
        """
        return self.upper_percent - self.lower_percent


@dataclass(frozen=True)
class BandGeometry:
    """Pixel geometry of the two passing bounds, ready to be drawn."""

    points: tuple[BandPoint, ...]
    """The sieve openings, in the engine's canonical order (coarsest first)."""

    x_min_mm: float
    """Left edge of the x axis, in millimetres."""

    x_max_mm: float
    """Right edge of the x axis, in millimetres."""

    width: int
    height: int

    @property
    def plot_left(self) -> float:
        """Return the x coordinate of the plot's left edge.

        Returns:
            The left padding, in user units.
        """
        return float(_PAD_LEFT)

    @property
    def plot_top(self) -> float:
        """Return the y coordinate of the plot's top edge.

        Returns:
            The top padding, in user units.
        """
        return float(_PAD_TOP)

    @property
    def plot_width(self) -> float:
        """Return the width of the plot area.

        Returns:
            Width in user units, excluding both side paddings.
        """
        return float(self.width - _PAD_LEFT - _PAD_RIGHT)

    @property
    def plot_height(self) -> float:
        """Return the height of the plot area.

        Returns:
            Height in user units, excluding the top and bottom paddings.
        """
        return float(self.height - _PAD_TOP - _PAD_BOTTOM)

    def x_px(self, opening_mm: float) -> float:
        """Map a sieve opening to a horizontal coordinate.

        Args:
            opening_mm: Opening in millimetres; must be positive.

        Returns:
            The horizontal coordinate, on a logarithmic axis.
        """
        low = math.log10(self.x_min_mm)
        high = math.log10(self.x_max_mm)
        fraction = (math.log10(opening_mm) - low) / (high - low)
        return self.plot_left + fraction * self.plot_width

    def y_px(self, percent: float) -> float:
        """Map a passing percentage to a vertical coordinate.

        Args:
            percent: Percentage passing, 0 to 100.

        Returns:
            The vertical coordinate; 0 % is at the bottom of the plot.
        """
        fraction = percent / 100.0
        return self.plot_top + (1.0 - fraction) * self.plot_height

    def lower_xy(self) -> tuple[tuple[float, float], ...]:
        """Return the lower bound as drawable points.

        Returns:
            One ``(x, y)`` pair per sieve opening, coarsest first.
        """
        return tuple((self.x_px(p.opening_mm), self.y_px(p.lower_percent)) for p in self.points)

    def upper_xy(self) -> tuple[tuple[float, float], ...]:
        """Return the upper bound as drawable points.

        Returns:
            One ``(x, y)`` pair per sieve opening, coarsest first.
        """
        return tuple((self.x_px(p.opening_mm), self.y_px(p.upper_percent)) for p in self.points)

    def band_polygon(self) -> tuple[tuple[float, float], ...]:
        """Return the closed outline of the region between the two bounds.

        The outline runs along the upper bound and returns along the lower
        bound, so it encloses exactly the mass that was not recovered.

        Returns:
            The polygon's vertices, in drawing order.
        """
        return self.upper_xy() + tuple(reversed(self.lower_xy()))

    @property
    def bounds_coincide(self) -> bool:
        """Whether both bounds are the same at every opening.

        This happens when the mass balance closes: the band then has zero
        width and the two drawn curves lie on top of each other.

        Returns:
            ``True`` when no opening has a non-zero band width.
        """
        return all(p.width_percent == 0.0 for p in self.points)


def band_points(result: Mapping[str, Any]) -> tuple[BandPoint, ...]:
    """Extract the two passing bounds from an engine result document.

    Args:
        result: A particle size distribution ``result`` mapping.

    Returns:
        One :class:`BandPoint` per curve row, in the engine's order.
    """
    points: list[BandPoint] = []
    for row in result.get("curve", ()):
        lower = row.get("percent_passing_lower_bound")
        upper = row.get("percent_passing_upper_bound")
        if lower is None or upper is None:  # pragma: no cover - the engine never emits this
            continue
        points.append(
            BandPoint(
                sieve=str(row.get("sieve", "")),
                opening_mm=float(row["opening_mm"]),
                lower_percent=float(lower),
                upper_percent=float(upper),
            )
        )
    return tuple(points)


def geometry_from_result(
    result: Mapping[str, Any],
    *,
    width: int = DEFAULT_WIDTH,
    height: int = DEFAULT_HEIGHT,
) -> BandGeometry:
    """Build the plot geometry for an engine result document.

    Args:
        result: A particle size distribution ``result`` mapping.
        width: Figure width in user units.
        height: Figure height in user units.

    Returns:
        The geometry of both passing bounds.

    Raises:
        ValueError: If the result contains no sieve openings at all.
    """
    points = band_points(result)
    if not points:
        raise ValueError("a gradation curve needs at least one sieve opening")

    openings = [point.opening_mm for point in points]
    low = min(openings)
    high = max(openings)
    if low == high:
        # A single opening cannot span a logarithmic axis; one decade of
        # context on each side keeps the point visible and the axis honest.
        low, high = low / math.sqrt(10.0), high * math.sqrt(10.0)

    return BandGeometry(
        points=points,
        x_min_mm=low,
        x_max_mm=high,
        width=width,
        height=height,
    )


def _line(points: Sequence[tuple[float, float]]) -> str:
    """Render a polyline's vertex list as an SVG ``points`` attribute.

    Args:
        points: The vertices.

    Returns:
        The attribute value, for example ``"12.5,300.0 40.0,280.5"``.
    """
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def _decade_ticks(low: float, high: float) -> list[float]:
    """Return the powers of ten that fall inside the axis range.

    Args:
        low: Smallest opening in millimetres.
        high: Largest opening in millimetres.

    Returns:
        The decade values, ascending.
    """
    start = math.floor(math.log10(low))
    stop = math.ceil(math.log10(high))
    ticks: list[float] = []
    for exponent in range(start, stop + 1):
        value = 10.0**exponent
        if low <= value <= high:
            ticks.append(value)
    return ticks


def _format_opening(value: float) -> str:
    """Format an opening for a tick label.

    Args:
        value: Opening in millimetres.

    Returns:
        A short label, for example ``"0.075"`` or ``"19"``.
    """
    if value >= 1.0:
        return f"{value:g}"
    return f"{value:.3g}"


def passing_band_svg(
    result: Mapping[str, Any],
    *,
    width: int = DEFAULT_WIDTH,
    height: int = DEFAULT_HEIGHT,
) -> str:
    """Render the two passing bounds and the band between them as SVG.

    Args:
        result: A particle size distribution ``result`` mapping.
        width: Figure width in user units.
        height: Figure height in user units.

    Returns:
        A self-contained SVG document. It contains no script, no external
        resource and no single-curve approximation of the gradation.

    Raises:
        ValueError: If the result contains no sieve openings at all.
    """
    geometry = geometry_from_result(result, width=width, height=height)
    left, top = geometry.plot_left, geometry.plot_top
    right = left + geometry.plot_width
    bottom = top + geometry.plot_height

    parts: list[str] = [
        (
            f'<svg class="band" xmlns="http://www.w3.org/2000/svg" '
            f'viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
            f'role="img" aria-label="Percent passing by mass against sieve opening, '
            f'showing the lower and upper passing bounds and the band between them">'
        ),
        "<style>"
        ".band text{font:12px system-ui,-apple-system,Segoe UI,Roboto,sans-serif;fill:#3b4652}"
        ".band .grid{stroke:#dfe5ec;stroke-width:1}"
        ".band .axis{stroke:#7c8d9e;stroke-width:1.2}"
        ".band .tick{stroke:#7c91a9;stroke-width:1}"
        ".band .band-area{fill:#2f6fb3;fill-opacity:.14;stroke:none}"
        ".band .upper{fill:none;stroke:#1f4e79;stroke-width:2.2;stroke-dasharray:7 4}"
        ".band .lower{fill:none;stroke:#1f4e79;stroke-width:2.2}"
        ".band .marker{fill:#fff;stroke:#1f4e79;stroke-width:1.6}"
        "</style>",
    ]

    for percent in _PERCENT_GRID:
        y = geometry.y_px(percent)
        parts.append(
            f'<line class="grid" x1="{left:.1f}" y1="{y:.1f}" x2="{right:.1f}" y2="{y:.1f}"/>'
        )
        parts.append(
            f'<text x="{left - 10:.1f}" y="{y + 4:.1f}" text-anchor="end">{percent:.0f}</text>'
        )

    for decade in _decade_ticks(geometry.x_min_mm, geometry.x_max_mm):
        x = geometry.x_px(decade)
        parts.append(
            f'<line class="grid" x1="{x:.1f}" y1="{top:.1f}" x2="{x:.1f}" y2="{bottom:.1f}"/>'
        )

    for point in geometry.points:
        x = geometry.x_px(point.opening_mm)
        parts.append(
            f'<line class="tick" x1="{x:.1f}" y1="{bottom - 5:.1f}" '
            f'x2="{x:.1f}" y2="{bottom:.1f}"/>'
        )
        parts.append(
            f'<text x="{x:.1f}" y="{bottom + 19:.1f}" text-anchor="middle">'
            f"{escape(_format_opening(point.opening_mm))}</text>"
        )

    parts.append(
        f'<rect class="axis" x="{left:.1f}" y="{top:.1f}" '
        f'width="{geometry.plot_width:.1f}" height="{geometry.plot_height:.1f}" fill="none"/>'
    )

    if len(geometry.points) >= 2:
        parts.append(f'<polygon class="band-area" points="{_line(geometry.band_polygon())}"/>')
        parts.append(f'<polyline class="upper" points="{_line(geometry.upper_xy())}"/>')
        parts.append(f'<polyline class="lower" points="{_line(geometry.lower_xy())}"/>')

    for x, y in geometry.upper_xy():
        parts.append(f'<circle class="marker" cx="{x:.1f}" cy="{y:.1f}" r="3"/>')
    for x, y in geometry.lower_xy():
        parts.append(f'<circle class="marker" cx="{x:.1f}" cy="{y:.1f}" r="3"/>')

    parts.append(
        f'<text x="{(left + right) / 2:.1f}" y="{height - 8:.1f}" text-anchor="middle">'
        "Sieve opening (mm, logarithmic scale)</text>"
    )
    parts.append(
        f'<text x="16" y="{(top + bottom) / 2:.1f}" text-anchor="middle" '
        f'transform="rotate(-90 16 {(top + bottom) / 2:.1f})">Percent passing by mass</text>'
    )
    parts.append("</svg>")
    return "".join(parts)


__all__ = [
    "BandGeometry",
    "BandPoint",
    "band_points",
    "geometry_from_result",
    "passing_band_svg",
]
