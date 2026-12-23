#!/usr/bin/env python3
"""Reproducible layout revision using KiCad 10 pcbnew. Run with KiCad Python."""
from pathlib import Path
import pcbnew as p
import json, math

ROOT=Path(__file__).resolve().parents[1]
K=ROOT/'KiCad'; OUT=ROOT/'Auditoria/2026-11-11'
LIB=K/'Dimmer.pretty'; LIB.mkdir(exist_ok=True)
plugin=p.PCB_IO_MGR.FindPlugin(p.PCB_IO_MGR.KICAD_SEXP)
b=p.LoadBoard(str(OUT/'original/Dimmer.kicad_pcb'))
print('Board loaded',flush=True)
meta=json.loads((OUT/'componentes.json').read_text())
sch=json.loads((OUT/'despues/schematic.json').read_text())
old={f.GetReference():f for f in b.GetFootprints()}
def xy(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def mm(v):return (p.ToMM(v.x),p.ToMM(v.y))
def shape(parent,a,c,layer,width=.12,kind=p.SHAPE_T_SEGMENT):
    s=p.PCB_SHAPE(parent);s.SetShape(kind);s.SetStart(xy(*a));s.SetEnd(xy(*c));s.SetLayer(layer);s.SetWidth(p.FromMM(width));parent.Add(s);return s
def rect(parent,a,c,layer,width=.12):return shape(parent,a,c,layer,width,p.SHAPE_T_RECT)
def model(f,name,offset=(0,0,0),rot=(0,0,0)):
    m=p.FP_3DMODEL();m.m_Filename=name
    m.m_Offset=p.VECTOR3D(*offset);m.m_Rotation=p.VECTOR3D(*rot)
    if name.endswith('.wrl'):m.m_Scale=p.VECTOR3D(1/2.54,1/2.54,1/2.54)
    f.Add3DModel(m)
def base(name,descr):
    f=p.FOOTPRINT(b);f.SetFPID(p.LIB_ID('Dimmer',name));f.SetLibDescription(descr);f.SetAttributes(p.FP_THROUGH_HOLE);return f
def pad(f,num,pos,size=2.4,drill=1.0):
    d=p.PAD(f);d.SetNumber(str(num));d.SetAttribute(p.PAD_ATTRIB_PTH);d.SetShape(p.PAD_SHAPE_CIRCLE)
    d.SetSize(xy(size,size));d.SetDrillSize(xy(drill,drill))
    layers=p.LSET.AllCuMask();layers.AddLayer(p.F_Mask);layers.AddLayer(p.B_Mask);d.SetLayerSet(layers)
    d.SetPosition(xy(*pos));f.Add(d)
def savefp(f):
    # Native library copy is the source for future Update Footprints actions.
    plugin.FootprintSave(str(LIB),f)

# Manufacturer-specific footprints, not a generic body with an unrelated STEP.
f=base('PTN15_A_Inward','Same Sky PTN15-A100NB20-H; datasheet 2024-09-12 p3; top view pads 1=(0,0), 2=(5,-5), 3=(10,0); drill 1.3mm')
for n,pos in [(1,(0,0)),(2,(5,-5)),(3,(10,0))]:pad(f,n,pos,2.5,1.3)
rect(f,(-2.75,-5.55),(12.75,.55),p.F_CrtYd,.05)
rect(f,(-2.5,-5.3),(12.5,.3),p.F_Fab,.1)
shape(f,(-2.65,-5.45),(12.65,-5.45),p.F_SilkS)
shape(f,(-2.65,-5.45),(-2.65,.45),p.F_SilkS)
shape(f,(12.65,-5.45),(12.65,.45),p.F_SilkS)
model(f,'${KIPRJMOD}/3dmodels/PTN15_A_envolvente.wrl')
savefp(f)

# Use actual resistor families, including coating and lead diameter margins.
for name,pitch,length,diameter,drill,filename,desc in [
 ('R_MFR50_P12_70',12.7,9.5,3.6,1.0,'MFR50_envolvente.wrl','YAGEO MFR-50 (not miniature MFR50S), max body9.5 x3.6mm, 0.55mm leads, formed to12.7mm pitch'),
 ('R_SPR1_P15_24',15.24,11.1,4.0,1.1,'SPR1_envolvente.wrl','KOA SPR1 1W carbon film, Cmax11.1mm, Dmax4mm, nominal0.8mm leads, 1.1mm drills, 15.24mm pitch'),
]:
    f=base(name,desc)
    pad(f,1,(0,0),2.4,drill);pad(f,2,(pitch,0),2.4,drill)
    rect(f,(-1.45,-diameter/2-.25),(pitch+1.45,diameter/2+.25),p.F_CrtYd,.05)
    rect(f,((pitch-length)/2,-diameter/2),((pitch+length)/2,diameter/2),p.F_Fab,.1)
    rect(f,((pitch-length)/2-.12,-diameter/2-.12),((pitch+length)/2+.12,diameter/2+.12),p.F_SilkS)
    model(f,'${KIPRJMOD}/3dmodels/'+filename)
    savefp(f)

f=base('TB009_508_02','Same Sky TB009-508-02BE; datasheet 2024-09-12 p2; 5.08mm pitch; 1.60mm drills; 10.16 x 10.5mm body')
for n,pos in [(1,(0,0)),(2,(5.08,0))]:pad(f,n,pos,3.0,1.6)
rect(f,(-2.79,-5.15),(7.87,5.85),p.F_CrtYd,.05)
rect(f,(-2.54,-4.9),(7.62,5.6),p.F_Fab,.1)
rect(f,(-2.69,-5.05),(7.77,5.75),p.F_SilkS)
shape(f,(-2.69,3.6),(7.77,3.6),p.F_SilkS)
for m in old['J1'].Models(): f.Add3DModel(m)
savefp(f)

f=base('Littelfuse_392','Littelfuse 392 TE5; 8.5 x 4.0mm body, 5.08mm pitch. Original spurious 0.01mm offset removed.')
for n,pos in [(1,(0,0)),(2,(5.08,0))]:pad(f,n,pos,2.4,1.0)
rect(f,(-1.96,-2.25),(7.04,2.25),p.F_CrtYd,.05)
rect(f,(-1.71,-2),(6.79,2),p.F_Fab,.1)
rect(f,(-1.86,-2.15),(6.94,2.15),p.F_SilkS)
for m in old['F1'].Models():f.Add3DModel(m)
savefp(f)

f=base('MOV07D241_P5mm','Bourns MOV-07D241K; datasheet dimensions: P5mm, lead offset 1.9mm typ, D9mm max, thickness3.6mm max; MPN suffix C must be confirmed')
pad(f,1,(0,0),2,1.2);pad(f,2,(5,1.9),2,1.2)
rect(f,(-2.3,-1.1),(7.3,3.0),p.F_CrtYd,.05)
rect(f,(-2,-.85),(7,2.75),p.F_Fab,.1)
shape(f,(-2.15,-1),(7.15,-1),p.F_SilkS)
shape(f,(-2.15,2.9),(7.15,2.9),p.F_SilkS)
for m in old['RV2'].Models():f.Add3DModel(m)
savefp(f)

syslib='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/Package_TO_SOT_THT.pretty'
f=plugin.FootprintLoad(syslib,'TO-220-3_Vertical')
f.SetFPID(p.LIB_ID('Dimmer','TO220_3_Staggered_4mm'))
f.Models().clear()
model(f,'${KIPRJMOD}/3dmodels/BTA08_escalonado_envolvente.wrl')
f.SetLibDescription('BTA08 isolated TO220AB. LEAD FORMING REQUIRED: center lead A2 bent 4.0mm forward. Pads1=(0,0),2=(2.54,4),3=(5.08,0), drills1.3mm. Body pin pitch remains2.54mm. Confirm forming on physical part before manufacture.')
for d in f.Pads():
    if d.GetNumber()=='2':d.SetPosition(xy(2.54,4))
    d.SetSize(xy(2.2,2.2));d.SetDrillSize(xy(1.3,1.3));d.SetShape(p.PAD_SHAPE_CIRCLE)
for g in list(f.GraphicalItems()):
    if g.GetLayer() in [p.F_CrtYd,p.F_SilkS]:f.RemoveNative(g)
rect(f,(-2.95,-3.65),(8.03,5.35),p.F_CrtYd,.05)
rect(f,(-2.7,-3.5),(7.78,-1.65),p.F_SilkS)
savefp(f)


# Freeze original standard footprints locally as well, retaining their exact geometry.
for ref,original in old.items():
    if ref not in ['RV1','RV2','U1','J1','J2','F1','R3','R5']:
        original.SetOrientationDegrees(0);original.SetPosition(xy(0,0))
        name=str(original.GetFPID().GetLibItemName())
        original.SetFPID(p.LIB_ID('Dimmer',name))
        if ref.startswith('H'):
            original.SetAttributes(p.FP_BOARD_ONLY|p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES)
        savefp(original)

(K/'fp-lib-table').write_text('(fp_lib_table\n (version 7)\n (lib (name "Dimmer")(type "KiCad")(uri "${KIPRJMOD}/Dimmer.pretty")(options "")(descr "Manufacturer-specific, audited 2026-11-11"))\n)\n')

print('Footprints generated',flush=True)
# Retain original logo vector geometry; remove all old routing and annotations.
logo=[d for d in b.GetDrawings() if isinstance(d,p.PCB_SHAPE) and d.GetLayer()==p.F_SilkS]
for t in list(b.GetTracks()):b.RemoveNative(t)
for z in list(b.Zones()):b.RemoveNative(z)
for d in list(b.GetDrawings()):
    if d not in logo:b.RemoveNative(d)
for d in logo:
    d.Scale(.75);d.Move(xy(82-.75*109.75,44.5-.75*44.45))

print('Old routing removed',flush=True)
uuidmap={}
fps={}
for ref,f in old.items():
    if ref in meta and meta[ref].get('Footprint','').startswith('Dimmer:'):
        nf=plugin.FootprintLoad(str(LIB),meta[ref]['Footprint'].split(':')[1]);nf.SetParent(b);nf.SetFPID(p.LIB_ID('Dimmer',meta[ref]['Footprint'].split(':')[1]))
        uuidmap[nf.m_Uuid.AsString()]=f.m_Uuid.AsString();nf.SetPath(f.GetPath());nf.SetReference(ref);nf.SetValue(f.GetValue())
        b.RemoveNative(f);b.Add(nf);f=nf
    fps[ref]=f
    if ref.startswith('H'):
        f.SetAttributes(p.FP_BOARD_ONLY|p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES)
    elif ref in meta:
        for name,value in meta[ref].items():
            if name not in ['Reference','Value','Footprint']:
                f.SetField(name,value);f.GetField(name).SetVisible(False);f.GetField(name).SetLayer(p.F_Fab)
    f.Value().SetVisible(False)

print('Metadata synchronized',flush=True)
placement={
 'H1':(47,45,0),'H2':(117,45,0),'H3':(47,105,0),'H4':(117,105,0),
 'J1':(55,62,0),'J2':(74,62,0),'F1':(55,74,0),'RV2':(75,75,0),
 'U1':(53,95.08,90),'R5':(60,100,0),'C3':(80,100,0),
 'R1':(85,62,0),'RV1':(102,62,0),'C1':(98,73,0),
 'R2':(90,80,0),'C2':(98,86,0),'D1':(81,81,180),
 'R3':(70,79.3,270),'R4':(76,96.16,90),
}
for ref,(x,y,a) in placement.items():
    f=fps[ref];f.SetOrientationDegrees(a);f.SetPosition(xy(x,y))
    r=f.Reference();r.SetVisible(not ref.startswith('H'));r.SetTextSize(xy(1,1));r.SetTextThickness(p.FromMM(.15));r.SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T));r.SetLayer(p.F_SilkS)
    r.SetPosition(xy(x+3,y-3))
