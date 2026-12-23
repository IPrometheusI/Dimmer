# Auditoría de PCB Dimmer — revisión 2.2

Fecha: 11 de noviembre de 2026. KiCad 10.0.1. Fuentes activas en `KiCad/`.

**Layout compactado y comprobaciones estáticas terminadas. La aptitud del potenciómetro de panel, la disipación y el montaje físico de U1 siguen pendientes; esta revisión no libera el conjunto para conexión a red.**

## Dimensiones y acceso al cableado

| Magnitud | Original | Rev. 2.1 | Rev. 2.2 actual |
|---|---:|---:|---:|
| Placa | 100 × 84 mm | 80 × 70 mm | **70 × 55 mm** |
| Rectángulo exterior | 8400 mm² | 5600 mm² | **3850 mm²** |
| Reducción frente al original | — | 33,33 % | **54,17 %** |
| Reducción frente a Rev. 2.1 | — | — | **31,25 %** |
| Pistas totales | 434,07 mm | 442,52 mm | 419,25 mm |
| Longitud GATE | 41,92 mm | 31,20 mm | 32,19 mm |
| Vías | 0 | 0 | 0 |

J1 y J2 están alineadas en el borde superior, con la cara de entrada de cables a **0,4 mm del borde** y orientada hacia afuera. J3 está en el lateral derecho con el mismo margen. Los tornillos se acceden desde arriba. Se comprobó la cara de cable contra el STEP, sus aberturas y las transformaciones reales de la exportación VRML de KiCad; no se dedujo la orientación solamente del rectángulo de la huella. Evidencia: [modelo_borneras.json](Auditoria/2026-11-11/bordes/modelo_borneras.json) y [vista exterior](Auditoria/2026-11-11/bordes/3d_cables.png).

Los cuatro agujeros M3 de Ø3,2 mm forman una retícula simétrica de **60 × 45 mm**, con centros a 5 mm de cada borde. Esquinas con radio de 3 mm. Se mantuvo el título al pie y la retirada del rótulo del curso que tenía la copia recibida; el logotipo original y los nombres se conservan en el reverso. Las posiciones de las borneras responden al paso y a las redes reales; no se fuerza simetría visual a costa del cableado.

## Cableado de las borneras y del pote

| Conector | Terminal 1 | Terminal 2 | Ubicación y acceso |
|---|---|---|---|
| J1 ENTRADA | L, AC_LINE_IN | N, AC_NEUTRAL | Borde superior; N a la izquierda y L a la derecha en vista superior |
| J2 SALIDA | L regulada, LOAD_SW | N, AC_NEUTRAL | Borde superior; mismo orden físico que J1 |
| J3 RV1 | POT_TOP → terminal 1 del pote | VC1 → cursor 2 unido al 3 en el pote | Lateral derecho; en vista superior, 2+3 arriba y 1 abajo |

RV1 pasa a **montaje en panel**, como el de la foto del usuario. Se conserva en el esquemático y en la BOM con `on_board=no`; se retira su huella de la PCB y se añade J3, del mismo modelo TB009-508-02BE que las otras dos borneras. La unión de cursor y terminal 3 se realiza en el propio potenciómetro, de modo que solo necesita dos cables. La numeración real del pote debe comprobarse antes de cablear: la foto no identifica por sí sola sus terminales.

Se conserva el circuito de fase protegida: `J1.1 → F1 → A1 de U1`, `A2 → J2.1`, neutro directo entre J1.2 y J2.2. RC y snubber siguen entre A2 y A1. El snubber permite corriente residual en bloqueo; la salida no actúa como seccionador. El cableado externo del ajuste queda a potencial de red y sus parásitos no están modelados.

## Correcciones adicionales

