#!/usr/bin/env python3
"""CLI entry point for poster ratio engine."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, UnidentifiedImageError

from poster_engine.image_processor import ExportConfig, export_target
from poster_engine.naming import output_dir, sanitize_base_name
from poster_engine.sizes import build_targets

VALID_FORMATS = {"jpg", "png"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate poster print variants for common ratios.")
    parser.add_argument("input_path", type=Path, help="Path to source image")
    parser.add_argument("--name", required=True, help="Base name for generated files")
    parser.add_argument(
        "--bg",
        default="white",
        choices=["white", "transparent"],
        help="Padding background (PNG only for transparency)",
    )
    parser.add_argument(
        "--formats",
        default="jpg,png",
        help="Comma-separated output formats. Allowed: jpg,png",
    )
    return parser.parse_args()


def parse_formats(raw_formats: str) -> set[str]:
    formats = {item.strip().lower() for item in raw_formats.split(",") if item.strip()}
    invalid = formats - VALID_FORMATS
    if invalid:
        raise ValueError(f"Invalid formats: {', '.join(sorted(invalid))}. Use jpg,png.")
    if not formats:
        raise ValueError("No output formats selected.")
    return formats


def create_zip(folder: Path, zip_path: Path) -> None:
    with ZipFile(zip_path, "w", ZIP_DEFLATED) as archive:
        for file_path in sorted(folder.glob("*")):
            if file_path.is_file():
                archive.write(file_path, arcname=file_path.name)


def main() -> int:
    args = parse_args()

    try:
        formats = parse_formats(args.formats)
    except ValueError as exc:
        print(f"[ERROR] {exc}")
        return 2

    if not args.input_path.exists() or not args.input_path.is_file():
        print(f"[ERROR] Input file not found: {args.input_path}")
        return 2

    base_name = sanitize_base_name(args.name)
    destination = output_dir(base_name)
    destination.mkdir(parents=True, exist_ok=True)

    print(f"[INFO] Loading image: {args.input_path}")
    try:
        with Image.open(args.input_path) as source:
            source.load()
            targets = build_targets()
            config = ExportConfig(formats=formats, bg_mode=args.bg)
            generated_count = 0

            for target in targets:
                print(
                    f"[INFO] Processing {target.ratio_label} {target.size_label} "
                    f"({target.width_px}x{target.height_px}px)"
                )
                files = export_target(source, base_name, target, destination, config)
                generated_count += len(files)

    except UnidentifiedImageError:
        print(f"[ERROR] Unsupported or invalid image file: {args.input_path}")
        return 2
    except OSError as exc:
        print(f"[ERROR] Failed to process image: {exc}")
        return 1

    zip_path = destination.parent / f"{base_name}.zip"
    create_zip(destination, zip_path)

    print(f"[INFO] Done. Generated {generated_count} file(s) in {destination}")
    print(f"[INFO] ZIP archive: {zip_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
