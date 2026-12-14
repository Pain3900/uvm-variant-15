"""Выполнение машинного кода УВМ и сохранение дампа памяти."""

import argparse
from pathlib import Path
import xml.etree.ElementTree as element_tree

from .isa import MAX_ADDRESS, MEMORY_SIZE, Instruction, Opcode
from .machine_code import COMMAND_SIZE, decode


def execute_instruction(command: Instruction, memory: list[int]) -> None:
    """Выполнить команду над памятью данных."""
    b, c = command.b, command.c
    if command.opcode == Opcode.LOAD:
        memory[b] = c
    elif command.opcode == Opcode.READ:
        memory[b] = memory[c]
    elif command.opcode == Opcode.WRITE:
        memory[c] = memory[b]
    elif command.opcode == Opcode.NEG:
        memory[b] = -memory[c]


def execute(program: bytes) -> list[int]:
    """Декодировать команды по порядку и вернуть память данных."""
    memory = [0] * MEMORY_SIZE
    for offset in range(0, len(program), COMMAND_SIZE):
        chunk = program[offset:offset + COMMAND_SIZE]
        try:
            execute_instruction(decode(chunk), memory)
        except ValueError as error:
            number = offset // COMMAND_SIZE + 1
            raise ValueError(f"команда {number}: {error}") from error
    return memory


def parse_range(value: str) -> tuple[int, int]:
    """Разобрать включительный диапазон в виде НАЧАЛО:КОНЕЦ."""
    try:
        start, end = map(int, value.split(":"))
    except ValueError as error:
        raise ValueError("укажите диапазон как НАЧАЛО:КОНЕЦ") from error
    if not 0 <= start <= end <= MAX_ADDRESS:
        raise ValueError(
            f"нужен диапазон 0 <= начало <= конец <= {MAX_ADDRESS}"
        )
    return start, end


def dump_memory(memory: list[int], start: int, end: int, output: Path) -> None:
    """Сохранить ячейки из включительного диапазона в XML."""
    root = element_tree.Element("memory", start=str(start), end=str(end))
    for address in range(start, end + 1):
        cell = element_tree.SubElement(root, "cell", address=str(address))
        cell.text = str(memory[address])
    element_tree.indent(root, space="  ")
    element_tree.ElementTree(root).write(
        output, encoding="utf-8", xml_declaration=True
    )


def main() -> None:
    """Принять параметры CLI, выполнить программу и сохранить дамп."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program", type=Path, help="машинный код")
    parser.add_argument("output", type=Path, help="выходной XML-файл")
    parser.add_argument("range", metavar="НАЧАЛО:КОНЕЦ", help="адреса дампа")
    args = parser.parse_args()
    try:
        start, end = parse_range(args.range)
        memory = execute(args.program.read_bytes())
        dump_memory(memory, start, end, args.output)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
