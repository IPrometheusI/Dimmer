#!/usr/bin/env python3
"""Convierte los CSV de v2/validacion/resultados en los .dat que dibuja Dimmer_v2.tex."""
import csv
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(AQUI, '..', '..', 'validacion', 'resultados')


def lee(nombre):
    with open(os.path.join(RES, nombre + '.csv'), encoding='utf-8') as fh:
        return list(csv.DictReader(fh))


def escribe(nombre, cabecera, filas):
    with open(os.path.join(AQUI, nombre + '.dat'), 'w', encoding='utf-8') as fh:
        fh.write(' '.join(cabecera) + '\n')
        fh.writelines(' '.join(str(x) for x in f) + '\n' for f in filas)


v1 = {float(f['giro_%']): f['V'] for f in lee('version1')}
escribe('regulacion', ['giro', 'v1', 'tip', 'peor', 'facil'],
        [(f['giro_%'], v1[float(f['giro_%'])], f['V_tip'], f['V_peor'], f['V_facil']) for f in lee('regulacion')])
escribe('ondas', ['t', 'red', 'v20', 'v50', 'v90', 'vc2'],
        [(f['t_ms'], f['red_V'], f['V_20'], f['V_50'], f['V_90'], f['VC2_50']) for f in lee('ondas')[::2]])
for caso in ('v1', 'v2_tip'):
    for sentido in ('sube', 'baja'):
        filas = [f for f in lee('histeresis') if f['caso'] == caso and f['sentido'] == sentido]
        filas = filas[3:] if sentido == 'sube' else filas   # los primeros puntos son el arranque
        escribe(f'histeresis_{caso[:2]}_{sentido}', ['giro', 'v'], [(f['giro_%'], f['V']) for f in filas if float(f['giro_%']) > -1])
escribe('tolerancias', ['x', 'y'], [(k + (int(f['placa']) % 21 - 10) * .017, float(f[c]) / float(f['red_V']) * 100)
                                    for f in lee('tolerancias') for k, c in enumerate(('V_0', 'V_8', 'V_50', 'V_100'))])
for ta in ('25', '40'):
    escribe(f'termico_{ta}', ['p', 'tj'], [(f['carga_W'], f['T_union_C']) for f in lee('termico') if f['ambiente_C'] == ta and f['red_V'] == '120'])
