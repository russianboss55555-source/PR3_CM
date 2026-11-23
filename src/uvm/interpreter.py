"""Интерпретатор команд и XML-дамп памяти данных."""

import argparse
from pathlib import Path
from xml.etree import ElementTree

from .codec import decode_program
from .isa import CONSTANT_WIDTH, OFFSET_WIDTH, REGISTER_WIDTH, Opcode

REGISTER_COUNT = 1 << REGISTER_WIDTH
WORD_MODULUS = 1 << CONSTANT_WIDTH
SIGN_BIT = WORD_MODULUS >> 1
MAX_ADDRESS = SIGN_BIT - 1 + ((1 << OFFSET_WIDTH) - 1)


def check_address(address: int) -> None:
    """Проверить, что адрес находится в памяти данных."""
    if not 0 <= address <= MAX_ADDRESS:
        raise ValueError(f"Адрес {address} вне диапазона 0..{MAX_ADDRESS}.")


class Machine:
    """Регистры и память данных, отдельные от байтов программы."""

    def __init__(self) -> None:
        """Создать нулевые регистры и пустую память данных."""
        self.registers = [0] * REGISTER_COUNT
        self.memory: dict[int, int] = {}
        self.operations = {
            Opcode.LOAD: self.load_constant,
            Opcode.READ: self.read_memory,
            Opcode.STORE: self.store_memory,
            Opcode.SHR: self.shift_right,
        }

    def load_constant(self, register: int, value: int) -> None:
        """Преобразовать константу из дополнительного кода и загрузить её."""
        if value >= SIGN_BIT:
            value -= WORD_MODULUS
        self.registers[register] = value

    def read_memory(self, target: int, base: int, offset: int) -> None:
        """Прочитать данные по адресу из регистра со смещением."""
        address = self.registers[base] + offset
        check_address(address)
        self.registers[target] = self.memory.get(address, 0)

    def store_memory(self, source: int, address: int) -> None:
        """Записать значение регистра по прямому адресу."""
        check_address(address)
        self.memory[address] = self.registers[source]

    def shift_right(self, base: int, target: int, offset: int) -> None:
        """Сдвинуть значение R[target] с сохранением его знака."""
        address = self.registers[base] + offset
        check_address(address)
        amount = self.memory.get(address, 0)
        if amount < 0:
            raise ValueError("Число позиций должно быть неотрицательным.")
        self.registers[target] >>= amount

    def execute(self, program: bytes) -> None:
        """Декодировать программу и выполнить команды по порядку."""
        for command in decode_program(program):
            self.operations[command.opcode](*command.operands)


def dump_memory(
    memory: dict[int, int], output: Path, start: int, end: int
) -> None:
    """Записать ячейки из включительного диапазона в XML."""
    check_address(start)
    check_address(end)
    if start > end:
        raise ValueError("Начальный адрес превышает конечный.")
    root = ElementTree.Element("memory", start=str(start), end=str(end))
    for address in range(start, end + 1):
        cell = ElementTree.SubElement(root, "cell", address=str(address))
        cell.text = str(memory.get(address, 0))
    output.parent.mkdir(parents=True, exist_ok=True)
    ElementTree.indent(root)
    ElementTree.ElementTree(root).write(
        output, encoding="utf-8", xml_declaration=True
    )


def run_program(program: Path, output: Path, start: int, end: int) -> None:
    """Выполнить двоичную программу и сохранить дамп памяти."""
    if program.resolve() == output.resolve():
        raise ValueError("Для XML-дампа укажи отдельный файл.")
    machine = Machine()
    machine.execute(program.read_bytes())
    dump_memory(machine.memory, output, start, end)


def main() -> None:
    """Запустить интерпретатор из командной строки."""
    parser = argparse.ArgumentParser(description="Интерпретатор УВМ №22.")
    parser.add_argument("program", type=Path, help="Двоичный файл программы")
    parser.add_argument("output", type=Path, help="XML-дамп")
    parser.add_argument("start", type=int, help="Первый адрес")
    parser.add_argument("end", type=int, help="Последний адрес")
    args = parser.parse_args()
    try:
        run_program(args.program, args.output, args.start, args.end)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")
    print(f"Дамп памяти сохранён: {args.output}")


if __name__ == "__main__":
    main()
