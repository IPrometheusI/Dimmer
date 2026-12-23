# Potenciómetro de panel para Dimmer

Consulta directa con curl: 11 de noviembre de 2026. Precios en USD, antes de IVA y envío. No se realizó compra ni contacto con la tienda.

| Opción CRCibernética | Precio | Disponibilidad directa | Ajuste al proyecto |
|---|---:|---|---|
| [Potentiometer Kit with Caps](https://crcibernetica.com/potentiometer-kit-with-caps/), SKU COM-CB5005 | US$12,95 + IVA por kit | En stock; la página actual no expone cantidad numérica | Incluye 100 kΩ; la etiqueta de la foto dice WH148 y lineales, y muestra cinco piezas de 100 kΩ. Eje estriado, tuerca, arandela y perilla del estilo solicitado. |
| [Rotary Potentiometer 20 kOhms](https://crcibernetica.com/rotary-potentiometer-20-kohms/), SKU COM-CB1673-20K | US$2,49 + IVA | En stock | Es un módulo/brick de 20 kΩ y 5 V según la ficha. No sustituye directamente RV1 de 100 kΩ. |

La opción concreta de interés es el de **100 kΩ lineal del kit COM-CB5005**. La ficha declara paso de terminales de 5 mm y agujero de panel de 7,5 mm. Su tensión máxima publicada es «150 V AC / 20 V DC»; esa combinación es ambigua y no se toma como una ficha de seguridad suficiente para red de 120 V. No indica fabricante identificable, potencia, corriente de cursor ni aislamiento entre pista, carcasa y eje. Se mantiene como **candidato pendiente de validación eléctrica**, sin inventar MPN o potencia nominal.

Montaje implementado en revisión 2.2: fijado al panel, unido a la PCB mediante una bornera de dos polos. Terminal 1 a POT_TOP; terminal 2 (cursor) unido al 3 en el propio potenciómetro y conectado a VC1. Verificar la numeración real con multímetro antes del cableado; el orden físico de las patillas no se deduce solamente de la foto. Mantener los cables cortos y con aislamiento adecuado a red. El mando y su montaje necesitan aislamiento apto para el usuario; el circuito RC queda a potencial de red.

Las capturas HTML, la foto y los datos estructurados del vendedor están en [potenciometro_panel_2026-11-11/](potenciometro_panel_2026-11-11/). Los recuentos antiguos de buscadores no se consideran inventario actual.

La PCB activa mide 70 × 55 mm. J3 queda en el borde derecho con la boca de cable a 0,4 mm del borde, orientada hacia afuera. RV1 permanece en la BOM como componente externo sin MPN aprobado; el candidato CRC requiere los datos eléctricos indicados.
