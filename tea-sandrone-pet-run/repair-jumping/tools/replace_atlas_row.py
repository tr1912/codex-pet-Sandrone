#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from PIL import Image


ATLAS_SIZE = (1536, 2288)
CELL_SIZE = (192, 208)


def _load_atlas(path: Path) -> Image.Image:
    image = Image.open(path)
    if image.size != ATLAS_SIZE:
        raise ValueError(f"expected atlas size {ATLAS_SIZE}, got {image.size}")
    return image.convert("RGBA")


def _changed_pixels(first: Image.Image, second: Image.Image) -> int:
    first_bytes = first.tobytes()
    second_bytes = second.tobytes()
    return sum(
        first_bytes[offset : offset + 4] != second_bytes[offset : offset + 4]
        for offset in range(0, len(first_bytes), 4)
    )


def verify_preservation(original_path: Path, repaired_path: Path, row_index: int = 4) -> dict:
    original = _load_atlas(Path(original_path))
    repaired = _load_atlas(Path(repaired_path))
    row_top = row_index * CELL_SIZE[1]
    row_bottom = row_top + CELL_SIZE[1]
    changed = _changed_pixels(
        original.crop((0, 0, ATLAS_SIZE[0], row_top)),
        repaired.crop((0, 0, ATLAS_SIZE[0], row_top)),
    )
    changed += _changed_pixels(
        original.crop((0, row_bottom, ATLAS_SIZE[0], ATLAS_SIZE[1])),
        repaired.crop((0, row_bottom, ATLAS_SIZE[0], ATLAS_SIZE[1])),
    )
    return {
        "original": str(Path(original_path).resolve()),
        "repaired": str(Path(repaired_path).resolve()),
        "row_index": row_index,
        "outside_row_changed_pixels": changed,
        "ok": changed == 0,
    }


def save_lossless_webp(png_path: Path, webp_path: Path) -> dict:
    with Image.open(png_path) as source:
        rgba = source.convert("RGBA")
    if rgba.size != ATLAS_SIZE:
        raise ValueError(f"expected atlas size {ATLAS_SIZE}, got {rgba.size}")
    webp_path = Path(webp_path)
    webp_path.parent.mkdir(parents=True, exist_ok=True)
    rgba.save(webp_path, format="WEBP", lossless=True, quality=100, method=6, exact=True)
    with Image.open(webp_path) as decoded:
        identical = rgba.tobytes() == decoded.convert("RGBA").tobytes()
    report = {
        "source": str(Path(png_path).resolve()),
        "output": str(webp_path.resolve()),
        "decoded_pixels_identical": identical,
        "ok": identical,
    }
    if not identical:
        raise ValueError("lossless WebP decode differs from source PNG")
    return report


def replace_atlas_row(
    atlas_path: Path,
    frames_dir: Path,
    output_path: Path,
    row_index: int = 4,
    used_frames: int = 5,
) -> dict:
    atlas_path = Path(atlas_path)
    frames_dir = Path(frames_dir)
    output_path = Path(output_path)
    atlas = _load_atlas(atlas_path)
    output = atlas.copy()
    row_top = row_index * CELL_SIZE[1]
    output.paste(Image.new("RGBA", (ATLAS_SIZE[0], CELL_SIZE[1]), (0, 0, 0, 0)), (0, row_top))

    for index in range(used_frames):
        frame_path = frames_dir / f"{index:02d}.png"
        if not frame_path.is_file():
            raise FileNotFoundError(frame_path)
        frame = Image.open(frame_path)
        if frame.mode != "RGBA":
            raise ValueError(f"{frame_path} must be RGBA, got {frame.mode}")
        if frame.size != CELL_SIZE:
            raise ValueError(f"{frame_path} must be {CELL_SIZE}, got {frame.size}")
        output.paste(frame, (index * CELL_SIZE[0], row_top))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output.save(output_path, format="PNG")
    preservation = verify_preservation(atlas_path, output_path, row_index=row_index)
    unused = output.crop(
        (used_frames * CELL_SIZE[0], row_top, ATLAS_SIZE[0], row_top + CELL_SIZE[1])
    )
    alpha_histogram = unused.getchannel("A").histogram()
    unused_alpha = unused.width * unused.height - alpha_histogram[0]
    return {
        **preservation,
        "used_frames": used_frames,
        "unused_target_alpha_pixels": unused_alpha,
        "ok": preservation["ok"] and unused_alpha == 0,
    }


def _write_report(report: dict, report_path: Path | None) -> None:
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if report_path:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(payload, encoding="utf-8")
    print(payload, end="")


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    replace_parser = subparsers.add_parser("replace")
    replace_parser.add_argument("--atlas", type=Path, required=True)
    replace_parser.add_argument("--frames-dir", type=Path, required=True)
    replace_parser.add_argument("--output", type=Path, required=True)
    replace_parser.add_argument("--row-index", type=int, default=4)
    replace_parser.add_argument("--used-frames", type=int, default=5)
    replace_parser.add_argument("--report", type=Path)
    verify_parser = subparsers.add_parser("verify")
    verify_parser.add_argument("--original", type=Path, required=True)
    verify_parser.add_argument("--repaired", type=Path, required=True)
    verify_parser.add_argument("--row-index", type=int, default=4)
    verify_parser.add_argument("--report", type=Path)
    webp_parser = subparsers.add_parser("webp")
    webp_parser.add_argument("--png", type=Path, required=True)
    webp_parser.add_argument("--output", type=Path, required=True)
    webp_parser.add_argument("--report", type=Path)
    args = parser.parse_args()

    if args.command == "replace":
        report = replace_atlas_row(
            args.atlas, args.frames_dir, args.output, args.row_index, args.used_frames
        )
    elif args.command == "verify":
        report = verify_preservation(args.original, args.repaired, args.row_index)
    else:
        report = save_lossless_webp(args.png, args.output)
    _write_report(report, args.report)
    if not report["ok"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
