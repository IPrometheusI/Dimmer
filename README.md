<div align="center">

# Dimmer de 120 V y 300 W

Regula la luz de una lámpara o la potencia de un calefactor con una perilla, por control de fase con
un TRIAC. El repositorio reúne dos versiones del proyecto.

![KiCad](https://img.shields.io/badge/KiCad-PCB%20rev.%203.0-314CB0?logo=kicad&logoColor=white)
![ngspice](https://img.shields.io/badge/ngspice-792%20comprobaciones-e16737)
![Autodesk Fusion](https://img.shields.io/badge/Fusion-carcasa%203D-0696D7?logo=autodesk&logoColor=white)
![Red](https://img.shields.io/badge/red-120%20V%20%C2%B7%2060%20Hz-c0392b)
![Estado](https://img.shields.io/badge/estado-v2%20simulada-yellow)
![Licencia](https://img.shields.io/badge/licencia-CC%20BY%204.0-lightgrey)

<table>
  <tr>
    <th align="center" width="50%">Versión 1</th>
    <th align="center" width="50%">Versión 2 (actual)</th>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="legacy/Paper/cmain.png" alt="Circuito de la versión 1" width="420"><br>
      <sub>Circuito del curso, simulado en Proteus</sub>
    </td>
    <td align="center" width="50%">
      <img src="v2/3D/docs/vistas.png" alt="Modelo 3D de la carcasa de la versión 2" width="420"><br>
      <sub>Una sola placa, con carcasa para imprimir en 3D</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <a href="#versión-1-diseño-del-curso"><b>Ver versión 1</b></a> ·
      <a href="legacy/">Archivos originales</a>
    </td>
    <td align="center" width="50%">
      <a href="#versión-2-dimmer-en-una-placa"><b>Ver versión 2</b></a> ·
      <a href="#resultados">Resultados</a> ·
      <a href="v2/paper/Dimmer_v2.pdf">Paper</a> ·
      <a href="v2/PCB/README.md">PCB</a> ·
      <a href="v2/3D/README.md">Diseño 3D</a> ·
      <a href="v2/validacion/README.md">Simulación</a>
    </td>
  </tr>
</table>

</div>

> **Peligro: trabaja directo con la red de 120 V.** El circuito no tiene aislamiento y una descarga
> puede ser mortal. Desenchufe antes de abrirlo y no lo use sin la carcasa cerrada.

## Principio de funcionamiento

1. La red cambia de sentido 120 veces por segundo y pasa por cero en cada cambio.
2. En cada semiciclo, un condensador se carga a través de la **perilla**.
3. Cuando llega a unos 32 V, el **DIAC** dispara el **TRIAC** y la carga recibe tensión.
4. El TRIAC se apaga solo en el siguiente cruce por cero. Cuanto antes se dispara, más potencia
   recibe la carga.

## Diferencias entre las versiones

| | Versión 1 (curso) | Versión 2 |
| --- | --- | --- |
| Zona sin efecto al inicio de la perilla | 20 % del giro | **Ninguna** con piezas típicas; menos del 8 % en 100 placas al azar |
| Histéresis entre encender y apagar | 11 puntos de giro | **Ninguna dentro del recorrido** |
| Potencia en el potenciómetro | 754 mW | **86 mW** |
| Tensión máxima en la carga | 115 V | 113 V |
| Protección | Ninguna | Fusible, varistor y tierra de protección |
| Motores y otras cargas inductivas | Sin *snubber* | Con *snubber* |
| Construcción | Simulación | Placa de dos capas con BOM y gerbers, y carcasa impresa en 3D |

Todas las cifras son de simulación, con 120 V y 60 Hz.

## Versión 1: diseño del curso

Un TRIAC BT137, un DIAC DB3 y una sola red RC. Se simuló en Proteus y no se fabricó. Tiene dos
problemas: la perilla no hace nada en el primer tramo y la lámpara enciende de golpe.

| Potencia baja | Potencia alta |
| :---: | :---: |
| ![Recorte con potencia baja](legacy/Paper/max.png) | ![Recorte con potencia alta](legacy/Paper/min.png) |

## Versión 2: dimmer en una placa

![Esquemático](docs/images/esquematico.png)

- Carga de hasta 300 W: incandescente, halógena, calefactor, motor universal o LED *dimmable*.
- Segunda red RC que elimina la histéresis.
- Fusible reemplazable, varistor y tierra de protección hasta la carga.
- TRIAC con la pestaña aislada y disipador en la placa.
- [Carcasa](v2/3D/README.md) de 75 × 85 × 47 mm, sin metal accesible unido a la red.

| Placa | Carcasa |
| :---: | :---: |
| ![Placa](v2/PCB/docs/render_3d.png) | ![Carcasa](v2/3D/docs/abierta.png) |

El funcionamiento y las especificaciones están en [`v2/`](v2/README.md).

### Resultados

Simulados en ngspice con 120 V y 300 W. Los datos de cada gráfica están en
[`v2/validacion/resultados/`](v2/validacion/resultados/).

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/v2_regulacion.png" alt="Tensión en la carga según el giro de la perilla" width="420"><br>
      <sub>La v2 regula en todo el recorrido. La v1 no enciende en el primer 20 %.</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/v2_ondas.png" alt="Forma de onda en la carga al 20, 50 y 90 % del giro" width="420"><br>
      <sub>El TRIAC recorta el inicio de cada semiciclo; al girar, recorta menos.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/v2_histeresis.png" alt="Histéresis de la perilla en las dos versiones" width="420"><br>
      <sub>En la v1, la lámpara enciende de golpe y se apaga en otro punto. En la v2, las dos curvas coinciden.</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/v2_tolerancias.png" alt="Tensión de 100 placas con tolerancias al azar" width="420"><br>
      <sub>El mínimo es lo que más cambia entre placas. El máximo casi no varía.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/images/v2_inductiva.png" alt="Regulación con cargas inductivas" width="420"><br>
      <sub>Con motores y transformadores regula sin perder el control del TRIAC.</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/images/v2_termico.png" alt="Temperatura del TRIAC según la carga" width="420"><br>
      <sub>A 300 W y 40 °C de ambiente quedan 10 °C de margen. Con la red a 132 V, ninguno.</sub>
    </td>
  </tr>
</table>

## Validación

El circuito se simuló en ngspice con [792 comprobaciones](v2/validacion/README.md): regulación,
histéresis, cargas inductivas, sobretensiones, temperatura y 100 placas con tolerancias al azar. El
programa también compara el circuito simulado con el esquemático de KiCad, para asegurar que son el
mismo.

**Falta armar la placa y medirla, e imprimir la carcasa.** Hasta entonces, las cifras son una
predicción. El diseño no tiene certificación eléctrica.

## Construirlo

1. Pedir la placa con los [gerbers](v2/PCB/fabricacion/README.md).
2. Comprar las piezas con el [BOM de LCSC](v2/PCB/BOM/BOM_LCSC.csv): 7,74 USD por placa.
3. Seguir el [orden de armado y las medidas previas](v2/PCB/README.md#armado).
4. Imprimir la [carcasa](v2/3D/README.md) en ABS o ASA: cuatro piezas, sin soportes.

## Paper

[Dimmer de 120 V y 300 W sin Histéresis con TRIAC y Red RC Doble](v2/paper/Dimmer_v2.pdf), en formato
IEEE. Se compila con [`compilar.sh`](v2/paper/compilar.sh).

## Estructura

```
legacy/   versión 1: simulación e informe originales
v2/       validacion/  PCB/  3D/  paper/
docs/     imágenes de este README
```

`KiCad/`, `Simulaciones/`, `paper/`, `Compras/`, `Auditoria/` y `tools/` pertenecen a la revisión
2.2, anterior a la actual, y se conservan sin cambios. Las hojas de datos y los modelos 3D de los
fabricantes no se incluyen en el repositorio.

## Autores

- Maickol A. Fernández Obando
- Vladimir Morera González
- Jordi Pérez Barquero
- Pablo José Navarro Robles

Escuela de Ingeniería Electrónica, Tecnológico de Costa Rica.

## Licencia

[CC BY 4.0](LICENSE).
