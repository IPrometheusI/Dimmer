# Auditoría de PCB Dimmer — revisión 2.1

Fecha: 11 de noviembre de 2026. KiCad 10.0.1. Circuito de 120 V AC, 60 Hz, sin aislamiento galvánico.

**La optimización de layout y las comprobaciones estáticas están terminadas. Quedan pendientes de resolver la disipación a plena carga, la aptitud de RV1 como reóstato y el montaje físico del TRIAC con patilla central escalonada. Esta revisión no constituye una liberación para fabricación o conexión a red.**

## Resultado y comparación

| Magnitud | Antes | Después |
|---|---:|---:|
| Dimensiones | 100 × 84 mm | 80 × 70 mm |
| Superficie del rectángulo exterior | 8400 mm² | 5600 mm², reducción del 33,3 % |
| Componentes eléctricos / agujeros M3 | 15 / 4 | 15 / 4 |
| ERC nativo | 0 | 0 |
| DRC nativo | 0 con reglas anteriores | 0 con separación mínima de 1,6 mm |
| Conexiones pendientes | 0 | 0 |
| Discrepancias PCB–esquemático | 51 de nombres/campos | 0 |
| Vías | 0 | 0 |
| Longitud total de pistas | 434,07 mm | 442,52 mm |
| Longitud de la red GATE | 41,92 mm | 31,20 mm, reducción del 25,6 % |

La reducción se concentra en superficie y recorrido de compuerta. La longitud total aumenta un 1,9 % al dar más separación a los conductores y llevar el TRIAC al borde. Los cuatro agujeros de Ø3,2 mm forman un rectángulo de 70 × 60 mm; sus centros quedan a 5 mm de cada borde. Se conservan el logotipo TEC, la identificación del curso y los nombres del equipo, estos últimos en la cara posterior.

Se guardó la versión recibida completa en [original/](Auditoria/2026-11-11/original/). No había un informe anterior de auditoría; la comparación usa esa copia y los resultados [antes/](Auditoria/2026-11-11/antes/). Los PDF e imágenes existentes en `paper/` corresponden al diseño anterior y no se han actualizado.

## Hallazgos pendientes

| Prioridad | Hallazgo y fundamento | Acción pendiente |
|---|---|---|
| Alta | U1 disipa aproximadamente 5,08 W a 5 A sinusoidales según el modelo estático de la ficha ST. Sin disipador, la extrapolación con 60 K/W supera ampliamente Tj máxima. Es una estimación, no una temperatura medida. | Elegir y comprobar el disipador, la interfaz, el montaje y la ventilación con la carga real. |
| Alta | RV1 tiene 0,2 W para la pista completa de 100 kΩ. Comparar únicamente su potencia total simulada con 0,2 W no valida el uso parcial de la pista como reóstato. | Confirmar con el fabricante la corriente de cursor y la reducción de potencia para este uso, o cambiar la selección/topología. |
| Alta, mecánica | La huella de U1 desplaza A2 4 mm para mantener separación entre redes. Requiere formar la patilla central antes del montaje. | Probar físicamente el formado, la altura y el acceso al disipador antes de fabricar. |
| Advertencia | El modelo SPICE original era de un BT137 con disparo de 10 mA; el BTA08-CW seleccionado especifica hasta 35 mA a 25 °C. | Completar validación con modelo adecuado o hardware y tolerancias/temperatura. La sensibilidad genérica añadida no sustituye esa prueba. |
| Advertencia | La carga original de 20 Ω demanda idealmente 6 A y 720 W a 120 V, frente a F1 de 5 A. | Definir corriente continua, carga, arranque y coordinación de protección. No anunciar 720 W continuos para esta configuración. |
| Advertencia | No hay comprobación física de sobretensiones, coordinación MOV–fusible, emisiones, aislamiento ni acceso del usuario al ajuste. | Validar el conjunto, incluida la envolvente. Toda la red RC y RV1 están a potencial de red. |

## Cambios implementados

