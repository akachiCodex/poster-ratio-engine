"""File and path naming utilities."""

from __future__ import annotations

import re
from pathlib import Path


def sanitize_base_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", name.strip())
    return cleaned.strip("_") or "output"


def build_file_name(base_name: str, ratio_label: str, size_label: str, ext: str) -> str:
    normalized_ratio = ratio_label.replace(":", "x")
    return f"{base_name}_{normalized_ratio}_{size_label}.{ext}"


def output_dir(base_name: str) -> Path:
    return Path("output") / base_name
