#!/usr/bin/env python3
"""Dibuja las gráficas del README a partir de resultados/. Requiere numpy y matplotlib.

    python3 validar.py && python3 graficas.py
"""
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, '..', '..', 'docs', 'images')
RESUMEN = json.load(open(os.path.join(AQUI, 'resultados', 'resumen.json'), encoding='utf-8'))

V2, V1, OTRA = '#257de0', '#f47230', '#00b894'   # la v1 siempre va en naranja
TINTA, GRIS, REJILLA = '#191919', '#666666', '#e4e4e4'

plt.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'DejaVu Sans'], 'font.size': 12,
    'text.color': TINTA, 'axes.labelcolor': GRIS, 'xtick.color': GRIS, 'ytick.color': GRIS,
    'axes.edgecolor': REJILLA, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.spines.left': False,
    'axes.grid': True, 'grid.color': REJILLA, 'grid.linewidth': .8, 'axes.axisbelow': True,
    'xtick.major.size': 0, 'ytick.major.size': 0, 'lines.linewidth': 2, 'lines.solid_capstyle': 'round',
    'legend.frameon': False, 'legend.fontsize': 11.5,
})


def datos(ensayo):
    return np.genfromtxt(os.path.join(AQUI, 'resultados', ensayo + '.csv'), delimiter=',', skip_header=1)


def num(x, decimales=None):
    """Número con coma decimal y signo menos tipográfico."""
    t = f'{x:g}' if decimales is None else f'{x:.{decimales}f}'
    return t.replace('-', '−').replace('.', ',')


def lienzo(titulo, x, y, filas=1):
    fig, ejes = plt.subplots(filas, 1, figsize=(6, 4), sharex=True, layout='constrained')
    fig.suptitle(titulo, x=.02, ha='left', fontsize=14, fontweight='bold')
    for e in np.atleast_1d(ejes):
        e.yaxis.set_major_formatter(FuncFormatter(lambda v, _: num(v)))
        e.xaxis.set_major_formatter(FuncFormatter(lambda v, _: num(v)))
    np.atleast_1d(ejes)[-1].set_xlabel(x)
    if y:
        ejes.set_ylabel(y)
    return fig, ejes


def marcas(eje, valores, textos):
    eje.set_major_locator(FixedLocator(valores))
    eje.set_minor_locator(NullLocator())
    eje.set_major_formatter(FuncFormatter(lambda v, i: textos[i]))


def referencia(e, texto, y=None, x=None, **donde):
    (e.axhline(y, color=GRIS, lw=1.5, ls=(0, (4, 2.7)), zorder=1) if x is None else
     e.axvline(x, color=GRIS, lw=1.5, ls=(0, (4, 2.7)), zorder=3))
    e.annotate(texto, color=GRIS, fontsize=11, **donde)


def punto(e, x, y, texto, color, dx, dy, **k):
    e.plot(x, y, 'o', ms=9, color=color, mec='white', mew=1.5, zorder=5, clip_on=False)
    e.annotate(texto, (x, y), xytext=(dx, dy), textcoords='offset points', fontsize=12, fontweight='bold', zorder=6, **k)


def guarda(fig, nombre):
    fig.savefig(os.path.join(SALIDA, f'v2_{nombre}.png'), dpi=200, facecolor='white', metadata={'Software': None})
    plt.close(fig)


PORCIENTO = [0, 25, 50, 75, 100], ['0 %', '25 %', '50 %', '75 %', '100 %']


def regulacion():
    a, v1 = datos('regulacion'), datos('version1')
    fig, e = lienzo('Tensión en la carga según el giro, 300 W', 'Giro de la perilla', 'Tensión eficaz (V)')
    e.fill_between(a[:, 0], a[:, 4], a[:, 5], color=V2, alpha=.15, lw=0, label='Versión 2, piezas extremas')
    e.plot(a[:, 0], a[:, 1], color=V2, label='Versión 2, piezas típicas')
    e.plot(v1[:, 0], v1[:, 1], color=V1, label='Versión 1')
    e.set(xlim=(0, 100), ylim=(0, 125)); marcas(e.xaxis, *PORCIENTO); e.legend(loc='lower right')
    guarda(fig, 'regulacion')


