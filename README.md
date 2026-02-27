# poster-ratio-engine

CLI tool to generate print-ready poster size variants from a single source image while preserving proportions and padding (no cropping).

## Requirements
- Python 3.11+
- Pillow

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run
```bash
python run.py path/to/input.jpg --name "DesignName"
```

Optional flags:
- `--bg white|transparent` (default: `white`)
  - `transparent` applies only to PNG padding.
  - JPG output always uses white padding.
- `--formats jpg,png` (default: both)

Example:
```bash
python run.py assets/Sunset.jpg --name "Sunset" --bg transparent --formats jpg,png
```

## Output
- Generated files go to:
  - `output/{baseName}/`
- A ZIP archive is also created:
  - `output/{baseName}.zip`

Filename pattern:
- `{baseName}_{ratio}_{size}.ext`
- Example: `Sunset_2x3_24x36.jpg`

## Generated targets
- `2:3` -> `4x6`, `8x12`, `12x18`, `24x36`
- `3:4` -> `6x8`, `9x12`, `12x16`
- `4:5` -> `8x10`, `16x20`
- `11x14` -> `11x14`
- `A-series` -> `A4`, `A3`, `A2`

## Processing behavior
- Uses Lanczos resampling.
- Maintains original proportions (no stretching).
- Pads to target canvas if aspect ratio differs (no cropping).
- Applies subtle UnsharpMask sharpening suitable for print.
- Sets output DPI metadata to 300.
- Exports JPG (`quality=95`, `optimize`, `progressive`) and PNG.
