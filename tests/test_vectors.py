"""Проверка трёх векторов на месте через ассемблер и интерпретатор."""

import unittest

from test_interpreter import cells_by_address, run_example

CASES = (
    ("vector_positive", [-1, -2, -3, -4, -5, -6, -7]),
    ("vector_mixed", [0, 3, -8, 1, 0, -5, 12]),
    ("vector_limits", [-1073741823, 1073741823, 0, -42, 42, -17, 17]),
)
VECTOR_START = 100
VECTOR_END = 106


class VectorTests(unittest.TestCase):
    def test_negate_seven_values_in_place(self):
        for name, result in CASES:
            with self.subTest(program=name):
                dump = run_example(name, f"{VECTOR_START}:{VECTOR_END}")
                self.assertEqual(
                    cells_by_address(dump),
                    dict(enumerate(result, start=VECTOR_START)),
                )
