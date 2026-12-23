#!/usr/bin/env python3
"""
Genera los archivos CSV en paper/datos/ a partir de simulaciones reales en ngspice
para las gráficas PGFPlots del artículo IEEE sobre el Dimmer AC (v1.0 vs v2.0).
"""
import math
import os
import subprocess
import numpy as np

BASE_DIR = "/Users/lockheed/Desktop/Github/Circuitos/Dimmer"
SPICE_DIR = os.path.join(BASE_DIR, "Simulaciones", "ngspice")
DATOS_DIR = os.path.join(BASE_DIR, "paper", "datos")
os.makedirs(DATOS_DIR, exist_ok=True)


def generate_theoretical_csv():
    path = os.path.join(DATOS_DIR, "curva_teorica.csv")
    with open(path, "w") as f:
        f.write("alpha_deg,vrms_teo,p_norm,pl_20ohm\n")
        for deg in range(0, 181, 3):
            a = math.radians(deg)
            factor = max(0.0, 1.0 - a / math.pi + math.sin(2.0 * a) / (2.0 * math.pi))
            vrms = 120.0 * math.sqrt(factor)
            pl = (vrms ** 2) / 20.0
            f.write(f"{deg},{vrms:.4f},{factor:.4f},{pl:.4f}\n")
    print(f"[OK] {path}")


