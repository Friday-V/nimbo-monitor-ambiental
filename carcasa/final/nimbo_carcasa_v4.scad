// =====================================================================
//  NIMBO — carcasa imprimible en 3D (OpenSCAD, paramétrica)       v2
//  24-nov-2026 · Prusa MK4S, boquilla 0.4 · prueba en PLA, final PETG
//  v2: posiciones de la Wio tomadas del STEP oficial de Seeed
//      (3D_Models_of_Enclosure-WioTerminal.stp): pantalla, joystick,
//      teclas A/B/C, interruptor, microSD, USB-C, micrófono y buzzer.
// ---------------------------------------------------------------------
//  PIEZAS (variable `pieza`):
//    "frente"  = FRENTE / chasis: cara frontal + piso + pared interna.
//                Aquí se sujetan la Wio y TODOS los sensores, así que al
//                quitar el cuerpo trasero todo queda a la vista y en su lugar.
//    "trasero" = CUERPO TRASERO: cascarón (lados, techo, espalda inclinada).
//                Se desliza hacia atrás para cambiar sensores.
//    "botones" = piezas chicas: funda azul del joystick + 3 empujadores
//                para las teclas A, B, C (asoman por el techo).
//    "ensamble" / "explosion" = solo para revisar (no exportar).
//
//  EJES: X = ancho (izq→der visto de frente) · Y = fondo (frente→atrás)
//        Z = alto (base→techo). Origen: esquina frontal inferior izquierda
//        del cuerpo (las patas quedan por debajo de Z = 0).
//
//  [STEP]   = medida sacada del modelo oficial de Seeed.
//  [Medir]  = valor PROVISIONAL que no viene en el encargo ni en el STEP.
//  [Ajustar]= apriete que depende de tu impresora; se afina con la prueba PLA.
//
//  AJUSTE DE TAMAÑO: con 95 mm de alto no cabe (ver respuesta del chat).
//  El alto del cuerpo sube a 110 mm; ancho 82 y fondo 60 se conservan.
//
//  TORNILLERÍA (4 tornillos, todos M3 × 10):
//    2 × M3×10 cabeza avellanada (ISO 10642) — lados del cuerpo trasero
//        → bloques bajo la pared interna del frente.
//    2 × M3×10 cabeza redonda/allen (ISO 7380 o ISO 4762) — por debajo,
//        a través de las patas traseras → jefes del cuerpo trasero.
//    Roscan directo en el plástico (agujero piloto 2.5 mm). Si prefieres
//    insertos de latón termofijados, cambia `tornillo_piloto_d` al
//    diámetro que pida tu inserto [Medir].
//    La Wio NO lleva tornillos: va a presión con 4 clips.
//
//  EXPORTAR STL: pon `orientar_para_imprimir = true`, elige `pieza`,
//    F6 (Renderizar) y Archivo → Exportar → STL. Repite por pieza.
//    O en terminal:
//    openscad -o frente.stl  -D 'pieza="frente"'  -D orientar_para_imprimir=true nimbo_carcasa.scad
//    openscad -o trasero.stl -D 'pieza="trasero"' -D orientar_para_imprimir=true nimbo_carcasa.scad
//    openscad -o botones.stl -D 'pieza="botones"' -D orientar_para_imprimir=true nimbo_carcasa.scad
// =====================================================================

/* [Qué mostrar] */
pieza = "ensamble";            // [ensamble, explosion, frente, trasero, botones]
orientar_para_imprimir = false; // true = pieza ya acostada como va en la cama
mostrar_componentes = true;     // fantasmas de Wio y sensores (solo vista F5)
trasero_transparente = true;    // ver adentro en el ensamble

/* [Exterior] */
ancho = 82;          // ancho exterior (encargo)
alto = 110;          // alto del CUERPO sin patas. Encargo: 95 → no cabe; mínimo calculado ≈ 109.7
fondo_base = 60;     // fondo exterior abajo (encargo)
fondo_sup = 40;      // fondo exterior arriba = inclinación trasera. Decisión de diseño (la Wio con cables pide ≥ 37)
pared = 2.5;         // espesor de pared (encargo)
radio_frente = 3;    // redondeo de aristas verticales del frente (más de 3 adelgaza la unión frente/trasero)
radio_trasero = 8;   // redondeo de aristas verticales traseras
chaflan_sup = 3;     // chaflán 45° del borde del techo (un redondeo real necesitaría soportes)
chaflan_frente = 1.5;// chaflán del borde superior de la cara frontal
pata_alto = 3;       // alto de patas = rendija para la entrada de aire por la base
pata_lado = 10;      // patas cuadradas de 10 × 10

