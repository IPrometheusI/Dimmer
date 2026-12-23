# PCB del dimmer · revisión 3.0

Placa de dos capas, 64 × 50 mm, con todas las piezas de inserción. KiCad 10.

> **Peligro: toda la placa está unida a la red de 120 V**, también el potenciómetro y J3.
> Desenchufe antes de tocarla y úsela solo dentro de la [carcasa](../3D/README.md).

![Placa](docs/render_3d.png)

| Archivo | Contenido |
| --- | --- |
| [`dimmer.kicad_sch`](dimmer.kicad_sch) · [PDF](docs/esquematico.pdf) | Esquemático |
| [`dimmer.kicad_pcb`](dimmer.kicad_pcb) · [STEP](docs/dimmer.step) | Placa |
| [`BOM/BOM_LCSC.csv`](BOM/BOM_LCSC.csv) | Lista de compra con códigos, existencias y precios de LCSC |
| [`fabricacion/`](fabricacion/README.md) | Gerbers para JLCPCB |

## Verificación

- Revisión eléctrica (ERC): 0 errores y 0 advertencias.
- Reglas de fabricación de JLCPCB (DRC): 0 errores. Quedan 13 avisos de serigrafía, casi todos por
  el borde de las borneras y los rótulos vecinos.
- Paridad entre esquemático y placa: sin diferencias.
- Las conexiones coinciden con las del circuito simulado ([ensayo `kicad`](../validacion/README.md)).
- 1,6 mm como mínimo entre conductores de redes distintas.
- Pistas de 3 mm para la corriente de la carga y de 2,4 mm o más para la tierra de protección.

## Cambios respecto a la revisión 2.2

| | Revisión 2.2 | Revisión 3.0 |
| --- | --- | --- |
| Tamaño | 70 × 55 mm | **64 × 50 mm** |
| Tierra de protección | No llegaba a la carga | Pasa de J1 a J2 y al disipador |
| Disipador | Pendiente | En la placa, con huella propia |
| Pata A2 del TRIAC | Doblada 4 mm | Doblada 3 mm |
| Piezas | Mouser | **LCSC** |

## Conexiones

| Conector | Uso |
| --- | --- |
| J1 | Red de 120 V: `L`, `N` y `PE` |
| J2 | Carga de hasta 300 W: `PE`, `N` y `CARGA` |
| J3 | Potenciómetro: 1 a las patas 1 y 2, 2 a la pata 3. Así la luz sube al girar a la derecha |

`L` y `N` no se pueden intercambiar: el fusible y el TRIAC van en la fase.

## Lista de compra

16 referencias de LCSC, todas con existencias el 23 de diciembre de 2026. Las piezas de una placa
suman **7,74 USD**, de los que 4,03 son del potenciómetro; con las cantidades mínimas de LCSC el
pedido es de 15,47 USD, sin envío. Para actualizar precios y existencias:

```sh
python3 BOM/bom_lcsc.py --live
```

Del potenciómetro quedaban 14 unidades y del fusible 55. En la columna `Nota` del BOM hay
alternativas para los dos. Los tornillos y los insertos están en la
[carcasa](../3D/README.md#armado).

## Armado

1. Soldar de menor a mayor altura: resistencias, D1, condensadores, varistor, borneras y
   portafusible. D1 no tiene polaridad.
2. Doblar la pata central de U1 (A2) **3 mm hacia el frente**, sujetándola con una pinza junto al
   cuerpo para no forzarlo.
3. Poner pasta térmica y atornillar U1 al disipador con un M3 × 8. No hace falta aislante: la
   pestaña del BTA08 ya está aislada. **No sirve un BTB08**, que la tiene unida a la red.
4. Soldar el disipador y después las patas de U1.
5. Cortar todas las patas a 3 mm o menos por debajo de la placa.
6. Poner el fusible de 3,15 A retardado y su tapa.
7. Limpiar los restos de fundente, sobre todo entre las patas de U1.

| Valor | Referencias | | Valor | Referencias |
| --- | --- | --- | --- | --- |
| 10 kΩ | R1 | | 100 Ω, 1 W | R5 |
| 39 kΩ | R2 | | 47 nF X2 | C1, C2 |
| 100 Ω | R3 | | 100 nF X2 | C3 |
| 1 kΩ | R4 | | | |

## Primer encendido

Sin enchufar, con el fusible puesto y sin carga:

| Medida | Valor esperado |
| --- | --- |
| Entre `L` y `N` de J1 | más de 1 MΩ |
| Entre `L` o `N` y `PE` | más de 1 MΩ |
| Entre `PE` de J1, `PE` de J2 y el disipador | menos de 1 Ω |
| Entre 1 y 2 de J3, al girar la perilla | de 100 kΩ a cerca de 0 Ω |

Después, con la carcasa cerrada, probar con una lámpara incandescente de 40 a 60 W en una toma con
interruptor diferencial. La luz debe subir de forma continua al girar a la derecha. No medir con un
osciloscopio conectado a tierra: provoca un cortocircuito.
