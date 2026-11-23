"""Упаковка и декодирование команд УВМ."""

from collections.abc import Iterator

from .isa import Instruction, Opcode

OPCODES_BY_CODE = {opcode.code: opcode for opcode in Opcode}


def encode_instruction(instruction: Instruction) -> bytes:
    """Разместить поля по битам и записать младший байт первым."""
    word = instruction.opcode.code
    for value, field in zip(instruction.operands, instruction.opcode.fields):
        word |= value << field.shift
    return word.to_bytes(instruction.opcode.size, "little")


def decode_program(program: bytes) -> Iterator[Instruction]:
    """Декодировать команды последовательно, учитывая длину каждой."""
    offset = 0
    while offset < len(program):
        opcode = OPCODES_BY_CODE.get(program[offset])
        if opcode is None:
            raise ValueError(f"Неизвестный код операции у байта {offset}.")
        end = offset + opcode.size
        if end > len(program):
            raise ValueError(f"Неполная команда у байта {offset}.")
        word = int.from_bytes(program[offset:end], "little")
        operands = tuple(
            (word >> field.shift) & field.mask for field in opcode.fields
        )
        yield Instruction(opcode, operands)
        offset = end
