#!/usr/bin/env python3
"""Sensitivity check of actual topology. Behavioral model, not ST qualification."""
from pathlib import Path
import subprocess, re, json
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'Auditoria/2026-11-11/despues/spice_sensibilidad'
WORK.mkdir(exist_ok=True)
model=(ROOT/'Simulaciones/ngspice/models.lib').read_text()
model=model.replace('.subckt BT137_600E', '.subckt TRIAC_BEHAVIORAL')
model=model.replace('.ends BT137_600E','.ends TRIAC_BEHAVIORAL')
model=model.replace('Vgt=0.75 Ih=15m','Igt=35m Vgt=0.75 Ih=35m')
model=model.replace('R_gk_int g_int MT1 75','R_gk_int g_int MT1 {Vgt/Igt}')
(WORK/'behavioral.lib').write_text('* SENSITIVITY ONLY. Generic threshold model, not ST SPICE.\n'+model)
source='''Actual PCB topology: switched live, 120 Vrms, 60 Hz, 24 ohm load
.include behavioral.lib
.param Rpot=1 Igt=35m Lload=1u
VS AC_LINE_IN 0 SIN(0 169.7056 60)
VFUSE AC_LINE_IN AC_HOT 0
RL LOAD_SW NIND 24
RCORE NIND 0 800
LL NIND 0 {Lload}
R1 LOAD_SW POT_TOP 2.2k
RPOT POT_TOP VC1 {Rpot}
C1 VC1 AC_HOT 68n IC=0
R2 VC1 VC2 22k
C2 VC2 AC_HOT 47n IC=0
XD1 VC2 DIAC_OUT DB3
R3 DIAC_OUT GPRE 100
VGATE GPRE GATE 0
R4 GATE AC_HOT 1k
XU1 LOAD_SW GATE AC_HOT TRIAC_BEHAVIORAL Igt={Igt}
R5 LOAD_SW SNUB_MID 100
C3 SNUB_MID AC_HOT 100n IC=0
.control
set noaskquit
foreach inductance 1u 40m
 foreach threshold 10m 35m
  foreach setting 1 20000 50000 75000 100000
   alterparam Lload=$inductance
   alterparam Igt=$threshold
   alterparam Rpot=$setting
   reset
   tran 2u 160m 0 2u uic
   let vload = v(LOAD_SW)
   let ppot = (v(POT_TOP)-v(VC1))^2/$setting
   let pr1 = (v(LOAD_SW)-v(POT_TOP))^2/2200
   let igr = abs(i(VGATE))
   let irc = (v(LOAD_SW)-v(POT_TOP))/2200
   echo CASE L=$inductance IGT=$threshold POT=$setting
   meas tran load_rms RMS vload from=80m to=160m
   meas tran ppot_avg AVG ppot from=80m to=160m
   meas tran pr1_avg AVG pr1 from=80m to=160m
   meas tran ig_peak MAX igr from=80m to=160m
   meas tran irc_rms RMS irc from=80m to=160m
  end
 end
end
quit
.endc
.end
'''
(WORK/'sensibilidad.cir').write_text(source)
run=subprocess.run(['/opt/homebrew/bin/ngspice','-b','sensibilidad.cir'],cwd=WORK,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180)
(WORK/'ngspice.log').write_text(run.stdout)
cases=[]
for block in run.stdout.split('CASE ')[1:]:
 header=block.splitlines()[0]
 vals={k:float(v) for k,v in re.findall(r'(load_rms|ppot_avg|pr1_avg|ig_peak|irc_rms)\s*=\s*([-+0-9.eE]+)',block)}
 cases.append({'case':header,**vals})
complete=[c for c in cases if len(c)==6]
out={'model':'Generic behavioral sensitivity only; gate threshold 10/35mA; no worst-case commutation, tolerance or latching qualification','source':'actual PCB netlist topology, ideal fuse, 24ohm load, no MOV surge model','exit_code':run.returncode,'status':'complete' if len(complete)==20 else 'partial','complete_cases':len(complete),'incomplete_cases':len(cases)-len(complete),'cases':cases}
(WORK/'resultados.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
if run.returncode or len(cases)!=20:raise SystemExit('Incomplete simulation: see ngspice.log')
if len(complete)!=20:print('PARTIAL: incomplete cases are invalid; inspect the raw convergence log.')