/* [Tolerancias] */
holgura = 0.25;      // juego en encajes (rango del encargo 0.2–0.3)
juego_sensor = 0.5;  // juego alrededor de sensores sueltos (PMS)

/* [Distribución interna] */
camara_sensores_alto = 43.5; // alto libre de la cámara de sensores (PMS 21 + repisa + protoboard 20)
divisor_t = 2;               // espesor de la pared interna entre cámaras
aire_techo = 0.3;            // aire entre la ceja de los empujadores y el techo

/* [Wio Terminal — cuerpo] */
wio_ancho = 72;          // (medido; coincide con Seeed)
wio_alto = 57;           // (medido)
wio_grueso = 12.3;       // [STEP] sin cables (tú mediste 12; las patitas de silicón suman 0.3)
wio_fondo_cables = 30;   // (medido) con los Dupont del conector de 40 pines
// Todas las posiciones siguientes: vista de FRENTE, origen en la esquina
// inferior izquierda del cuerpo de la Wio.

/* [Wio Terminal — pantalla] */
pant_ancho = 48.8;   // [STEP] zona iluminada (tú mediste 49)
pant_alto = 36.5;    // [STEP] zona iluminada (tú mediste 37)
pant_x = 11.6;       // [STEP] borde izq. de la zona iluminada desde el borde izq. de la Wio
pant_z = 14.1;       // [STEP] borde inf. de la zona iluminada desde el borde inf. de la Wio
// La ventana deja ver TODO el panel negro y se une con el agujero del joystick.
panel_x = [1.27, 70.73]; // [STEP] panel negro (acrílico): de izq. a der. desde el borde izq. de la Wio
panel_z = [6.72, 55.73]; // [STEP] panel negro: de abajo a arriba desde el borde inf. de la Wio
ventana_solape = 0.3;    // el marco tapa 0.3 mm de la orilla del panel para que no asome
                         // lo blanco de la Wio si la impresión se corre. 0 = exacto.
ventana_r = 1.5;         // radio de esquinas de la ventana

/* [Wio Terminal — joystick y botón azul] */
joy_x = 63.57;           // [STEP] centro del joystick desde el borde izq. de la Wio
joy_z = 6.65;            // [STEP] centro del joystick desde el borde inf. de la Wio
joy_tapa_d = 7.96;       // [STEP] diámetro del capuchón original del joystick
joy_tapa_saliente = 2.75;// [STEP] cuánto sobresale el capuchón del frente de la Wio
joy_tapa_cil = 1.9;      // [STEP] tramo cilíndrico del capuchón (donde abraza la funda)
boton_zocalo_extra = 0.1;// [Ajustar] funda sobre el capuchón: más chico = más apretado
boton_pared = 1.0;       // pared de la funda
boton_cabeza_d = 15;     // botón azul visible (más grande que el agujero del joystick)
boton_cabeza_t = 1.8;    // espesor de la cabeza
boton_separacion = 1.2;  // aire entre cabeza y frente (para inclinar y presionar)
joy_juego_lateral = 1.5; // holgura radial alrededor de la funda para mover el joystick en 4 direcciones [Ajustar]

/* [Wio Terminal — teclas A, B, C (arriba)] */
teclas_x = [12, 25, 38]; // [STEP] centros desde el borde izq. (vistos de frente)
teclas_y = 5.78;         // [STEP] centro desde la cara frontal de la Wio
tecla_largo = 7.8;       // [STEP] huella de cada tecla en X
tecla_ancho = 4.86;      // [STEP] huella de cada tecla en Y
tecla_saliente = 0.82;   // [STEP] sobresalen arriba del cuerpo de la Wio
empujador_juego = 0.3;   // juego del empujador en su agujero del techo
empujador_ceja = 1.1;    // ceja (por lado) que lo retiene bajo el techo
empujador_ceja_t = 0.8;  // espesor de la ceja
empujador_asoma = 1.2;   // cuánto asoma sobre el techo

/* [Wio Terminal — bordes] */
ranura_lat_z = [12, 47];  // [STEP] microSD (13.5–28.2) + interruptor (31.9–45.2), lado izq.
usb_pos = [36.0, 6.33];   // [STEP] centro del USB-C: x desde borde izq., y desde la cara frontal
usb_paso = [14, 9];       // [Medir] hueco en la pared interna para el conector acodado
usb_conector_alto = 15;   // [Medir] cuánto baja el conector acodado bajo la Wio (solo fantasma)
usb_cable_d = 4.5;        // [Medir] diámetro del cable USB-C (solo para la opción "base")
salida_usb = "trasera";   // [trasera, base] salida del cable: atrás abajo o por la base
usb_hueco = [16, 10];     // [Medir] agujero trasero (ancho × alto): debe pasar la cabeza del conector acodado
usb_hueco_z = 3.5;        // altura del borde inferior del agujero sobre la base del cuerpo
usb_hueco_r = 3;          // radio de esquinas

