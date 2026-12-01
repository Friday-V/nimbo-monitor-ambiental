# 3. Carcasa

## Archivos finales (`carcasa/final/`)

| Archivo | Qué es |
|---|---|
| `FRENTE.stl` | Chasis: cara frontal, piso y pared interna. Aquí se sujetan el Wio y todos los sensores |
| `TRASERO.stl` | Cubierta: lados, techo y espalda inclinada, con rejillas para el aire |
| `BOTONES.stl` | Funda del joystick y empujadores de los botones A, B y C |
| `nimbo_carcasa_v4.scad` | Modelo paramétrico editable en OpenSCAD, del que salieron los tres STL |

Los STL ya vienen orientados para imprimir. Medidas exteriores: 82 × 110 × 60 mm.

## Editar el modelo (OpenSCAD)

1. Abre `nimbo_carcasa_v4.scad` en [OpenSCAD](https://openscad.org).
2. La variable `pieza` elige qué se muestra: `ensamble`, `explosion`, `frente`, `trasero` o `botones`. Las medidas están al inicio, comentadas.
3. Para exportar, pon `orientar_para_imprimir = true`, elige la pieza, renderiza (F6) y exporta a STL. Desde la terminal:

```bash
openscad -o FRENTE.stl  -D 'pieza="frente"'  -D orientar_para_imprimir=true nimbo_carcasa_v4.scad
openscad -o TRASERO.stl -D 'pieza="trasero"' -D orientar_para_imprimir=true nimbo_carcasa_v4.scad
openscad -o BOTONES.stl -D 'pieza="botones"' -D orientar_para_imprimir=true nimbo_carcasa_v4.scad
```

## Imprimir

| Parámetro | Valor que usamos |
|---|---|
| Impresora | Prusa MK4S, boquilla 0.4 mm |
| Laminador | PrusaSlicer, perfil 0.20 mm SPEED |
| Relleno | 15 % |
| Soportes | Solo desde la base |
| Balsa (*raft*) | **Sí**: sin ella, las dos primeras piezas se despegaron de la cama |
| Material | PLA+ blanco para la carcasa y PLA+ rojo para los botones |

## Armar

1. Coloca el Wio Terminal a presión en sus cuatro clips (no lleva tornillos).
2. Pon el PMS5003 acostado en la base, y el SCD30 y la placa AHT21/ENS160 contra la pared perforada.
3. Acomoda la mini protoboard y el cableado.
4. Cierra con 4 tornillos M3 × 10 y coloca los botones.

## Versiones anteriores

`carcasa/historial/` guarda los modelos v1 a v3:

| Versión | Cambio principal |
|---|---|
| v1 | Primera distribución; posiciones de pantalla, joystick y botones provisionales |
| v2 | Posiciones reales tomadas del modelo oficial del Wio Terminal; funda del joystick, empujadores, micrófono y zumbador en su lugar |
| v3 | Ventana que deja ver todo el panel, más holgura para el joystick y rejillas del PMS5003 |
| v4 (final) | Geometría corregida para que el STL saliera sin errores |

Siguiente: [4. Programa de la computadora](04_programa.md).
