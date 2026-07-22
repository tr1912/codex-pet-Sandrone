import importlib.util
import tempfile
import unittest
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
TOOL_PATH = ROOT / "tools" / "export_standard_frames.py"


def load_tool():
    spec = importlib.util.spec_from_file_location("export_standard_frames", TOOL_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ExportStandardFramesTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(TOOL_PATH.exists(), "export_standard_frames.py has not been implemented")
        self.tool = load_tool()

    def test_exports_expected_v2_frame_counts_and_cells(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            atlas_path = tmp / "atlas.png"
            output_dir = tmp / "frames"
            atlas = Image.new("RGBA", (1536, 2288), (0, 0, 0, 0))
            for row in range(11):
                for col in range(8):
                    color = (row * 20 % 256, col * 25 % 256, (row + col) * 10 % 256, 255)
                    cell = Image.new("RGBA", (192, 208), color)
                    atlas.paste(cell, (col * 192, row * 208))
            atlas.save(atlas_path)

            report = self.tool.export_standard_frames(atlas_path, output_dir)

            expected = {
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
            self.assertEqual(report["frame_counts"], expected)
            with Image.open(output_dir / "jumping" / "04.png") as exported:
                self.assertEqual(exported.size, (192, 208))
                self.assertEqual(exported.convert("RGBA").getpixel((5, 5)), (80, 100, 80, 255))


if __name__ == "__main__":
    unittest.main()
