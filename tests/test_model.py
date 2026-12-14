"""Regression tests of the baseline; run python3 test_model.py before editing the model."""
from itertools import product
from math import isclose
from decimal import Decimal
import unittest
from fuzzy_menu.fuzzy_model import RULES, PRICE, RATING, TASTE, memberships, calculate, NoActiveRuleError, firing_strength, consequent_inverse
from fuzzy_menu.menu_recommendation import load_menu, recommend, published_experiment, conflicting_groups


class BaselineTests(unittest.TestCase):
    def test_rules(self):
        self.assertEqual(len(RULES), 36)
        self.assertEqual({r[:3] for r in RULES}, set(product(PRICE, RATING, TASTE)))
        self.assertEqual(RULES[30], ('Expensive','Medium','Sweet',True))

    def test_membership_boundaries(self):
        for x,expected in [(10000,(1,0,0)),(15000,(0,1,0)),(20000,(0,0,1))]:
            self.assertEqual(tuple(memberships('Price',x).values()),expected)
        self.assertAlmostEqual(memberships('Taste',61)['Spicy'],11/13)
        self.assertAlmostEqual(memberships('Rating',79)['High'],.95)

    def test_operators(self):
        self.assertEqual(firing_strength(.2,.95,.846),.2)
        self.assertEqual(consequent_inverse(.2,True),44)
        self.assertEqual(consequent_inverse(.2,False),56)

    def test_reference(self):
        for mode in ('example','literal'):
            score, _, trace = calculate(14000,79,61,mode)
            self.assertAlmostEqual(score,53.6)
            self.assertEqual([r.number for r in trace if r.alpha>0],[3,11])

    def test_coverage_gap(self):
        for taste in (25,26,50,75,76):
            with self.assertRaises(NoActiveRuleError):
                calculate(14000,79,taste)

    def test_menu(self):
        rows = load_menu()
        self.assertEqual([r['id'] for r in rows],list(range(1,84)))
        score,_,_ = calculate(14000,79,61)
        published = published_experiment(rows,score)
        self.assertEqual([r['id'] for r,g in published[:5]],[34,12,6,23,54])
        self.assertEqual(len(published),11)
        self.assertEqual(dict((r['id'],g) for r,g in published),dict(zip((1,6,9,12,23,34,41,54,55,63,70),map(Decimal,('5.32','5.27','5.43','4.42','5.27','1.78','5.43','5.27','6.68','6.68','6.68')))))
        strict,n = recommend(rows,score,61)
        self.assertEqual(n,10)
        self.assertEqual([r['id'] for r,g in strict],[34,12,6,54,1])
        self.assertEqual(len(conflicting_groups(rows)),10)

    def test_invalid_inputs(self):
        for values in [(-1,79,61),(14000,101,61),(14000,79,float('nan'))]:
            with self.assertRaises(ValueError):
                calculate(*values)


if __name__ == '__main__':
    unittest.main(verbosity=2)
