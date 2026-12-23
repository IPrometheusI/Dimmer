#!/usr/bin/env python3
"""Audit invariants, current/thermal estimates and partial SPICE data coverage."""
from pathlib import Path
import json, math, hashlib
ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'Auditoria/2026-11-11'
s=json.loads((A/'despues/schematic.json').read_text())
p=json.loads((A/'despues/pcb.json').read_text())
before=json.loads((A/'antes/pcb.json').read_text())
pro=json.loads((ROOT/'KiCad/Dimmer.kicad_pro').read_text())
expected={
 'AC_LINE_IN':{'J1:1','F1:1'},
 'AC_NEUTRAL':{'J1:2','J2:2','RV2:2'},
 'AC_HOT':{'F1:2','RV2:1','U1:1','C1:2','C2:2','C3:2','R4:2'},
 'LOAD_SW':{'J2:1','U1:2','R1:1','R5:1'},
 'POT_TOP':{'R1:2','RV1:1'},'VC1':{'RV1:2','RV1:3','R2:1','C1:1'},
 'VC2':{'R2:2','D1:1','C2:1'},'DIAC_OUT':{'D1:2','R3:1'},
 'GATE':{'R3:2','R4:1','U1:3'},'SNUB_MID':{'R5:2','C3:1'},
}
actual={n:{x['component']+':'+x['pin_number'] for x in d['pins']} for n,d in s['nets'].items()}
assert actual==expected,(actual,expected)
assert p['statistics']['board_width_mm']==80 and p['statistics']['board_height_mm']==70
assert p['statistics']['routing_complete']
assert p['statistics']['via_count']==0
assert pro['board']['design_settings']['rules']['min_clearance']==1.6
assert not pro['board']['design_settings']['drc_exclusions']
for fp in p['footprints']:
 if fp['reference'].startswith('H'):
  assert fp['x'] in [47,117] and fp['y'] in [45,105]

# Cross-check every schematic pin at the raw PCB level, independent of net names
# synthesized by the PCB analyzer. Native --schematic-parity also checks this.
import sys
sys.path.insert(0,'/Users/lockheed/.codex/skills/kicad-happy-kicad/scripts')
from sexp_parser import parse_file,find_all
board=parse_file(str(ROOT/'KiCad/Dimmer.kicad_pcb'))
pcbmap={}
for f in find_all(board,'footprint'):
 props={v[1]:v[2] for v in find_all(f,'property')};ref=props['Reference']
 for pad in find_all(f,'pad'):
  net=find_all(pad,'net')
  if net:pcbmap[ref+':'+pad[1]]=net[0][-1].lstrip('/')
for net,pins in expected.items():
 for pin in pins:assert pcbmap[pin]==net,(pin,pcbmap[pin],net)

I=5;vto=.85;rd=.05;rja=60;rjc=2.5;ambient=40;target=105;interface=1
power=vto*(2*math.sqrt(2)/math.pi)*I+rd*I**2
allow_sink=(target-ambient)/power-rjc-interface
area=(3/.0254)*(.035/.0254)
capacity=.048*10**.44*area**.725
sp=json.loads((A/'despues/spice_sensibilidad/resultados.json').read_text())
valid35=[c for c in sp['cases'] if 'IGT=35m' in c['case'] and 'load_rms' in c and 'irc_rms' in c]
assert len(valid35)==10
derating=[dict(case=c['case'],power_w=c['ppot_avg'],allowed_w=.2*float(c['case'].split('POT=')[1])/100000) for c in valid35]
for c in derating:c['ratio_to_track_section_rating']=c['power_w']/c['allowed_w']
out={
 'sch_pins_checked':sum(map(len,expected.values())), 'pcb_pad_net_match':True,
 'board_mm':[80,70],'board_area_reduction_percent':100*(1-5600/8400),
 'mounting_hole_grid_mm':[70,60],'mounting_hole_edge_margins_mm':[5,5,5,5],
 'minimum_configured_clearance_mm':1.6,'new_drc_exclusions':0,
 'track_length_mm_before':before['statistics']['total_track_length_mm'],
 'track_length_mm_after':p['statistics']['total_track_length_mm'],
 'trace_estimate':{'method':'classic IPC2221 outer conductor, illustrative, no thermal measurement','width_mm':3,'copper_um':35,'rise_c':10,'current_a':capacity},
 'triac_estimate':{'method':'DS2114 Vto=.85V,Rd=.05ohm; full sine at5A; Rja60,Rjc2.5K/W; assumed interface1K/W','power_w':power,'tj_no_sink_at_25c':25+power*rja,'sink_max_k_per_w_for_tj105_at_40c':allow_sink},
 'rv1':{'full_track_power_w':.2,'full_track_ohm':100000,'uniform_track_current_a':math.sqrt(.2/100000),'section_derating_inference':derating},
 'spice':{'valid_new_threshold_cases':10,'invalid_old_threshold_inductive_cases':5,'coverage':'behavioral sensitivity, no manufacturer qualification'},
 'old_20ohm_load':{'ideal_full_power_w':120**2/20,'ideal_full_current_a':120/20,'fuse_a':5},
 'hashes':{str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [ROOT/'KiCad/Dimmer.kicad_pcb',ROOT/'KiCad/Dimmer.kicad_sch',ROOT/'KiCad/Dimmer.kicad_pro']},
}
(A/'despues/calculos.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
