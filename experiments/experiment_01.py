"""Reproduce Table 4 inference in Pranoto et al. (2026).
DOI: 10.29100/jipi.v11i3.10175
Scope: inference from published membership degrees, not full raw-input fuzzification.
No third-party dependencies. Rule numbering follows Table 2.
"""
from itertools import product
from math import isclose

# C/M/E: cheap/medium/expensive; H/M/L: high/medium/low;
# A/W/P/S: sour/sweet/spicy/salty. Table 2, pp. 2207–2208.
RULES = (
    'CHA CHW CHP CHS CMW CMP CMS CLW CLP MHW MHP MHS MMW MMP MLA '
    'EHW EHP ELS CMA CLA CLS MHA MMA MMS MLW MLP MLS EHA EHS '
    'EMA EMW EMP EMS ELA ELW ELP'
).split()
NOT_RECOMMENDED = {15, 18, 20, 21, 24, 25, 26, 27, 30, 31, 32, 33, 34, 35, 36}


def infer(price, rating, taste):
    """Return crisp score and trace for a complete set of membership degrees."""
    for values, keys in [(price, 'CME'), (rating, 'HML'), (taste, 'AWPS')]:
        if set(values) != set(keys) or not all(0 <= v <= 1 for v in values.values()):
            raise ValueError('Expected all membership degrees in [0, 1].')
    trace = []
    for number, (p, r, t) in enumerate(RULES, 1):
        alpha = min(price[p], rating[r], taste[t])
        recommended = number not in NOT_RECOMMENDED
        z = 40 + 20 * alpha if recommended else 60 - 20 * alpha
        trace.append((number, recommended, alpha, z))
    total = sum(row[2] for row in trace)
    if total == 0:
        raise ValueError('No rule activated; cannot defuzzify.')
    return sum(alpha * z for _, _, alpha, z in trace) / total, trace


def main():
    assert len(RULES) == 36
    assert set(RULES) == {''.join(x) for x in product('CME', 'HML', 'AWPS')}
    # Table 4, pp. 2209–2210: price=14000, rating=79, taste=61.
    # The degrees are taken from the source, not estimated or fitted.
    price = {'C': 0.2, 'M': 0.8, 'E': 0.0}
    rating = {'L': 0.0, 'M': 0.0, 'H': 0.950}
    taste = {'A': 0.0, 'W': 0.0, 'P': 0.846, 'S': 0.0}
    score, trace = infer(price, rating, taste)
    active = [(i, a, z) for i, _, a, z in trace if a > 0]
    assert [i for i, _, _ in active] == [3, 11]
    assert isclose(score, 53.60, abs_tol=1e-9)
    print('Original experiment: price=14000 IDR, rating=79, taste=61')
    print('Rule | Consequent | Alpha | Z | Alpha*Z')
    for i, rec, a, z in trace:
        print(f'{i:>4} | {"yes" if rec else "no":>10} | {a:.3f} | {z:.3f} | {a*z:.3f}')
    print(f'\nCalculated: {score:.2f}')
    print('Published:  53.60')
    print(f'Abs. error: {abs(score - 53.60):.10f}')
    print('PASS: published inference example reproduced.')
    print('LIMIT: raw-input fuzzification and full menu ranking not yet validated.')


if __name__ == '__main__':
    main()
