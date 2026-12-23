#!/usr/bin/env python3
"""Valida la v2 del dimmer en ngspice y compara el circuito simulado con el esquemático de KiCad.

Uso:  python3 validar.py               todos los ensayos (termina con error si algo no cumple)
      python3 validar.py regulacion    solo los ensayos indicados
"""
import csv, json, math, os, random, re, subprocess, sys, tempfile, time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(AQUI, 'resultados')
SCH = os.path.join(AQUI, '..', 'PCB', 'dimmer.kicad_sch')
CLI = os.environ.get('KICAD_CLI', '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli')
HILOS = int(os.environ.get('HILOS', max(2, min(8, (os.cpu_count() or 4) - 2))))
T, V, P = 1 / 60, 120.0, 300.0                      # red de 120 V y 60 Hz; carga nominal
# Límites de las hojas de datos
IGT, IL, IH, VDRM, TJMAX, ITSM, I2T = 10e-3, 30e-3, 15e-3, 600, 125, 84, 36   # BTA08-600SW (ST DocID7472)
DIDT = {0.1: 5.4, 10: 2.98}                         # A/ms de conmutación según dV/dt en V/us
P_RV1, RV1_NOM, P_R5, P_R1, I2T_FUS = .6 * 35 / 45, 100e3, 1.0, .25, 38.15     # RV30YN a 50 °C, MF1W, MFR-25 y fusible 218 de 3,15 A
RTH_CAJA = 1 / ((1 / (1 / 8 + 1 / 6 + .0024 / .2)) * .0277)   # carcasa de 277 cm2 sin contar las ranuras: 8 y 6 W/m2K por fuera y por dentro, pared de 2,4 mm
RTH_JC, RTH_CS, RTH_SA = 2.5, 1.0, 22.0             # °C/W; RTH_SA es una estimación por área (XSD2156-067)
PEOR = dict(vbop=36, vbon=36, ibo='100u', dv_db3=7.9, igt='10m', il='30m', ih='15m')
FACIL = dict(vbop=28, vbon=28, igt='0.5m', il='5m', ih='3m')
R, FALLOS, N = {}, [], [0]
rms = lambda x: float(np.sqrt(np.mean(np.square(x[:-1])))); med = lambda x: float(np.mean(x[:-1]))


def cumple(cond, texto):
    N[0] += 1
    if not cond: FALLOS.append(texto); print('   NO CUMPLE:', texto)
    return bool(cond)