/* [Wio Terminal — micrófono y buzzer (frente, abajo del panel negro)] */
abrir_mic = true;
mic_pos = [46.09, 4.54];  // [STEP] centro del puerto del micrófono (x, z)
mic_d = 2.0;
abrir_buzzer = true;
buzzer_pos = [11.55, 3.36];// [STEP] centro de la rejilla del buzzer (4 × 2 agujeros)
buzzer_ranura = [9, 3.2]; // ranura que deja libre toda la rejilla (ancho × alto)

/* [Fijación de la Wio (encaje a presión)] */
// El STEP muestra 2 tuercas M2.5 en la espalda (x 5.5 y 66.5, z 28.5). No se usan
// todavía: la izquierda cae entre la microSD y el interruptor. Ver notas del chat.
labio_fondo = 6;          // riel lateral que centra la Wio
clip_z_izq = [1, 50];     // clips del lado izq. (fuera de la microSD y el interruptor)
clip_z_der = [10, 41];    // clips del lado der.
clip_ancho = 6;
clip_t = 1.5;             // espesor del brazo flexible
clip_gancho = 0.8;        // cuánto engancha sobre la espalda de la Wio [Ajustar]
clip_punta = 1.6;         // largo de la rampa de entrada

/* [Sensores] */
pms_med = [50, 37, 21];   // PMS5003: ancho × fondo × alto (datasheet/medido). Cara de aire al frente
// Cara de aire del PMS (50 × 21) según tu foto: ventilador (SALIDA) a la izquierda,
// ranura delgada de ENTRADA a la derecha, a media altura. Medidas por foto (±1.5 mm),
// por eso las rejillas son más grandes que las aberturas.
pms_ventilador_izq = true;          // false = el PMS va volteado (ventilador a la derecha)
pms_salida  = [11.7, 10.5, 18, 17]; // ventilador: centro x (desde borde izq. del PMS visto de frente), centro z, ancho, alto
pms_entrada = [36, 10.5, 22, 6];    // ranura de entrada: igual
scd_med = [35, 24, 7];    // SCD30 (medido); va de canto, 35 hacia atrás, 24 de alto
scd_cables = 16;          // 40 − 24: cables soldados hacia arriba (medido 35 × 40)
aht_med = [25, 35, 7];    // AHT21 + ENS160 (medido); de canto, 35 hacia atrás, 25 de alto
pcb_t = 1.6;              // [Medir] espesor de PCB de SCD30 y AHT (para las ranuras)
ranura_prof = 2;          // [Medir] cuánto entra el borde de la PCB en la ranura: debe haber ese margen libre de componentes
ranura_scd_x = 57;        // posición X de la ranura del SCD30
ranura_aht_x = 66;        // posición X de la ranura del AHT21+ENS160 (cerca de la rejilla)
proto_med = [30, 20, 10]; // ZY-55 (medido): ancho × alto × espesor, pegada de pie a la cara frontal
proto_cables = 20;        // 30 − 10: cables clavados (medido ~30)
proto_x = 3.5;            // posición X de la protoboard
repisa_t = 1.5;           // repisa que la apoya

/* [Rejillas] */
rejilla_d = 2;            // agujeros (encargo 1.5–2)
rejilla_paso = 3.5;       // paso entre agujeros
rejilla_sens_frente = [56, 6, 22, 30]; // x0, z0, ancho, alto: rejilla frontal de SCD30/AHT
rejilla_base = [56, 16, 21, 28];       // x0, y0, ancho, fondo: rejilla del piso entre patas
salida_z = [82, 100];     // tramo Z de las ranuras de salida de aire caliente (trasera alta)
entrada_baja_wio = true;  // ranuras bajas atrás para que la cámara de la Wio haga tiro
ranura_ancho = 2;         // ranuras traseras
ranura_paso = 5;
ranura_tramo = 42;        // ancho total del grupo de ranuras traseras
pasacables = [24, 8];     // paso de cables entre cámaras (rellena con espuma al final)

/* [Tornillos] */
tornillo_libre_d = 3.4;   // agujero pasante M3
tornillo_piloto_d = 2.5;  // piloto para que M3 rosque en el plástico
avellanado_d = 6.5;       // cabeza avellanada M3
cabeza_d = 6.2;           // caja para cabeza redonda M3 (bajo la pata)
cabeza_alto = 2;
bloque = 7;               // bloques de tornillo bajo la pared interna
bloque_y = 40;            // dónde empiezan (atrás de los cables de la protoboard)
tornillo_tras_x = 7;      // tornillos de abajo, desde cada lado
jefe_alto = 8;
jefe_r = 4.5;

