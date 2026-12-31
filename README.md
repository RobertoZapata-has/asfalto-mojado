# Asfalto Mojado

Juego de carreras 3D de noche y bajo la lluvia, para el celu y la PC. Si aparece la policía, se corta la carrera y hay que escapar.

**Jugar:** https://robertozapata-has.github.io/asfalto-mojado/

Modos: circuito, eliminación, sprint, contrarreloj, radar, derrape y fuga.

| | Celu | PC |
|---|---|---|
| Doblar | Flechas en pantalla | ← → o A D |
| Derrape | DERRAPE | Espacio |
| Nitro | NITRO | Shift |
| Freno y marcha atrás | FRENO (parado, pasa a ser R) | ↓ o S |
| Pausa | II | Esc o P |

El auto acelera solo.

## Archivos

- `index.html`: todo el juego. Los valores para ajustar el manejo están en "Ajustes para tocar".
- `sw.js` y `manifest.webmanifest`: permiten instalarlo y jugar sin conexión. Al publicar cambios, subí el número de `V` en `sw.js`.
- `vendor/`: [three.js](https://threejs.org) 0.170.0, licencia MIT.
- `tex/`: imágenes. Vidrieras, neones, publicidades, fachada y cordillera hechas con Gemini; asfalto, vereda y ladrillo de [ambientCG](https://ambientcg.com) (Road007, Concrete047A, Concrete049, Bricks105), licencia CC0.
- `son/`: música y efectos originales, sintetizados para el juego. `t1` a `t7` son los temas de carrera, uno por paisaje (ver `PAISAJE` en `index.html`); en memoria queda solo el que suena.

## Autos y pistas

seis autos originales modelados en Blender (Tupungato, Viento Blanco, Chango, Puestero y Filo) y cinco pistas (Centro, Zona industrial, Ruta del vino, Alta montaña y Médanos), cada una de noche, al atardecer o de día.

- `herramientas/autos.py` arma los autos, `herramientas/autos.glb` es el resultado y `herramientas/paquete.py` lo achica para el juego (`mod/autos.bin`).
- El manejo de cada auto está en `AUTOS` el trazado de cada pista en `PISTAS` y la luz de cada horario en `MOMENTOS`, al principio de `index.html`.
- `NIVELES` tiene la dificultad de los rivales. Los árboles, la parra y los suelos salen de `herramientas/plantas.py`, `suelos.py` y `laminas.py`.
- Teclas: flechas para manejar, Espacio derrape, Shift nitro, C cámara, P pausa.
- Cada departamento es un territorio (`TERR`): cuatro retos dan bolsa y, al juntar lo que se pide, se abre el duelo con el jefe. `MANAS` dice cómo corre cada uno, `PAGA` cuánto da cada reto y `PRECIO` cuánto sale cada pieza, en petrom.
- Los atajos (`ATAJOS`) van por número de nodo: si se cambia el trazado de una pista, hay que volver a calcularlos.
- La hora y el clima salen al azar (`sorteo`): en Carrera libre se pueden fijar, y en la historia cambian cada vez que se corre un reto. `ambiente()` arma cada combinación.
- Las dos cartas del Zurdo y la patente (`tex/carta`, `tex/carta2`, `tex/chapa`) se modelaron en Blender con `herramientas/carta`.
- La historia está en `CAPS` (capítulos, diálogos y objetivos), `PROLOGO` y `PRONTO`. El garaje sale de `herramientas/garaje.py`.

Límites departamentales: [mgaitan/departamentos_argentina](https://github.com/mgaitan/departamentos_argentina), con datos del Instituto Geográfico Nacional.

## Antes de vender o monetizar

`son/suno.mp3` se hizo con el plan gratis de Suno y es solo para uso personal, sin ganar plata. Antes de vender el juego: poner `SUNO=false` en `index.html` (vuelve a sonar `menu.mp3`), sacar `suno` de `sw.js` y borrar el archivo. Pagar el plan después no da permiso para esta canción: habría que hacer otra con el plan pago.

## Lugares de cada departamento y color de película

- Cada pista tiene un lugar propio armado por código: `OBRAS` (cómo se construye), `LUGAR` (qué va en cada pista) y `lugares()` (busca dónde ponerlo). Son versiones simplificadas, no copias exactas.
- El color de película se aplica en el mapeo de tonos y también a los videos. Se prende y apaga desde el menú principal.
- La pintura de los autos refleja una foto del entorno que se saca al cargar cada pista (`fotoEntorno`).

## Árboles, muros, agua y vuelo de largada

- `herramientas/arboles.py` + `laminas_arboles.py`: plátano, olivo y algarrobo con corteza (Blender). `herramientas/muros.py`: ladrillo, piedra, teja, chapa, hormigón, adobe, revoque, madera, paneles, ventanas y el relieve del agua.
- `MAT_` dice qué material lleva cada color de las `OBRAS`.
- `agua()` refleja el cielo y la cordillera, se aclara y hace espuma contra la costa, y fondea veleros.
- `armarVuelo()` arma el vuelo de dron antes de largar. Se corta con un toque y no se repite al reintentar la misma pista.

## Monumentos, montaña y choques

- `herramientas/lugares.py` esculpe las figuras (Cristo Redentor, Cristo Rey, Retorno a la Patria, fuerte de San Carlos) y `lugares_paquete.py` las junta en `mod/lugares.bin`. En el juego entran con `modelo()`; el resto de cada lugar se arma en `OBRAS`.
- En la montaña no hay pinos: van coirones (`plantas.py coiron`) y peñascos. El cobertizo queda solo en Las Heras.
- `herramientas/choques.py` arma `son/choques.mp3`. Ver `CREDITOS.md`.

## Versión 33: autos argentinos
- El Zaino y la Sombra son un Torino de TC; el Remate, un Falcon Sprint; la Doña, un 504 coupé; el Rápido, un Renault 12 de rally. El Bramido (Chevy TC90) es un auto nuevo del garaje.
- `herramientas/torino.py` y `herramientas/ajenos.py` adaptan los modelos de `herramientas/modelos/`; `paquete.py` los une con los de `autos.py`.
- Cromados con material propio, juntas de chapa por auto y pantalla de créditos en el menú (ver CREDITOS.md).

## Versión 34: carga a prueba de fallas
- Los archivos se piden con reintentos; si algo falla al abrir, el juego borra su copia guardada y vuelve a bajar solo una vez. Si sigue, muestra el motivo y un botón.
- `sw.js` baja solo lo que cambió: al subir una versión hay que sumar sus archivos a `CAMBIOS`.

## Versión 36: diques, cordillera al oeste y edificios con detalle
- El Atuel pasa por arriba del dique Valle Grande (contrafuertes, vertedero, central), baja al río y lo deja de fondo. El embalse tiene el murallón de El Carrizal con compuertas y torre de toma.
- La cordillera se ve solo al oeste (izquierda del mapa).
- `herramientas/plano_edificios.mjs` saca las medidas, `edificios.py` arma los edificios en Blender con la sombra horneada y `edificios_paquete.py` los suma a `mod/lugares.bin`.
- `herramientas/patona.py`: cubiertas de barro 4x4 para la arena.
- Prueba de arranque: `herramientas/prueba_arranque.mjs`.

## Versión 37: Fiat 147, Sierra y Fuego
- La Centella de Chispa es un Fiat 147; el Turco corre con un Sierra (Cerro Negro) y La Negra con una Fuego (Fogata). Los dos últimos también están en el garaje.
- `herramientas/ajenos2.py` los adapta. El Fuego original tiene 2,2 millones de triángulos: en `modelos/` queda la versión reducida.

## Versión 41: la historia de los testigos
- Las patentes ya no forman una frase: cada jefe cuenta qué vio la noche de la carrera arreglada (`dicho` en `CAPS`), y se puede releer en el mapa.
- `INTER` son los dos momentos entre capítulos: seguir a la Sombra en el cañón (después de San Rafael) y volver a Luján a buscar el Zaino en el galpón de Potrerillos (después de Malargüe). Lo que ya se hizo se guarda en `inter`.
- El Zaino no aparece en el garaje hasta el galpón, y el duelo de La Paz se corre solo con él (`soloZaino`).
- Pista `potrerillos`: la costa sale del contorno real del embalse (OpenStreetMap), achicado; `adentro` deja el agua del lado de adentro y `presa()` arma la presa. La costa norte en la realidad no tiene ruta.
- Cinemáticas que faltan: `sombra` y `galpon`. Mientras no esté `galpon`, se usa `premio`.

## Mapa real

Las calles y rutas reales están dentro de `index.html`: `ZONAS` (ciudades con cuadrícula), las `PISTAS` con `real` o `sierra`, y el relieve en `mapa-real/*.bin`. Los retos que dan bolsa (`TERR`) se corren ahí; los duelos con los jefes, en las pistas originales. `mapa-real/index.html` solo lleva al juego.

## Modo libre de la historia

Cada departamento arranca manejando. `HUB` dice en qué pista: calles libres donde hay ciudad (`zona:'real'`) y, donde no, una ruta que se recorre para los dos lados. `puntosHub` reparte los cuatro retos, el taller y el jefe; `guiar` calcula el camino, `abrirPlano` es el mapa grande y `abrirParada` el cartel de cada punto.
