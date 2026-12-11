"""Двоичное представление команд УВМ."""

from .isa import ADDRESS_BITS, Instruction

COMMAND_SIZE = 7
BYTE_ORDER = "little"
OPCODE_BITS = 6
B_SHIFT = OPCODE_BITS
C_SHIFT = B_SHIFT + ADDRESS_BITS


def encode(instruction: Instruction) -> bytes:
    """Упаковать поля A, B и C в семь байт."""
    word = (
        instruction.opcode.value
        | (instruction.b << B_SHIFT)
        | (instruction.c << C_SHIFT)
    )
    return word.to_bytes(COMMAND_SIZE, BYTE_ORDER)
