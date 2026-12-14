"""Tsukamoto FIS — Pranoto et al. (2026), DOI: 10.29100/jipi.v11i3.10175.
Modelin tüm matematiksel tanımları burada; arayüz veya grafik kodu içermez.
Fiyat: Figure 6. Rating/taste: yeniden kurulan aday parametreler.
Çıkış: Table 4'teki sayısal örnekten çıkarılan 40–60 geçiş aralığı.
"""
from math import isfinite
from typing import NamedTuple

# 1. MEMBERSHIP PARAMETERS — Hocanın istediği sınır/tepe değişiklikleri burada.
# left(a,b): a'ya kadar 1, b'de 0. right(a,b): a'da 0, b'den sonra 1.
# triangle(a,b,c): a ve c'de 0, b'de 1. Parametreler üyelik derecesi değil, x koordinatıdır.
PRICE = {
    'Cheap':     ('left', 10000, 15000),  # Figure 6: doğrulanmış
    'Medium':    ('triangle', 10000, 15000, 20000),
    'Expensive': ('right', 15000, 20000),
}
RATING = {  # Aday model: tüm kırılma noktaları yayımlanmamış.
    'Low':    ('left', 30, 40),
    'Medium': ('triangle', 30, 50, 70),
    'High':   ('right', 60, 80),
}
TASTE = {  # Aday model: Table 4'te 61 için 11/13 = 0.846 elde edilir.
    'Sour':  ('left', 0, 25),
    'Sweet': ('triangle', 26, 38, 50),
    'Spicy': ('triangle', 50, 63, 75),
    'Salty': ('right', 76, 100),
}
# Makaledeki sözel aralığa sadık alternatif: Spicy başlangıcı 51.
# Diğer noktalar yine hipotezdir; iki model de referans Z=53.60 üretir.
LITERAL_SPICY_START = 51
OUTPUT_LOW = 40.0
OUTPUT_HIGH = 60.0
DOMAINS = {'Price': (0, 50000), 'Rating': (0, 100), 'Taste': (0, 100), 'Output': (0, 100)}


# 2. MEMBERSHIP FUNCTIONS — Her crisp x için μ(x) ∈ [0,1].
def left(x, a, b):
    # Sol omuz: azalan doğrusal üyelik; min/max ile 0–1 aralığına sıkıştırılır.
    return max(0.0, min(1.0, (b - x) / (b - a)))


def right(x, a, b):
    # Sağ omuz: artan doğrusal üyelik.
    return max(0.0, min(1.0, (x - a) / (b - a)))


def triangle(x, a, b, c):
    # Üçgen: yükselen ve düşen omuzların kesişimi (minimumu).
    return min(right(x, a, b), left(x, b, c))


FUNCTIONS = {'left': left, 'right': right, 'triangle': triangle}


def membership_spec(variable, model='example'):
    if model not in ('example', 'literal'):
        raise ValueError('Unknown taste model.')
    if variable == 'Taste':
        spec = TASTE.copy()
        if model == 'literal':
            _, _, peak, end = spec['Spicy']
            spec['Spicy'] = ('triangle', LITERAL_SPICY_START, peak, end)
        return spec
    if variable == 'Output':
        return {'Not Recommended': ('left', OUTPUT_LOW, OUTPUT_HIGH),
                'Recommended': ('right', OUTPUT_LOW, OUTPUT_HIGH)}
    return {'Price': PRICE, 'Rating': RATING}[variable]


def memberships(variable, x, model='example'):
    lo, hi = DOMAINS[variable]
    if not isfinite(x) or not lo <= x <= hi:
        raise ValueError(f'{variable} must be in [{lo}, {hi}].')
    result = {}
    for label, (shape, *points) in membership_spec(variable, model).items():
        if not all(isfinite(p) and lo <= p <= hi for p in points) or any(a >= b for a, b in zip(points, points[1:])):
            raise ValueError(f'Invalid breakpoints for {variable}/{label}: {points}')
        result[label] = FUNCTIONS[shape](x, *points)
    return result


def fuzzify(price, rating, taste, model='example'):
    # 3. FUZZIFICATION — Sayısal girdileri dilsel kümelerin üyelik derecelerine dönüştürür.
    return {name: memberships(name, x, model) for name, x in
            [('Price', price), ('Rating', rating), ('Taste', taste)]}


