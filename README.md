# Asfalto Mojado

Juego de carreras 3D de noche y bajo la lluvia, para el celu y la PC. Si aparece la policía, se corta la carrera y hay que escapar.

**Jugar:** https://robertozapata-has.github.io/asfalto-mojado/

Modos: circuito, eliminación, sprint, derrape y fuga.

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
- `son/`: música y efectos originales, sintetizados para el juego. Los tres temas y `efectos.mp3` se cargan al empezar a jugar.

## El auto

Modelo original hecho en Blender. `herramientas/auto.py` lo arma entero; `mod/auto.glb` es el resultado (piezas `_a` detalladas y `_b` livianas) y `herramientas/decoracion.png` es la pintura.
