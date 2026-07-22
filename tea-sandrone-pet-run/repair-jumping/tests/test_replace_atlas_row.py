import importlib.util
import tempfile
import unittest
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
TOOL_PATH = ROOT / "tools" / "replace_atlas_row.py"


def load_tool():
    spec = importlib.util.spec_from_file_location("replace_atlas_row", TOOL_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ReplaceAtlasRowTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(TOOL_PATH.exists(), "replace_atlas_row.py has not been implemented")
        self.tool = load_tool()

    def test_replaces_only_used_cells_and_clears_unused_cells(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            atlas_path = tmp / "atlas.png"
            frames_dir = tmp / "frames"
            output_path = tmp / "output.png"
            frames_dir.mkdir()

            atlas = Image.new("RGBA", (1536, 2288), (17, 34, 51, 255))
            atlas.save(atlas_path)
            expected_colors = []
            for index in range(5):
                color = (100 + index, 20 + index, 200 - index, 255)
                expected_colors.append(color)
                Image.new("RGBA", (192, 208), color).save(frames_dir / f"{index:02d}.png")

            report = self.tool.replace_atlas_row(
                atlas_path, frames_dir, output_path, row_index=4, used_frames=5
            )

            output = Image.open(output_path).convert("RGBA")
            self.assertEqual(report["outside_row_changed_pixels"], 0)
            self.assertEqual(report["unused_target_alpha_pixels"], 0)
            self.assertTrue(report["ok"])
            self.assertEqual(output.getpixel((0, 0)), (17, 34, 51, 255))
            for index, color in enumerate(expected_colors):
                self.assertEqual(output.getpixel((index * 192 + 20, 4 * 208 + 20)), color)
            for index in range(5, 8):
                self.assertEqual(output.getpixel((index * 192 + 20, 4 * 208 + 20)), (0, 0, 0, 0))

    def test_verify_preservation_detects_changes_outside_target_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            original_path = tmp / "original.png"
            repaired_path = tmp / "repaired.png"
            original = Image.new("RGBA", (1536, 2288), (1, 2, 3, 255))
            repaired = original.copy()
            repaired.putpixel((10, 10), (9, 9, 9, 255))
            original.save(original_path)
            repaired.save(repaired_path)

            report = self.tool.verify_preservation(original_path, repaired_path, row_index=4)

            self.assertEqual(report["outside_row_changed_pixels"], 1)
            self.assertFalse(report["ok"])

    def test_preserves_low_alpha_edge_pixels_without_squaring_alpha(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            atlas_path = tmp / "atlas.png"
            frames_dir = tmp / "frames"
            output_path = tmp / "output.png"
            frames_dir.mkdir()
            Image.new("RGBA", (1536, 2288), (0, 0, 0, 0)).save(atlas_path)
            for index in range(5):
                frame = Image.new("RGBA", (192, 208), (0, 0, 0, 0))
                if index == 0:
                    frame.putpixel((10, 10), (200, 100, 50, 1))
                frame.save(frames_dir / f"{index:02d}.png")

            self.tool.replace_atlas_row(atlas_path, frames_dir, output_path)

            with Image.open(output_path) as output:
                self.assertEqual(output.convert("RGBA").getpixel((10, 4 * 208 + 10)), (200, 100, 50, 1))

    def test_saves_lossless_webp_with_identical_decoded_pixels(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            png_path = tmp / "atlas.png"
            webp_path = tmp / "atlas.webp"
            image = Image.new("RGBA", (1536, 2288), (12, 34, 56, 78))
            image.putpixel((100, 200), (200, 150, 100, 255))
            image.save(png_path)

            self.tool.save_lossless_webp(png_path, webp_path)

            with Image.open(png_path) as png, Image.open(webp_path) as webp:
                self.assertEqual(png.convert("RGBA").tobytes(), webp.convert("RGBA").tobytes())


if __name__ == "__main__":
    unittest.main()