# 4. RULE BASE — Table 2 ve Table 4'teki 36 IF–THEN kuralı (orijinal sıra).
# Sütunlar: Price, Rating, Taste, Consequent (True=Recommended, False=Not Recommended).
# Örn. R3: IF Cheap AND High AND Spicy THEN Recommended.
RULES = [
    ('Cheap', 'High', 'Sour', True),          # R01
    ('Cheap', 'High', 'Sweet', True),         # R02
    ('Cheap', 'High', 'Spicy', True),         # R03
    ('Cheap', 'High', 'Salty', True),         # R04
    ('Cheap', 'Medium', 'Sweet', True),       # R05
    ('Cheap', 'Medium', 'Spicy', True),       # R06
    ('Cheap', 'Medium', 'Salty', True),       # R07
    ('Cheap', 'Low', 'Sweet', True),          # R08
    ('Cheap', 'Low', 'Spicy', True),          # R09
    ('Medium', 'High', 'Sweet', True),        # R10
    ('Medium', 'High', 'Spicy', True),        # R11
    ('Medium', 'High', 'Salty', True),        # R12
    ('Medium', 'Medium', 'Sweet', True),      # R13
    ('Medium', 'Medium', 'Spicy', True),      # R14
    ('Medium', 'Low', 'Sour', False),         # R15
    ('Expensive', 'High', 'Sweet', True),     # R16
    ('Expensive', 'High', 'Spicy', True),     # R17
    ('Expensive', 'Low', 'Salty', False),     # R18
    ('Cheap', 'Medium', 'Sour', True),        # R19
    ('Cheap', 'Low', 'Sour', False),          # R20
    ('Cheap', 'Low', 'Salty', False),         # R21
    ('Medium', 'High', 'Sour', True),         # R22
    ('Medium', 'Medium', 'Sour', True),       # R23
    ('Medium', 'Medium', 'Salty', False),     # R24
    ('Medium', 'Low', 'Sweet', False),        # R25
    ('Medium', 'Low', 'Spicy', False),        # R26
    ('Medium', 'Low', 'Salty', False),        # R27
    ('Expensive', 'High', 'Sour', True),      # R28
    ('Expensive', 'High', 'Salty', True),     # R29
    ('Expensive', 'Medium', 'Sour', False),   # R30
    ('Expensive', 'Medium', 'Sweet', True),   # R31: Recommended, düzeltilmiş aktarım.
    ('Expensive', 'Medium', 'Spicy', False),  # R32
    ('Expensive', 'Medium', 'Salty', False),  # R33
    ('Expensive', 'Low', 'Sour', False),      # R34
    ('Expensive', 'Low', 'Sweet', False),     # R35
    ('Expensive', 'Low', 'Spicy', False),     # R36
]


class RuleResult(NamedTuple):
    number: int
    price_set: str
    rating_set: str
    taste_set: str
    recommended: bool
    alpha: float
    z: float

    @property
    def weighted_z(self):
        return self.alpha * self.z


class NoActiveRuleError(ValueError):
    """Üyelik kapsamı boşluğu: payda sıfır, durulaştırma yapılamaz."""


def firing_strength(mu_price, mu_rating, mu_taste):
    # 5. T-NORM / AND — Kuralın doğruluk derecesi α = min(μP, μR, μT).
    # Hocanın operatör değişikliği istemesi durumunda bu tek satır düzenlenir.
    return min(mu_price, mu_rating, mu_taste)


def consequent_inverse(alpha, recommended):
    # 6. TSUKAMOTO INFERENCE — Monoton çıkış üyelik fonksiyonunu tersine çevir.
    # Recommended: z = 40 + 20α; Not Recommended: z = 60 − 20α.
    # Sınırlar yukarıdaki OUTPUT_LOW / OUTPUT_HIGH sabitlerinden gelir.
    span = OUTPUT_HIGH - OUTPUT_LOW
    if not 0 <= OUTPUT_LOW < OUTPUT_HIGH <= 100:
        raise ValueError('Invalid output breakpoints.')
    return OUTPUT_LOW + span * alpha if recommended else OUTPUT_HIGH - span * alpha


def evaluate_rules(degrees):
    # Her kural için α-predikat, crisp z_i ve α_i*z_i hesaplanır.
    trace = []
    for i, (p, r, t, yes) in enumerate(RULES, 1):
        alpha = firing_strength(degrees['Price'][p], degrees['Rating'][r], degrees['Taste'][t])
        trace.append(RuleResult(i, p, r, t, yes, alpha, consequent_inverse(alpha, yes)))
    return trace


def defuzzify(trace):
    # 7. DEFUZZIFICATION — Ağırlıklı ortalama: Z = Σ(α_i*z_i) / Σα_i.
    # Tsukamoto'da centroid kullanılmaz; her kural zaten bir crisp değer verir.
    denominator = sum(row.alpha for row in trace)
    if denominator == 0:
        raise NoActiveRuleError('No rule activated; Z is undefined (sum of alpha = 0).')
    return sum(row.weighted_z for row in trace) / denominator


def calculate(price, rating, taste, model='example'):
    # Tüm işlem zinciri; grafik, test ve arayüz aynı fonksiyonu çağırır.
    degrees = fuzzify(price, rating, taste, model)
    trace = evaluate_rules(degrees)
    return defuzzify(trace), degrees, trace
