#!/usr/bin/env python3
"""Check Rev2.2 pad nets, masks and physical edge orientation. Use KiCad Python."""
from pathlib import Path
import json, math, hashlib
import pcbnew as p
ROOT=Path(__file__).resolve().parents[1]; A=ROOT/'Auditoria/2026-11-11'; OUT=A/'bordes'
sch=json.loads((OUT/'schematic.json').read_text()); pcb=json.loads((OUT/'pcb.json').read_text())
expected={
 'AC_LINE_IN':{'J1:1','F1:1'},'AC_NEUTRAL':{'J1:2','J2:2','RV2:2'},
 'AC_HOT':{'F1:2','RV2:1','U1:1','C1:2','C2:2','C3:2','R4:2'},
 'LOAD_SW':{'J2:1','U1:2','R1:1','R5:1'},'POT_TOP':{'R1:2','RV1:1','J3:1'},
 'VC1':{'RV1:2','RV1:3','R2:1','C1:1','J3:2'},'VC2':{'R2:2','D1:1','C2:1'},
 'DIAC_OUT':{'D1:2','R3:1'},'GATE':{'R3:2','R4:1','U1:3'},'SNUB_MID':{'R5:2','C3:1'}}
actual={n:{x['component']+':'+x['pin_number'] for x in d['pins']} for n,d in sch['nets'].items()}
assert actual==expected,(actual,expected)
rv=next(c for c in sch['components'] if c['reference']=='RV1')
assert rv['on_board'] is False and rv['in_bom'] is True and not rv['footprint'] and not rv['mpn']
b=p.LoadBoard(str(ROOT/'KiCad/Dimmer.kicad_pcb'));fps={f.GetReference():f for f in b.GetFootprints()}
assert 'RV1' not in fps and 'J3' in fps
padmap={f.GetReference()+':'+d.GetNumber():d.GetNetname().lstrip('/') for f in fps.values() for d in f.Pads() if d.GetNetname()}
board_expected={pin:net for net,pins in expected.items() for pin in pins if not pin.startswith('RV1:')}
assert padmap==board_expected
masked=0
for f in fps.values():
    for d in f.Pads():
        assert d.GetLayerSet().Contains(p.F_Mask) and d.GetLayerSet().Contains(p.B_Mask),(f.GetReference(),d.GetNumber())
        if d.GetNetname():masked+=1
stat=pcb['statistics'];assert (stat['board_width_mm'],stat['board_height_mm'])==(70,55)
assert stat['routing_complete'] and stat['via_count']==0 and stat['zone_count']==0
pro=json.loads((ROOT/'KiCad/Dimmer.kicad_pro').read_text());rules=pro['board']['design_settings']['rules']
assert rules['min_clearance']==1.6 and rules['min_copper_edge_clearance']==1
assert pro['board']['design_settings']['drc_exclusions']==[]
mounts={ref:[round(p.ToMM(fps[ref].GetPosition().x),3),round(p.ToMM(fps[ref].GetPosition().y),3)] for ref in ['H1','H2','H3','H4']}
assert mounts=={'H1':[47,45],'H2':[107,45],'H3':[47,90],'H4':[107,90]}
edge={}
for ref,angle in [('J1',180),('J2',180),('J3',90)]:
    f=fps[ref];a=math.radians(f.GetOrientationDegrees());x=p.ToMM(f.GetPosition().x);y=p.ToMM(f.GetPosition().y)
    assert round(f.GetOrientationDegrees()%360)==angle
    # Local cable opening plane is +4.9mm Y, established from STEP x=0
    # opening vertices and the pin registration (raw x=4.9mm).
    mouth=[x+2.54*math.cos(a)+4.9*math.sin(a),y-2.54*math.sin(a)+4.9*math.cos(a)]
    gap=mouth[1]-40 if ref in ['J1','J2'] else 112-mouth[0]
    assert abs(gap-.4)<1e-5,(ref,mouth,gap)
    edge[ref]={'mouth_center_mm':[round(v,3) for v in mouth],'outward_direction':[round(math.sin(a)),round(math.cos(a))], 'body_to_edge_mm':round(gap,3)}
gate=next(n['total_length_mm'] for n in pcb['net_lengths'] if n['net']=='/GATE')
out={'revision':'2.2','board_mm':[70,55],'area_mm2':3850,'reduction_from_80x70_percent':31.25,'reduction_from_100x84_percent':round(100*(1-3850/8400),4),
 'schematic_pins_checked':sum(map(len,expected.values())),'pcb_pad_nets_checked':len(padmap),'electrical_pads_with_both_mask_openings':masked,
 'minimum_configured_clearance_mm':1.6,'copper_edge_clearance_mm':1,'drc_exclusions':0,'mounting_hole_grid_mm':[60,45],'mounting_centers_mm':mounts,
 'edge_connectors':edge,'track_length_mm':stat['total_track_length_mm'],'gate_length_mm':gate,
 'external_RV1':{'on_board':False,'in_bom':True,'connection':'J3.1 -> RV1.1; J3.2 -> RV1.2+3 joined at panel pot','qualification':'candidate only; power, wiper and shaft insulation pending'},
 'cross_analysis_adjudication':{'XV-001':'Expected RV1 absent from PCB because on_board=no. Native parity checks pass.'},
 'hashes':{str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [ROOT/'KiCad/Dimmer.kicad_pcb',ROOT/'KiCad/Dimmer.kicad_sch',ROOT/'KiCad/Dimmer.kicad_pro']}}
(OUT/'verificacion.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
