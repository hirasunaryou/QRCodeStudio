import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from artwork import matrix
from batch import excel_cells, export_batch


class BatchTests(unittest.TestCase):
    def test_excel_range(self):
        data = '001\t\t001\r\n"複数\r\n行"\t"引用""符"\t A '
        self.assertEqual(excel_cells(data), ["001", "001", "複数\n行", '引用"符', " A "])

    def test_fixed_version_capacity(self):
        self.assertEqual(len(matrix("A", "H", 3)), 29)
        with self.assertRaises(ValueError):
            matrix("A" * 30, "H", 1)

    def test_batch_failure_preserves_previous_output(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "labels.zip"
            style = dict(show=False, font_path="", size=36, alignment="中央", gap=8)
            export_batch(["A", "B"], style, target, lambda count: None)
            original = target.read_bytes()
            with self.assertRaisesRegex(ValueError, "2件目"):
                export_batch(["A", "界" * 2000], style, target, lambda count: None)
            self.assertEqual(target.read_bytes(), original)
            with ZipFile(target) as archive:
                self.assertEqual(archive.namelist(), ["QR-001.png", "QR-002.png"])


if __name__ == "__main__":
    unittest.main()
