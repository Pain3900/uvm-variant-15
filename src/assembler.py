"""Трансляция алгебраического синтаксиса УВМ."""

import argparse
from pathlib import Path
import re

from .isa import Instruction, Opcode
from .machine_code import encode

NUMBER = r"([0-9]+)"
CELL = rf"\[\s*{NUMBER}\s*\]"
SYNTAX = (
    (Opcode.LOAD, re.compile(rf"{CELL}\s*=\s*{NUMBER}")),
    (Opcode.READ, re.compile(rf"{CELL}\s*=\s*{CELL}")),
    (Opcode.WRITE, re.compile(rf"{CELL}\s*->\s*{CELL}")),
    (Opcode.NEG, re.compile(rf"{CELL}\s*=\s*-\s*{CELL}")),
)


def parse_instruction(line: str) -> Instruction:
    """Разобрать одну непустую строку без комментария."""
    for opcode, pattern in SYNTAX:
        match = pattern.fullmatch(line)
        if match:
            b, c = map(int, match.groups())
            return Instruction(opcode, b, c)
    raise ValueError(f"неизвестный синтаксис: {line}")


def parse_program(source: str) -> list[Instruction]:
    """Преобразовать текст программы в список инструкций."""
    instructions = []
    for line_no, raw_line in enumerate(source.splitlines(), start=1):
        line = raw_line.partition("#")[0].strip()
        if line:
            try:
                instructions.append(parse_instruction(line))
            except ValueError as error:
                raise ValueError(f"строка {line_no}: {error}") from error
    return instructions


def main() -> None:
    """Собрать программу и при тестировании вывести её машинный код."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="исходный файл")
    parser.add_argument("output", type=Path, help="выходной двоичный файл")
    parser.add_argument("--test", action="store_true", help="показать байты")
    args = parser.parse_args()
    try:
        program = parse_program(args.source.read_text(encoding="utf-8"))
        commands = [encode(instruction) for instruction in program]
        args.output.write_bytes(b"".join(commands))
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")
    print(f"Ассемблировано команд: {len(commands)}")
    if args.test:
        for command in commands:
            print(", ".join(f"0x{byte:02X}" for byte in command))


if __name__ == "__main__":
    main()
