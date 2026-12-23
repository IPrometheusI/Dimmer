#!/usr/bin/env python3
"""Simple dimensioned VRML envelopes; not manufacturer CAD or a fit certification."""
from pathlib import Path
from math import sqrt, acos, cos, sin, pi
K=Path(__file__).resolve().parents[1]/'KiCad/3dmodels'
HEAD='#VRML V2.0 utf8\n# Millimetres; representative envelope derived from the cited datasheet.\n'
def box(pos,size,color):
    return f'Transform {{ translation {" ".join(map(str,pos))} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {color} }} }} geometry Box {{ size {" ".join(map(str,size))} }} }} ] }}\n'
def cylinder(pos,r,h,color):
    # KiCad's VRML loader consumes face meshes consistently across versions.
    n=64
    pts=[(r*cos(2*pi*i/n),y,r*sin(2*pi*i/n)) for y in [-h/2,h/2] for i in range(n)]
    faces=[list(range(n)),list(range(2*n-1,n-1,-1))]
    faces += [[i,n+i,n+(i+1)%n,(i+1)%n] for i in range(n)]
    points=', '.join(' '.join(map(str,p)) for p in pts)
    indices=', '.join(' '.join(map(str,f+[-1])) for f in faces)
    return f'Transform {{ translation {" ".join(map(str,pos))} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {color} }} }} geometry IndexedFaceSet {{ coord Coordinate {{ point [ {points} ] }} coordIndex [ {indices} ] creaseAngle 0.3 }} }} ] }}\n'
def lead(a,b,size=.65):
    # Box's local +Y follows the lead; xz rotation axis = Y cross direction.
    v=[y-x for x,y in zip(a,b)];L=sqrt(sum(x*x for x in v));axis=[v[2],0,-v[0]]
    norm=sqrt(sum(x*x for x in axis));axis=[x/norm for x in axis] if norm else [1,0,0]
    angle=acos(v[1]/L);mid=[(x+y)/2 for x,y in zip(a,b)]
    inner=box((0,0,0),(size,L,size),'.65 .65 .65')
    return f'Transform {{ translation {" ".join(map(str,mid))} rotation {" ".join(map(str,axis))} {angle} children [ {inner} ] }}\n'

# PTN15-A: outer terminals 10mm apart; wiper 5mm to rear; 15mm disc,
# 5.6mm depth, body lower edge 4mm over PCB. Datasheet p3.
s=HEAD
s+=cylinder((5,2.5,11.5),7.5,5.6,'.08 .08 .08')
s+=cylinder((5,-.34,11.5),5.7,.12,'.72 .72 .72')
s+=cylinder((5,-.43,11.5),2.1,.15,'.08 .08 .08')
for x,y in [(0,0),(5,5),(10,0)]:s+=lead((x,y,-3.8),(x,y,5.5),.65)
(K/'PTN15_A_envolvente.wrl').write_text(s)

# BTA08 TO220AB: body envelope; center lead A2 staggered 4mm.
# Package dimensions DS2114 p10-11. Tab hole is represented on silk/fab;
# this deliberately simple envelope cannot validate screw/heatsink fit.
s=HEAD
s+=box((2.54,1.05,8.5),(10.4,4.6,10),'.08 .08 .08')
s+=box((2.54,3.0,16),(10.4,.7,5.9),'.53 .53 .53')
for x in [0,5.08]:s+=lead((x,0,-3.8),(x,0,4),.75)
s+=lead((2.54,-4,-3.8),(2.54,-4,1),.75)
s+=lead((2.54,-4,1),(2.54,0,3),.75)
s+=lead((2.54,0,3),(2.54,0,4),.75)
(K/'BTA08_escalonado_envolvente.wrl').write_text(s)

for pitch,length,diameter,color,name in [
    (12.7,9.5,3.6,'.12 .35 .55','MFR50_envolvente.wrl'),
    (15.24,11.1,4.0,'.23 .36 .24','SPR1_envolvente.wrl'),
]:
    z=diameter/2+.5
    body=cylinder((0,0,0),diameter/2,length,color)
    s=HEAD+f'Transform {{ translation {pitch/2} 0 {z} rotation 0 0 1 1.5707963267948966 children [ {body} ] }}\n'
    for x,end in [(0,(pitch-length)/2),(pitch,(pitch+length)/2)]:
        s+=lead((x,0,-3.8),(x,0,z),.65 if pitch==12.7 else .8)
        s+=lead((x,0,z),(end,0,z),.65 if pitch==12.7 else .8)
    (K/name).write_text(s)
print('Representative envelopes generated; original vendor STEP files preserved.')
