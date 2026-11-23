"""Ассемблер команд варианта 22 из CSV."""

import argparse
import csv
import re
from pathlib import Path

from .isa import Field, Instruction, Opcode

REGISTER = re.compile(r"r([0-9]+)")
DECIMAL = re.compile(r"[0-9]+")


def parse_operand(token: str, field: Field) -> int:
    """Перевести регистр или десятичный операнд в значение поля."""
    if field.kind == "reg":
        match = REGISTER.fullmatch(token)
        if match is None:
            raise ValueError(f"Ожидалось имя регистра, получено {token!r}.")
        return int(match[1])
    if DECIMAL.fullmatch(token) is None:
        raise ValueError(f"Ожидалось десятичное число, получено {token!r}.")
    return int(token)


def parse_row(row: list[str]) -> Instruction:
    """Разобрать одну непустую строку CSV."""
    mnemonic, *tokens = [cell.strip() for cell in row]
    try:
        opcode = Opcode[mnemonic]
    except KeyError:
        raise ValueError(f"Неизвестная команда {mnemonic!r}.") from None
    if len(tokens) != len(opcode.fields):
        expected = len(opcode.fields)
        raise ValueError(
            f"{mnemonic}: операндов {len(tokens)}, нужно {expected}."
        )
    operands = tuple(
        parse_operand(token, field)
        for token, field in zip(tokens, opcode.fields)
    )
    return Instruction(opcode, operands)


def parse_source(source: Path) -> list[Instruction]:
    """Прочитать программу и добавить номера строк в сообщения об ошибках."""
    instructions = []
    with source.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        try:
            for row in reader:
                if row and any(cell.strip() for cell in row):
                    instructions.append(parse_row(row))
        except (ValueError, csv.Error) as error:
            raise ValueError(f"{source}:{reader.line_num}: {error}") from error
    return instructions


def show_fields(instructions: list[Instruction]) -> None:
    """Напечатать значения полей каждой команды."""
    for instruction in instructions:
        fields = instruction.field_values()
        values = ", ".join(f"{key}={value}" for key, value in fields.items())
        print(f"({values})")


def main() -> None:
    """Обработать аргументы первого этапа и показать промежуточный код."""
    parser = argparse.ArgumentParser(description="Ассемблер CSV, вариант 22.")
    parser.add_argument("source", type=Path, help="Исходный CSV")
    parser.add_argument("output", type=Path, help="Путь выходного файла")
    parser.add_argument("--test", action="store_true", help="Вывести поля")
    args = parser.parse_args()
    try:
        instructions = parse_source(args.source)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")
    if args.test:
        show_fields(instructions)


if __name__ == "__main__":
    main()
