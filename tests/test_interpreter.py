"""Проверки интерпретатора и сохранения XML."""

import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from src.uvm.assembler import assemble, parse_row
from src.uvm.codec import encode_instruction
from src.uvm.interpreter import Machine, run_program

PROGRAMS = Path(__file__).with_name("programs")


class InterpreterTest(unittest.TestCase):
    """Сквозные проверки CSV, машинного кода и памяти данных."""

    def test_copy_array(self):
        """Проверить результат копирования в XML."""
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "array.bin"
            xml = Path(directory) / "array.xml"
            assemble(PROGRAMS / "copy_array.csv", binary)
            run_program(binary, xml, 10, 22)
            root = ElementTree.parse(xml).getroot()
        cells = {int(cell.attrib["address"]): int(cell.text) for cell in root}
        expected = {20: 17, 21: 42, 22: 9}
        limits = root.attrib["start"], root.attrib["end"]
        self.assertEqual(limits, ("10", "22"))
        self.assertEqual({key: cells[key] for key in expected}, expected)
        self.assertEqual([cells[10], cells[11], cells[12]], [17, 42, 9])
        self.assertEqual(cells[19], 0)

    def test_arithmetic_shift(self):
        """Проверить в XML сдвиг положительного и отрицательного чисел."""
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "shift.bin"
            xml = Path(directory) / "shift.xml"
            assemble(PROGRAMS / "shift_right.csv", binary)
            run_program(binary, xml, 60, 61)
            cells = ElementTree.parse(xml).getroot()
        self.assertEqual([int(cell.text) for cell in cells], [16, -4])

    def test_negative_shift_count(self):
        """Проверить ошибку при отрицательном количестве позиций."""
        machine = Machine()
        machine.memory[0] = -1
        instruction = parse_row(["SHR", "r0", "r1", "0"])
        program = encode_instruction(instruction)
        with self.assertRaisesRegex(ValueError, "неотрицательным"):
            machine.execute(program)