- Se sustituyó la huella Bourns de RV1 por el patrón de la ficha Same Sky: terminales 1=(0,0), 2=(5,−5), 3=(10,0) mm y taladros de 1,3 mm.
- J1/J2 usan el cuerpo y taladros del TB009-508: paso de 5,08 mm, taladros de 1,6 mm y cuerpo de 10,16 × 10,5 mm. Ambas borneras comparten alineación y orden L/N.
- Se eliminó el desplazamiento espurio de 0,01 mm de una pata de F1.
- Se ajustó RV2 al patrón de 5 mm y al desplazamiento típico de terminales de 1,9 mm de la familia Bourns. El sufijo comercial `C` del MPN debe confirmarse con el proveedor; la tabla de familia no resuelve por sí sola esa variante.
- R3 se corrigió al cuerpo de la familia YAGEO MFR-50, de mayor tamaño que MFR50S; paso formado de 12,7 mm. R5 usa paso de 15,24 mm, envolvente de recubrimiento de hasta 11,1 × 4 mm y taladros de 1,1 mm para sus patas nominales de 0,8 mm.
- U1 queda orientado hacia el lateral izquierdo, con acceso para estudiar un disipador. Se agrupó su disparo y se acortó GATE.
- Se establecieron separación mínima de cobre de 1,6 mm, distancia al borde de 1 mm y separación de serigrafía de 0,15 mm. No se añadieron exclusiones DRC.
- Se sustituyeron los grandes polígonos anteriores por recorridos definidos; las rutas principales de corriente usan pistas de 3 mm. Las derivaciones RC y de compuerta son de 0,8 mm.
- Se sincronizaron nombres de red, MPN, fabricante, descripción, valor, huella y datos asociados. Los precios y existencias copiados son datos históricos, sin consulta comercial nueva. Las huellas se incluyen en la biblioteca local [Dimmer.pretty](KiCad/Dimmer.pretty/).
- Se eliminó la referencia duplicada de U1. La ecuación de Vrms y los nombres pasan a la cara posterior; se retiró de la serigrafía la fórmula de desfase de primer orden, que no describe por sí sola la red RC doble con disparo.

**Cambio eléctrico:** se pasó de conmutar el retorno neutro a conmutar la fase. J1.1 → F1 → A1 de U1; A2 → J2.1, fase regulada. J1.2 → J2.2, neutro directo. Se mantienen valores y componentes. La referencia de C1/C2/C3 y R4 pasa a fase protegida. El snubber permite corriente residual incluso en bloqueo; la salida no es un seccionador.

## Verificación de conectividad y componentes

El analizador, los archivos originales y la correspondencia nativa de KiCad se contrastaron entre sí. [calculos_auditoria.py](tools/calculos_auditoria.py) comprueba los 32 terminales eléctricos contra los pads reales, dimensiones, simetría de montaje y ausencia de exclusiones. No se encontraron diferencias finales.

| Referencia | Pad → red | Base de comprobación física |
|---|---|---|
| J1 | 1=AC_LINE_IN; 2=AC_NEUTRAL | Same Sky TB009, plano p.2; pin 1 definido por huella y rótulo |
| J2 | 1=LOAD_SW; 2=AC_NEUTRAL | Mismo plano y orden físico que J1 |
| F1 | 1=AC_LINE_IN; 2=AC_HOT | Ficha Littelfuse 392, dimensiones p.2; no polarizado |
| RV2 | 1=AC_HOT; 2=AC_NEUTRAL | Bourns MOV07D, dimensiones; no polarizado; sufijo pendiente |
| R1 | 1=LOAD_SW; 2=POT_TOP | YAGEO MFR50S; no polarizado |
| RV1 | 1=POT_TOP; 2=VC1; 3=VC1 | Same Sky PTN15 p.3; 2 es cursor, 1 inicial, 3 final |
| C1 | 1=VC1; 2=AC_HOT | Patrón de 15 mm; película no polarizada; variante exacta pendiente |
| R2 | 1=VC1; 2=VC2 | No polarizado; envolvente genérica, variante SFR25 sin ficha local |
| C2 | 1=VC2; 2=AC_HOT | Patrón de 15 mm; no polarizado; variante exacta pendiente |
| D1 | 1=VC2; 2=DIAC_OUT | Diotec DB3, DO-35 bidireccional; la marca K de la huella no implica polaridad funcional |
| R3 | 1=DIAC_OUT; 2=GATE | YAGEO MFR-50, cuerpo y terminales cotejados |
| R4 | 1=GATE; 2=AC_HOT | YAGEO MFR50S; no polarizado |
| U1 | 1=AC_HOT/A1; 2=LOAD_SW/A2; 3=GATE/G | ST DS2114 p.1 y encapsulado p.10–11; A2 formado 4 mm |
| R5 | 1=LOAD_SW; 2=SNUB_MID | KOA SPR1, cuerpo y diámetro de terminales cotejados |
| C3 | 1=SNUB_MID; 2=AC_HOT | Patrón de 15 mm; no polarizado; variante exacta pendiente |

