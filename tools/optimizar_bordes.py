#!/usr/bin/env python3
"""Rev2.2 edge connectors, from the preserved user-edited Rev2.1. KiCad Python."""
from pathlib import Path
import json
import pcbnew as p
ROOT=Path(__file__).resolve().parents[1]; K=ROOT/'KiCad'
OUT=ROOT/'Auditoria/2026-11-11/bordes'; BASE=OUT.parent/'pre_borneras_borde'
b=p.LoadBoard(str(BASE/'Dimmer.kicad_pcb'))
def xy(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
fps={f.GetReference():f for f in b.GetFootprints()}
nets={d.GetNetname().lstrip('/'):d.GetNet() for f in fps.values() for d in f.Pads() if d.GetNetname()}
b.RemoveNative(fps.pop('RV1'))
plugin=p.PCB_IO_MGR.FindPlugin(p.PCB_IO_MGR.KICAD_SEXP)
def mask_pads(f):
    for d in f.Pads():
        layers=d.GetLayerSet();layers.AddLayer(p.F_Mask);layers.AddLayer(p.B_Mask);d.SetLayerSet(layers)
def terminal_geometry(f):
    # STEP opening vertices: raw x=0, y=2.5..8.65. In PCB coordinates
    # this is y=+4.9; the closed back is y=-5.6. Keep model/pad registration.
    f.SetOrientationDegrees(0);f.SetPosition(xy(0,0))
    for g in f.GraphicalItems():
        a=g.GetStart();c=g.GetEnd()
        if g.GetShape()==p.SHAPE_T_SEGMENT:
            g.SetStart(p.VECTOR2I(a.x,p.FromMM(3.6)));g.SetEnd(p.VECTOR2I(c.x,p.FromMM(3.6)))
        else:
            g.SetStart(p.VECTOR2I(a.x,-a.y));g.SetEnd(p.VECTOR2I(c.x,-c.y))
    f.SetLibDescription('Same Sky TB009-508-02BE; pitch5.08 drill1.60mm; body10.16x10.5mm; CABLE FACE y=+4.9mm; rear y=-5.6mm. Datasheet p2 and supplied STEP opening vertices.')
def mov_silk(f):
    f.SetOrientationDegrees(0);f.SetPosition(xy(0,0))
    for g in f.GraphicalItems():
        if g.GetLayer()!=p.F_SilkS:continue
        a=g.GetStart();c=g.GetEnd()
        dy=-.3 if p.ToMM(a.y)<0 else .3
        g.SetStart(a+xy(0,dy));g.SetEnd(c+xy(0,dy))
for src in sorted((BASE/'Dimmer.pretty').glob('*.kicad_mod')):
    lf=plugin.FootprintLoad(str(src.parent),src.stem);mask_pads(lf)
    if src.stem=='TB009_508_02':terminal_geometry(lf)
    if src.stem=='MOV07D241_P5mm':mov_silk(lf)
    plugin.FootprintSave(str(K/'Dimmer.pretty'),lf)
for ref in ['J1','J2']:terminal_geometry(fps[ref])
mov_silk(fps['RV2'])
f=plugin.FootprintLoad(str(K/'Dimmer.pretty'),'TB009_508_02')
f.SetParent(b);f.SetFPID(p.LIB_ID('Dimmer','TB009_508_02'));f.SetReference('J3');f.SetValue('RV1_PANEL')
panel=json.loads((OUT/'panel.json').read_text());f.SetPath(p.KIID_PATH(panel['j3_path']))
for k,v in {'MPN':'TB009-508-02BE','Manufacturer':'Same Sky','Mouser_PN':'490-TB009-508-02BE','Price_CRC':'','Stock':'',
            'Datasheet':'https://www.sameskydevices.com/product/resource/tb009-508.pdf',
            'Description':'Generic screw terminal, single row, 01x02, script generated (kicad-library-utils/schlib/autogen/connector/)',
            'BOM Comments':'2-pole panel potentiometer cable connection. Pin1=POT_TOP; Pin2=VC1. Live mains potential.'}.items():
    f.SetField(k,v);f.GetField(k).SetVisible(False);f.GetField(k).SetLayer(p.F_Fab)
for d in f.Pads():d.SetNet(nets['POT_TOP' if d.GetNumber()=='1' else 'VC1'])
b.Add(f);fps['J3']=f
for t in list(b.GetTracks()):b.RemoveNative(t)
for z in list(b.Zones()):b.RemoveNative(z)
logo=[d for d in b.GetDrawings() if isinstance(d,p.PCB_SHAPE) and d.GetLayer()==p.F_SilkS]
for d in list(b.GetDrawings()):
    if d not in logo:b.RemoveNative(d)
boxes=[d.GetBoundingBox() for d in logo]
cx=p.ToMM(min(d.GetLeft() for d in boxes)+max(d.GetRight() for d in boxes))/2
cy=p.ToMM(min(d.GetTop() for d in boxes)+max(d.GetBottom() for d in boxes))/2
for d in logo:
    d.Move(xy(77-cx,59.1-cy));d.Flip(xy(77,59.1),p.FLIP_DIRECTION_LEFT_RIGHT)
placement={
 'H1':(47,45,0),'H2':(107,45,0),'H3':(47,90,0),'H4':(107,90,0),
 'J1':(61,45.3,180),'J2':(79,45.3,180),'J3':(106.7,56.54,90),
 'F1':(56,58,0),'RV2':(56,67,0),'U1':(50.3,80.08,90),
 'R1':(84,54,0),'C1':(87,63,0),'R2':(87,69.5,0),'C2':(87,77,0),
 'D1':(81.5,70,180),'R3':(70,68.3,270),'R4':(78,83.46,90),
 'R5':(58,85,0),'C3':(82,87,0),
}
for ref,(x,y,a) in placement.items():
    f=fps[ref];mask_pads(f);f.SetOrientationDegrees(a);f.SetPosition(xy(x,y));f.Value().SetVisible(False)
    r=f.Reference();r.SetVisible(not ref.startswith('H'));r.SetTextSize(xy(.9,.9));r.SetTextThickness(p.FromMM(.13));r.SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T));r.SetLayer(p.F_SilkS)