/* [Hidden] */
$fn = 48;
e = 0.01;

// ======================= VALORES DERIVADOS ===========================
wio_x0 = (ancho - wio_ancho) / 2;                 // Wio centrada
z_div = pared + camara_sensores_alto;             // cara inferior de la pared interna
wio_z0 = z_div + divisor_t + holgura;             // la Wio se apoya en la pared interna
z_teclas = wio_z0 + wio_alto + tecla_saliente;    // punta de las teclas A, B, C
alto_minimo = z_teclas + empujador_ceja_t + aire_techo + pared;
inclin = fondo_base - fondo_sup;
cos_t = alto / sqrt(alto * alto + inclin * inclin);
ch_int = max(chaflan_sup + pared * (sqrt(2) - 2), e);
r_int = max(radio_trasero - pared, e);
function yr(z) = fondo_base - inclin * z / alto;      // cara exterior trasera
function y_int(z) = yr(z) - pared / cos_t;            // cara interior trasera
pms_x0 = pared + juego_sensor;
z_proto = pared + pms_med[2] + 0.25 + repisa_t;
tornillo_lat_y = bloque_y + bloque / 2;
tornillo_lat_z = z_div - bloque / 2;
tornillo_tras_y = y_int(pared + jefe_alto + 5) - 4;
// funda azul del joystick (coordenada local: 0 = borde de la funda, hacia afuera)
funda_d = joy_tapa_d + 2 * boton_pared;
zocalo = joy_tapa_cil - 0.1;                                  // cuánto abraza el capuchón
borde_funda = joy_tapa_saliente - zocalo;                     // distancia del borde a la cara de la Wio
cabeza_z0 = pared + boton_separacion - borde_funda;           // donde empieza la cabeza
joy_agujero_d = funda_d + 2 * joy_juego_lateral;
// empujadores de las teclas
emp_l = tecla_largo + 0.2;  emp_w = tecla_ancho + 0.2;        // vástago
emp_alto = (alto - pared - z_teclas) + pared + empujador_asoma;

// ========================== COMPROBACIONES ===========================
assert(holgura >= 0.15 && holgura <= 0.35, "holgura fuera de rango");
assert(alto >= alto_minimo, str("alto debe ser >= ", alto_minimo));
assert(wio_x0 - pared - 2 * holgura >= 1.2, "No queda espacio lateral para el riel de la Wio");
assert(pared + wio_fondo_cables + 1 <= y_int(alto - pared), "La Wio con cables no cabe arriba: sube fondo_sup");
assert(z_proto + proto_med[1] + 0.5 <= z_div, "La protoboard choca con la pared interna");
assert(pared + scd_med[1] + scd_cables + 0.5 <= z_div, "El SCD30 con cables choca con la pared interna");
assert(pared + pms_med[1] + juego_sensor + 4 <= y_int(pared + pms_med[2]), "El PMS no cabe a lo hondo");
assert(borde_funda >= 0.6, "La funda del joystick tocaría la cara de la Wio");
assert(cabeza_z0 > zocalo, "Revisa boton_separacion / medidas del capuchón");
assert(joy_agujero_d < boton_cabeza_d - 1, "La cabeza del botón no tapa el agujero");
// pared que queda entre la ventana y el micrófono (franja blanca bajo el panel)
_pared_mic = (panel_z[0] + ventana_solape) - (mic_pos[1] + mic_d / 2);
assert(!abrir_mic || _pared_mic >= 1.2, str("Queda solo ", _pared_mic, " mm entre la ventana y el micrófono"));
echo(str("NIMBO · alto mínimo del cuerpo = ", alto_minimo, " mm · alto usado = ", alto,
         " · total con patas = ", alto + pata_alto, " mm"));
usb_x_izq = wio_x0 + usb_pos[0] - usb_paso[0] / 2;
if (usb_x_izq < proto_x + proto_med[0] + 0.3)
    echo("AVISO: el conector USB-C puede rozar la protoboard; mueve proto_x o revisa usb_pos [Medir]");

// =========================== FORMA BASE ==============================
module huella(x0, x1, y0, y1, rf, rr) {
    hull() {
        translate([x0 + rf, y0 + rf]) circle(r = rf);
        translate([x1 - rf, y0 + rf]) circle(r = rf);
        translate([x0 + rr, y1 - rr]) circle(r = rr);
        translate([x1 - rr, y1 - rr]) circle(r = rr);
    }
}

