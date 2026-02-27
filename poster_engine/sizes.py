"""Target size definitions for poster export."""

from __future__ import annotations

from dataclasses import dataclass

DPI = 300


@dataclass(frozen=True)
class TargetSpec:
    ratio_label: str
    size_label: str
    width_px: int
    height_px: int


def _inches_to_px(value_in_inches: float) -> int:
    return int(round(value_in_inches * DPI))


def _mm_to_px(value_in_mm: float) -> int:
    return int(round((value_in_mm / 25.4) * DPI))


RATIO_TARGETS_INCHES: dict[str, list[tuple[float, float]]] = {
    "2x3": [(4, 6), (8, 12), (12, 18), (24, 36)],
    "3x4": [(6, 8), (9, 12), (12, 16)],
    "4x5": [(8, 10), (16, 20)],
    "11x14": [(11, 14)],
}

A_SERIES_MM: dict[str, tuple[float, float]] = {
    "A4": (210, 297),
    "A3": (297, 420),
    "A2": (420, 594),
}


def build_targets() -> list[TargetSpec]:
    targets: list[TargetSpec] = []

    for ratio_label, sizes in RATIO_TARGETS_INCHES.items():
        for width_in, height_in in sizes:
            size_label = f"{int(width_in)}x{int(height_in)}"
            targets.append(
                TargetSpec(
                    ratio_label=ratio_label,
                    size_label=size_label,
                    width_px=_inches_to_px(width_in),
                    height_px=_inches_to_px(height_in),
                )
            )

    for paper_label, (width_mm, height_mm) in A_SERIES_MM.items():
        targets.append(
            TargetSpec(
                ratio_label="A-series",
                size_label=paper_label,
                width_px=_mm_to_px(width_mm),
                height_px=_mm_to_px(height_mm),
            )
        )

    return targets
