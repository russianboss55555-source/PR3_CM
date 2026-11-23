"""Упаковка команд в машинный код."""

from .isa import Instruction


def encode_instruction(instruction: Instruction) -> bytes:
    """Разместить поля по битам и записать младший байт первым."""
    word = instruction.opcode.code
    for value, field in zip(instruction.operands, instruction.opcode.fields):
        word |= value << field.shift
    return word.to_bytes(instruction.opcode.size, "little")