// Rebanada delgada del contorno a la altura z (ox/of/orr = desfase lados/frente/atrás)
module losa(z, ox, of, orr, ins, insf, rf, rr) {
    translate([0, 0, z])
        linear_extrude(height = e)
            huella(ox + ins, ancho - ox - ins,
                   of + insf, yr(z) - orr / cos_t - ins,
                   max(rf - ins, e), max(rr - ins, e));
}

// Caja con espalda inclinada y chaflán superior, desfasada hacia adentro
module forma(ox, of, orr, ot, ch, chf, zb, rf, rr) {
    zt = alto - ot - e;
    hull() {
        losa(zb,      ox, of, orr, 0,  0,   rf, rr);
        losa(zt - ch, ox, of, orr, 0,  0,   rf, rr);
        losa(zt,      ox, of, orr, ch, chf, rf, rr);
    }
}

module exterior() forma(0, 0, 0, 0, chaflan_sup, chaflan_frente, 0, radio_frente, radio_trasero);
module hueco()    forma(pared, pared, pared, pared, ch_int, 0, -1, e, r_int);
module interior_chasis()
    forma(pared + holgura, pared - e, pared + holgura, pared + holgura, ch_int, 0, -1, e,
          max(r_int - holgura, e));

module espejo_x(m) {
    if (m) translate([ancho, 0, 0]) mirror([1, 0, 0]) children();
    else children();
}

// Óvalo alargado (estadio) centrado, largo en X, ancho en Y, alto h
module estadio(l, w, h) {
    hull() for (s = [-1, 1]) translate([s * (l - w) / 2, 0, 0]) cylinder(d = w, h = h);
}

// Prisma de sección redondeada en el plano XZ, de y0 a y1
module prisma_xz(x0, z0, w, h, r, y0, y1) {
    translate([0, y1, 0]) rotate([90, 0, 0])
        linear_extrude(height = y1 - y0)
            translate([x0, z0]) offset(r = r) offset(delta = -r) square([w, h]);
}

module rejilla_xz(x0, z0, w, h) {        // agujeros en la cara frontal
    p = rejilla_paso; pz = p * 0.866;
    for (i = [0 : floor((w - rejilla_d) / p)], j = [0 : floor((h - rejilla_d) / pz)]) {
        x = x0 + rejilla_d / 2 + i * p + (j % 2) * p / 2;
        z = z0 + rejilla_d / 2 + j * pz;
        if (x <= x0 + w - rejilla_d / 2)
            translate([x, -1, z]) rotate([-90, 0, 0])
                cylinder(d = rejilla_d, h = pared + 1 + e, $fn = 16);
    }
}

module rejilla_xy(x0, y0, w, d) {        // agujeros en el piso
    p = rejilla_paso; py = p * 0.866;
    for (i = [0 : floor((w - rejilla_d) / p)], j = [0 : floor((d - rejilla_d) / py)]) {
        x = x0 + rejilla_d / 2 + i * p + (j % 2) * p / 2;
        y = y0 + rejilla_d / 2 + j * py;
        if (x <= x0 + w - rejilla_d / 2)
            translate([x, y, -1]) cylinder(d = rejilla_d, h = pared + 1 + e, $fn = 16);
    }
}

// ============================ FRENTE =================================
module placa() intersection() {
    exterior();
    translate([-1, -1, -1]) cube([ancho + 2, pared + 1, alto + 2]);
}

module losa_interior(z0, h) intersection() {
    interior_chasis();
    translate([-1, -1, z0]) cube([ancho + 2, fondo_base + 2, h]);
}

module clip(xi, yc) {                    // brazo flexible + gancho
    translate([xi - clip_t, pared + labio_fondo - e, 0])
        cube([clip_t, yc + clip_punta - pared - labio_fondo + e, clip_ancho]);
    linear_extrude(height = clip_ancho)
        polygon([[xi - e, yc], [xi + clip_gancho, yc], [xi - e, yc + clip_punta]]);
}

module lado_wio(clips_z) {               // riel + clips del lado izquierdo
    xi = wio_x0 - holgura;               // cara que toca la Wio
    translate([pared + holgura, pared - e, wio_z0])
        cube([xi - pared - holgura, labio_fondo + e, wio_alto - 3]);
    for (cz = clips_z)
        translate([0, 0, wio_z0 + cz]) clip(xi, pared + wio_grueso + holgura);
}

module ranura_placa(xs, largo, alto_guia) { // dos costillas en piso + dos en el frente
    g = pcb_t + 2 * holgura;
    for (dx = [-1.2, g]) {
        translate([xs + dx, pared - e, pared - e]) cube([1.2, largo, ranura_prof]);
        translate([xs + dx, pared - e, pared - e]) cube([1.2, ranura_prof, alto_guia]);
    }
}

