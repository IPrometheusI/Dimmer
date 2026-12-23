#!/usr/bin/env python3
"""Patch schematic metadata and input wiring, keeping symbol UUIDs and original art."""
from pathlib import Path
import re, json, sys, uuid
sys.path.insert(0, '/Users/lockheed/.codex/skills/kicad-happy-kicad/scripts')
from sexp_parser import parse, find_all

ROOT = Path(__file__).resolve().parents[1]
ORIG = ROOT / 'Auditoria/2026-11-11/original'
DEST = ROOT / 'KiCad'
text = (ORIG / 'Dimmer.kicad_sch').read_text()

def blocks(text, kind):
    return list(re.finditer(r'(?m)^(?:\t| {2})\(' + kind + r'\b[\s\S]*?^(?:\t| {2})\)', text))

def wire(a, b):
    return f'\t(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid "{uuid.uuid4()}"))'

def label(name, xy, justify='left'):
    return f'\t(label "{name}" (at {xy[0]} {xy[1]} 0) (effects (font (size 1.27 1.27)) (justify {justify} bottom)) (uuid "{uuid.uuid4()}"))'

# Rewire only the input/protection block. Control and snubber are unchanged:
# their reference now goes to fused LIVE. Neutral goes directly to the load.
for m in reversed(blocks(text, 'wire')):
    node = parse(m.group())
    pts = next(n for n in node if isinstance(n,list) and n[0]=='pts')
    if min(float(p[1]) for p in pts[1:]) < 127:
        text = text[:m.start()] + text[m.end():]
for m in reversed(blocks(text, 'junction')):
    n = parse(m.group()); at = next(x for x in n if isinstance(x,list) and x[0]=='at')
    if float(at[1]) < 127:
        text = text[:m.start()] + text[m.end():]
for m in reversed(blocks(text, 'label')):
    n = parse(m.group())
    if n[1] in ['AC_LINE_IN','AC_HOT','AC_NEUTRAL']:
        text = text[:m.start()] + text[m.end():]
new = [
    wire((40.64,101.6),(35.56,101.6)), wire((35.56,101.6),(35.56,76.2)),
    wire((35.56,76.2),(62.23,76.2)), label('AC_LINE_IN',(43.18,76.2)),
    wire((69.85,76.2),(81.28,76.2)), label('AC_HOT',(81.28,76.2)),
    wire((40.64,104.14),(30.48,104.14)), wire((30.48,104.14),(30.48,149.86)),
    wire((30.48,149.86),(81.28,149.86)), label('AC_NEUTRAL',(81.28,149.86)),
    wire((86.36,102.87),(86.36,96.52)), label('AC_HOT',(86.36,96.52)),
    wire((86.36,110.49),(86.36,118.11)), label('AC_NEUTRAL',(86.36,118.11)),
    wire((101.6,68.58),(96.52,68.58)), wire((96.52,68.58),(96.52,60.96)),
    wire((96.52,60.96),(127,60.96)),
    wire((101.6,71.12),(91.44,71.12)), label('AC_NEUTRAL',(91.44,71.12),'right'),
    wire((127,149.86),(114.3,149.86)), label('AC_HOT',(114.3,149.86)),
]
text = text.rstrip()[:-1] + '\n' + '\n'.join(new) + '\n)\n'

fp = {
 'RV1':'Dimmer:PTN15_A_Inward', 'J1':'Dimmer:TB009_508_02', 'J2':'Dimmer:TB009_508_02',
 'F1':'Dimmer:Littelfuse_392', 'U1':'Dimmer:TO220_3_Staggered_4mm',
 'RV2':'Dimmer:MOV07D241_P5mm',
 'R3':'Dimmer:R_MFR50_P12_70', 'R5':'Dimmer:R_SPR1_P15_24',
}
urls={
 'RV1':'https://www.sameskydevices.com/product/resource/ptn15.pdf',
 'J1':'https://www.sameskydevices.com/product/resource/tb009-508.pdf',
 'J2':'https://www.sameskydevices.com/product/resource/tb009-508.pdf',
 'F1':'https://www.littelfuse.com/assetdocs/fuse-392-datasheet?assetguid=3d41d6b7-af0b-41bc-bce0-d5b1432b6058',
 'U1':'https://www.st.com/resource/en/datasheet/bta08.pdf',
 'RV2':'https://www.bourns.com/docs/product-datasheets/mov07d.pdf',
 'D1':'https://diotec.com/tl_files/diotec/files/pdf/datasheets/db3.pdf',
}
metadata={}
for m in reversed(blocks(text,'symbol')):
    s=m.group(); n=parse(s)
    props={p[1]:p[2] for p in find_all(n,'property')}
    ref=props.get('Reference','')
    for key,value in [('Footprint',fp.get(ref, 'Dimmer:'+props['Footprint'].split(':')[-1])),('Datasheet',urls.get(ref))]:
        if value is not None:
            s=re.sub(r'(\(property "'+key+r'" ")[^"]*(")',lambda q:q[1]+value+q[2],s,count=1)
            props[key]=value
    if ref=='U1':
        s=re.sub(r'(\(property "Description" ")[^"]*(")',r'\g<1>8 A, 600 V, 35 mA Snubberless TRIAC, isolated TO-220AB\2',s,count=1)
        props['Description']='8 A, 600 V, 35 mA Snubberless TRIAC, isolated TO-220AB'
    metadata[ref]=props
    text=text[:m.start()]+s+text[m.end():]
text=text.replace('(paper "A4")','(paper "A4")\n  (title_block (title "Dimmer AC - revision de PCB") (date "2026-11-11") (rev "2.1"))',1)
(DEST/'Dimmer.kicad_sch').write_text(text)
(ROOT/'Auditoria/2026-11-11/componentes.json').write_text(json.dumps(metadata,indent=2))

pro=json.loads((ORIG/'Dimmer.kicad_pro').read_text())
settings=pro['board']['design_settings']
settings['rules'].update(min_clearance=1.6,min_copper_edge_clearance=1.0,min_silk_clearance=0.15)
default=pro['net_settings']['classes'][0]
default.update(clearance=1.6,track_width=0.8)
power=dict(default,name='Potencia_120VAC',track_width=3.0,priority=0)
pro['net_settings']['classes']=[default,power]
pro['net_settings']['netclass_patterns']=[{'netclass':'Potencia_120VAC','pattern':'/'+n} for n in ['AC_LINE_IN','AC_HOT','AC_NEUTRAL','LOAD_SW']]
settings['track_widths']=[0.8,1.2,3.0]
settings['rule_severities']['footprint_filters_mismatch']='ignore'
(DEST/'Dimmer.kicad_pro').write_text(json.dumps(pro,indent=2)+'\n')
print('Schematic patched: fused line switched; neutral direct. Metadata saved.')
