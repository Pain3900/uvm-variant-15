"""Проверка операций с памятью и XML-дампа через CLI."""

from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as element_tree

from src.interpreter import execute, parse_range
from test_assembler import EXAMPLES

PROJECT = EXAMPLES.parent


def run_example(name, address_range):
    """Собрать и выполнить пример, затем прочитать XML."""
    with TemporaryDirectory() as directory:
        binary = Path(directory) / "program.bin"
        dump = Path(directory) / "dump.xml"
        source = EXAMPLES / f"{name}.asm"
        for args in (
            ["assemble", source, binary],
            ["execute", binary, dump, address_range],
        ):
            subprocess.run(
                [PROJECT / "run.sh", *args], check=True, capture_output=True
            )
        return element_tree.parse(dump).getroot()


def cells_by_address(root):
    """Представить ячейки XML как словарь адресов и значений."""
    return {int(cell.attrib["address"]): int(cell.text) for cell in root}


class InterpreterTests(unittest.TestCase):
    def test_copy_array_and_dump(self):
        dump = run_example("copy", "10:22")
        self.assertEqual(dump.tag, "memory")
        self.assertEqual(dump.attrib, {"start": "10", "end": "22"})
        expected = dict.fromkeys(range(10, 23), 0)
        expected.update({10: 7, 12: 41, 20: 7, 22: 41})
        self.assertEqual(cells_by_address(dump), expected)

    def test_unary_minus(self):
        dump = run_example("neg", "5:9")
        expected = {5: 17, 6: -17, 7: 17, 8: 0, 9: -1073741823}
        self.assertEqual(cells_by_address(dump), expected)

    def test_rejects_truncated_command(self):
        with self.assertRaisesRegex(ValueError, "команда 1"):
            execute(b"\x2a")

    def test_range_validation(self):
        self.assertEqual(parse_range("65535:65535"), (65535, 65535))
        for value in ("10:9", "-1:2", "0:65536", "10"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_range(value)