def ondas():
    o = datos('ondas'); t = o[:, 0]
    fig, e = lienzo('Tensión en la carga en tres posiciones de la perilla', 'Tiempo (ms)', 'Tensión (V)')
    e.plot(t, o[:, 1], color='#bbbbbb', lw=1.5, ls=(0, (4, 2.7)), label='Red de 120 V')
    for k, c, n in ((4, V2, '90 %'), (3, OTRA, '50 %'), (2, V1, '20 %')): e.plot(t, o[:, k], color=c, label=f'Giro del {n}')
    e.set(xlim=(0, 1000 / 60), ylim=(-190, 260), yticks=(-170, -85, 0, 85, 170)); e.legend(loc='upper right', ncol=2)
    guarda(fig, 'ondas')


def histeresis():
    f = [l.strip().split(',') for l in open(os.path.join(AQUI, 'resultados', 'histeresis.csv'), encoding='utf-8')][1:]
    fig, e = lienzo('Encendido y apagado al mover la perilla despacio', 'Giro de la perilla', 'Tensión eficaz (V)')
    for caso, c, n in (('v1', V1, 'Versión 1'), ('v2_tip', V2, 'Versión 2')):
        for sentido, ls in (('sube', '-'), ('baja', (0, (2, 1.6)))):
            q = np.array([[float(a[1]), float(a[2])] for a in f if a[0] == caso and a[3] == sentido]); q = q[3:] if sentido == 'sube' else q; q = q[np.argsort(q[:, 0])]   # los primeros puntos son el arranque
            e.plot(*q.T, color=c, ls=ls, label=f'{n}, {"subiendo" if sentido == "sube" else "bajando"}')
    e.set(xlim=(0, 45), ylim=(0, 90)); marcas(e.xaxis, [0, 10, 20, 30, 40], ['0 %', '10 %', '20 %', '30 %', '40 %']); e.legend(loc='upper left')
    guarda(fig, 'histeresis')


def tolerancias():
    a = datos('tolerancias'); rng = np.random.default_rng(1)
    fig, e = lienzo(f'{len(a)} placas con piezas al azar', 'Giro de la perilla', 'Tensión en la carga / tensión de la red')
    for x, k in enumerate((5, 6, 7, 8)):
        y = a[:, k] / a[:, 1]; e.plot(x + rng.uniform(-.17, .17, len(y)), y, 'o', ms=5, color=V2, alpha=.45, mec='none', clip_on=False)
        e.annotate(f'{num(np.median(y) * 100, 0)} %', (x + .24, np.median(y)), va='center', fontsize=12, fontweight='bold')
    e.grid(axis='x', visible=False); e.set(xlim=(-.4, 3.6), ylim=(0, 1.05)); marcas(e.xaxis, range(4), ['0 %', '8 %', '50 %', '100 %']); marcas(e.yaxis, [0, .25, .5, .75, 1], PORCIENTO[1])
    guarda(fig, 'tolerancias')


def inductiva():
    a = datos('inductiva'); a = a[np.argsort(a[:, 1], kind='stable')]
    fig, e = lienzo('Regulación con cargas inductivas de 300 VA', 'Giro de la perilla', 'Tensión eficaz (V)')
    for fp, c, n in ((1, V2, 'Resistiva'), (.7, OTRA, 'Factor de potencia 0,7'), (.4, V1, 'Factor de potencia 0,4')):
        q = a[np.isclose(a[:, 0], fp)]; e.plot(q[:, 1], q[:, 2], 'o-', ms=6, color=c, label=n)
    e.set(xlim=(0, 100), ylim=(0, 125)); marcas(e.xaxis, *PORCIENTO); e.legend(loc='lower right')
    guarda(fig, 'inductiva')


def termico():
    a = datos('termico'); a = a[a[:, 1] == 120]
    fig, e = lienzo('Temperatura del TRIAC dentro de la carcasa', 'Carga (W)', 'Temperatura de unión (°C)')
    for ta, c in ((40, V1), (25, V2)):
        q = a[a[:, 2] == ta]; e.plot(q[:, 0], q[:, 7], 'o-', ms=6, color=c, label=f'Ambiente a {ta} °C')
        punto(e, q[-1, 0], q[-1, 7], f'{num(q[-1, 7], 0)} °C', c, -8, 8, ha='right')
    referencia(e, 'Máximo del BTA08: 125 °C', y=125, xy=(62, 127)); e.set(xlim=(50, 310), ylim=(20, 140)); e.legend(loc='lower right')
    guarda(fig, 'termico')


if __name__ == '__main__':
    os.makedirs(SALIDA, exist_ok=True)
    for grafica in (regulacion, ondas, histeresis, tolerancias, inductiva, termico):
        grafica()
