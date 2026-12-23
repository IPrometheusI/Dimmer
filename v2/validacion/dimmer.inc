* Dimmer v2 rev 2.3. Referencias y redes iguales a las del esquemático de KiCad.
F1 l_in l_f 17m
RV2 l_f n MOV
R1 carga pot 10k
RV1 pot vc1 50k
C1 vc1 l_f 47n
R2 vc1 vc2 39k
C2 vc2 l_f 47n
D1 vc2 trig DB3
R3 trig gate 100
R4 gate l_f 1k
U1 carga l_f gate BTA08
R5 carga snub 100
C3 snub l_f 100n
