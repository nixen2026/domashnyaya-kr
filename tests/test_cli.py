"""Проверки запуска транслятора как отдельного процесса."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


MAIN = Path(__file__).resolve().parents[1] / "src" / "main.py"


def launch(*args):
    """Вызвать обычную точку входа и захватить её вывод."""
    return subprocess.run(
        [sys.executable, "-X", "utf8", str(MAIN), *map(str, args)],
        capture_output=True, encoding="utf-8", timeout=15, check=False,
    )


class CliTest(unittest.TestCase):
    """Перевод файлов, коды завершения и диагностика."""

    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.input = self.root / "входной файл.cfg"
        self.output = self.root / "выходной файл.json"

    def run_tool(self):
        return launch("--input", self.input, "--output", self.output)

    def test_success(self):
        self.input.write_text(
            "-- комментарий\nN: 4\n{count: #(N)}", encoding="utf-8-sig"
        )
        self.output.write_text("old", encoding="utf-8")
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "")
        data = json.loads(self.output.read_text(encoding="utf-8"))
        self.assertEqual(data, {"count": 4})

    def test_invalid_config_preserves_output(self):
        self.input.write_text("{item: 0}", encoding="utf-8")
        self.output.write_text("old", encoding="utf-8")
        result = self.run_tool()
        self.assertEqual(result.returncode, 2)
        self.assertIn(":1:8: синтаксическая ошибка", result.stderr)
        self.assertEqual(self.output.read_text(encoding="utf-8"), "old")

    def test_empty_input_does_not_create_output(self):
        self.input.write_text("", encoding="utf-8")
        self.assertEqual(self.run_tool().returncode, 2)
        self.assertFalse(self.output.exists())

    def test_missing_argument(self):
        result = launch("--input", self.input)
        self.assertEqual(result.returncode, 2)
        self.assertIn("--output", result.stderr)

    def test_read_error(self):
        self.assertIn("ошибка чтения", self.run_tool().stderr)
        self.input.write_bytes(b"\xff")
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertIn("ошибка чтения", result.stderr)

    def test_write_error(self):
        self.input.write_text("123", encoding="utf-8")
        result = launch("-i", self.input, "-o", self.root / "missing" / "x")
        self.assertEqual(result.returncode, 1)
        self.assertIn("ошибка записи", result.stderr)
