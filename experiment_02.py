"""Raw-input reproduction of Pranoto et al. (2026), DOI 10.29100/jipi.v11i3.10175.
Price functions: Figure 6. Rating and taste: candidate reconstructions, not
fully published functions. Output inverses: reconstructed from Table 4.
No third-party dependencies. Standalone; experiment_01.py is unchanged.
"""
from itertools import product
from math import isclose, isfinite
import argparse

RULES = ('CHA CHW CHP CHS CMW CMP CMS CLW CLP MHW MHP MHS MMW MMP MLA '
         'EHW EHP ELS CMA CLA CLS MHA MMA MMS MLW MLP MLS EHA EHS '
         'EMA EMW EMP EMS ELA ELW ELP').split()
# Rule 31 is Recommended in the actual PDF (Tables 2 and 4).
NOT_RECOMMENDED = {15, 18, 20, 21, 24, 25, 26, 27, 30, 32, 33, 34, 35, 36}


def left(x, a, b):
    return max(0.0, min(1.0, (b - x) / (b - a)))


def right(x, a, b):
    return max(0.0, min(1.0, (x - a) / (b - a)))


def triangle(x, a, b, c):
    return min(right(x, a, b), left(x, b, c))


def fuzzify(price, rating, taste, model='example'):
    for name, x, hi in [('price', price, 50000), ('rating', rating, 100), ('taste', taste, 100)]:
        if not isfinite(x) or not 0 <= x <= hi:
            raise ValueError(f'{name} must be in [0, {hi}].')
    # Figure 6: exact plotted price breakpoints.
    p = {'C': left(price, 10000, 15000),
         'M': triangle(price, 10000, 15000, 20000),
         'E': right(price, 15000, 20000)}
    # Candidate rating curves: stated supports; high at 79 = 0.95.
    # The paper does not show the full rating graph.
    r = {'L': left(rating, 30, 40), 'M': triangle(rating, 30, 50, 70),
         'H': right(rating, 60, 80)}
    # Taste curves are NOT fully published. Example model uses a lower
    # breakpoint of 50 instead of the stated category start 51: 11/13
    # rounds to the paper's spicy membership 0.846 at taste=61.
    # Literal model uses the reported ranges; other breakpoints are hypotheses.
    if model not in ('example', 'literal'):
        raise ValueError('Unknown taste model.')
    spicy_start = 50 if model == 'example' else 51
    t = {'A': left(taste, 0, 25), 'W': triangle(taste, 26, 38, 50),
         'P': triangle(taste, spicy_start, 63, 75), 'S': right(taste, 76, 100)}
    return p, r, t


def infer(p, r, t):
    trace = []
    for i, (pc, rc, tc) in enumerate(RULES, 1):
        alpha = min(p[pc], r[rc], t[tc])
        yes = i not in NOT_RECOMMENDED
        z = 40 + 20 * alpha if yes else 60 - 20 * alpha
        trace.append((i, yes, alpha, z))
    total = sum(a for _, _, a, _ in trace)
    if total == 0:
        raise ValueError('No rule activated. Candidate taste curves have coverage gaps; do not invent an output.')
    return sum(a*z for _, _, a, z in trace) / total, trace


def self_test():
    assert len(RULES) == 36
    assert set(RULES) == {''.join(x) for x in product('CME', 'HML', 'AWPS')}
    assert RULES[30] == 'EMW' and 31 not in NOT_RECOMMENDED
    p, r, t = fuzzify(14000, 79, 61)
    for actual, expected in [(p['C'], .2), (p['M'], .8), (p['E'], 0), (r['H'], .95), (t['P'], 11/13)]:
        assert isclose(actual, expected, abs_tol=1e-12)
    assert round(t['P'], 3) == .846
    for mode in ('example', 'literal'):
        score, trace = infer(*fuzzify(14000, 79, 61, mode))
        assert isclose(score, 53.6, abs_tol=1e-9)
        assert [i for i, _, a, _ in trace if a > 0] == [3, 11]
    assert fuzzify(10000, 79, 61)[0] == {'C': 1, 'M': 0, 'E': 0}
    assert fuzzify(15000, 79, 61)[0] == {'C': 0, 'M': 1, 'E': 0}
    assert fuzzify(20000, 79, 61)[0] == {'C': 0, 'M': 0, 'E': 1}
    for price in (0, 50000):
        assert max(fuzzify(price, 79, 61)[0].values()) == 1
    # Uncovered input is an explicit error, not a made-up score.
    try:
        infer(*fuzzify(14000, 79, 25))
    except ValueError:
        pass
    else:
        raise AssertionError('Expected coverage gap to be reported')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--price', type=float, default=14000)
    parser.add_argument('--rating', type=float, default=79)
    parser.add_argument('--taste', type=float, default=61)
    parser.add_argument('--model', choices=['example', 'literal'], default='example')
    args = parser.parse_args()
    self_test()
    print('PASS: internal tests (rules, price boundaries, reference case, coverage gap).')
    print(f'Input: price={args.price:g}, rating={args.rating:g}, taste={args.taste:g}')
    print(f'Taste reconstruction: {args.model}')
    try:
        p, r, t = fuzzify(args.price, args.rating, args.taste, args.model)
        for title, vals in [('Price', p), ('Rating', r), ('Taste', t)]:
            print(title + ': ' + ', '.join(f'{k}={v:.3f}' for k,v in vals.items()))
        score, trace = infer(p, r, t)
    except ValueError as exc:
        parser.exit(2, f'ERROR: {exc}\n')
    print('Active rule | Consequent | Alpha | Z | Alpha*Z')
    for i, yes, a, z in trace:
        if a > 0:
            print(f'{i:>11} | {"yes" if yes else "no":>10} | {a:.3f} | {z:.3f} | {a*z:.3f}')
    print(f'Calculated: {score:.2f}')
    if (args.price, args.rating, args.taste) == (14000, 79, 61):
        print('Published:  53.60')
        print(f'Abs. error: {abs(score-53.60):.10f}')
        print('PASS: reference score reproduced with reconstructed membership functions.')
    print('LIMIT: rating/taste breakpoints are hypotheses; complete raw-input model not validated.')


if __name__ == '__main__':
    main()