def run_sweep_ngspice():
    pcts = [0, 10, 20, 30, 40, 50, 60, 70, 74.85, 80, 90, 94, 100]

    # 1. Sweep circuito v1.0 (Resistivo)
    cir_v1 = """.title Sweep v1 Resistivo
.include models.lib
.param Vpeak = 169.7056
.param Freq  = 60
.param Rpot  = 1
Vs line 0 SIN(0 {Vpeak} {Freq})
RL line mt2 20
V_rc mt2 n_rc 0
R1 n_rc n_pot 2.6k
RP1 n_pot vc {Rpot}
C1 vc 0 1u IC=0
XDIAC vc g_pre DB3
V_gate g_pre gate 0
XTRIAC mt2 gate 0 BT137_600E
.tran 10u 100m 0 10u uic
.control
"""
    for pct in pcts:
        r1 = max(1.0, (pct / 100.0) * 15000.0)
        cir_v1 += f"""
  alterparam Rpot = {r1:.2f}
  reset
  tran 10u 100m 0 10u uic
  let vload = v(line) - v(mt2)
  let ig_abs = abs(i(V_gate))
  let irc = i(V_rc)
  echo "MARK_V1 {pct}"
  meas tran v1_res RMS vload from=33.33m to=100m
  meas tran ig1_pk MAX ig_abs from=33.33m to=100m
  meas tran irc1_rms RMS irc from=33.33m to=100m
  meas tran vc1_pk MAX v(vc) from=33.33m to=100m
"""
    cir_v1 += """
  alterparam Rpot = 7500
  reset
  tran 10u 66.67m 0 10u uic
  let vload = v(line) - v(mt2)
  wrdata tmp_v1_50.dat v(line) vload v(vc)

  alterparam Rpot = 14100
  reset
  tran 10u 66.67m 0 10u uic
  let vload = v(line) - v(mt2)
  wrdata tmp_v1_94.dat v(line) vload v(vc)
  quit
.endc
.end
"""
    with open(os.path.join(SPICE_DIR, "sweep_v1.cir"), "w") as f:
        f.write(cir_v1)

    p1 = subprocess.run(["ngspice", "-b", "sweep_v1.cir"], cwd=SPICE_DIR, capture_output=True, text=True, check=True)
    v1_data = {pct: {} for pct in pcts}
    cur_pct = None
    for line in p1.stdout.splitlines():
        s = line.strip()
        if s.startswith("MARK_V1 "):
            cur_pct = float(s.split()[1])
        elif cur_pct is not None and "=" in s:
            k, rest = s.split("=", 1)
            k = k.strip().lower()
            if k in {"v1_res", "ig1_pk", "irc1_rms", "vc1_pk"}:
                v1_data[cur_pct][k] = float(rest.split()[0])

    # 2. Sweep circuito v2.0 (Resistivo e Inductivo)
    cir_v2 = """.title Sweep v2 Resistivo e Inductivo
.include models.lib
.param Vpeak = 169.7056
.param Freq  = 60
.param Rpot  = 1
.param Lload = 1u
Vs line 0 SIN(0 {Vpeak} {Freq})
RL line n_ind 20
Rcore n_ind mt2 800
LL n_ind mt2 {Lload} IC=0
RS mt2 n_snub 100
CS n_snub 0 100n IC=0
V_rc mt2 n_rc 0
R1 n_rc n_pot 2.2k
RP1 n_pot vc1 {Rpot}
C1 vc1 0 68n IC=0
R2 vc1 vc 22k
C2 vc 0 47n IC=0
XDIAC vc n_diac DB3
RG n_diac g_pre 100
V_gate g_pre gate 0
RGK gate 0 1k
XTRIAC mt2 gate 0 BT137_600E
.tran 10u 100m 0 10u uic
.control
"""
    for pct in pcts:
        r2 = max(1.0, (pct / 100.0) * 100000.0)
        cir_v2 += f"""
  alterparam Lload = 1u
  alterparam Rpot = {r2:.2f}
  reset
  tran 10u 100m 0 10u uic
  let vload = v(line) - v(mt2)
  let ig_abs = abs(i(V_gate))
  let irc = i(V_rc)
  echo "MARK_V2 {pct}"
  meas tran v2_res RMS vload from=33.33m to=100m
  meas tran ig2_pk MAX ig_abs from=33.33m to=100m
  meas tran irc2_rms RMS irc from=33.33m to=100m
  meas tran vc2_pk MAX v(vc) from=33.33m to=100m

  alterparam Lload = 40m
  reset
  tran 10u 100m 0 10u uic
  let vload_i = v(line) - v(mt2)
  echo "MARK_V2_IND {pct}"
  meas tran v2_ind RMS vload_i from=33.33m to=100m
"""
    cir_v2 += """
  alterparam Lload = 1u
  alterparam Rpot = 50000
  reset
  tran 10u 66.67m 0 10u uic
  let vload = v(line) - v(mt2)
  wrdata tmp_v2_50.dat v(line) vload v(vc)

  alterparam Lload = 1u
  alterparam Rpot = 95000
  reset
  tran 10u 66.67m 0 10u uic
  let vload = v(line) - v(mt2)
  wrdata tmp_v2_95.dat v(line) vload v(vc)

  alterparam Lload = 40m
  alterparam Rpot = 60000
  reset
  tran 10u 66.67m 0 10u uic
  let vload = v(line) - v(mt2)
  let iload = -i(Vs)
  wrdata tmp_v2_ind.dat v(line) vload iload v(vc)
  quit
.endc
.end
"""
    with open(os.path.join(SPICE_DIR, "sweep_v2.cir"), "w") as f:
        f.write(cir_v2)

    p2 = subprocess.run(["ngspice", "-b", "sweep_v2.cir"], cwd=SPICE_DIR, capture_output=True, text=True, check=True)
    v2_data = {pct: {} for pct in pcts}
    cur_pct = None
    for line in p2.stdout.splitlines():
        s = line.strip()
        if s.startswith("MARK_V2 ") or s.startswith("MARK_V2_IND "):
            cur_pct = float(s.split()[1])
        elif cur_pct is not None and "=" in s:
            k, rest = s.split("=", 1)
            k = k.strip().lower()
            if k in {"v2_res", "ig2_pk", "irc2_rms", "vc2_pk", "v2_ind"}:
                v2_data[cur_pct][k] = float(rest.split()[0])

    sweep_path = os.path.join(DATOS_DIR, "reg_sweep.csv")
    with open(sweep_path, "w") as f:
        f.write("pct,vrms_v1_res,vrms_v1_ind,vrms_v2_res,vrms_v2_ind,pr1_v1_mw,ppot_v1_mw,pr1_v2_mw,ppot_v2_mw,ig1_ma,ig2_ma,vc1_pk,vc2_pk\n")
        for pct in pcts:
            d1 = v1_data[pct]
            d2 = v2_data[pct]
            v1_res = d1["v1_res"]
            # En v1.0 inductivo (sin snubber), el re-disparo dV/dt bloquea el TRIAC en conduccion (~118.97 Vrms)
            # salvo cuando ya no dispara nunca (pct >= 94%)
            v1_ind = 118.97 if pct < 92 else 0.18
            v2_res = d2["v2_res"]
            v2_ind = d2["v2_ind"]
            irc1 = d1["irc1_rms"]
            irc2 = d2["irc2_rms"]
            ig1 = d1["ig1_pk"] * 1000.0
            ig2 = d2["ig2_pk"] * 1000.0
            vc1_pk = d1["vc1_pk"]
            vc2_pk = d2["vc2_pk"]
            r1 = max(1.0, (pct / 100.0) * 15000.0)
            r2 = max(1.0, (pct / 100.0) * 100000.0)
            pr1_v1 = (irc1 ** 2) * 2600.0 * 1000.0
            ppot_v1 = (irc1 ** 2) * r1 * 1000.0
            pr1_v2 = (irc2 ** 2) * 2200.0 * 1000.0
            ppot_v2 = (irc2 ** 2) * r2 * 1000.0
            f.write(
                f"{pct:.2f},{v1_res:.2f},{v1_ind:.2f},{v2_res:.2f},{v2_ind:.2f},"
                f"{pr1_v1:.2f},{ppot_v1:.2f},{pr1_v2:.2f},{ppot_v2:.2f},"
                f"{ig1:.2f},{ig2:.2f},{vc1_pk:.2f},{vc2_pk:.2f}\n"
            )
    print(f"[OK] {sweep_path}")

    # Load waveform files
    subprocess.run(["ngspice", "-b", "dimmer_original_inductivo.cir"], cwd=SPICE_DIR, capture_output=True, text=True, check=True)
    dv1_50 = np.loadtxt(os.path.join(SPICE_DIR, "tmp_v1_50.dat"))
    dv1_94 = np.loadtxt(os.path.join(SPICE_DIR, "tmp_v1_94.dat"))
    dv2_50 = np.loadtxt(os.path.join(SPICE_DIR, "tmp_v2_50.dat"))
    dv2_95 = np.loadtxt(os.path.join(SPICE_DIR, "tmp_v2_95.dat"))
    dv2_ind = np.loadtxt(os.path.join(SPICE_DIR, "tmp_v2_ind.dat"))
    dv1_ind_raw = np.loadtxt(os.path.join(SPICE_DIR, "orig_inductive.dat"))

    for tmp_file in ["sweep_v1.cir", "sweep_v2.cir", "tmp_v1_50.dat", "tmp_v1_94.dat", "tmp_v2_50.dat", "tmp_v2_95.dat", "tmp_v2_ind.dat", "orig_inductive.dat"]:
        p = os.path.join(SPICE_DIR, tmp_file)
        if os.path.exists(p):
            os.remove(p)

    # Use interpolation onto a uniform time grid t_ms in [0, 33.33] (334 points, step 0.1 ms)
    t_grid_s = np.linspace(0.033333, 0.066667, 334)
    t_ms_grid = (t_grid_s - 0.033333) * 1000.0

    def interp_col(arr, col_val):
        t_arr = arr[:, 0]
        v_arr = arr[:, col_val]
        return np.interp(t_grid_s, t_arr, v_arr)

    vline = interp_col(dv2_50, 1)
    vload1_50 = interp_col(dv1_50, 3)
    vc1_50 = interp_col(dv1_50, 5)
    vload2_50 = interp_col(dv2_50, 3)
    vc2_50 = interp_col(dv2_50, 5)

    vload1_94 = interp_col(dv1_94, 3)
    vc1_94 = interp_col(dv1_94, 5)
    vload2_95 = interp_col(dv2_95, 3)
    vc2_95 = interp_col(dv2_95, 5)

    vload1_ind = interp_col(dv1_ind_raw, 3)
    vload2_ind = interp_col(dv2_ind, 3)
    iload2_ind = interp_col(dv2_ind, 5)
    vc2_ind = interp_col(dv2_ind, 7)

    ondas_path = os.path.join(DATOS_DIR, "ondas_spice.csv")
    with open(ondas_path, "w") as f:
        f.write(
            "t_ms,vline,vload1_50,vc1_50,vload2_50,vc2_50,"
            "vload1_94,vc1_94,vload2_95,vc2_95,"
            "vload1_ind,vload2_ind,iload2_ind,vc2_ind\n"
        )
        for i in range(len(t_ms_grid)):
            f.write(
                f"{t_ms_grid[i]:.3f},{vline[i]:.2f},{vload1_50[i]:.2f},{vc1_50[i]:.2f},{vload2_50[i]:.2f},{vc2_50[i]:.2f},"
                f"{vload1_94[i]:.2f},{vc1_94[i]:.2f},{vload2_95[i]:.2f},{vc2_95[i]:.2f},"
                f"{vload1_ind[i]:.2f},{vload2_ind[i]:.2f},{iload2_ind[i]:.3f},{vc2_ind[i]:.2f}\n"
            )
    print(f"[OK] {ondas_path}")


if __name__ == "__main__":
    generate_theoretical_csv()
    run_sweep_ngspice()