module bloque_tapa() {                   // bloque con rampa 45° (se imprime sin soporte)
    hull() {
        translate([pared + holgura, bloque_y, z_div - bloque]) cube([bloque, bloque, bloque + e]);
        translate([pared + holgura, bloque_y - bloque, z_div - e]) cube([bloque, e, e]);
    }
}

module pata() {                          // chaflán al frente para imprimir de cara
    rotate([90, 0, 90]) linear_extrude(height = pata_lado)
        polygon([[0, 0], [pata_lado, 0], [pata_lado, -pata_alto], [pata_alto, -pata_alto]]);
}
patas_pos = [[tornillo_tras_x, 10], [ancho - tornillo_tras_x, 10],
             [tornillo_tras_x, tornillo_tras_y], [ancho - tornillo_tras_x, tornillo_tras_y]];

module frente() {
    difference() {
        union() {
            placa();
            losa_interior(0, pared);                       // piso
            losa_interior(z_div, divisor_t);               // pared interna entre cámaras
            lado_wio(clip_z_izq);
            espejo_x(1) lado_wio(clip_z_der);
            // repisa de la protoboard (pegada con su adhesivo a la cara frontal)
            translate([proto_x, pared - e, pared + pms_med[2] + 0.25])
                cube([proto_med[0], 3, repisa_t]);
            // PMS5003: costilla a la derecha + 2 topes atrás (sale por la izquierda)
            translate([pms_x0 + pms_med[0] + juego_sensor, pared + 4, pared - e])
                cube([1.5, pms_med[1] - 8, 5]);
            for (px = [8, pms_med[0] - 8])
                translate([pms_x0 + px, pared + pms_med[1] + juego_sensor + 2, pared - e])
                    cylinder(d = 4, h = 5);
            // ranuras de SCD30 y AHT21+ENS160 (placas de canto, entran desde atrás)
            ranura_placa(ranura_scd_x, scd_med[0] - 5, scd_med[1] * 0.8);
            ranura_placa(ranura_aht_x, aht_med[1] - 5, aht_med[0] * 0.8);
            // bloques para los tornillos laterales
            bloque_tapa();
            espejo_x(1) bloque_tapa();
            // patas
            for (p = patas_pos) translate([p[0] - pata_lado / 2, p[1] - pata_lado / 2, 0]) pata();
        }
        // --- ventana: todo el panel negro + agujero del joystick (con holgura), unidos ---
        translate([0, pared + 1, 0]) rotate([90, 0, 0]) linear_extrude(height = pared + 2)
            union() {
                translate([wio_x0 + panel_x[0] + ventana_solape, wio_z0 + panel_z[0] + ventana_solape])
                    offset(r = ventana_r) offset(delta = -ventana_r)
                        square([panel_x[1] - panel_x[0] - 2 * ventana_solape,
                                panel_z[1] - panel_z[0] - 2 * ventana_solape]);
                translate([wio_x0 + joy_x, wio_z0 + joy_z]) circle(d = joy_agujero_d);
            }
        // --- rejillas del frente: PMS entrada / PMS salida (separadas) y sensores ---
        for (g = [pms_entrada, pms_salida]) {
            gx = pms_ventilador_izq ? g[0] : pms_med[0] - g[0];
            rejilla_xz(pms_x0 + gx - g[2] / 2, pared + g[1] - g[3] / 2, g[2], g[3]);
        }
        rejilla_xz(rejilla_sens_frente[0], rejilla_sens_frente[1],
                   rejilla_sens_frente[2], rejilla_sens_frente[3]);
        // --- rejilla de la base ---
        rejilla_xy(rejilla_base[0], rejilla_base[1], rejilla_base[2], rejilla_base[3]);
        // --- micrófono y buzzer en el frente (franja bajo el panel negro) ---
        if (abrir_mic)
            translate([wio_x0 + mic_pos[0], -1, wio_z0 + mic_pos[1]]) rotate([-90, 0, 0])
                cylinder(d = mic_d, h = pared + 1 + e, $fn = 24);
        if (abrir_buzzer)
            prisma_xz(wio_x0 + buzzer_pos[0] - buzzer_ranura[0] / 2,
                      wio_z0 + buzzer_pos[1] - buzzer_ranura[1] / 2,
                      buzzer_ranura[0], buzzer_ranura[1], buzzer_ranura[1] / 2 - e, -1, pared + e);
        // --- libera el riel izquierdo frente al interruptor y la microSD ---
        translate([pared, pared + e, wio_z0 + ranura_lat_z[0]])
            cube([wio_x0 - pared, wio_grueso + 2, ranura_lat_z[1] - ranura_lat_z[0]]);
        // --- pasos en la pared interna: conector USB-C y cables ---
        translate([usb_x_izq, pared + usb_pos[1] - usb_paso[1] / 2, z_div - 1])
            cube([usb_paso[0], usb_paso[1], divisor_t + 2]);
        translate([ancho / 2 - pasacables[0] / 2, pared + wio_fondo_cables + 1, z_div - 1])
            cube([pasacables[0], pasacables[1], divisor_t + 2]);
        // --- tornillos de abajo (atraviesan patas traseras y piso) ---
        for (x = [tornillo_tras_x, ancho - tornillo_tras_x]) {
            translate([x, tornillo_tras_y, -pata_alto - 1])
                cylinder(d = tornillo_libre_d, h = pata_alto + pared + 2);
            translate([x, tornillo_tras_y, -pata_alto - 1])
                cylinder(d = cabeza_d, h = cabeza_alto + 1);
        }
        // --- pilotos en los bloques laterales ---
        for (x = [pared + holgura - 1, ancho - pared - holgura - bloque - 1])
            translate([x, tornillo_lat_y, tornillo_lat_z]) rotate([0, 90, 0])
                cylinder(d = tornillo_piloto_d, h = bloque + 2);
        // --- salida del USB por la base (opción) ---
        if (salida_usb == "base")
            translate([wio_x0 + usb_pos[0] - (usb_cable_d + 1) / 2, y_int(0) - 12, -pata_alto - 1])
                cube([usb_cable_d + 1, 20, pared + pata_alto + 2]);
    }
}

