"""Core image processing for poster targets."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageFilter

from poster_engine.naming import build_file_name
from poster_engine.sizes import DPI, TargetSpec

JPG_BG_RGBA = (255, 255, 255, 255)
WHITE_RGBA = (255, 255, 255, 255)
TRANSPARENT_RGBA = (255, 255, 255, 0)


@dataclass(frozen=True)
class ExportConfig:
    formats: set[str]
    bg_mode: str


def _fit_with_padding(
    image: Image.Image,
    target_width: int,
    target_height: int,
    rgba_background: tuple[int, int, int, int],
) -> Image.Image:
    source = image.convert("RGBA")
    source_w, source_h = source.size

    scale = min(target_width / source_w, target_height / source_h)
    resized_w = max(1, int(round(source_w * scale)))
    resized_h = max(1, int(round(source_h * scale)))

    resized = source.resize((resized_w, resized_h), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (target_width, target_height), rgba_background)
    offset = ((target_width - resized_w) // 2, (target_height - resized_h) // 2)
    canvas.paste(resized, offset, resized)
    return canvas


def _apply_print_sharpening(image: Image.Image) -> Image.Image:
    return image.filter(ImageFilter.UnsharpMask(radius=1.1, percent=85, threshold=3))


def export_target(
    input_image: Image.Image,
    base_name: str,
    target: TargetSpec,
    output_folder: Path,
    config: ExportConfig,
) -> list[Path]:
    files: list[Path] = []

    png_bg = TRANSPARENT_RGBA if config.bg_mode == "transparent" else WHITE_RGBA
    png_image = _fit_with_padding(input_image, target.width_px, target.height_px, png_bg)
    png_image = _apply_print_sharpening(png_image)

    if "png" in config.formats:
        png_name = build_file_name(base_name, target.ratio_label, target.size_label, "png")
        png_path = output_folder / png_name
        png_image.save(png_path, format="PNG", dpi=(DPI, DPI))
        files.append(png_path)

    if "jpg" in config.formats:
        jpg_canvas = Image.new("RGBA", png_image.size, JPG_BG_RGBA)
        jpg_canvas.paste(png_image, mask=png_image.split()[3])
        jpg_image = jpg_canvas.convert("RGB")

        jpg_name = build_file_name(base_name, target.ratio_label, target.size_label, "jpg")
        jpg_path = output_folder / jpg_name
        jpg_image.save(
            jpg_path,
            format="JPEG",
            quality=95,
            optimize=True,
            progressive=True,
            dpi=(DPI, DPI),
        )
        files.append(jpg_path)

    return files
