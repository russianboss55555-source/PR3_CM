"""Проверки разбора CSV и промежуточного представления."""

import tempfile
import unittest
from pathlib import Path

from src.uvm.assembler import parse_row, parse_source

PROGRAMS = Path(__file__).with_name("programs")


class AssemblerTest(unittest.TestCase):
    """Проверки варианта 22 по полям из методички."""

    def test_specification_fields(self):
        """Проверить A, B, C и D всех четырёх команд."""
        instructions = parse_source(PROGRAMS / "specification.csv")
        self.assertEqual(
            [instruction.field_values() for instruction in instructions],
            [
                {"A": 65, "B": 3, "C": 394},
                {"A": 232, "B": 6, "C": 4, "D": 70},
                {"A": 244, "B": 0, "C": 972},
                {"A": 47, "B": 2, "C": 4, "D": 50},
            ],
        )

    def test_invalid_operands(self):
        """Проверить неизвестную команду, форму регистра и границы полей."""
        bad_rows = [
            ["COPY", "r0", "1"],
            ["LOAD", "r8", "1"],
            ["LOAD", "1", "1"],
            ["LOAD", "r0", "65536"],
            ["READ", "r0", "r1", "256"],
            ["STORE", "r0", "16384"],
            ["SHR", "r0", "r1"],
        ]
        for row in bad_rows:
            with self.subTest(row=row):
                with self.assertRaises(ValueError):
                    parse_row(row)

    def test_source_error_has_line_number(self):
        """Проверить номер ошибочной строки."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.csv"
            path.write_text("LOAD,r0,1\nNOOP\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "bad.csv:2"):
                parse_source(path)
