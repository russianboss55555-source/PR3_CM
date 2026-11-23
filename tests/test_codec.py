"""Проверки машинного представления команд."""

import tempfile
import unittest
from pathlib import Path

from src.uvm.assembler import assemble, parse_source
from src.uvm.codec import encode_instruction

PROGRAM = Path(__file__).with_name("programs") / "specification.csv"
EXPECTED = [
    bytes.fromhex("41 53 0C 00"),
    bytes.fromhex("E8 A6 11"),
    bytes.fromhex("F4 60 1E 00"),
    bytes.fromhex("2F A2 0C"),
]


class CodecTest(unittest.TestCase):
    """Сверка каждого эталона и полного бинарного файла."""

    def test_exact_bytes(self):
        """Проверить все команды из спецификации."""
        instructions = parse_source(PROGRAM)
        self.assertEqual(
            [encode_instruction(command) for command in instructions],
            EXPECTED,
        )

    def test_binary_output(self):
        """Проверить содержимое выходного файла и число команд."""
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "build" / "out.bin"
            self.assertEqual(assemble(PROGRAM, target), len(EXPECTED))
            self.assertEqual(target.read_bytes(), b"".join(EXPECTED))
