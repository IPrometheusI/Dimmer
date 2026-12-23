# Validación SPICE · dimmer v2 (revisión 3.0)

Ensayos en ngspice 47 del circuito completo del [esquemático](../PCB/dimmer.kicad_sch): fusible,
varistor, red RC, DIAC, TRIAC, snubber y carga.

**Resultado.** Cumplen **792 de 792** comprobaciones. De ellas, 50 confirman que el circuito
simulado y el esquemático de KiCad tienen las mismas piezas, valores y conexiones. Todo es
simulación; falta comprobarlo con la placa armada.

## Resultados

| Ensayo | Resultado (120 V, 60 Hz, 300 W) |
| --- | --- |
| Regulación | 31 a 113 V eficaces; 20 a 265 W |
| Piezas extremas (DIAC de 36 V, TRIAC duro) | enciende desde el 0 % del giro; al mover la perilla despacio, desde el 1,5 % |
| 100 placas al azar (tolerancias, DIAC, TRIAC, red de 108 a 132 V) | 6 se apagan al mínimo y todas encienden antes del 8 % del giro; máximo del 93 al 96 % de la red |
| Histéresis de la perilla | ninguna dentro del recorrido con piezas típicas; la v1 tiene 11 puntos de giro |
| Cargas inductivas (factor de potencia de 1 a 0,4) | conmuta siempre; dI/dt de 1,3 A/ms y dV/dt de 1,2 V/µs |
| Carga mínima | 15 W |
| Pulso de compuerta con el DIAC más débil | 50 mA: 5 veces la IGT del BTA08-600SW |
| Encendido con lámpara fría | 53 A de pico, 1,8 A²s (el fusible aguanta 38 A²s) |
| Impulso de 2 kV en la red | 477 V en el TRIAC, que soporta 600 V |
| Snubber | R5 disipa 0,18 W; fuga de 4,5 mA con el TRIAC apagado |
| Potenciómetro | 86 mW, de 600 mW nominales |
| TRIAC dentro de la carcasa, 300 W | disipa 1,9 W; unión a 100 °C con 25 °C de ambiente y a 115 °C con 40 °C. Con la red a 132 V y 40 °C llega a 125 °C, el máximo |

## Gráficas

<table>
  <tr>
    <td align="center" width="50%">
      <img src="../../docs/images/v2_regulacion.png" alt="Tensión en la carga según el giro de la perilla" width="420"><br>
      <sub>La v2 regula en todo el recorrido. La v1 no enciende en el primer 20 %.</sub>
    </td>
    <td align="center" width="50%">
      <img src="../../docs/images/v2_ondas.png" alt="Forma de onda en la carga al 20, 50 y 90 % del giro" width="420"><br>
      <sub>El TRIAC recorta el inicio de cada semiciclo; al girar, recorta menos.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="../../docs/images/v2_histeresis.png" alt="Histéresis de la perilla en las dos versiones" width="420"><br>
      <sub>En la v1, la lámpara enciende de golpe y se apaga en otro punto. En la v2, las dos curvas coinciden.</sub>
    </td>
    <td align="center" width="50%">
      <img src="../../docs/images/v2_tolerancias.png" alt="Tensión de 100 placas con tolerancias al azar" width="420"><br>
      <sub>El mínimo es lo que más cambia entre placas. El máximo casi no varía.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="../../docs/images/v2_inductiva.png" alt="Regulación con cargas inductivas" width="420"><br>
      <sub>Con motores y transformadores regula sin perder el control del TRIAC.</sub>
    </td>
    <td align="center" width="50%">
      <img src="../../docs/images/v2_termico.png" alt="Temperatura del TRIAC según la carga" width="420"><br>
      <sub>A 300 W y 40 °C de ambiente quedan 10 °C de margen. Con la red a 132 V, ninguno.</sub>
    </td>
  </tr>
</table>

## Qué cambió respecto a la revisión 2.2

| Cambio | Motivo |
| --- | --- |
| TRIAC BTA08-600CW → **BTA08-600SW** | El CW exige 35 mA de compuerta; con el DIAC más débil el margen baja a 1,4 |
| R1 2,2 kΩ → **10 kΩ** | Con 2,2 kΩ, la corriente en la pista del potenciómetro pasaba de su límite |
| C1 68 nF → **47 nF** y R2 22 kΩ → **39 kΩ** | Recuperan el rango bajo y evitan que alguna placa quede con un mínimo alto |
| Terminales de RV1 intercambiados | Con el cableado anterior, girar a la derecha bajaba la luz |

El costo es un máximo de 113 V en lugar de 117 V.

## Alcance de los modelos

- **Los modelos del DB3, el BTA08 y el varistor son propios.** Se ajustaron a las hojas de datos de
  ST y Dersonic, y el ensayo `modelos` lo comprueba: tensión de ruptura, salto del DIAC, caída del
  TRIAC, IGT y tensión del varistor.
- El calor usa 22 °C/W para el disipador, que es una **estimación por área**: el fabricante no da el
  dato. La carcasa se calcula cerrada, sin contar las ranuras.
- La corriente del potenciómetro se compara con el límite a 50 °C dentro de la caja, que equivale a
  300 W con unos 25 °C de ambiente.
- No se simulan el ruido de radio ni las lámparas LED. Una lámpara LED necesita decir *dimmable*.

## Reproducir

```sh
python3 validar.py             # todos los ensayos (unos 4 min); termina con error si algo no cumple
python3 validar.py regulacion  # solo los indicados
python3 graficas.py            # redibuja las gráficas con los resultados guardados
```

Requiere ngspice, numpy, KiCad 10 y, para las gráficas, matplotlib. Ensayos: `modelos`,
`regulacion`, `tolerancias`, `histeresis`, `inductiva`, `carga_minima`, `snubber`, `encendido`,
`sobretension`, `termico`, `seleccion`, `version1` y `kicad`.

| Archivo | Contenido |
| --- | --- |
| [`dimmer.inc`](dimmer.inc) | Circuito, con las referencias del esquemático |
| [`modelos.lib`](modelos.lib) | Modelos del DIAC, el TRIAC y el varistor |
| [`validar.py`](validar.py) | Ensayos y límites |
| [`graficas.py`](graficas.py) | Gráficas de este README |
| [`resultados/`](resultados/) | Un CSV por ensayo y `resumen.json` |
