# Dibujos animados de los ejercicios

`motor.js` dibuja un cuerpo en 3D en SVG, desde varias vistas. Cada ejercicio es un fichero `ejercicios/<id>.js` que solo
dice cómo está el cuerpo al empezar y al final, qué máquina hay y qué texto sale en cada fase. Los músculos en rojo y
naranja salen solos de `vista` en `../ejercicios.json`.

## Medidas

- 100 unidades = 30 cm. Suelo: `y = 0`. `x` = hacia delante (la persona mira a la derecha), `y` = arriba, `z` = hacia
  quien mira de lado. Lado cercano `c` = derecho de la persona (z positivo); lejano `l` (z negativo).
- Brazo 100, antebrazo hasta el agarre 90, cadera a hombros 165, muslo 143, espinilla 143, tobillo a 20 del suelo.
  Hombros en z = ±62, caderas en z = ±27. De pie y recto la cadera está a `y = 304` como mucho.
- Grosor del tronco: el pecho sobresale 40 por delante de la línea de la espalda y la espalda 38 por detrás. Sentado, la
  línea de la cadera va unos 28-30 por encima del asiento; tumbado, unos 46 por encima del suelo o del banco.

## La postura (`pose`)

`pose: [inicio, final]` (el motor interpola) o `pose(p, {mezcla, dir})` con p de 0 a 1 para recorridos que no son una
línea o que son cíclicos. En la interpolación, la mano va en línea recta si usas `mano`, y en arco si usas `sup`/`ante`.

| Campo | Qué es |
|---|---|
| `cadera: [x, y]` | centro de la pelvis |
| `tronco` | grados: 0 vertical, 90 tumbado hacia delante (boca abajo), -90 boca arriba con la cabeza a la izquierda |
| `curva` | cuánto se enrolla la espalda hacia delante (abdominales); negativo = arquea |
| `giro`, `inclina` | gira o inclina los hombros respecto a la pelvis |
| `rueda` | rueda todo el cuerpo sobre su eje largo (±90 = de costado) |
| `cabeza` | grados extra de la cabeza (positivo = barbilla al pecho) ; `giraCabeza` |
| `hombros: [delante, arriba]` | mueve los hombros respecto al tronco (encogerlos, juntar escápulas) |
| `brazo` (los dos) o `brazos: {c, l}` | con mano fija: `{mano: [x, y, z], codo: [x, y, z]}`, donde `codo` es hacia dónde apunta el codo; o por ángulos: `{sup: [g, ab], ante: [g, ab]}` |
| `pierna` (las dos) o `piernas: {c, l}` | `{pie: [x, y, z] (tobillo), rodilla: [x, y, z] (hacia dónde apunta), punta: grados del pie (0 plano, -50 de puntillas, 60 punta hacia arriba; sin poner = a 90° de la espinilla), fuera: grados hacia fuera}` o `{muslo: [g, ab], espinilla: [g, ab], punta}` |

- Ángulos `[g, ab]` en el mundo, no respecto al tronco: `g` = 0 hacia abajo, 90 al frente, 180 arriba, -90 atrás;
  `ab` = cuánto se abre hacia fuera (90 = en cruz). En `mano`, `codo`, `pie` y `rodilla`, `z` es positiva hacia fuera en
  los dos lados (con `absoluta: true` es la z real, para cuerpos de costado o un solo brazo cruzado).

## La máquina (`equipo(k, p, J, v)`)

`J` trae las articulaciones ya calculadas: `J.mano.c`, `J.codo.c`, `J.hombro.c`, `J.rodilla.c`, `J.tobillo.c`, `J.punta.c`
(y `.l`), `J.cadera`, `J.cabeza.p`, `J.marco` (`p`, `u`, `n`, `l` a la altura de los hombros), `J.espina(0…1)`.
`k.vista` es la vista que se dibuja (para quitar en una lo que tape). Piezas, todas en 3D:

- `k.suelo(x0, x1, {ancho})` siempre la primera.
- `k.tubo(a, b, radio, o)`, `k.cable([puntos], o)`, `k.tabla(a, b, ancho, grosor, o)` (almohadillas y bancos: línea central
  de a hasta b), `k.caja(centro, [tx, ty, tz], o)`, `k.disco(centro, eje, radio, grosor, o)`, `k.rodillo(centro, largo, radio, o)`,
  `k.polea(centro, o)`, `k.bulto(puntos, o)` (contorno de varios puntos).
- `k.mancuerna(mano, eje, {r, medio})`, `k.barra(centro, {medio, r})` (r: 0 sin discos; `eje`),
  `k.torre(x, z, alto, sube)` (torre de poleas con placas), `k.pila(x, z, sube)`.
- `o`: `{color, capa, opaco, cristal}`. Colores en `k.C` (`hierro`, `acero`, `plata`, `amarillo`, `tinta`, `madera`).
  `capa` fuerza el orden (más alto = más cerca de quien mira; el cuerpo está alrededor de -66…+80 de lado).

## El resto de la ficha

```js
Dibujo.registra('press_pecho_maquina', {
  vistas: ['lado', 'arriba'],   // la principal y la segunda: lado, frente, detras, arriba (cabeza hacia arriba de la imagen = delante), planta (desde arriba, tumbado)
  mano: 'abierta',              // solo si la mano se apoya plana; si no, puño
  pose: [...], equipo(k, p, J, v) {...},
  soloLado: 'c',                // solo si trabaja un brazo: no pinta los músculos del otro
  guia: ['mano', dx, dy],       // línea amarilla del recorrido: mano, codo, rodilla, tobillo, cadera, cabeza; dx, dy la apartan en la imagen (dy positivo = abajo)
  ritmo: [ida, pausa, vuelta, pausa],  // segundos, los de la ficha; o ciclo: segundos si no tiene ida y vuelta
  fases: [[titulo, frase] x 4], // inicio, ida, final, vuelta (con «ciclo»: las que haga falta, repartidas por igual)
  mide: ['codo', 'brazo'],      // codo, codo_lejos, brazo (brazo y tronco), rodilla, rodilla_lejos, cadera, tronco, curva; o ['Nombre', (J, p) => grados]
});
```

## Comprobar

```bash
node prueba/comprueba.mjs [id…]            # fallos seguros: no llega, atraviesa el suelo, saltos, textos
node prueba/tira.mjs salida.png id [id…]   # las dos vistas en cuatro puntos; hay que MIRARLA
```
