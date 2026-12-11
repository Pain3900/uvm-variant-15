"""Набор команд и промежуточное представление УВМ варианта 15."""

from dataclasses import dataclass
from enum import IntEnum

ADDRESS_BITS = 16
CONSTANT_BITS = 30
MEMORY_SIZE = 1 << ADDRESS_BITS
MAX_ADDRESS = MEMORY_SIZE - 1
MAX_CONSTANT = (1 << CONSTANT_BITS) - 1


class Opcode(IntEnum):
    """Значения поля A по спецификации УВМ."""

    LOAD = 42
    READ = 18
    WRITE = 21
    NEG = 27


@dataclass(frozen=True)
class Instruction:
    """Поля A, B и C одной инструкции."""

    opcode: Opcode
    b: int
    c: int

    def __post_init__(self):
        """Проверить, что операнды помещаются в свои битовые поля."""
        if not 0 <= self.b <= MAX_ADDRESS:
            raise ValueError(f"адрес B вне диапазона 0..{MAX_ADDRESS}")
        limit = MAX_CONSTANT if self.opcode == Opcode.LOAD else MAX_ADDRESS
        if not 0 <= self.c <= limit:
            raise ValueError(f"операнд C вне диапазона 0..{limit}")

    def fields(self) -> str:
        """Получить строку в формате теста из спецификации."""
        return f"A={self.opcode.value}, B={self.b}, C={self.c}"
