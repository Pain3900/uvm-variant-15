"""Тесты разбора исходного языка и эталонных полей."""

from pathlib import Path
import unittest

from src.assembler import parse_program

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
EXPECTED_FIELDS = [
    "A=42, B=776, C=971",
    "A=18, B=54, C=644",
    "A=21, B=316, C=786",
    "A=27, B=869, C=110",
]


class AssemblerTests(unittest.TestCase):
    def test_reference_fields(self):
        source = (EXAMPLES / "spec.asm").read_text(encoding="utf-8")
        self.assertEqual(
            [command.fields() for command in parse_program(source)],
            EXPECTED_FIELDS,
        )

    def test_comments_and_whitespace(self):
        source = "# первая строка\n\n [ 0 ] = - [ 65535 ] # комментарий"
        command, = parse_program(source)
        self.assertEqual(command.fields(), "A=27, B=0, C=65535")

    def test_invalid_operands_report_source_line(self):
        for line in ("[65536] = 0", "[0] = 1073741824", "[0] = [65536]"):
            with self.subTest(line=line):
                with self.assertRaisesRegex(ValueError, "строка 2"):
                    parse_program(f"\n{line}")
