"""Описание команд и проверка значений их полей."""

from dataclasses import dataclass
from enum import Enum

REGISTER_WIDTH = 3
CONSTANT_WIDTH = 16
OFFSET_WIDTH = 8
ADDRESS_WIDTH = 14
BITS_PER_BYTE = 8


@dataclass(frozen=True)
class Field:
    """Тип операнда и диапазон его битов."""

    kind: str
    shift: int
    width: int

    @property
    def mask(self) -> int:
        """Вернуть битовую маску значения поля."""
        return (1 << self.width) - 1


class Opcode(Enum):
    """Коды операций, длины команд и поля после опкода."""

    LOAD = (65, 4, (Field("reg", 8, REGISTER_WIDTH),
                    Field("int", 11, CONSTANT_WIDTH)))
    READ = (232, 3, (Field("reg", 8, REGISTER_WIDTH),
                     Field("reg", 11, REGISTER_WIDTH),
                     Field("int", 14, OFFSET_WIDTH)))
    STORE = (244, 4, (Field("reg", 8, REGISTER_WIDTH),
                      Field("int", 11, ADDRESS_WIDTH)))
    SHR = (47, 3, (Field("reg", 8, REGISTER_WIDTH),
                   Field("reg", 11, REGISTER_WIDTH),
                   Field("int", 14, OFFSET_WIDTH)))

    def __init__(self, code: int, size: int, fields: tuple[Field, ...]):
        """Связать мнемонику с её двоичным форматом."""
        self.code = code
        self.size = size
        self.fields = fields


@dataclass(frozen=True)
class Instruction:
    """Промежуточное представление одной команды."""

    opcode: Opcode
    operands: tuple[int, ...]

    def __post_init__(self) -> None:
        """Проверить число операндов и разрядность каждого поля."""
        fields = self.opcode.fields
        if len(self.operands) != len(fields):
            raise ValueError(f"{self.opcode.name}: нужно {len(fields)} поля.")
        for label, value, field in zip("BCD", self.operands, fields):
            if not 0 <= value <= field.mask:
                limits = f"0..{field.mask}"
                raise ValueError(f"{label}: допустимы значения {limits}.")

    def field_values(self) -> dict[str, int]:
        """Вернуть буквенные имена и значения полей из спецификации."""
        return dict(zip("ABCD", (self.opcode.code, *self.operands)))
