"""Демонстрация пяти этапов из одного запуска."""

from pathlib import Path
from xml.etree import ElementTree

from .assembler import assemble, parse_source, show_fields
from .interpreter import run_program

ROOT = Path(__file__).resolve().parents[2]
PROGRAMS = ROOT / "tests" / "programs"
BUILD = ROOT / "build"


def show_program_result(name: str, *ranges: tuple[int, int]) -> None:
    """Выполнить пример и показать заданные диапазоны в порядке адресов."""
    binary = BUILD / f"{name}.bin"
    output = BUILD / f"{name}.xml"
    count = assemble(PROGRAMS / f"{name}.csv", binary)
    run_program(binary, output, ranges[0][0], ranges[-1][1])
    root = ElementTree.parse(output).getroot()
    cells = {int(cell.attrib["address"]): cell.text for cell in root}
    print(f"{name}.csv ({count} команд)")
    for start, end in ranges:
        values = ", ".join(
            f"{address}={cells[address]}" for address in range(start, end + 1)
        )
        print(f"  {start}–{end}: {values}")
    print(f"Дамп: {output.relative_to(ROOT)}")


def main() -> None:
    """Показать поля, байты и результаты исполнения примеров."""
    source = PROGRAMS / "specification.csv"
    print("Этап 1. Поля команд")
    show_fields(parse_source(source))

    print("\nЭтап 2. Машинный код")
    count = assemble(source, BUILD / "spec.bin", show_bytes=True)
    print(f"Ассемблировано команд: {count}")

    print("\nЭтап 3. Копирование массива")
    show_program_result("copy_array", (20, 22))

    print("\nЭтап 4. Арифметический сдвиг вправо")
    show_program_result("shift_right", (60, 61))

    print("\nЭтап 5. Сдвиг двух векторов")
    print("Адреса 100–107: результат. Адреса 120–127: величины сдвига.")
    for name in ("vector_1", "vector_2", "vector_3"):
        show_program_result(name, (100, 107), (120, 127))


if __name__ == "__main__":
    main()