Las comprobaciones de los condensadores, R2 y variantes sin ficha local son de consistencia y plausibilidad, no una homologación de esos MPN. La selección original de valores se conserva. Los cuatro agujeros M3 se identifican como elementos exclusivos de PCB.

## Potencia, térmica y simulación

La ruta es `L → F1 → U1 → carga → N`. MOV está entre fase protegida y neutro. RC y snubber quedan entre A2 y A1. No hay fuente DC, microcontrolador, bus digital ni barrera de aislamiento.

Para U1 se usaron Vto=0,85 V, Rd=50 mΩ, Rθja=60 K/W y Rθjc=2,5 K/W de [ST DS2114](https://www.st.com/resource/en/datasheet/bta08.pdf), tablas 4 y 5. A 5 A de seno completo, `P≈Vto·0,9003·I+Rd·I²=5,08 W`. Con ambiente de 40 °C, objetivo Tj=105 °C e interfaz supuesta de 1 K/W, resulta un disipador de aproximadamente 9,3 K/W o menor. Se necesitan margen y ensayo; la extrapolación sin disipador no predice un equilibrio físico válido.

La estimación clásica de pista externa de 3 mm, cobre de 35 µm y aumento de 10 °C da unos 5,30 A. El margen sobre 5 A es pequeño y el cobre acabado no está especificado en el proyecto. Deben definirse cobre y corriente continua y comprobarse el calentamiento; no se atribuye una capacidad garantizada a la placa.

Se ejecutó `simulate_subcircuits.py`: detectó **0 subcircuitos simulables**, por lo que no aporta validación funcional. Se añadió [una sensibilidad específica](tools/simular_auditoria.py), con el circuito real, carga de 24 Ω, L=1 µH/40 mH y umbrales genéricos de 10/35 mA. De 20 casos, 15 produjeron métricas completas y 5 comparativos inductivos de 10 mA fallaron por convergencia; sus resultados se consideran inválidos. Los diez casos de 35 mA terminaron, con rangos aproximados de salida de 30,8–115,3 V RMS resistivos y 28,9–114,3 V RMS inductivos. Son resultados de modelo conductual, sin garantía de enganche, conmutación, temperatura o tolerancias del componente real.

En esos casos, RV1 alcanza aproximadamente 0,111 W totales. Sin embargo, a 20 kΩ la potencia inductiva es 0,0737 W; la regla proporcional de sección de pista daría 0,04 W. Esto es una **inferencia de riesgo térmico**, no una curva autorizada por Same Sky. La ficha [PTN15](https://www.sameskydevices.com/product/resource/ptn15.pdf), p.1, da 0,2 W para el conjunto; falta verificar cursor y uso como reóstato. El caso de 1 Ω también es una idealización por debajo de la resistencia residual especificada y no debe interpretarse como punto físico exacto.

No se modificaron las simulaciones originales, sus modelos ni el artículo. Los nuevos cálculos y salidas están en [despues/](Auditoria/2026-11-11/despues/).

## EMC, fabricación y falsos positivos

Se ejecutaron `analyze_schematic.py`, `analyze_pcb.py --full`, `cross_analysis.py`, `analyze_emc.py`, `analyze_thermal.py`, el simulador automático y los cálculos específicos. `cross_analysis` no encontró discrepancias. Los tres hallazgos de revisión profunda, con sus cálculos y anclajes, están en [deep_review.json](Auditoria/2026-11-11/despues/deep_review.json); su validador de evidencia terminó sin cuarentenas. Esto valida la trazabilidad de los cálculos, no el comportamiento físico. El análisis térmico automático quedó **SKIPPED**, con cero componentes evaluados; se sustituyó para U1 por el cálculo explícito anterior.

El EMC automático genera avisos de falta de plano de tierra, desacoplo y stitching. Son reglas orientadas a electrónica DC/digital; en este circuito no existe GND aislada y U1 es un TRIAC, no un IC alimentado por una fuente DC. Añadir un plano o condensadores DC para satisfacerlos sería una interpretación incorrecta. No se usa su puntuación como predicción de cumplimiento. Sí permanece abierto el riesgo real de emisiones conducidas por control de fase: no hay filtro de línea dedicado y requiere medición.

El aviso automático de test points no contempla los pads THT accesibles. No se añadieron superficies expuestas adicionales a potencial de red. Las exclusiones de tipos/filtros de huella, courtyard ausente y otras reglas ya presentes en el proyecto se conservan; las distancias de cobre, cortos, patios solapados y conectividad están activas. La correspondencia exacta de las huellas locales se comprobó con DRC y revisión de pads.

Placa de dos capas y 1,6 mm de espesor; componentes THT por una cara. El acabado y peso de cobre no quedan definidos para un pedido. No se generaron Gerbers, taladros de fabricación, BOM de compra ni archivos de ensamblaje: todavía existen los pendientes eléctricos y mecánicos indicados arriba.

## Alcance y límites de evidencia

- Los PDF descargados con `curl`, sus URL y SHA-256 están en [Datasheets/manifest.json](Datasheets/manifest.json). PTN15, TB009, DB3, MOV07D, YAGEO MFR y KOA SPR quedan archivados localmente. Para ST y Littelfuse se revisó la ficha oficial por web; `curl` devolvió errores o timeout y no se creó una copia local válida.
- No se obtuvo ficha exacta local de cada condensador ni R2. No se consultó ciclo de vida o stock actual mediante APIs de distribuidores. Son huecos de esta revisión, no validaciones superadas.
- Se revisaron vistas reales de KiCad: cobre, serigrafía, esquemático y volúmenes superior/isométrico. Las nuevas envolventes VRML de RV1, U1, R3 y R5 son representaciones dimensionadas simplificadas, no CAD de fabricante ni prueba de ajuste. Los STEP recibidos se preservan. El STEP de RV1 recibido no se usa como fuente del taladrado.
- Falta validar el conjunto a tensión de red: aislamiento, envolvente, acceso al ajuste, disipador, arranque, carga inductiva, fallos de cursor, protección y EMC. El valor de 1,6 mm es una regla de diseño comprobada, no una declaración de conformidad normativa para cualquier ambiente o altitud.

## Archivos y reproducción

Abrir [KiCad/Dimmer.kicad_pro](KiCad/Dimmer.kicad_pro). Las versiones activas son [PCB](KiCad/Dimmer.kicad_pcb) y [esquemático](KiCad/Dimmer.kicad_sch). Evidencias nativas: [DRC](Auditoria/2026-11-11/despues/drc.rpt), [ERC](Auditoria/2026-11-11/despues/erc.rpt), [cálculos](Auditoria/2026-11-11/despues/calculos.json). Vistas: [superior](Auditoria/2026-11-11/despues/vistas/3d.png), [isométrica](Auditoria/2026-11-11/despues/vistas/3d_iso.png), [capas](Auditoria/2026-11-11/despues/vistas/placa.png).

Para volver a comprobar la revisión sin regenerarla:

```sh
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli sch erc -o /tmp/Dimmer_erc.rpt KiCad/Dimmer.kicad_sch
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli pcb drc --schematic-parity -o /tmp/Dimmer_drc.rpt KiCad/Dimmer.kicad_pcb
/opt/homebrew/Caskroom/miniforge/base/bin/python3.12 tools/calculos_auditoria.py
```

Los generadores `preparar_revision.py` y `optimizar_pcb.py` reconstruyen esta revisión desde la copia original; sobrescriben las fuentes activas y no deben usarse después de nuevas ediciones manuales sin guardar antes esas ediciones. El segundo se ejecuta con el Python incluido en KiCad. `modelos_representativos.py` reconstruye las envolventes 3D y `simular_auditoria.py` reproduce la sensibilidad conductual y sus límites de convergencia.
