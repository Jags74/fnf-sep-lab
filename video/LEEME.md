# Estándar de vídeo FNF-SEP · v1 (03/12/2026)

Formato aprobado con el entreno 028 (archivo final: FNF-SEP-028-v4.mp4).

## Imagen
- 1080×1920, 30 fps, H.264. Identidad: fondo casi negro, ámbar #f0a23b, burdeos #7d1d2c, Oswald + JetBrains Mono.
- Intro (12 tiempos): 5 planos a pantalla completa (3-3-2-2-2 tiempos), «ENTRENO Nº» entra de golpe en el tiempo 6 con fecha, duración y etiqueta. Sin nombres de ejercicio.
- Bloques: cabecera con nombre, formato, rondas y lista completa de ejercicios (6 tiempos; 8 si hay 4 o más ejercicios). Con más de 6 ejercicios (hasta 8) las filas se juntan para que no se corte la lista (desde el 012).
- Ejercicios: clip en ventana superior (recorte 1080×796 elegido por ejercicio) y panel inferior: cifra con cuenta, nombre tecleado con cursor, chips de carga y rondas, clave técnica tecleada. 6 tiempos cada uno.
- Claves (8 tiempos), cierre con CTA «FNF-SEP LAB» (8 tiempos) y tarjeta final con logo + «FNF-SEP» dorado metalizado con contorno pizarra (3,6 s).
- Color: gradación común a todos los clips (ver build de clips en el chat: eq + huesaturation + colorbalance + curves).

## Sonido
- **Pista fija: «El camino de los guerreros» (remix del tema de Tyson, 2Pac)**, elegida por Jorge el 04/12/2026, hasta que él elija otra. 86 BPM, tramo desde 1:05,10, ganancia de música -9,2 dB y máster +7,0 dB (-15,4 LUFS). El archivo no va al repositorio: pedírselo a Jorge si no está en la sesión.
- Cortes en el tiempo fuerte de la pista y ~2,8 s por ejercicio:
  - Pista a ~126 BPM: 6 tiempos por ejercicio y por cabecera de bloque, intro de 12 tiempos con el título en el 6, claves y cierre de 8 (así es el 028).
  - Pista a ~86 BPM (hip-hop a medio tiempo): 1 compás (4 tiempos) por ejercicio y por cabecera, intro de 2 compases con el título al empezar el segundo (planos de 4-4-3-3-2 corcheas), cabecera de un bloque con 4 o más ejercicios de 6 tiempos, claves y cierre de 6 tiempos (así son el 028 y el 029).
  - Otro tempo: elegir el número de tiempos que deje cada ejercicio cerca de 2,8 s.
- Ejercicio repetido en varios bloques (como el peso muerto del 025): en `media` se le da una lista de tramos y cada aparición usa el siguiente. Un ejercicio sin clip no tiene escena propia en el reel: solo aparece en la lista de su bloque.
- Si Jorge cambia de pista: elegir la sección principal, hacer que el Bloque 1 entre con el cambio de sección y poner la intro sobre los 2 compases anteriores.
- Nivel: igualar la energía RMS del tramo a la de la pista del 028 (`mix_pista.py` acepta la ganancia de música) para que tecleado y golpes se oigan igual; ajustar el volumen del máster hasta ~-15,5 LUFS.
- Reels hechos: 006 (los seis puestos con tomas reales: cuerda de combate de Jorge con el fondo desenfocado, trineo de una atleta encuadrado para dejar fuera a la gente de la derecha, farmer carry de espaldas, comba y sprint de Jorge, complex con barra de Jorge y pull-ups de Jorge, otro tramo del clip del 009), 015 (trineo de Jorge y de una atleta, goblet squat de Jorge y walking lunges de otro atleta, estos dos con el fondo desenfocado; back squat solo en la lista: no hay toma, el clip 81592 es front squat), 009 (tomas reales: assault bike de dos atletas, flexiones diamante del compañero y de Jorge, pull-ups estrictos de Jorge y SkiErg de Jorge con el fondo desenfocado), 002 (completo desde el 18/12/2026: trineo, peso muerto, double unders, STOH, burpee pull-ups y hang power clean de Jorge, press de banca del compañero y suicidios de otro atleta), 017 (primeros planos con clips ya disponibles: remo y chin-ups de sesiones anteriores, clean y diamantes de la sesión del 012, con los diamantes del compañero en la intro; las dos carreras del bloque 2, con dos tramos distintos de un corredor de espaldas en el campo de fútbol, recortados para dejar fuera el contenedor con escudo), 021 (primeros planos con clips ya disponibles: sesión del 012 y remo de una sesión anterior; bloque 1 con carrera y bloque 2 con remo, las dos opciones del entreno), 012 (primeros planos, dos atletas: Jorge y su compañero; sin calentamiento; clean & jerk y squat clean sin toma real, solo en la lista), 008 (sin calentamiento, por decisión de Jorge), 024, 025, 026, 027 (estaciones en dos bloques), 028, 029, 022 y 023 con la pista fija (el 022 reutiliza clips del 008, 025 y 027; el 023 va sin calentamiento y con kettlebell en front squat y squat clean). El 028 se hizo primero con JUMP (126 BPM, desde 0:37,84) y se rehízo el 04/12/2026.
- Cambio de bloque: barrido + golpe grave (la música baja 8 dB un instante).
- Intro: solo golpe al entrar el título. Ejercicios: tecleado suave sincronizado con el texto. Sin «ping».
- Final: la música frena como una cinta, rugido (archivo «Som da Pantera Negra», tramo 9,45–12,05 s) + logo.
- Volumen final ~-15,5 LUFS, picos < -0,8 dBFS. Si tras el AAC los golpes de cambio de bloque pasan de -0,8 dBFS: alimiter 0,70 (attack 4 ms, release 50 ms) y subir el máster hasta ~-15,5 LUFS (012: +6,8 dB → -15,6 LUFS, pico -1,7 dBFS).

