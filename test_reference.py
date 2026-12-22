import json
from pathlib import Path
from decimal import Decimal, localcontext
import unittest
from generate import lines
from reference import P, Q, certified_rate, multiplier, threshold, loss, wins

root = Path(__file__).parent


class TestLottery(unittest.TestCase):
    def test_tables(self):
        actual = (root / 'circuits/tables.circom').read_text()
        self.assertEqual(actual, '\n'.join(lines()) + '\n')

    def test_public_rate_and_vectors(self):
        vectors = json.loads((root / 'tests/vectors.json').read_text())
        self.assertEqual(len(vectors), 188)
        for x in vectors:
            d, v, t = map(int, (x['D'], x['value'], x['ticket']))
            self.assertEqual(multiplier(d), certified_rate(d))
            self.assertEqual(multiplier(d), int(x['rate']))
            self.assertEqual(threshold(d, v), int(x['threshold']))
            self.assertEqual(wins(d, v, t), bool(x['win']))
        full = json.loads((root / 'tests/full-input.json').read_text())
        self.assertEqual(int(full['rate']), multiplier(100_000_000))

    def test_invalid_inputs(self):
        for d, v, t in [(0,1,1), (2**64,1,0), (1,-1,0), (1,2**64,0),
                        (1,1,-1), (1,1,P), (1,1,True), (1,1.0,1)]:
            with self.assertRaises(ValueError):
                wins(d, v, t)

    def test_fractions(self):
        for f in [(0, 1), (0, 0), (1, 0), (1, 1), (2, 1), (-1, 3),
                  (1, 2**32), (True, 30), (1, 30.0), (1,)]:
            with self.assertRaises(ValueError):
                multiplier(1, f)
        self.assertEqual(multiplier(1, (2, 60)), multiplier(1))
        self.assertEqual(multiplier(1, (3, 4)), 2 << 160)
        self.assertEqual(loss(1, 1 << 63, (3, 4)), 1)
        largest = (2**32 - 2, 2**32 - 1)
        self.assertEqual((multiplier(1, largest) * (2**64 - 1)).bit_length(), 229)
        cases = json.loads((root / 'tests/fractions.json').read_text())
        with localcontext() as ctx:
            ctx.prec = 130
            for case in cases:
                f = a, b = case['a'], case['b']
                d, v = int(case['D']), int(case['value'])
                self.assertEqual(multiplier(d, f), certified_rate(d, f))
                self.assertEqual(multiplier(d, f), int(case['rate']))
                self.assertEqual(threshold(d, v, f), int(case['threshold']))
                x = -(Decimal(b-a)/b).ln()*v/d
                exact = Q*(-x).exp() if x < 250 else Decimal(0)
                self.assertTrue(0 <= loss(d, v, f)-exact < 25+2*Decimal(2).ln())

    def test_rounding(self):
        with localcontext() as ctx:
            ctx.prec = 120
            a = (Decimal(30) / 29).ln()
            bound = 25 + 2 * Decimal(2).ln()
            for d in (1, 10**8, 10**19, 2**64-1):
                for v in [0, d, 2**64-1] + [1 << i for i in range(64)]:
                    x = a*v/d
                    exact = Q*(-x).exp() if x < 250 else Decimal(0)
                    self.assertTrue(0 <= loss(d, v)-exact < bound)
        self.assertEqual(threshold(1, 0), 0)
        self.assertEqual(loss(1, 2**64-1), 1)


if __name__ == '__main__':
    unittest.main()
