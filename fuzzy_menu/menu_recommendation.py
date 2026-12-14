"""Recommendation layer — published Table 3 scores, not recalculated food scores."""
from pathlib import Path
from decimal import Decimal
import csv
from collections import defaultdict

DATA = Path(__file__).resolve().parents[1] / 'data' / 'menu_83.csv'
TABLE5_IDS = (1, 6, 9, 12, 23, 34, 41, 54, 55, 63, 70)


def load_menu(path=DATA):
    with Path(path).open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        row['id'] = int(row['id'])
        row['price_idr'] = int(row['price_idr'])
        row['rating'] = int(row['rating'])
        row['preference'] = Decimal(row['preference'])
    return rows


def taste_category(taste):
    # Makaledeki Table 3/5 için bildirilen lezzet sınıfları.
    # Bu kategorik filtre, fuzzy üyelik derecesinden ayrı bir işlemdir.
    for lo, hi, name in [(0, 25, 'Sour'), (26, 50, 'Sweet'),
                         (51, 75, 'Spicy'), (76, 100, 'Salty')]:
        if lo <= taste <= hi:
            return name
    return None


def rank_menu(rows, user_score):
    # Table 5 — Mutlak skor farkı. Küçük gap = yakın tercih.
    # Yayımlanan 2 ondalıklı skorlarla önceki deneydeki aynı hassasiyet.
    score = Decimal(str(round(user_score, 2)))
    return sorted(((r, abs(r['preference'] - score)) for r in rows),
                  key=lambda item: (item[1], item[0]['id']))  # Eşitlikte ID sırası bizim seçimimiz.


def recommend(rows, user_score, taste, limit=5):
    category = taste_category(taste)
    candidates = [r for r in rows if r['taste'] == category]
    return rank_menu(candidates, user_score)[:limit], len(candidates)


def published_experiment(rows, score):
    # Orijinal deneydeki aday listesi; Ayam Betutu tutarsızlığı korunur.
    by_id = {r['id']: r for r in rows}
    return rank_menu([by_id[i] for i in TABLE5_IDS], score)


def conflicting_groups(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[(r['price_idr'], r['rating'], r['taste'])].append(r)
    return [g for g in groups.values() if len({r['preference'] for r in g}) > 1]