for ref,pos in {'J1':(58.46,53.6),'J2':(76.46,53.6),'J3':(98.2,54.2),'F1':(58.54,55.05),'RV2':(58.5,64.8),
 'U1':(44.2,77.5),'R1':(89.08,51.4),'C1':(94.5,59.4),'R2':(92.08,67.1),'C2':(94.5,73.4),
 'D1':(77.7,67.8),'R3':(67,73.6),'R4':(80.5,78.4),'R5':(65.62,81.8),'C3':(89.5,83.5)}.items():fps[ref].Reference().SetPosition(xy(*pos))
def route(net,pts,layer='F.Cu',width=.8):
    for a,c in zip(pts,pts[1:]):
        if a==c:continue
        t=p.PCB_TRACK(b);t.SetStart(xy(*a));t.SetEnd(xy(*c));t.SetWidth(p.FromMM(width));t.SetLayer(p.F_Cu if layer=='F.Cu' else p.B_Cu);t.SetNet(nets[net]);b.Add(t)
route('AC_LINE_IN',[(61,45.3),(61,51),(56,56),(56,58)],width=3)
route('AC_NEUTRAL',[(55.92,45.3),(55.92,49),(59.92,53),(69.92,53),(73.92,49),(73.92,45.3)],'B.Cu',3)
route('AC_NEUTRAL',[(69.92,53),(68,54.92),(68,61.9),(61,68.9)],'B.Cu',1.2)
route('AC_HOT',[(61.08,58),(61.08,61.92),(56,67)],width=3)
route('AC_HOT',[(56,67),(45.5,67),(45.5,80.08),(50.3,80.08)],'B.Cu',3)
route('AC_HOT',[(50.3,80.08),(50.3,84),(58.3,92),(101.2,92),(101.2,63.8),(102,63)],'B.Cu',3)
route('AC_HOT',[(102,77),(101.2,77)],'B.Cu',3)
route('AC_HOT',[(97,87),(101.2,91.2)],'B.Cu',.8)
route('AC_HOT',[(78,73.3),(81.7,77),(81.7,82),(98,82),(102,78),(102,77)],width=.8)
route('LOAD_SW',[(79,45.3),(79,50),(65.5,63.5),(65.5,73.64),(61.6,77.54),(54.3,77.54)],width=3)
route('LOAD_SW',[(79,45.3),(79,49),(84,54)],width=.8)
route('LOAD_SW',[(54.3,77.54),(55.3,78.54),(55.3,82.3),(58,85)],width=3)
route('POT_TOP',[(94.16,54),(104.16,54),(106.7,56.54)])
route('VC1',[(106.7,51.46),(98,51.46),(98,59),(92,65),(87,65),(87,63)],'B.Cu')
route('VC1',[(87,63),(87,69.5)],'B.Cu')
route('VC2',[(97.16,69.5),(97.16,72),(92.16,77),(87,77)])
route('VC2',[(81.5,70),(83,71.5),(83,74),(86,77),(87,77)],'B.Cu')
route('DIAC_OUT',[(73.88,70),(71.7,70),(70,68.3)])
route('GATE',[(70,81),(70,80.3),(64,74.3),(51,74.3),(50.3,75)],'B.Cu')
route('GATE',[(78,83.46),(75.54,81),(70,81)],'B.Cu')
route('SNUB_MID',[(73.24,85),(75.24,87),(82,87)],width=1.2)
def shape(a,c,layer=p.Edge_Cuts,width=.05,kind=p.SHAPE_T_SEGMENT):
    s=p.PCB_SHAPE(b);s.SetShape(kind);s.SetStart(xy(*a));s.SetEnd(xy(*c));s.SetLayer(layer);s.SetWidth(p.FromMM(width));b.Add(s);return s
