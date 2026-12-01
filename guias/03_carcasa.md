# 3. Carcasa

**Objetivo.** Imprimir y armar la carcasa de tres piezas: el frente sostiene el Wio y los sensores, el trasero cierra con rejillas para que circule el aire, y los botones extienden A, B, C y el joystick. Medidas exteriores: 82 × 110 × 60 mm.

## Qué necesitas

- Los archivos de `carcasa/final/`: `FRENTE.stl`, `TRASERO.stl` y `BOTONES.stl`, ya orientados para imprimir, y `nimbo_carcasa_v4.scad`, el modelo editable del que salieron.
- Una impresora 3D, PLA+ y 4 tornillos M3 × 10.

## Pasos

1. **Imprimir.** Usamos una Prusa MK4S con boquilla de 0.4 mm, PrusaSlicer con el perfil 0.20 mm SPEED, relleno de 15 % y soportes solo desde la base. Activa la **balsa** (*raft*): sin ella, nuestras dos primeras piezas se despegaron de la cama. La carcasa va en PLA+ blanco y los botones en PLA+ rojo.
2. **Montar el Wio.** Colócalo a presión en sus cuatro clips; no lleva tornillos.
3. **Montar los sensores.** El PMS5003 va acostado en la base; el SCD30 y la placa AHT21/ENS160, contra la pared perforada.
4. **Acomodar el cableado** y la mini protoboard a un costado.
5. **Cerrar** con los 4 tornillos y colocar los botones.

## Editar el modelo

Abre `nimbo_carcasa_v4.scad` en [OpenSCAD](https://openscad.org). La variable `pieza` elige qué se muestra (`ensamble`, `explosion`, `frente`, `trasero` o `botones`) y las medidas están comentadas al inicio. Para exportar una pieza, pon `orientar_para_imprimir = true`, renderiza (F6) y exporta a STL. Desde la terminal:

```bash
openscad -o FRENTE.stl -D 'pieza="frente"' -D orientar_para_imprimir=true nimbo_carcasa_v4.scad
```

## Versiones anteriores

`carcasa/historial/` guarda los modelos v1 a v3. La v2 tomó las posiciones reales del modelo oficial del Wio Terminal, la v3 abrió la ventana para ver todo el panel y la v4, la final, corrigió la geometría para que el STL saliera sin errores.

Siguiente: [4. Programa de la computadora](04_programa.md).