for ref,pos in {'J1':(57.54,55.1),'J2':(76.54,55.1),'RV1':(107,53.8),'U1':(48,98.5),'C1':(105.5,69.3),'C2':(105.5,82.3),'C3':(87.5,96.4),'R1':(90.08,59.4),'R2':(95.08,77.3),'D1':(83.5,78.8),'R3':(66.6,83.65),'R4':(79,91.08),'F1':(57.54,70.5),'RV2':(77.5,71.5),'R5':(67.62,96.8)}.items():fps[ref].Reference().SetPosition(xy(*pos))

nets={}
for name,net in sch['nets'].items():
    netname='/'+name; ni=p.NETINFO_ITEM(b,netname);b.Add(ni);nets[name]=ni
    for pin in net['pins']:
        f=fps[pin['component']]
        for d in f.Pads():
            if d.GetNumber()==pin['pin_number']:d.SetNet(ni)

def route(net,points,layer='F.Cu',width=.8):
    for a,c in zip(points,points[1:]):
        if a==c:continue
        t=p.PCB_TRACK(b);t.SetStart(xy(*a));t.SetEnd(xy(*c));t.SetWidth(p.FromMM(width));t.SetLayer(p.F_Cu if layer=='F.Cu' else p.B_Cu);t.SetNet(nets[net]);b.Add(t)