for a,c in [((45,40),(109,40)),((112,43),(112,92)),((109,95),(45,95)),((42,92),(42,43))]:shape(a,c)
for a,m,c in [((109,40),(111.12132,40.87868),(112,43)),((112,92),(111.12132,94.12132),(109,95)),((45,95),(42.87868,94.12132),(42,92)),((42,43),(42.87868,40.87868),(45,40))]:
    s=p.PCB_SHAPE(b);s.SetShape(p.SHAPE_T_ARC);s.SetArcGeometry(xy(*a),xy(*m),xy(*c));s.SetLayer(p.Edge_Cuts);s.SetWidth(p.FromMM(.05));b.Add(s)
def text(txt,pos,size=.85,layer=p.F_SilkS,angle=0):
    t=p.PCB_TEXT(b);t.SetText(txt);t.SetPosition(xy(*pos));t.SetTextSize(xy(size,size));t.SetTextThickness(p.FromMM(.13));t.SetLayer(layer);t.SetMirrored(layer==p.B_SilkS);t.SetTextAngle(p.EDA_ANGLE(angle,p.DEGREES_T));b.Add(t)
text('DIMMER AC 120 V / 60 Hz - REV 2.2',(77,93.5),1)
text('N',(55.92,52),.8);text('L',(61,52),.8);text('N',(73.92,52),.8);text('L',(79,52),.8)
text('ENTRADA',(51.3,46),.8,angle=90);text('SALIDA',(69.3,46),.8,angle=90)
text('RV1',(107,62),.8)
text('1',(99.2,56.54),.8);text('2+3',(98.8,51.46),.8)
text('DISIPADOR',(44.2,75),.8,p.Cmts_User,90)
shape((42,71),(46.65,83),p.Cmts_User,.15,p.SHAPE_T_RECT)
text('PELIGRO 120 VAC - SIN AISLAMIENTO',(77,43),.85,p.B_SilkS)
text('Maickol A. Fernández Obando / Vladimir Morera González',(77,55.9),.8,p.B_SilkS)
text('Jordi Pérez Barquero / Pablo José Navarro Robles',(77,64.9),.8,p.B_SilkS)
text('Vrms(alpha)=Vin sqrt(1-alpha/pi+sin(2alpha)/(2pi))',(109.4,77),.8,p.B_SilkS,90)
text('U1: formar A2 +4 mm. Ver informe.',(77,89.8),.8,p.B_SilkS)
title=b.GetTitleBlock();title.SetRevision('2.2');title.SetDate('2026-11-11');title.SetTitle('Dimmer AC - borneras al borde y pote de panel')
b.BuildConnectivity();p.SaveBoard(str(K/'Dimmer.kicad_pcb'),b)
print('Saved 70 x 55 mm; panel RV1 external; edge-facing J1/J2/J3.')
