"""Двоичное представление команд УВМ."""

from .isa import ADDRESS_BITS, CONSTANT_BITS, MAX_ADDRESS
from .isa import Instruction, Opcode

COMMAND_SIZE = 7
BYTE_ORDER = "little"
OPCODE_BITS = 6
OPCODE_MASK = (1 << OPCODE_BITS) - 1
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


def decode(command: bytes) -> Instruction:
    """Распаковать одну команду и проверить зарезервированные биты."""
    if len(command) != COMMAND_SIZE:
        raise ValueError(f"ожидалось {COMMAND_SIZE} байт команды")
    word = int.from_bytes(command, BYTE_ORDER)
    code = word & OPCODE_MASK
    try:
        opcode = Opcode(code)
    except ValueError as error:
        raise ValueError(f"неизвестный код операции {code}") from error
    b = (word >> B_SHIFT) & MAX_ADDRESS
    c = word >> C_SHIFT
    width = CONSTANT_BITS if opcode == Opcode.LOAD else ADDRESS_BITS
    if c >> width:
        raise ValueError("зарезервированные биты команды должны быть нулями")
    return Instruction(opcode, b, c)