- Se ajustó la envolvente local de las borneras al STEP y al plano: frente de cables en Y local +4,9 mm y parte posterior en −5,6 mm. Taladros de 1,6 mm y paso de 5,08 mm conservados.
- Se encontraron pads THT sin aperturas de máscara. Se habilitaron **F.Mask y B.Mask en los 31 pads eléctricos**, también en las copias de biblioteca local, y se volvió a ejecutar DRC con esas aperturas reales. Se recolocó la serigrafía afectada.
- Se rerutearon las dos capas sin vías, conservando separación mínima de cobre de **1,6 mm** y distancia al borde de **1 mm**. Las rutas principales de carga usan 3 mm; las derivaciones RC/compuerta 0,8 mm. La derivación al MOV y el enlace del snubber usan 1,2 mm.
- Se conservan las correcciones anteriores de F1, MOV, R3, R5 y U1. U1 sigue usando la huella escalonada de A2: **requiere formado físico de la patilla central 4 mm**, no es un TO-220 de inserción directa.
- Se retiró la selección PTN15 y sus datos comerciales de RV1; no se atribuyó un MPN ni potencia inventados al pote genérico del kit.

## Potenciómetro encontrado en CRCibernética

La opción del estilo solicitado es el **100 kΩ lineal del [Potentiometer Kit with Caps](https://crcibernetica.com/potentiometer-kit-with-caps/)**, SKU COM-CB5005. Consulta directa con curl del 11 de noviembre de 2026: **US$12,95 + IVA por kit, en stock**, sin cantidad numérica publicada. Incluye otros valores, perillas, tuercas y arandelas; la etiqueta identifica la familia WH148 y cinco piezas de 100 kΩ. No se realizó compra.

**Es un candidato, no un componente eléctricamente aprobado para este dimmer.** La página no publica potencia, corriente de cursor ni aislamiento entre pista, carcasa y eje. Declara «150 V AC / 20 V DC», dato ambiguo que no basta para validar el uso a red ni el mando metálico. El otro producto encontrado es un módulo de 20 kΩ/5 V y no sustituye RV1.

Precios, enlaces, existencias, especificaciones y huecos están en [OPCIONES_POTENCIOMETRO_PANEL.md](Compras/OPCIONES_POTENCIOMETRO_PANEL.md); HTML y foto del vendedor archivados allí. Los precios y stocks históricos de los demás componentes no se han actualizado y no son cotización de compra.

## Verificaciones de esta revisión

| Comprobación sobre las fuentes finales | Resultado |
|---|---|
| ERC nativo, errores y advertencias | **0** |
| DRC nativo, errores y advertencias | **0** |
| Pads sin conectar | **0** |
| Discrepancias nativas PCB–esquemático | **0** |
| Terminales de esquemático cotejados por red | **34**, incluidos los 3 de RV1 externo |
| Pads eléctricos de PCB cotejados | **31**; ambos lados con apertura de máscara |
| Exclusiones DRC añadidas | **0**; lista de exclusiones vacía |
| Orientación y margen de las 3 borneras | Exterior, **0,4 mm** |
| Agujeros y dimensiones | Retícula 60 × 45 mm; placa 70 × 55 mm |

Informes: [ERC](Auditoria/2026-11-11/bordes/erc.rpt), [DRC y correspondencia](Auditoria/2026-11-11/bordes/drc.rpt), [verificación independiente de pads/máscaras/medidas y hashes](Auditoria/2026-11-11/bordes/verificacion.json). Se inspeccionaron las vistas [superior](Auditoria/2026-11-11/bordes/3d.png), [isométrica](Auditoria/2026-11-11/bordes/3d_iso.png), [acceso exterior](Auditoria/2026-11-11/bordes/3d_cables.png), [capas](Auditoria/2026-11-11/bordes/placa.png), [reverso](Auditoria/2026-11-11/bordes/reverso.png) y [esquemático](Auditoria/2026-11-11/bordes/esquema.png).

El analizador cruzado emite XV-001 por ausencia de RV1 en PCB: es un falso positivo de ese analizador al no filtrar `on_board=no`. El cotejo nativo y la comprobación explícita de los 31 pads no encuentran discrepancias. No se eliminó el aviso del archivo bruto.

EMC se volvió a ejecutar sobre Rev. 2.2: nueve avisos. Las reglas de GND, desacoplo DC de U1 y stitching no representan esta topología de TRIAC sin fuente DC ni tierra aislada. La distancia del MOV a la entrada y la ausencia de filtrado específico quedan para revisión de sobretensiones y emisiones; no se toma la puntuación automática como certificación. Permanecen los checks ignorados heredados que enumeran ERC/DRC; no se deshabilitaron reglas adicionales para compactar la placa.

## Pendientes antes de fabricar y conectar a red

| Prioridad | Pendiente y evidencia |
|---|---|
| Alta | **Calificar RV1:** potencia por sección de pista como reóstato, corriente de cursor, tensión y aislamiento de mando/panel. Un cuerpo metálico con tuerca no demuestra aptitud para red. |
| Alta | **Disipador U1:** el cálculo previo con datos ST da unos 5,08 W a 5 A sinusoidales. Para Ta=40 °C, Tj objetivo=105 °C e interfaz supuesta de 1 K/W, la estimación pide ≤9,3 K/W. Falta elegir y ensayar el conjunto; el disipador no está incluido en los 70 × 55 mm de PCB. |
| Alta, mecánica | **Probar el formado de A2 +4 mm**, altura, tornillo/interfaz y acceso al disipador con una pieza real. Las envolventes VRML de U1/R3/R5 son simplificadas, no prueba de ajuste. |
| Abierto | Definir corriente continua, cobre acabado, carga y coordinación de fusible/MOV. La carga histórica de 20 Ω equivale idealmente a 6 A/720 W frente a F1 de 5 A. La estimación de pista de 3 mm no garantiza esa corriente. |
| Abierto | Verificar variantes exactas de MOV/condensadores/R2, sobretensiones, fallos, aislamiento, envolvente y EMC. La regla de 1,6 mm comprobada no certifica cumplimiento para toda altitud/ambiente. |

La sensibilidad SPICE de Rev. 2.1 permanece como evidencia histórica: 15/20 casos completos; los cinco comparativos inductivos de umbral 10 mA fallaron por convergencia. Los diez casos de 35 mA terminaron con un modelo genérico. No se presenta como modelo validado de fabricante, ensayo físico ni simulación de los nuevos cables de RV1. El análisis térmico automático previo no evaluó componentes; el cálculo de U1 fue explícito. Los detalles y fuentes están en el [informe anterior conservado](Auditoria/2026-11-11/pre_borneras_borde/AUDITORIA_PCB_2_1.md).

## Fuentes, copia y reproducción

Proyecto activo: [Dimmer.kicad_pro](KiCad/Dimmer.kicad_pro), [PCB](KiCad/Dimmer.kicad_pcb), [esquemático](KiCad/Dimmer.kicad_sch). Se guardó la versión recibida con las ediciones del usuario, biblioteca y generadores en [pre_borneras_borde/](Auditoria/2026-11-11/pre_borneras_borde/). El original de 100 × 84 mm permanece en [original/](Auditoria/2026-11-11/original/). Los PDF e imágenes de `paper/` siguen correspondiendo al diseño anterior.

No se generaron Gerbers ni un pedido de fabricación. Para repetir las comprobaciones nativas:

```sh
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli sch erc --exit-code-violations -o /tmp/Dimmer_erc.rpt KiCad/Dimmer.kicad_sch
/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli pcb drc --exit-code-violations --schematic-parity -o /tmp/Dimmer_drc.rpt KiCad/Dimmer.kicad_pcb
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 tools/verificar_bordes.py
```

`verificar_bordes.py` utiliza los JSON de análisis de esta revisión; para nuevas ediciones deben regenerarse primero con `analyze_schematic.py` y `analyze_pcb.py --full`. `preparar_panel.py` y `optimizar_bordes.py` regeneran Rev. 2.2 desde la copia previa y sobrescriben las fuentes activas. No ejecutarlos tras futuras ediciones manuales sin guardarlas antes. Los generadores `preparar_revision.py`, `optimizar_pcb.py` y `calculos_auditoria.py` pertenecen a la revisión histórica 2.1.
