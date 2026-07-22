#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from PIL import Image


ATLAS_SIZE = (1536, 2288)
CELL_SIZE = (192, 208)
ROW_FRAME_COUNTS = {
    "idle": 6,
    "running-right": 8,
    "running-left": 8,
    "waving": 4,
    "jumping": 5,
    "failed": 8,
    "waiting": 6,
    "running": 6,
    "review": 6,
}


def export_standard_frames(atlas_path: Path, output_dir: Path) -> dict:
    atlas_path = Path(atlas_path)
    output_dir = Path(output_dir)
    atlas = Image.open(atlas_path).convert("RGBA")
    if atlas.size != ATLAS_SIZE:
        raise ValueError(f"expected atlas size {ATLAS_SIZE}, got {atlas.size}")

    for row_index, (state, frame_count) in enumerate(ROW_FRAME_COUNTS.items()):
        state_dir = output_dir / state
        state_dir.mkdir(parents=True, exist_ok=True)
        for frame_index in range(frame_count):
            left = frame_index * CELL_SIZE[0]
            top = row_index * CELL_SIZE[1]
            frame = atlas.crop((left, top, left + CELL_SIZE[0], top + CELL_SIZE[1]))
            frame.save(state_dir / f"{frame_index:02d}.png", format="PNG")

    return {
        "atlas": str(atlas_path.resolve()),
        "output_dir": str(output_dir.resolve()),
        "frame_counts": ROW_FRAME_COUNTS.copy(),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--atlas", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    report = export_standard_frames(args.atlas, args.output_dir)
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(payload, encoding="utf-8")
    print(payload, end="")


if __name__ == "__main__":
    main()
