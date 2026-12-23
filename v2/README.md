# Versión 2 · dimmer en una sola placa

Regulador de luz para la red de 120 V. Entrega de **20 a 265 W a una carga de 300 W** con una
perilla, sin microcontrolador ni ajustes internos.

| Carpeta | Contenido |
| --- | --- |
| [`validacion/`](validacion/README.md) | Simulación en ngspice, 792 comprobaciones |
| [`PCB/`](PCB/README.md) | Esquemático, placa de 64 × 50 mm, BOM de LCSC y gerbers |
| [`3D/`](3D/README.md) | Carcasa para imprimir, de 75 × 85 × 47 mm |
| [`paper/`](paper/Dimmer_v2.pdf) | Artículo en formato IEEE |

## Cómo funciona

1. **Protección.** F1 corta ante un cortocircuito y RV2 absorbe los picos de la red.
2. **Retardo.** En cada semiciclo, C1 se carga a través de R1 y la perilla RV1. Con menos
   resistencia se carga antes.
3. **Segunda red RC.** R2 y C2 repiten el retardo, y C1 repone la carga que C2 pierde en cada
   disparo. Así la lámpara enciende y se apaga en el mismo punto de la perilla.
4. **Disparo.** Cuando C2 llega a unos 32 V, el DIAC D1 conduce y envía un pulso a la compuerta del
   TRIAC. R3 limita ese pulso y R4 evita disparos por ruido.
5. **Conmutación.** U1 conduce hasta que la corriente pasa por cero. R5 y C3 (*snubber*) frenan la
   subida de tensión para que los motores no lo vuelvan a encender.

## Especificaciones (simuladas)

| | |
| --- | --- |
| Red | 120 V, 60 Hz (108 a 132 V) |
| Carga | 15 a 300 W, 2,5 A |
| Tensión en la carga | 31 a 113 V eficaces |
| Tipo de carga | Lámparas incandescentes y halógenas, calefactores, motores universales y LED *dimmable* que sumen 15 W o más |
| Fusible | 3,15 A retardado, 5 × 20 mm |
| Al mínimo | La carga queda con 31 V: **no tiene posición de apagado** |
| Temperatura del TRIAC a 300 W | 100 °C a 25 °C de ambiente, dentro de la carcasa |

Para apagar la carga hay que desenchufar el dimmer o usar un interruptor aparte.

No sirve para fuentes conmutadas, lámparas fluorescentes ni motores de arranque por condensador.

Todo es simulación. Falta fabricar la placa, medirla e imprimir la carcasa.
