# Fuzzy Food Menu Recommendation — Tsukamoto FIS

Graduate Fuzzy Logic course project by **Safvan ÖZTÜRK** (2026).

This repository is an educational reproduction and critical evaluation of an existing research paper, not a claim of original authorship of the published method, rule base, dataset or results.

**Original paper:** Yosep Agus Pranoto, Suryo Adi Wibowo, Nurlaily Vendyansyah, and Kartiko Ardi Widodo, “Penerapan Logika Fuzzy Dalam Aplikasi Sistem Pendukung Keputusan Berbasis Web Untuk Rekomendasi Menu Makanan Di Jawa Timur,” JIPI, 11(3), 2202–2216, September 2026. [DOI: 10.29100/jipi.v11i3.10175](https://doi.org/10.29100/jipi.v11i3.10175).

## Quick start

Python 3 is required. From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 test_model.py
python3 app.py
```

The core model, tests and localhost web app use the Python standard library only.

## Historical experiments

Run these historical scripts as modules from the repository root. They share the dataset in `data/`.

```sh
python3 -m experiments.experiment_01
python3 -m experiments.experiment_02
python3 -m experiments.experiment_03
python3 -m pip install -r requirements.txt
python3 -m experiments.experiment_04
```

Experiment 01 reproduces the inference calculation using published membership degrees; Experiment 02 reconstructs raw-input fuzzification; Experiment 03 reproduces the published recommendation ranking and contrasts it with strict taste filtering; Experiment 04 generates six offline figures under `figures/`.

## macOS / Linux

Run from the repository root. No additional Python dependencies are needed for the web interface.

```sh
python3 test_model.py
python3 app.py
```

Open http://127.0.0.1:8501 in your browser. The web server binds only to localhost. Ctrl+C stops it. If necessary, use `python3 app.py --port 8502`.

## Presentation guide

- `fuzzy_menu/fuzzy_model.py`: sections 1–7, marked with Turkish comments. Edit PRICE/RATING/TASTE, OUTPUT_LOW/HIGH, RULES, or firing_strength() here. Save and restart app.py after code changes. All curves and predictions use the same mathematical implementation.
- `fuzzy_menu/menu_recommendation.py`: published menu data, categorical taste filter, absolute gap, sorting.
- `fuzzy_menu/visualization.py`: SVG membership charts and a 31×31 price/rating decision-surface heatmap.
- `fuzzy_menu/app.py`: browser/server presentation and input/output orchestration; root `app.py` is a launcher.
- `tests/test_model.py`: seven baseline regression tests; root `test_model.py` is a compatible launcher. Deliberate model changes can cause baseline tests to fail; restore the original before claiming replication.
- `data/menu_83.csv`: original published Table 3 data and preference scores.

## Baseline examples

- Price 14000, rating 79, taste 61: Z = 53.60, R03 and R11 active. Strict top five: Ayam rica rica, Ikan Bakar Pedas, NasGor Spesial, Soto Tauco, Ayam Geprek.
- Price 17000, rating 79, taste 61: Z = 50.40 (new simulated example, not published experiment).
- Taste 25: no active rule in the candidate membership model; no crisp score or recommendations are generated.

## Reproduction limitations

Price curves follow Figure 6. Rating and taste parameters are hypotheses based on the published ranges and reference example. The alternative literal model changes the Spicy start to 51. Output inverses use the 40–60 transition from Table 4. Menu scores are published reference values, not independently computed because numeric taste inputs are absent. There are ten groups with identical published inputs but different scores. Table 5 includes Ayam Betutu (Salty in Table 3); the reference and strict taste-filter scenarios are therefore displayed separately. Equal gaps use ID order. User score rounded to two decimals for gap ranking, as in experiment_03.py. If model parameters change, the published menu scores remain fixed: this is an input/model sensitivity demonstration, not a recalculation of the original menu data.

## Attribution and licensing

The independently written Python implementation is offered under the MIT License (see `LICENSE`). Source-derived material, including the CSV data and published rule definitions, is separately attributed and subject to the source license; see `DATA_NOTICE.md`. The journal's stated article license is CC BY-SA 4.0. No rights to third-party materials are granted under the MIT License.

## Repository layout and report baseline

The report documents the original code snapshot `f1c7f1f2809dc7cf88a99324a76d1eeaa36b0004`. The current folder layout is a later organizational refactor only; the model parameters and published data are unchanged. `python3 app.py` and `python3 test_model.py` remain compatible. Historical experiment commands now use `python3 -m experiments.experiment_01` (and similarly for 02–04).

- `fuzzy_menu/`: model, recommendation, charts and HTTP interface.
- `data/`: published dataset transcription.
- `experiments/`: historical experiments.
- `tests/`: regression tests.
- `docs/`: academic report.
- `figures/`: generated offline experiment figures (not tracked).