def guarda(nombre, cab, filas):
    with open(f'{RES}/{nombre}.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(cab)
        w.writerows([[f'{v:.6g}' if isinstance(v, float) else v for v in x] for x in filas])

def par(f, casos):
    with ThreadPoolExecutor(HILOS) as ex: return list(ex.map(f, casos))

METODOS = ('reltol=1e-3 method=gear', 'reltol=1e-3 method=trap', 'reltol=3e-3 method=gear itl4=50', 'reltol=5e-3 method=trap itl4=50 cshunt=1e-12')
def corre(texto, t=60):
    """Ejecuta ngspice; si el paso de tiempo se agota, reintenta con otro método y otro paso."""
    for k, m in enumerate(METODOS * 2):
        if k: texto = re.sub(r'(?m)^(tran \S+ \S+ \S+) (\S+) uic', lambda q: f'{q[1]} {float(q[2]) * .83:g} uic' if re.fullmatch(r'[\d.e-]+', q[2]) else q[0], texto)
        with tempfile.TemporaryDirectory() as d:
            open(f'{d}/c.cir', 'w').write(texto.replace('.options', f'.options {m}'))
            p = subprocess.run(['ngspice', '-b', 'c.cir'], cwd=d, capture_output=True, text=True, timeout=t); s = p.stdout + p.stderr
            if os.path.exists(f'{d}/s.txt') and 'aborted' not in s: return np.atleast_2d(np.loadtxt(f'{d}/s.txt'))
    raise RuntimeError('\n'.join(l for l in s.splitlines() if 'too small' in l or 'rror' in l and 'interpol' not in l)[:600])

def ng(cuerpo, control, params=None, val=None, inc=None):
    """Simula la placa. params = parámetros de modelos.lib; val = {referencia: valor nuevo}. Devuelve s.txt."""
    lib = open(f'{AQUI}/modelos.lib').read(); s = inc or open(f'{AQUI}/dimmer.inc').read()
    for k, v in (params or {}).items(): lib, n = re.subn(rf'(?m)^(\.param .*\b{k}=)\S+', rf'\g<1>{v}', lib); assert n == 1, k
    for k, v in (val or {}).items(): s, n = re.subn(rf'(?m)^({k} \S+ \S+) \S+$', rf'\g<1> {v}', s); assert n == 1, k
    s = re.sub(r'(?m)^(RV2|D1|U1) ', r'X\1 ', re.sub(r'(?m)^F1 ', 'RF1 ', s))   # letra de SPICE para cada referencia
    return corre(f'* dimmer v2\n{lib}{s}{cuerpo}\n.options abstol=1e-9 vntol=1e-5\n.control\nset wr_singlescale\n{control}\nquit\n.endc\n.end\n')

VECES = 'let vl=v(carga)-v(n)\nlet vt=v(carga)-v(l_f)\nlet c2=v(vc2)-v(l_f)\nlet ig=(v(trig)-v(gate))/100\nlet ip=(v(carga)-v(pot))/10000\nlet vs=v(carga)-v(snub)\nlet ve=v(l_f)-v(n)\nwrdata s.txt vl vt c2 i(vload) ig ip vs ve'
def carga(p=P, fp=1.0):
    """Carga de p vatios a 120 V (o p voltamperios si fp < 1, como R y L en serie)."""
    z = V ** 2 / p; return f'Vload carga x 0\nRL x y {z * fp:.6g}\nLL y n {max(z * math.sqrt(1 - fp * fp) / (2 * math.pi * 60), 1e-6):.6g}\n'
def red(v=V): return f'Vr l_in 0 sin(0 {v * 2 ** .5:.6g} 60)\nVn n 0 0\n'
def regimen(rv1, p=P, v=V, params=None, val=None, fp=1.0, ciclos=3, asienta=6, h=10e-6, inc=None, veces=VECES):
    """Régimen permanente con ciclos completos de red. rv1 en ohm."""
    d = ng(red(v) + carga(p, fp), f'tran {h:g} {(asienta + ciclos) * T:.9g} {asienta * T:.9g} {h:g} uic\nlinearize\n{veces}', params, {'RV1': f'{max(rv1, 3):.6g}', **(val or {})}, inc)
    x = dict(zip(('t', 'vl', 'vt', 'c2', 'i', 'ig', 'ip', 'vs', 've'), d.T)); x['t'] = x['t'] - x['t'][0]; x['V'] = rms(x['vl']); x['P'] = med(x['vl'] * x['i']); x['dc'] = med(x['vl'])
    return x
def angulo(x):
    """Ángulo de disparo en grados del primer semiciclo completo (tensión en el TRIAC que se desploma)."""
    k = (x['t'] < T / 2) & (np.abs(x['vt']) > 5) & (x['t'] > 1e-4); i = np.where(k)[0]; return float(x['t'][i[-1]] / T * 360) if len(i) else 0.0
def p_triac(i): return .85 * med(np.abs(i)) + .05 * rms(i) ** 2        # máximos de la tabla 4 de ST, a 125 °C


# ---------------------------------------------------------------- ensayos
def modelos():
    """DB3, BTA08-600SW y 14D241K frente a sus hojas de datos."""
    lib = open(f'{AQUI}/modelos.lib').read(); r = {}
    def pieza(cuerpo, control, params=None):
        l = lib
        for k, v in (params or {}).items(): l = re.sub(rf'(?m)^(\.param .*\b{k}=)\S+', rf'\g<1>{v}', l)
        return corre(f'* pieza\n{l}{cuerpo}\n.options abstol=1e-9\n.control\nset wr_singlescale\n{control}\nquit\n.endc\n.end\n')
    for et, vb, dv in (('min', 28, 7.9), ('tip', 32, 9), ('max', 36, 7.9)):
        # Circuito de medida de ST: C = 0,1 uF y R = 20 ohm. También la caída a 10 mA.
        pr = dict(vbop=vb, vbon=vb, dv_db3=dv)
        d = pieza('V1 a 0 pwl(0 0 1m 60)\nR1 a b 10k\nC1 b 0 0.1u ic=0\nXd b o DB3\nR2 o 0 20\n', 'tran 0.1u 4m 0 0.1u uic\nwrdata s.txt v(b) v(o)', pr)
        vbo = float(d[:, 1].max()); vo = float(d[:, 2].max())
        i10 = pieza('I1 0 b pwl(0 0 1m 10m 3m 10m)\nC1 b 0 1n ic=0\nXd b 0 DB3\n', 'tran 1u 3m 0 1u uic\nwrdata s.txt v(b)', pr)[-1, 1]
        r[f'db3_{et}'] = dict(Vbo=vbo, caida_10mA=vbo - i10, Vo_20ohm=vo)
        cumple(abs(vbo - vb) < .5, f'DB3 {et}: rompe a {vbo:.1f} V'); cumple(vbo - i10 >= 5, f'DB3 {et}: caída de {vbo - i10:.1f} V a 10 mA'); cumple(vo >= 5, f'DB3 {et}: {vo:.1f} V sobre 20 ohm')
    vt = float(pieza('I1 0 a pwl(0 0 1m 11 2m 11)\nIg 0 g 40m\nXt a 0 g BTA08\n', 'tran 1u 2m 0 1u uic\nwrdata s.txt v(a)')[-1, 1]); r['vt_11A'] = vt; cumple(1.2 < vt <= 1.55, f'TRIAC: VT = {vt:.2f} V a 11 A')
    for s in (1, -1):      # cuadrantes I y III: 12 V y 30 ohm como en la hoja de datos
        for k, debe in ((.7, False), (1.3, True)):
            d = pieza(f'V1 v 0 {12 * s}\nRl v a 30\nIg 0 g {IGT * k * s}\nXt a 0 g BTA08\n', 'tran 1u 1m 0 1u uic\nwrdata s.txt v(a)', dict(igt='10m'))[-1, 1]
            cumple((abs(d) < 2) == debe, f'TRIAC: con {k:.1f} IGT y {12 * s} V queda en {d:.1f} V')
    for i, lo, hi in ((1e-3, 216, 264), (50, 0, 400)):
        v = float(pieza(f'I1 0 a pwl(0 0 10u {i})\nXm a 0 MOV\n', f'tran {"1m" if i < 1 else "1u"} {"1" if i < 1 else "1m"} 0 uic\nwrdata s.txt v(a)')[-1, 1]); r[f'mov_{i:g}A'] = v; cumple(lo <= v <= hi, f'MOV: {v:.0f} V a {i:g} A')
    R['modelos'] = r

GIRO = [0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100]
def regulacion():
    """Tensión, potencia y ángulo según el giro de la perilla (0 = mínimo), con 300 W."""
    casos = [(g, n) for n in ('tip', 'peor', 'facil') for g in GIRO]; pr = dict(tip={}, peor=PEOR, facil=FACIL)
    X = dict(zip(casos, par(lambda c: regimen(RV1_NOM * (1 - c[0] / 100), params=pr[c[1]], h=20e-6), casos))); f = []
    IG = dict(zip([(g, n) for n in ('tip', 'peor') for g in (10, 50, 90)], par(lambda c: float(np.abs(regimen(RV1_NOM * (1 - c[0] / 100), params=pr[c[1]], h=1e-6, ciclos=1, asienta=4)['ig']).max()) * 1e3, [(g, n) for n in ('tip', 'peor') for g in (10, 50, 90)])))
    for g in GIRO:
        x = X[g, 'tip']; ir = rms(x['ip']); rv = RV1_NOM * (1 - g / 100)
        f.append([g, x['V'], x['P'], angulo(x), X[g, 'peor']['V'], X[g, 'facil']['V'], ir * 1e3, ir ** 2 * rv * 1e3])
        i_max = math.sqrt(P_RV1 / RV1_NOM) * 1e3   # la pista del potenciómetro limita la corriente aunque se use un tramo corto
        cumple(ir * 1e3 < i_max, f'giro {g} %: {ir * 1e3:.2f} mA en la pista de RV1 (límite {i_max:.2f})'); cumple(ir ** 2 * rv < P_RV1 / 2, f'giro {g} %: RV1 disipa {ir ** 2 * rv * 1e3:.0f} mW')
        cumple(ir ** 2 * 1e4 < P_R1 / 2, f'giro {g} %: R1 disipa {ir ** 2 * 1e7:.0f} mW'); cumple(abs(x['dc']) < 1, f'giro {g} %: {x["dc"]:.2f} V de continua en la carga')
    v = [a[1] for a in f]; cumple(all(b > a for a, b in zip(v, v[1:])), 'la tensión no crece siempre con el giro'); cumple(v[-1] > 112, f'máximo de {v[-1]:.1f} V'); cumple(v[0] < 40, f'mínimo de {v[0]:.1f} V')
    for n in ('peor', 'facil'): u = [X[g, n]['V'] for g in GIRO]; cumple(all(b > a - .3 for a, b in zip(u, u[1:])), f'{n}: la tensión no crece siempre con el giro'); cumple(u[-1] > 111, f'{n}: máximo de {u[-1]:.1f} V')
    muerto = next(g for g in GIRO if X[g, 'peor']['V'] > 5); cumple(muerto <= 20, f'en el peor caso la lámpara enciende al {muerto} % del giro')
    R['regulacion'] = dict(Vmin=v[0], Vmax=v[-1], Pmax=f[-1][2], P_medio=f[10][2], angulo_min=f[-1][3], angulo_max=f[0][3], enciende_peor=muerto, P_RV1_mW=max(a[7] for a in f), I_RV1_mA=max(a[6] for a in f), ig_tip_mA=min(v for (g, n), v in IG.items() if n == 'tip'),
                           ig_peor_mA=min(v for (g, n), v in IG.items() if n == 'peor'))
    cumple(R['regulacion']['ig_peor_mA'] > 2 * IGT * 1e3, f"pulso de compuerta de {R['regulacion']['ig_peor_mA']:.0f} mA en el peor caso")
    guarda('regulacion', ['giro_%', 'V_tip', 'P_tip_W', 'angulo_grados', 'V_peor', 'V_facil', 'I_RV1_mA', 'P_RV1_mW'], f)
    o = [regimen(RV1_NOM * (1 - g / 100), h=5e-6) for g in (20, 50, 90)]
    guarda('ondas', ['t_ms', 'red_V'] + [f'V_{g}' for g in (20, 50, 90)] + ['VC2_50', 'Ig_50_mA'], [[o[0]['t'][i] * 1e3, o[0]['ve'][i]] + [x['vl'][i] for x in o] + [o[1]['c2'][i], o[1]['ig'][i] * 1e3] for i in range(0, int(2 * T / 5e-6) + 1, 10)])

def azar(s):
    g = random.Random(s); u = g.uniform; vb = u(28, 36); a = u(-1.5, 1.5); c = lambda n: f'{n * u(.9, 1.1):.5g}n'
    return dict(vbop=vb + a, vbon=vb - a, ibo=f'{u(10, 100):.4g}u', dv_db3=u(7.9, 11), igt=f'{u(.5, 10):.4g}m', il=f'{u(5, 30):.4g}m', ih=f'{u(3, 15):.4g}m'), \
        dict(R1=1e4 * u(.99, 1.01), R2=39e3 * u(.99, 1.01), R3=100 * u(.99, 1.01), R4=1e3 * u(.99, 1.01), R5=100 * u(.99, 1.01), C1=c(47), C2=c(47), C3=c(100)), u(.9, 1.1), u(108, 132)
def tolerancias():
    """100 placas al azar: tolerancias, DIAC de 28 a 36 V con 3 V de asimetría, TRIAC y red de 108 a 132 V."""
    placas = [azar(s) for s in range(100)]; giros = (0, 8, 50, 100)
    X = par(lambda c: (lambda x: (x['V'], x['dc']))(regimen(RV1_NOM * placas[c[0]][2] * (1 - c[1] / 100), v=placas[c[0]][3], params=placas[c[0]][0], val=placas[c[0]][1], ciclos=2, asienta=4, h=20e-6)), [(s, g) for s in range(100) for g in giros]); f = []
    for s, (p, _, k, v) in enumerate(placas):
        a = X[4 * s:4 * s + 4]; r = [z[0] / v for z in a]; f.append([s, v, p['vbop'], p['vbon'], k] + [z[0] for z in a] + [max(abs(z[1]) for z in a)])
        cumple(r[0] < .5, f'placa {s}: mínimo de {a[0][0]:.0f} V con {v:.0f} V de red'); cumple(r[1] > .05, f'placa {s}: apagada al 8 % del giro'); cumple(.2 < r[2] < .95, f'placa {s}: {a[2][0]:.0f} V a media vuelta'); cumple(r[3] > .92, f'placa {s}: máximo de {a[3][0]:.0f} V con {v:.0f} V de red'); cumple(f[-1][-1] < 5, f'placa {s}: {f[-1][-1]:.1f} V de continua')
    q = lambda k: [min(a[k] / a[1] for a in f), max(a[k] / a[1] for a in f)]; R['tolerancias'] = dict(minimo_rel=q(5), medio_rel=q(7), maximo_rel=q(8), dc_max=max(a[-1] for a in f), apagan_al_minimo=sum(a[5] < 5 for a in f))
    guarda('tolerancias', ['placa', 'red_V', 'Vbo_pos_V', 'Vbo_neg_V', 'RV1_rel', 'V_0', 'V_8', 'V_50', 'V_100', 'dc_max_V'], f)

V1 = 'RF1 l_in l_f 17m\nR1 carga pot 2.6k\nRV1 pot vc2 15k\nC1 vc2 l_f 1u\nD1 vc2 gate DB3\nU1 carga l_f gate BTA08\n'
def histeresis():
    """La perilla sube y baja despacio: diferencia entre el giro en que la lámpara enciende y en el que se apaga, en v2 y v1.
    En la v2 el umbral queda fuera del recorrido, así que RV1 se lleva hasta 150k (giro negativo) para encontrarlo."""
    def rampa(c):
        nombre, inc, ra, r0, pr, p = c; rn = 15e3 if inc else RV1_NOM; tr = .5   # RV1 baja de rn a r0 en tr y vuelve
        exp = f'R={{{r0}+({ra}-{r0})*abs(time-{tr})/{tr}}}'
        d = ng(red() + carga(p), f'tran 20u {2 * tr} 0 20u uic\nlinearize\nlet vl=v(carga)-v(n)\nwrdata s.txt vl', pr, {'RV1': exp}, inc); n = int(round(T / 20e-6)); k = len(d) // n
        t = d[:k * n, 0].reshape(k, n).mean(1); v = np.sqrt((d[:k * n, 1].reshape(k, n) ** 2).mean(1)); g = 100 * (1 - (r0 + (ra - r0) * np.abs(t - tr) / tr) / rn)
        on = [i for i in range(3, k) if t[i] < tr and v[i] > 8]; of = [i for i in range(k) if t[i] > tr and v[i] > 8]
        return nombre, g, v, t, (float(g[on[0]]), float(v[on[0] + 2]), float(g[of[-1]]), float(v[of[-1] - 1]))
    c = [('v2_tip', None, 150e3, 80e3, {}, P), ('v2_peor', None, 130e3, 60e3, PEOR, P), ('v1', V1, 15e3, 8e3, {}, 720)]; r, f = {}, []
    for nombre, g, v, t, (gon, von, gof, vof) in par(rampa, c):
        r[nombre] = dict(enciende=gon, salto_V=von, apaga=gof, histeresis=gon - gof); f += [[nombre, float(a), float(b), 'sube' if q < .5 else 'baja'] for a, b, q in zip(g, v, t)]
    cumple(r['v2_peor']['histeresis'] < 6, f"histéresis de {r['v2_peor']['histeresis']:.1f} % del giro")
    cumple(r['v2_peor']['histeresis'] < r['v1']['histeresis'], 'la v2 no mejora la histéresis de la v1'); R['histeresis'] = r; guarda('histeresis', ['caso', 'giro_%', 'V', 'sentido'], f)

def inductiva():
    """Cargas de 300 VA con factor de potencia de 1 a 0,4: disparo simétrico y conmutación dentro de la hoja de datos."""
    casos = [(fp, g) for fp in (1, .9, .8, .7, .6, .5, .4) for g in (10, 30, 50, 70, 100)]; f = []
    for (fp, g), x in zip(casos, par(lambda c: regimen(RV1_NOM * (1 - c[1] / 100), fp=c[0], h=4e-6, asienta=10), casos)):
        i, vt, h = x['i'], x['vt'], 4e-6; on = np.abs(vt) < 2.5; ap = [k for k in np.where(on[:-1] & ~on[1:])[0] if 60 < k < len(i) - 80]     # instantes en que el TRIAC se apaga
        di = max([abs(i[k - 50] - i[k - 10]) / (40 * h) / 1e3 for k in ap] or [0]); dv = max([np.abs(np.diff(vt[k:k + 40])).max() / (h * 1e6) for k in ap] or [0]); lim = 10 ** np.interp(math.log10(max(dv, .1)), [-1, 1], [math.log10(DIDT[.1]), math.log10(DIDT[10])])
        f.append([fp, g, x['V'], x['dc'], di, dv, float(np.abs(vt).max())]); et = f'fp {fp}, giro {g} %'
        cumple(abs(x['dc']) < 2, f'{et}: {x["dc"]:.1f} V de continua'); cumple(di < lim, f'{et}: {di:.1f} A/ms con {dv:.2f} V/us (límite {lim:.1f})'); cumple(np.abs(vt).max() < VDRM / 1.5, f'{et}: {np.abs(vt).max():.0f} V en el TRIAC')
    R['inductiva'] = dict(didt_max=max(a[4] for a in f), dvdt_max=max(a[5] for a in f), vt_max=max(a[6] for a in f), dc_max=max(abs(a[3]) for a in f)); guarda('inductiva', ['fp', 'giro_%', 'V', 'dc_V', 'dI/dt_A_ms', 'dV/dt_V_us', 'V_triac_max'], f)

def carga_minima():
    """Cargas de 3 a 300 W con el TRIAC menos sensible: desde qué potencia regula en todo el giro."""
    ps = (3, 5, 7.5, 10, 15, 25, 40, 60, 100, 300); casos = [(p, g) for p in ps for g in (20, 50, 100)]; X = dict(zip(casos, par(lambda c: regimen(RV1_NOM * (1 - c[1] / 100), p=c[0], params=PEOR, h=20e-6), casos))); f = []
    for p in ps: f.append([p] + [X[p, g]['V'] for g in (20, 50, 100)] + [max(abs(X[p, g]['dc']) for g in (20, 50, 100))])
    ref = f[-1]; bien = [a[0] for a in f if all(abs(a[k] - ref[k]) < 8 for k in (1, 2, 3)) and a[4] < 2]; m = min(p for p in ps if all(q in bien for q in ps if q >= p)); cumple(m <= 25, f'carga mínima de {m} W'); R['carga_minima'] = dict(W=m); guarda('carga_minima', ['carga_W', 'V_20', 'V_50', 'V_100', 'dc_V'], f)

def snubber():
    """R5 y C3: calor, corriente de fuga con la lámpara apagada y dV/dt al conectar la red en el pico."""
    x = par(lambda g: regimen(RV1_NOM * (1 - g / 100), h=2e-6, ciclos=2), (0, 20, 40, 50, 60, 80, 100)); p5 = max(rms(a['vs']) ** 2 / 100 for a in x); cumple(p5 < P_R5 / 2, f'R5 disipa {p5:.2f} W')
    d = ng(red() + carga(), f'tran 10u {8 * T:.8g} {6 * T:.8g} 10u uic\nlinearize\nwrdata s.txt i(vload)', val={'RV1': '1g'}); fuga = rms(d[:, 1]) * 1e3; cumple(fuga < 8, f'fuga de {fuga:.1f} mA')
    z = ng(f'Vr l_in 0 pwl(0 0 1u 0 1.1u {V * 2 ** .5 * 1.1:.5g})\nVn n 0 0\n' + carga(), 'tran 5n 20u 0 5n uic\nlinearize\nlet vt=v(carga)-v(l_f)\nwrdata s.txt vt i(vload)', val={'RV1': '100k'}); R['snubber'] = dict(P_R5=p5, fuga_mA=fuga, i_pico_R5=max(float(np.abs(a['vs']).max()) / 100 for a in x), escalon_V=float(np.abs(z[:, 1]).max()))
    cumple(R['snubber']['escalon_V'] < VDRM, f"{R['snubber']['escalon_V']:.0f} V al conectar en el pico")

def encendido():
    """Lámpara incandescente de 300 W en frío: pico de corriente e I2t frente al TRIAC y al fusible."""
    def frio(c):
        g, fase = c; rh = V ** 2 / P; w = 360 * 60       # el filamento arranca en 1/14 de su resistencia; T relativa a la de trabajo
        lamp = f'Vload carga x 0\nBL x n I = V(x,n)/({rh}*max(1/14,pwr(max(V(tf),0.05),1.2)))\nBt 0 tf I = V(x,n)*V(x,n)/({rh}*max(1/14,pwr(max(V(tf),0.05),1.2)))-{P}*pwr(max(V(tf),0),4)\nCt tf 0 48 ic=0.11\n'
        d = ng(f'Vr l_in 0 sin(0 {V * 1.1 * 2 ** .5:.6g} 60 0 0 {fase})\nVn n 0 0\n' + lamp, 'tran 10u 0.6 0 10u uic\nlinearize\nwrdata s.txt i(vload) v(tf)', val={'RV1': f'{max(3, RV1_NOM * (1 - g / 100)):g}'}); i = d[:, 1]; q = np.cumsum(i ** 2) * 1e-5; n = int(T / 2 / 1e-5)
        return g, fase, float(np.abs(i).max()), float((q[n:] - q[:-n]).max()), d
    f = par(frio, [(g, a) for g in (50, 100) for a in (0, 45, 90, 135)]); ip = max(a[2] for a in f); e = max(a[3] for a in f)
    cumple(ip < ITSM / 1.3, f'pico de {ip:.0f} A en frío'); cumple(e < I2T / 1.5, f'I2t de {e:.0f} A2s en el TRIAC'); cumple(e < I2T_FUS / 1.5, f'I2t de {e:.0f} A2s en el fusible'); R['encendido'] = dict(pico_A=ip, I2t=e); guarda('encendido', ['giro_%', 'fase', 'pico_A', 'I2t_A2s'], [list(a[:4]) for a in f])

def sobretension():
    """Impulso combinado 1,2/50 us con 2 ohm, sumado al pico de la red, entre línea y neutro."""
    f = []
    for vs, pol, p in ((500, 1, P), (1000, 1, P), (1000, -1, P), (2000, 1, P), (2000, -1, P), (2000, 1, 25)):
        d = ng(f'Vr a 0 dc {pol * V * 2 ** .5:.6g}\nVs b a exp(0 {pol * vs * 1.037:.6g} 5u 0.4u 5.1u 68u)\nRs b l_in 2\nLs l_in l_z 0.1u\nRz l_z 0 1g\nVn n 0 0\n' + carga(p), 'tran 20n 150u 0 20n uic\nlinearize\nlet ve=v(l_f)-v(n)\nlet vt=v(carga)-v(l_f)\nwrdata s.txt ve vt i(vload)', val={'RV1': '100k'})
        f.append([vs * pol, p, float(np.abs(d[:, 1]).max()), float(np.abs(d[:, 2]).max()), float(np.abs(d[:, 3]).max())]); cumple(f[-1][3] < VDRM, f'impulso de {vs * pol} V: {f[-1][3]:.0f} V en el TRIAC')
    R['sobretension'] = dict(V_triac_1kV=max(a[3] for a in f if abs(a[0]) == 1000), V_triac_2kV=max(a[3] for a in f if abs(a[0]) == 2000)); guarda('sobretension', ['impulso_V', 'carga_W', 'V_entrada', 'V_TRIAC', 'I_carga_A'], f)

def termico():
    """Calor del TRIAC con los máximos de ST y temperatura de unión con el disipador, dentro de la caja."""
    f = []
    for p, v in ((60, V), (100, V), (150, V), (200, V), (300, V), (300, 132)):
        x = regimen(3, p=p, v=v); q = p_triac(x['i']); otros = .3 + rms(x['i']) ** 2 * .055   # R5, RV1, fusible en caliente, borneras y pistas
        for ta in (25, 40):
            caja = ta + (q + otros) * RTH_CAJA
            f.append([p, v, ta, rms(x['i']), q, caja, caja + q * RTH_SA, caja + q * (RTH_SA + RTH_CS + RTH_JC)])
            if p <= 300: cumple(f[-1][-1] < TJMAX, f'{p} W a {ta} °C: unión a {f[-1][-1]:.0f} °C')
    k = [a for a in f if a[0] == 300 and a[1] == V]; R['termico'] = dict(P_triac=k[0][4], I=k[0][3], caja25=k[0][5], dis25=k[0][6], Tj25=k[0][7], caja40=k[1][5], dis40=k[1][6], Tj40=k[1][7], Tj_132V_40=f[-1][7]); guarda('termico', ['carga_W', 'red_V', 'ambiente_C', 'I_A', 'P_TRIAC_W', 'T_caja_C', 'T_disipador_C', 'T_union_C'], f)

def seleccion():
    """Margen de disparo: pulso de compuerta con el DIAC más débil frente a la IGT máxima de los TRIAC SW, CW y BW."""
    ig = min(par(lambda g: float(np.abs(regimen(RV1_NOM * (1 - g / 100), params=PEOR, h=1e-6, ciclos=1, asienta=4)['ig']).max()) * 1e3, (30, 60, 90)))
    r = dict(pulso_mA=ig, SW=ig / 10, CW=ig / 35, BW=ig / 50); cumple(r['SW'] > 2, f"SW: margen de {r['SW']:.1f}"); R['seleccion'] = r

def version1():
    """Circuito del curso (v1) con el mismo programa: 720 W, R1 = 2,6k, P1 = 15k y C1 = 1 uF."""
    ve = VECES.replace('v(trig)-v(gate)', 'v(gate)*0').replace('/10000', '/2600').replace('v(snub)', 'v(pot)'); f = []
    for g, x in zip(GIRO, par(lambda g: regimen(15e3 * (1 - g / 100), p=720, inc=V1, veces=ve), GIRO)): f.append([g, x['V'], rms(x['ip']) ** 2 * 15e3 * (1 - g / 100) * 1e3])
    R['version1'] = dict(Vmin=min(a[1] for a in f if a[1] > 5), Vmax=f[-1][1], enciende=next(a[0] for a in f if a[1] > 5), P_RV1_mW=max(a[2] for a in f)); guarda('version1', ['giro_%', 'V', 'P_pot_mW'], f)

def kicad():
    """Las piezas, valores y conexiones del esquemático de KiCad coinciden con dimmer.inc."""
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([CLI, 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', f'{d}/n.xml', SCH], check=True, capture_output=True); x = ET.parse(f'{d}/n.xml').getroot()
    pin = {(n.get('ref'), n.get('pin')): net.get('name').strip('/') for net in x.iter('net') for n in net.iter('node')}; val = {c.get('ref'): c.findtext('value') for c in x.iter('comp')}
    # orden de patas de SPICE -> patas de KiCad; U1: 1 = A1, 2 = A2, 3 = G. RV1 trabaja entre el cursor (2) unido a 1 y la pata 3
    patas = dict(U1='213', RV1='32'); nums = dict(k=1e3, n=1e-9, m=1e-3); vistos = set(); eq = lambda s: re.fullmatch(r'([\d.]+)([knm]?)', s)
    for l in open(f'{AQUI}/dimmer.inc'):
        if l.startswith('*') or not l.strip(): continue
        ref, *nodos, v = l.split(); vistos.add(ref)
        for p, nodo in zip(patas.get(ref, '12'), nodos): cumple(pin.get((ref, p), '').lower() == nodo, f'{ref}.{p}: {pin.get((ref, p))} en KiCad y {nodo} en SPICE')
        a, b = eq(v), eq(re.sub(r'\s.*', '', val.get(ref, '')))
        if a and ref not in ('F1', 'RV1'): cumple(b and math.isclose(float(a[1]) * nums.get(a[2], 1), float(b[1]) * nums.get(b[2], 1), rel_tol=1e-6), f'{ref}: {val.get(ref)} en KiCad y {v} en SPICE')
        else: cumple({'F1': '3.15A', 'RV1': '100k', 'RV2': '14D241K', 'D1': 'DB3', 'U1': 'BTA08-600SW'}[ref] in val.get(ref, ''), f'{ref}: {val.get(ref)}')
    for k, n in {('RV1', '1'): 'VC1', ('J1', '3'): 'L_IN', ('J1', '2'): 'N', ('J1', '1'): 'PE', ('J2', '1'): 'CARGA', ('J2', '2'): 'N', ('J2', '3'): 'PE', ('J3', '1'): 'VC1', ('J3', '2'): 'POT'}.items(): cumple(pin.get(k) == n, f'{k[0]}.{k[1]}: {pin.get(k)} en vez de {n}')
    sobra = {r for r in val if re.match(r'(R|C|D|U|F|RV)\d', r)} - vistos; cumple(not sobra, f'piezas sin simular: {sobra}')

ENSAYOS = [modelos, regulacion, tolerancias, histeresis, inductiva, carga_minima, snubber, encendido, sobretension, termico, seleccion, version1, kicad]
if __name__ == '__main__':
    os.makedirs(RES, exist_ok=True); pedidos = sys.argv[1:]; todo = not pedidos
    for e in ENSAYOS:
        if todo or e.__name__ in pedidos:
            t0, n0, f0 = time.time(), N[0], len(FALLOS); e(); print(f'{e.__name__:14} {N[0] - n0:4} comprobaciones, {len(FALLOS) - f0} fallos, {time.time() - t0:.0f} s')
    if todo:
        R['comprobaciones'] = dict(total=N[0], fallos=len(FALLOS)); json.dump(R, open(f'{RES}/resumen.json', 'w'), indent=1, ensure_ascii=False)
    else: print(json.dumps(R, indent=1, ensure_ascii=False))
    print(f'{N[0] - len(FALLOS)} de {N[0]} comprobaciones cumplen'); sys.exit(bool(FALLOS))
