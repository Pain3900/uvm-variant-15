"""Сверка кодирования с четырьмя эталонами спецификации."""

import unittest

from src.assembler import parse_program
from src.machine_code import encode
from test_assembler import EXAMPLES

REFERENCE_BYTES = (
    "2A C2 C0 F2 00 00 00",
    "92 0D 00 A1 00 00 00",
    "15 4F 80 C4 00 00 00",
    "5B D9 80 1B 00 00 00",
)


class MachineCodeTests(unittest.TestCase):
    def test_reference_encoding(self):
        source = (EXAMPLES / "spec.asm").read_text(encoding="utf-8")
        self.assertEqual(
            [encode(command) for command in parse_program(source)],
            [bytes.fromhex(line) for line in REFERENCE_BYTES],
        )
