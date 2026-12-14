"""Visualize the reconstructed Tsukamoto model, Pranoto et al. (2026).
Requires experiment_02.py, experiment_03.py, menu_83.csv, matplotlib, numpy.
Plots are newly generated simulation outputs, not figures copied from the paper.
Rating/taste/output parameterizations are reconstructed hypotheses (see experiment_02).
"""
import argparse
from decimal import Decimal
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from .experiment_02 import fuzzify, infer, self_test
from .experiment_03 import load_menu, rank


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--show', action='store_true', help='Show figure windows after saving')
    parser.add_argument('--model', choices=['example', 'literal'], default='example')
    args = parser.parse_args()
    self_test()
    folder = Path(__file__).resolve().parents[1] / 'figures' / args.model
    folder.mkdir(parents=True, exist_ok=True)
    def save(fig, name):
        fig.tight_layout()
        fig.savefig(folder / name, dpi=200, bbox_inches='tight')
        print('Saved:', folder / name)
        if not args.show:
            plt.close(fig)

    settings = [
        (0, 50000, 14000, 'Price (IDR)', {'C':'Cheap','M':'Medium','E':'Expensive'}, '01_price.png', 'Price membership functions (paper Figure 6)'),
        (1, 100, 79, 'Rating', {'L':'Low','M':'Medium','H':'High'}, '02_rating.png', 'Rating membership functions (reconstructed)'),
        (2, 100, 61, 'Taste score', {'A':'Sour','W':'Sweet','P':'Spicy','S':'Salty'}, '03_taste.png', f'Taste membership functions (reconstructed: {args.model})'),
    ]
    ref = [14000, 79, 61]
    for idx, maximum, point, xlabel, names, filename, title in settings:
        xs = np.linspace(0, maximum, 1001)
        samples = []
        for x in xs:
            values = ref.copy(); values[idx] = float(x)
            samples.append(fuzzify(*values, args.model)[idx])
        fig, ax = plt.subplots(figsize=(8, 4.5))
        for key, name in names.items():
            ax.plot(xs, [s[key] for s in samples], label=name, linewidth=2)
        ax.axvline(point, linestyle='--', label=f'Reference input: {point:g}')
        ax.set(xlabel=xlabel, ylabel='Membership degree', ylim=(-.03,1.06), xlim=(0, maximum), title=title)
        ax.grid(alpha=.2); ax.legend(loc='best')
        save(fig, filename)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    z = np.linspace(0,100,1001)
    ax.plot(z, np.clip((60-z)/20,0,1), label='Not Recommended')
    ax.plot(z, np.clip((z-40)/20,0,1), label='Recommended')
    ax.axvline(53.6, linestyle='--', label='Reference aggregate: 53.60')
    ax.set(xlabel='Output score Z', ylabel='Membership degree', title='Output membership functions (reconstructed from Table 4)', xlim=(0,100), ylim=(-.03,1.06))
    ax.grid(alpha=.2); ax.legend(); save(fig, '04_output.png')

    prices = np.linspace(0,50000,101)
    ratings = np.linspace(0,100,101)
    X,Y = np.meshgrid(prices,ratings)
    Z = np.full(X.shape, np.nan)
    for i,j in np.ndindex(X.shape):
        p,r,t = fuzzify(float(X[i,j]),float(Y[i,j]),61,args.model)
        if min(max(p.values()),max(r.values()),max(t.values())) > 0:
            Z[i,j], _ = infer(p,r,t)
    fig, ax = plt.subplots(figsize=(9,6), subplot_kw={'projection':'3d'})
    surf = ax.plot_surface(X,Y,Z,cmap='viridis',vmin=40,vmax=60,linewidth=0)
    ax.scatter([14000],[79],[53.6], marker='o', s=45, label='Reference input')
    ax.set(xlabel='Price (IDR)',ylabel='Rating',zlabel='Preference score',title=f'Decision surface: taste = 61 ({args.model})',zlim=(40,60))
    ax.legend(); fig.colorbar(surf,ax=ax,shrink=.65,pad=.12,label='Preference score')
    save(fig,'05_decision_surface.png')
    print(f'Finite surface points: {np.isfinite(Z).sum()}/{Z.size}')

    score,_ = infer(*fuzzify(*ref,args.model))
    assert abs(score-53.6)<1e-9
    ranked = rank([r for r in load_menu() if r['taste']=='Spicy'],Decimal(str(round(score,2))))[:5]
    fig,ax = plt.subplots(figsize=(8,4.5))
    labels=[r['food'] for r,g in ranked]; gaps=[float(g) for r,g in ranked]
    bars=ax.barh(labels,gaps); ax.invert_yaxis()
    ax.bar_label(bars,fmt='%.2f',padding=3)
    ax.set(xlabel='Absolute preference-score gap (smaller is better)',title='Top five: strict Spicy filter (published food scores)',xlim=(0,max(gaps)*1.2))
    save(fig,'06_recommendations.png')

    # Integer-grid coverage audit, not a proof of continuous coverage.
    uncovered = [x for x in range(101) if max(fuzzify(14000,79,x,args.model)[2].values()) == 0]
    print('Taste values with no active membership (integer grid):', uncovered)
    print(f'PASS: reference Z={score:.2f}; six plots generated.')
    print('LIMIT: reconstructed curves are not independently validated; food scores are published values.')
    if args.show:
        plt.show()

if __name__ == '__main__':
    main()
