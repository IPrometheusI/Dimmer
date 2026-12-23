#!/usr/bin/env python3
"""Rev 2.2: external panel pot and a two-pole PCB connector; keeps prior edits."""
from pathlib import Path
import re, json, uuid, shutil

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'Auditoria/2026-11-11/pre_borneras_borde'
OUT=ROOT/'Auditoria/2026-11-11/bordes'; OUT.mkdir(exist_ok=True)
s=(BASE/'Dimmer.kicad_sch').read_text()
def blocks(text,kind):
    return list(re.finditer(r'(?m)^(?:\t| {2})\('+kind+r'\b[\s\S]*?^(?:\t| {2})\)',text))
def prop(s,key,value):
    pattern=r'(\(property "'+re.escape(key)+r'" ")[^"]*(")'
    if re.search(pattern,s):return re.sub(pattern,lambda m:m[1]+value+m[2],s,count=1)
    return s[:-1]+f'  (property "{key}" "{value}" (at 127 109.22 0) (effects (font (size 1 1)) (hide yes)))\n\t)'
symbols=blocks(s,'symbol')
j2=next(m[0] for m in symbols if '(property "Reference" "J2"' in m[0])
for m in reversed(symbols):
    if '(property "Reference" "RV1"' not in m[0]:continue
    rv=m[0].replace('(on_board yes)','(on_board no)').replace('(in_pos_files yes)','(in_pos_files no)')
    values={'Value':'100k_Linear_Panel','Footprint':'','Datasheet':'','MPN':'','Manufacturer':'','Mouser_PN':'','Price_CRC':'','Stock':'',
            'Supplier':'CRCibernetica','Supplier_URL':'https://crcibernetica.com/potentiometer-kit-with-caps/',
            'Supplier_SKU':'COM-CB5005','Supplier_Price_USD_kit':'12.95','Sourcing_Date':'2026-11-11',
            'BOM Comments':'Panel 100k linear, WH148 kit candidate only. Power, wiper current and shaft insulation unverified. Join 2+3 on pot; wires to J3.1=1, J3.2=2+3.'}
    for k,v in values.items():rv=prop(rv,k,v)
    s=s[:m.start()]+rv+s[m.end():]

j3=j2
for old in set(re.findall(r'\(uuid "([^"]+)"\)',j2)):
    j3=j3.replace(old,str(uuid.uuid4()))
j3=re.sub(r'\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)',lambda m:f'(at {float(m[1])+48.26:g} {float(m[2])+27.94:g} {m[3]})',j3)
j3=j3.replace('"J2"','"J3"')
for k,v in {'Value':'RV1_PANEL','Price_CRC':'','Stock':'','BOM Comments':'2-pole panel potentiometer cable connection. Pin1=POT_TOP; Pin2=VC1. Live mains potential.'}.items():j3=prop(j3,k,v)
j3uuid=re.search(r'\(uuid "([^"]+)"\)',j3)[1]
rootuuid=re.search(r'^\t\(uuid ([^)]+)\)',s,re.M)[1]
new=[j3]
for name,y in [('POT_TOP',96.52),('VC1',99.06)]:
    new.append(f'\t(wire (pts (xy 149.86 {y}) (xy 148.59 {y})) (stroke (width 0) (type default)) (uuid "{uuid.uuid4()}"))')
    new.append(f'\t(label "{name}" (at 148.59 {y} 0) (effects (font (size 1.27 1.27)) (justify right bottom)) (uuid "{uuid.uuid4()}"))')
new.append(f'\t(text "RV1: montaje en panel. Unir 2+3 en el pote.\\nJ3.1 -> RV1.1; J3.2 -> RV1.2+3.\\nAjuste a potencial de red; ver informe." (at 171.45 93.98 0) (effects (font (size 1 1)) (justify left top)) (uuid "{uuid.uuid4()}"))')
s=s.rstrip()[:-1]+'\n'+'\n'.join(new)+'\n)\n'
s=s.replace('(rev "2.1")','(rev "2.2")')
(ROOT/'KiCad/Dimmer.kicad_sch').write_text(s)
(OUT/'panel.json').write_text(json.dumps({'j3_uuid':j3uuid,'root_uuid':rootuuid,'j3_path':'/'+rootuuid+'/'+j3uuid},indent=2))
if not (BASE/'AUDITORIA_PCB_2_1.md').exists():shutil.copy2(ROOT/'AUDITORIA_PCB.md',BASE/'AUDITORIA_PCB_2_1.md')
print('Schematic Rev2.2: RV1 off-board and J3 added.')