## Primeros planos (desde el 012, petición de Jorge)
- Si un movimiento solo existe en tomas con gente detrás, se usa la mejor y se desenfoca el fondo para que no se reconozca a nadie (decisión de Jorge, 18/12/2026; primer caso, el SkiErg del 009): `encuadre.py` con `"fondo": 4.5` y `"keep"` para las zonas que deben seguir nítidas, como la columna de la máquina. Revisar siempre que la cabeza y las manos del atleta queden nítidas.
- Solo tomas reales de sesiones de verdad (decisión de Jorge, 17/12/2026). Nunca clips generados con IA en los reels del LAB, aunque falte un movimiento: ese ejercicio va solo en la lista hasta que haya toma real. Para detectarlos, buscar en el archivo la credencial C2PA (`strings clip.mp4 | grep -i trainedAlgorithmicMedia`).
- Solo planos cerrados del atleta: que no salga nadie detrás ni referencias claras de la instalación (rótulos, logos de la valla, carteles, espejos, las letras «arena» de la terraza inferior, las letras «MATRIX» de la valla de la zona exterior y la fachada de colores que se ven desde la pista de carrera). Las prendas del atleta no cuentan.
- Si Jorge pasa clips de otro atleta, entran en el reel con los mismos criterios: repartir los ejercicios entre los dos con la mejor toma de cada uno, sin preguntar si se incluyen.
- `motor/encuadre.py` reencuadra cada tramo antes del render: sigue al atleta (modo `track`), recorte fijo (`fixed`) o paneo por fotogramas clave (`keys`), con lanczos + enfoque suave y la gradación común. Salida 1080×796 para la ventana (en el trabajo, `crop` 0,0,1080,796) y 1080×1920 para los planos de la intro.
- Zoom máximo orientativo ×3: por encima se nota la falta de detalle. Encuadrar la acción en la mitad superior de la ventana: los 300 px de abajo quedan oscurecidos por el degradado.
- Rótulos de la valla: `logo` + `ref` en `encuadre.py` los borra copiando la valla limpia de un fotograma despejado; la barra y el cuerpo que pasan por delante se respetan. Sigue el rótulo hasta ±30 px si la cámara se mueve. Revisar siempre a tamaño real.
- Gente al borde del cuadro: `xmin`/`xmax` (y `ymin`/`ymax`) limitan el recorte en modo `track` para que no entre lo que hay a un lado (en el 017, xmax 630 en las chin-ups deja fuera a dos personas detrás del rack). Solo funcionan si el ancho del recorte cabe entre los dos límites: si no cabe, el recorte se pega al borde y el límite no se cumple. Bajar `maxh` hasta que quepa y comprobar en el .json que ningún recorte se sale.
- Reutilizar clips entre reels: otro tramo y otro encuadre (o el otro atleta) para que dos reels no repitan el mismo plano.
- Personas: `motor/revisar_personas.py` pasa un detector por cada clip reencuadrado y lista lo que no es el atleta. Cada aviso se revisa a ojo (suelen ser brazos o máquinas); si es una persona, se recorta o se acorta el tramo.
- Nombre en pantalla = movimiento real del clip: si no hay toma del ejercicio (en el 012, los thrusters del calentamiento no sirven como clean & jerk), no lleva escena; las tomas sobrantes pueden ir en la intro, que no lleva nombres.

## Piezas
- motor/: motor de vídeo (engine.js), lector de entrenos (parser.js), generador web (page.html + ui.js), arnés de render (render.html) y trabajos del 028 (render_job3.py a 126 BPM y render_job_028_86.py con la pista fija) del 029 (render_job_029.py, 86 BPM) del 026 (render_job_026.py + entreno_026.txt, 86 BPM) del 025 (render_job_025.py + entreno_025.txt, 86 BPM) del 008 (render_job_008.py + entreno_008.txt, 86 BPM) del 027 (render_job_027.py + entreno_027.txt, 86 BPM) del 024 (render_job_024.py + entreno_024.txt, 86 BPM) del 021 (render_job_021.py + entreno_021.txt, 86 BPM) y del 012 (render_job_012.py + entreno_012.txt, 86 BPM, clips reencuadrados con encuadre.py y revisados con revisar_personas.py). `python3 build.py` monta el HTML.
- audio/: mezcla del 028 (mix3.py), mezcla con tempo, tramo y ganancia de música configurables (mix_pista.py) y efectos sintéticos originales (sfx.py).
- activos/: logo. El rugido y la pista musical NO se suben al repositorio (licencia sin confirmar): se guardan aparte y se pasan al montar cada vídeo.
Licencias: la pista y el rugido son del usuario; comprobar licencia antes de publicar.

## Cómo se monta (para cualquier sesión de Claude)
1. `cd video/motor && npm install && python3 build.py` → genera `dist/index.html` (generador web). `python3 build.py render.html render.html` → arnés de render.
2. Clips: transcodificar a H.264 1080 de ancho, 30 fps, con la gradación común (ffmpeg: eq=contrast=1.07:saturation=0.86:gamma=0.97, huesaturation=saturation=-0.25:colors=g, colorbalance, curves).
3. `render_job3.py` es el trabajo del 028: define recortes por ejercicio, tramos de cada clip y duraciones en tiempos de música (P = 0,4761 s). Las rutas son las de la sesión original: ajustarlas.
4. `video/audio/mix3.py`: mezcla música + efectos + rugido sobre la línea de tiempo que escribe el render. Máster: volume +7,8 dB, alimiter 0,66, AAC 256k.
