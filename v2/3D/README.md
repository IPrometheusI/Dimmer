# Carcasa del dimmer · v2

Caja de **75,3 × 84,8 × 46,6 mm** (66 mm con la perilla) para la [placa rev 3.0](../PCB/README.md).
Son cuatro piezas impresas, sin soportes.

![Vistas de la carcasa](docs/vistas.png)

**Aún no se ha impreso.** El encaje se comprobó en Fusion con el modelo STEP de la placa.

| Archivo | Uso |
| --- | --- |
| [`dimmer_v2.f3d`](dimmer_v2.f3d) | Diseño editable de Fusion, con parámetros |
| [`dimmer_v2.step`](dimmer_v2.step) | Conjunto para otros programas CAD |
| [`stl/`](stl) | Las piezas, ya orientadas para imprimir |

## Distribución

| Lado | Qué hay |
| --- | --- |
| Arriba | Perilla con escala y ventilación sobre el disipador |
| Atrás | Entrada de la red y salida a la carga, para cables de 8 mm |
| Derecha | Ventilación en dos filas, con ranuras de 2 mm: el aire entra por la baja |
| Izquierda | Ventilación, con ranuras de 2 mm |

![Corte por el eje de la perilla](docs/corte.png)

## Seguridad

- **Ningún metal accesible toca la red.** La placa se fija con tornillos de nylon, la perilla cubre
  la tuerca y el eje del potenciómetro, y se sujeta con otro tornillo de nylon.
- Los tornillos de acero que cierran la caja van en columnas separadas de la placa.
- El disipador está a 6,5 mm de la pared y a 9 mm de la tapa.
- Una brida sujeta los dos cables por dentro: un tirón no llega a las borneras.
- El plástico impreso **no es retardante a la llama** ni está certificado. Para un uso permanente,
  conviene una caja eléctrica comercial.

## Impresión

**ABS o ASA**, capa de 0,2 mm y boquilla de 0,4 mm, 4 perímetros, sin soportes. Son unos 90 g si se
imprime todo macizo.

**No use PLA.** Con 300 W y 40 °C de ambiente, el cálculo da 67 °C en el aire de la caja y 108 °C en
el disipador. El PETG queda al límite: úselo solo hasta 200 W, donde el
cálculo da 58 °C en el aire y 84 °C en el disipador.

| Pieza | Volumen | Indicaciones |
| --- | ---: | --- |
| `base` | 30,0 cm³ | |
| `tapa` | 46,2 cm³ | La cara con los rótulos va en la cama |
| `perilla` | 8,7 cm³ | La cara con el indicador va en la cama |
| `brida` | 1,3 cm³ | Los canales de los cables van hacia arriba |

Imprima primero la `perilla` y pruébela en el potenciómetro.

## Armado

![Vista explosionada](docs/explosion.png)

| Cantidad | Fijación | Dónde va |
| ---: | --- | --- |
| 11 | Inserto ruthex RX-M3×5,7 | 4 bajo la placa, 3 bajo la brida y 4 en la tapa |
| 5 | Tornillo de **nylon** M3 × 6 alomado, kit Bovilevr 666 M3 | 4 en la placa y 1 en la perilla |
| 4 | Tornillo de botón M3 × 16 (ISO 7380), kit Fgruh 2300 M3 | Desde abajo; cierran la caja |
| 3 | Tornillo de botón M3 × 10 (ISO 7380), kit Fgruh 2300 M3 | Brida de los cables |
| 1 | Tornillo de botón M3 × 8 (ISO 7380), kit Fgruh 2300 M3 | TRIAC al disipador |

Todas salen del catálogo de fijaciones de Astra3D y están modeladas en el ensamble. **No cambie los
cinco tornillos de nylon por tornillos de acero.**

![Placa montada en la base](docs/abierta.png)

1. Ponga los insertos con el soldador a unos 250 °C, a ras del plástico.
2. Atornille la placa con los cuatro tornillos de nylon, sin apretar de más.
3. Pase los dos cables de 3 × 18 AWG, conecte las borneras y apriete la brida sobre la cubierta, no
   sobre los hilos sueltos. Deje el hilo de tierra más largo que los otros dos.
4. Suelde tres hilos de 8 cm, para 300 V o más, a las patas del potenciómetro. Una 1 y 2, y conéctelas al borne 1
   de J3; la pata 3 va al borne 2. Cubra las patas con termorretráctil.
5. Monte el potenciómetro en la tapa: el pin entra en el hueco ciego. Apriete su tuerca.
6. Cierre la tapa y ponga los cuatro M3 × 16 desde abajo.
7. Gire el eje del todo a la izquierda, ponga la perilla con la línea en `MÍN` y apriete su tornillo
   de nylon.

Para cambiar el fusible hay que **desenchufar** y abrir la tapa.

## Ajustes en Fusion

En *Modificar → Cambiar parámetros*:

| Parámetro | Valor | Cuándo cambiarlo |
| --- | --- | --- |
| `d_cable` | 8 mm | Sus cables no miden entre 7,4 y 8,4 mm |
| `d_eje` | 6,15 mm | La perilla entra muy justa o floja |
| `d_rosca` | 2,7 mm | El tornillo de nylon entra muy duro o flojo |
| `d_inserto` | 4 mm | Los insertos quedan flojos |
| `j_tapa` | 0,2 mm | La tapa no entra en la base |

## Comprobaciones

- Sin choques entre la carcasa, la placa, el potenciómetro y los tornillos. Los únicos solapes son
  los insertos en el plástico y las roscas.
- Quedan 3,4 mm entre el potenciómetro y la pieza más cercana de la placa.
- Las patas del TRIAC, el contacto con tensión más próximo a las ranuras bajas, quedan a 17 mm de ellas.
- Las patas sobresalen 1,9 mm bajo la placa y hay 5 mm hasta el piso.
- Las cuatro mallas STL están cerradas.

## Pendiente de comprobar en físico

- El ajuste de la perilla, la tapa, los insertos y la brida en su impresora.
- La altura del portafusible con su tapa: el plano solo acota la base.
- La temperatura del disipador a 300 W con la caja cerrada.