route('AC_LINE_IN',[(55,62),(55,74)],width=3)
route('AC_NEUTRAL',[(60.08,62),(65.08,67),(84.08,67),(79.08,62)],'B.Cu',3)
route('AC_NEUTRAL',[(80,76.9),(84.08,72.82),(84.08,67)],'B.Cu',3)
route('AC_HOT',[(60.08,74),(60.08,78),(59.08,79),(48,79),(48,95.08),(53,95.08)],'B.Cu',3)
route('AC_HOT',[(60.08,74),(74,74),(75,75)],'B.Cu',3)
route('AC_HOT',[(53,95.08),(53,104.5),(113,104.5),(113,73)],'B.Cu',3)
route('AC_HOT',[(95,100),(99.5,104.5)],'B.Cu',.8)
route('AC_HOT',[(76,86),(81,91),(113,91)],'B.Cu',.8)
route('LOAD_SW',[(74,62),(71,65),(71,70),(58,83),(58,91.54),(57,92.54)],width=3)
route('LOAD_SW',[(74,62),(74,55),(82,55),(85,58),(85,62)],width=.8)
route('LOAD_SW',[(57,92.54),(58,93.54),(58,98),(60,100)],width=3)
route('POT_TOP',[(95.16,62),(102,62)])
route('VC1',[(107,57),(112,62)])
route('VC1',[(107,57),(100,57),(98,59),(98,73)],'B.Cu')
route('VC1',[(98,73),(95,76),(90,76),(90,80)],'B.Cu')
route('VC2',[(100.16,80),(100.16,83.84),(98,86)])
route('VC2',[(81,81),(84,84),(96,84),(98,86)],'B.Cu')
route('DIAC_OUT',[(73.38,81),(71.68,79.3),(70,79.3)])
route('GATE',[(70,92),(62,84),(59,84),(53,90)],'B.Cu')
route('GATE',[(76,96.16),(76,95),(73,92),(70,92)],'B.Cu')
route('SNUB_MID',[(75.24,100),(80,100)],width=1.2)

