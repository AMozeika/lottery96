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