// ========================= CUERPO TRASERO ============================
module jefe() {                          // jefe del tornillo de abajo, con rampa 45°
    x1 = tornillo_tras_x + jefe_r;
    z0 = pared + holgura;                // queda encima del piso del frente
    intersection() {
        // 1 mm adentro de la cara exterior: evita caras coincidentes (aristas raras en el STL)
        forma(1, 0, 1, 0, chaflan_sup, chaflan_frente, 0, radio_frente, radio_trasero - 1);
        hull() {
            translate([pared - 0.5, tornillo_tras_y - jefe_r, z0])
                cube([x1 - pared + 0.5, fondo_base, jefe_alto]);
            translate([pared - 0.5, tornillo_tras_y - jefe_r, z0])
                cube([0.5, fondo_base, jefe_alto + x1 - pared]);
        }
    }
}

module ranuras_traseras(zr) {
    n = floor(ranura_tramo / ranura_paso);
    x0 = ancho / 2 - n * ranura_paso / 2;
    for (i = [0 : n])
        translate([x0 + i * ranura_paso - ranura_ancho / 2, fondo_sup - 6, zr[0]])
            cube([ranura_ancho, fondo_base, zr[1] - zr[0]]);
}

module trasero() {
    difference() {
        union() {
            difference() {
                exterior();
                hueco();
                translate([-1, -1, -1]) cube([ancho + 2, pared + 1, alto + 2]);
            }
            jefe();
            espejo_x(1) jefe();
        }
        // --- ranura lateral izquierda (interruptor + microSD); el borde
        //     inferior va a 45° para que se imprima sin soporte ---
        za = wio_z0 + ranura_lat_z[0];
        zb = wio_z0 + ranura_lat_z[1];
        pr = wio_grueso + 1;
        translate([-1, 0, 0]) rotate([90, 0, 90]) linear_extrude(height = pared + 2)
            polygon([[pared - 1, za - pr - 1], [pared + pr, za], [pared + pr, zb], [pared - 1, zb]]);
        // --- teclas A, B, C: agujeros ovalados para los empujadores ---
        for (tx = teclas_x)
            translate([wio_x0 + tx, pared + teclas_y, alto - pared - 2])
                estadio(emp_l + 2 * empujador_juego, emp_w + 2 * empujador_juego, pared + 3);
        // --- salida de aire caliente (trasera alta) + entrada baja de la cámara Wio ---
        ranuras_traseras(salida_z);
        if (entrada_baja_wio) ranuras_traseras([wio_z0 + 3, wio_z0 + 11]);
        // --- salida del cable USB-C: agujero atrás abajo, cabe el conector ---
        if (salida_usb == "trasera")
            prisma_xz(ancho / 2 - usb_hueco[0] / 2, usb_hueco_z, usb_hueco[0], usb_hueco[1],
                      usb_hueco_r, fondo_base - 15, fondo_base + 1);
        // --- tornillos laterales avellanados ---
        for (m = [0, 1]) espejo_x(m)
            translate([-e, tornillo_lat_y, tornillo_lat_z]) rotate([0, 90, 0]) {
                translate([0, 0, -1]) cylinder(d = tornillo_libre_d, h = pared + 2);
                cylinder(d1 = avellanado_d, d2 = tornillo_libre_d,
                         h = (avellanado_d - tornillo_libre_d) / 2);
            }
        // --- pilotos en los jefes ---
        for (x = [tornillo_tras_x, ancho - tornillo_tras_x])
            translate([x, tornillo_tras_y, pared + holgura - 1])
                cylinder(d = tornillo_piloto_d, h = jefe_alto + 1);
    }
}

