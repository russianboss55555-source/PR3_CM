"""Сквозные проверки трёх программ по тестовой задаче."""

import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from src.uvm.assembler import assemble
from src.uvm.interpreter import run_program

PROGRAMS = Path(__file__).with_name("programs")
FIRST_VECTOR_START = 100
SECOND_VECTOR_START = 120
VECTOR_LENGTH = 8

CASES = [
    ("vector_1", [32, 8, 18, 8, 0, 1, 1, 0], [1, 2, 0, 4, 3, 7, 10, 1]),
    ("vector_2", [-4, -16, -1, 50, -19, 127, -1, 0],
     [2, 3, 12, 1, 4, 8, 15, 5]),
    ("vector_3", [5, -5, 0, -1, 1, -2, 0, -1],
     [0, 0, 15, 15, 9, 9, 16, 16]),
]


def read_cells(xml: Path) -> dict[int, int]:
    """Прочитать по адресам значения из сохранённого дампа."""
    root = ElementTree.parse(xml).getroot()
    return {int(cell.attrib["address"]): int(cell.text) for cell in root}


def vector_at(cells: dict[int, int], start: int) -> list[int]:
    """Выбрать восемь соседних ячеек из дампа."""
    return [cells[address] for address in range(start, start + VECTOR_LENGTH)]


class VectorTest(unittest.TestCase):
    """Проверки поэлементного сдвига и итоговых адресов."""

    def test_three_vector_programs(self):
        """Сверить результаты и значения второго вектора для всех входов."""
        with tempfile.TemporaryDirectory() as directory:
            build = Path(directory)
            for name, expected_result, expected_shifts in CASES:
                with self.subTest(program=name):
                    binary = build / f"{name}.bin"
                    xml = build / f"{name}.xml"
                    assemble(PROGRAMS / f"{name}.csv", binary)
                    end = SECOND_VECTOR_START + VECTOR_LENGTH - 1
                    run_program(binary, xml, FIRST_VECTOR_START, end)
                    cells = read_cells(xml)
                    self.assertEqual(
                        vector_at(cells, FIRST_VECTOR_START), expected_result
                    )
                    self.assertEqual(
                        vector_at(cells, SECOND_VECTOR_START), expected_shifts
                    )