# Symmetric 80 x 70mm outline, 3mm corner radii.
for a,c in [((45,40),(119,40)),((122,43),(122,107)),((119,110),(45,110)),((42,107),(42,43))]:shape(b,a,c,p.Edge_Cuts,.05)
for a,m,c in [((119,40),(121.12132,40.87868),(122,43)),((122,107),(121.12132,109.12132),(119,110)),((45,110),(42.87868,109.12132),(42,107)),((42,43),(42.87868,40.87868),(45,40))]:
    s=p.PCB_SHAPE(b);s.SetShape(p.SHAPE_T_ARC);s.SetArcGeometry(xy(*a),xy(*m),xy(*c));s.SetLayer(p.Edge_Cuts);s.SetWidth(p.FromMM(.05));b.Add(s)
def text(txt,pos,size=1,layer=p.F_SilkS):
    t=p.PCB_TEXT(b);t.SetText(txt);t.SetPosition(xy(*pos));t.SetTextSize(xy(size,size));t.SetTextThickness(p.FromMM(.15 if size>=1 else .12));t.SetLayer(layer);t.SetMirrored(layer==p.B_SilkS);b.Add(t)
text('DIMMER AC 120 V / 60 Hz - REV 2.1',(82,49.4),1.2)
text('EL-4702 Procesamiento Electrónico de Potencia',(82,51.4),.9)
text('ENTRADA L / N',(57.54,53.6),.9)
text('SALIDA L / N',(76.54,53.6),.9)
text('L',(55,68.6),.9);text('N',(60.08,68.6),.9)
text('L',(74,68.6),.9);text('N',(79.08,68.6),.9)
text('PELIGRO 120 VAC - SIN AISLAMIENTO',(82,107.8),1)
text('DISIPADOR',(46,87),.9,p.Cmts_User)
rect(b,(42,81),(49.3,99),p.Cmts_User,.15)
text('U1: formar A2 +4 mm. Ver informe antes de fabricar.',(82,101),1,p.B_SilkS)
text('Maickol A. Fernández Obando / Vladimir Morera González',(82,70),1,p.B_SilkS)
text('Jordi Pérez Barquero / Pablo José Navarro Robles',(82,72.5),1,p.B_SilkS)
text('Vrms(α) = Vin · √(1 - α/π + sin(2α)/(2π))',(82,78),1,p.B_SilkS)
text('Toda la red RC y el ajuste RV1 están a potencial de red.',(82,82),1,p.B_SilkS)
title=b.GetTitleBlock();title.SetTitle('Dimmer AC - PCB optimizada');title.SetRevision('2.1');title.SetDate('2026-11-11')
b.SetCopperLayerCount(2);b.BuildConnectivity()
p.SaveBoard(str(K/'Dimmer.kicad_pcb'),b)
boardfile=K/'Dimmer.kicad_pcb'
s=boardfile.read_text()
for new,oldid in uuidmap.items():s=s.replace(new,oldid)
boardfile.write_text(s)
print('Saved 80 x 70mm, 15 electrical parts + 4 board-only M3 holes.')