// ======================= BOTONES (piezas chicas) =====================
// Funda azul: se encaja a presión SOBRE el capuchón original del joystick,
// desde afuera, cuando la Wio ya está puesta. Local: z = 0 en el borde de la
// funda (lado Wio), +z hacia afuera.
module boton() {
    difference() {
        union() {
            cylinder(d = funda_d, h = cabeza_z0 + e);
            translate([0, 0, cabeza_z0]) hull() {
                cylinder(d = boton_cabeza_d, h = boton_cabeza_t - 0.6);
                cylinder(d = boton_cabeza_d - 1.2, h = boton_cabeza_t);
            }
        }
        translate([0, 0, -1]) cylinder(d = joy_tapa_d + boton_zocalo_extra, h = zocalo + 1);
    }
}

// Empujador de una tecla (A, B o C): la ceja queda atrapada bajo el techo,
// el vástago asoma por el agujero ovalado. Local: z = 0 apoyado en la tecla.
module empujador() {
    estadio(emp_l + 2 * empujador_ceja, emp_w + 2 * empujador_ceja, empujador_ceja_t);
    hull() {
        estadio(emp_l, emp_w, emp_alto - 0.4);
        estadio(emp_l - 0.8, emp_w - 0.8, emp_alto);
    }
}

module botones_para_imprimir() {
    translate([0, 0, cabeza_z0 + boton_cabeza_t]) rotate([180, 0, 0]) boton(); // cabeza en la cama
    for (i = [-1 : 1]) translate([i * 13, 16, 0]) empujador();                // ceja en la cama
}

// ===================== COMPONENTES (fantasmas) =======================
module componentes() {
    %translate([wio_x0, pared, wio_z0]) cube([wio_ancho, wio_grueso, wio_alto]);
    for (tx = teclas_x) %translate([wio_x0 + tx, pared + teclas_y, wio_z0 + wio_alto - 1])
        estadio(tecla_largo, tecla_ancho, tecla_saliente + 1);                    // teclas A, B, C
    %translate([wio_x0 + joy_x, pared, wio_z0 + joy_z]) rotate([90, 0, 0])
        cylinder(d = joy_tapa_d, h = joy_tapa_saliente);                         // capuchón original
    %translate([wio_x0 + 10, pared + wio_grueso, wio_z0 + 10])
        cube([wio_ancho - 20, wio_fondo_cables - wio_grueso, wio_alto - 20]);   // zona de Dupont
    %translate([pms_x0, pared, pared]) cube(pms_med);
    %translate([ranura_scd_x + holgura, pared, pared])
        cube([scd_med[2], scd_med[0], scd_med[1] + scd_cables]);
    %translate([ranura_aht_x + holgura, pared, pared]) cube([aht_med[2], aht_med[1], aht_med[0]]);
    %translate([proto_x, pared, z_proto])
        cube([proto_med[0], proto_med[2] + proto_cables, proto_med[1]]);
    %translate([usb_x_izq + 0.5, pared + usb_pos[1] - usb_paso[1] / 2 + 0.5, wio_z0 - usb_conector_alto])
        cube([usb_paso[0] - 1, usb_paso[1] - 1, usb_conector_alto]);
}

// ============================== SALIDA ===============================
if (pieza == "ensamble" || pieza == "explosion") {
    sep = (pieza == "explosion") ? 45 : 0;
    color("WhiteSmoke") frente();
    translate([0, sep, 0]) color("Gainsboro", trasero_transparente ? 0.35 : 1) trasero();
    translate([wio_x0 + joy_x, pared - borde_funda - sep / 3, wio_z0 + joy_z])
        rotate([90, 0, 0]) color("RoyalBlue") boton();
    for (tx = teclas_x) translate([wio_x0 + tx, pared + teclas_y, z_teclas + sep / 3])
        color("RoyalBlue") empujador();
    if (mostrar_componentes) componentes();
} else if (pieza == "frente") {
    if (orientar_para_imprimir) rotate([90, 0, 0]) frente();   // cara frontal sobre la cama
    else frente();
} else if (pieza == "trasero") {
    if (orientar_para_imprimir) translate([0, 0, alto]) rotate([180, 0, 0]) trasero(); // techo sobre la cama
    else trasero();
} else if (pieza == "botones") {
    botones_para_imprimir();                                    // ya van orientados
}
