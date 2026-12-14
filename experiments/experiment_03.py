"""Reproduce the recommendation ranking of Pranoto et al. (2026).
DOI: 10.29100/jipi.v11i3.10175. Requires experiment_02.py and menu_83.csv.
Menu preference scores are published values (Table 3), not recalculated.
Two modes are shown: published candidate list (Table 5), and strict taste filter.
"""
from pathlib import Path
from decimal import Decimal
from collections import defaultdict
import csv
from .experiment_02 import fuzzify, infer

DATA = Path(__file__).resolve().parents[1] / 'data' / 'menu_83.csv'
TABLE5_IDS = (1, 6, 9, 12, 23, 34, 41, 54, 55, 63, 70)
EXPECTED_GAPS = ('5.32','5.27','5.43','4.42','5.27','1.78','5.43','5.27','6.68','6.68','6.68')


def load_menu():
    with DATA.open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        row['id'] = int(row['id'])
        row['price_idr'] = int(row['price_idr'])
        row['rating'] = int(row['rating'])
        row['preference'] = Decimal(row['preference'])
    assert [r['id'] for r in rows] == list(range(1,84))
    return rows


def rank(rows, score):
    # Stable tie-break by original menu ID (explicit implementation choice).
    return sorted(((row, abs(row['preference'] - score)) for row in rows),
                  key=lambda item: (item[1], item[0]['id']))


def show(title, results):
    print('\n' + title)
    print(f'Candidates: {len(results)}')
    print(f'{"Rank":>4}  {"Food":<24} {"Taste":<7} {"Score":>7} {"Gap":>7}')
    for n, (row, gap) in enumerate(results[:5], 1):
        print(f'{n:4}  {row["food"]:<24} {row["taste"]:<7} {row["preference"]:7.2f} {gap:7.2f}')


def main():
    rows = load_menu()
    by_id = {r['id']:r for r in rows}
    raw_score, trace = infer(*fuzzify(14000, 79, 61))
    # Match the precision of the published reference result.
    assert abs(raw_score - 53.6) < 1e-9
    score = Decimal(str(round(raw_score, 2)))
    print(f'Menu rows: {len(rows)}')
    print(f'User inputs: price=14000, rating=79, taste=61 (Spicy)')
    print(f'Calculated user score: {score:.2f}')
    paper = [by_id[i] for i in TABLE5_IDS]
    strict = [r for r in rows if r['taste'] == 'Spicy']
    assert [abs(r['preference']-score) for r in paper] == list(map(Decimal, EXPECTED_GAPS))
    a, b = rank(paper, score), rank(strict, score)
    assert [r['id'] for r,g in a[:5]] == [34,12,6,23,54]
    assert [r['id'] for r,g in b[:5]] == [34,12,6,54,1]
    assert len(strict) == 10 and len(paper) == 11
    show('A: Published Table 5 candidate list', a)
    print('PASS: all 11 published gaps and published top 5 reproduced.')
    show('B: Strict Spicy filter from Table 3', b)
    print('PASS: strict filter and ranking verified.')
    extra = set(TABLE5_IDS) - {r['id'] for r in strict}
    for i in sorted(extra):
        print(f'DISCREPANCY: {by_id[i]["food"]} is {by_id[i]["taste"]} in Table 3, but included in Table 5.')
    groups = defaultdict(list)
    for r in rows:
        groups[(r['price_idr'],r['rating'],r['taste'])].append(r)
    conflicts = [g for g in groups.values() if len({r['preference'] for r in g}) > 1]
    print(f'Groups with identical published inputs but different scores: {len(conflicts)}')
    for g in conflicts:
        print('  ' + ', '.join(f'{r["food"]}={r["preference"]}' for r in g))
    print('LIMIT: all food scores are published reference values; numeric taste inputs are missing.')

if __name__ == '__main__':
    main()
