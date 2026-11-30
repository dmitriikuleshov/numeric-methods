"""Векторные графики отчёта по сохранённым результатам kp.ipynb."""
from pathlib import Path
import csv

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np


ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'figures' / 'report'
OUT.mkdir(parents=True, exist_ok=True)
font = Path('/mnt/c/Windows/Fonts/times.ttf')
if font.is_file():
    font_manager.fontManager.addfont(font)
plt.rcParams.update({
    'font.family': 'Times New Roman' if font.is_file() else 'DejaVu Serif',
    'font.size': 12, 'mathtext.fontset': 'stix',
    'axes.grid': True, 'grid.alpha': 0.25,
    'svg.fonttype': 'path', 'savefig.bbox': 'tight',
})
METHODS = [('cutoff', 'Алгоритм A', '#1f77b4'),
           ('uniform', 'Алгоритм B', '#d97706'),
           ('adaptive', 'Алгоритм C', '#2b8a3e')]


def rows(name):
    with (ROOT / 'results' / f'{name}.csv').open(encoding='utf-8-sig') as file:
        return list(csv.DictReader(file))


def save(fig, name):
    fig.tight_layout(pad=0.6)
    fig.savefig(OUT / f'{name}.svg')
    plt.close(fig)


comparison = rows('comparison')
fig, ax = plt.subplots(figsize=(6.5, 3.8))
x = np.arange(7)
for j, (key, label, color) in enumerate(METHODS):
    values = [int(r['evaluations']) for r in comparison if r['method'] == key]
    ax.bar(x + (j - 1)*0.24, values, width=0.24, color=color, label=label)
ax.set(yscale='log', ylabel='Число вычислений функции', xlabel='Тестовый интеграл')
ax.set_xticks(x, [f'I{k}' for k in range(1, 8)])
ax.legend(ncols=3, loc='upper center', bbox_to_anchor=(0.5, 1.18), frameon=False)
save(fig, 'cost')

order_rows = rows('quadrature_order')
fig, ax = plt.subplots(figsize=(6.5, 4.0))
for method, label, color in [('midpoint', 'Средние прямоугольники', '#1f77b4'),
                              ('simpson', 'Симпсон', '#2b8a3e')]:
    part = [r for r in order_rows if r['method'] == method]
    ax.loglog([float(r['h']) for r in part], [float(r['error']) for r in part],
              'o-', color=color, label=label)
ax.set(xlabel='Шаг сетки h', ylabel='Абсолютная ошибка')
ax.legend()
save(fig, 'order')

tolerance_rows = rows('tolerance_study')
for identifier in ('I2', 'I4'):
    fig, axes = plt.subplots(2, 1, figsize=(6.5, 6.1), sharex=True)
    for key, label, color in METHODS:
        part = [r for r in tolerance_rows if r['problem'] == identifier and r['method'] == key]
        eps = [float(r['tolerance']) for r in part]
        error = [float(r['absolute_error']) or np.nan for r in part]
        axes[0].loglog(eps, error, 'o-', color=color, label=label)
        axes[1].loglog(eps, [int(r['evaluations']) for r in part], 'o-', color=color, label=label)
    axes[0].loglog(eps, eps, 'k--', label='Ошибка = допуск')
    axes[0].set_ylabel('Фактическая ошибка')
    axes[1].set(ylabel='Число вычислений', xlabel='Запрошенный абсолютный допуск')
    axes[0].invert_xaxis()
    axes[0].legend(loc='best', fontsize=11)
    axes[1].legend(loc='best', ncols=3, fontsize=11)
    if identifier == 'I4':
        axes[0].text(0.04, 0.08, 'B и C: ошибка равна 0 в машинной арифметике',
                     transform=axes[0].transAxes, fontsize=11)
    save(fig, f'tolerance_{identifier.lower()}')

truncation_rows = rows('truncation_study')
fig, axes = plt.subplots(2, 1, figsize=(6.5, 6.0))
for ax, identifier, parameter in zip(axes, ('I2', 'I4'), ('R', 'δ')):
    part = [r for r in truncation_rows if r['problem'] == identifier]
    for key, label, style, color in [
        ('tail_error', 'Ошибка усечения', 'o-', '#1f77b4'),
        ('quadrature_error', 'Ошибка квадратуры', 's--', '#d97706'),
        ('total_error', 'Полная ошибка', 'x:', '#2b8a3e'),
    ]:
        ax.loglog([float(r['parameter']) for r in part],
                  [float(r[key]) or np.nan for r in part], style, label=label, color=color)
    ax.set(xlabel=f'{identifier}: параметр {parameter}', ylabel='Абсолютная ошибка')
    ax.legend(fontsize=11, ncols=1, loc='best')
save(fig, 'truncation')

dirichlet_rows = rows('dirichlet')
fig, ax = plt.subplots(figsize=(6.5, 3.8))
radii = [float(r['radius']) for r in dirichlet_rows]
ax.loglog(radii, [float(r['absolute_error']) for r in dirichlet_rows], 'o-', label='Фактическая ошибка')
ax.loglog(radii, [float(r['tail_bound']) for r in dirichlet_rows], '--', label='Граница хвоста 2/R')
ax.set(xlabel='Граница усечения R = Nπ', ylabel='Абсолютная ошибка')
ax.legend()
save(fig, 'dirichlet')
print(f'Создано {len(list(OUT.glob("*.svg")))} графиков в {OUT}')
