"""Проверки интерпретатора и сохранения XML."""

import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from src.uvm.assembler import assemble
from src.uvm.interpreter import run_program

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
