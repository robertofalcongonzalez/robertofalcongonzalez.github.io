# Entrega local — 2026-12-05

## Repositorio y alcance

Se comprobó primero `git remote -v` y `git status --short`. La carpeta inicial
pertenecía a Game, sin remoto de destino y con cambios ajenos. No se modificaron.
Se clonó una copia aislada en `marketing/cineforge-homepage`, con remoto
`https://github.com/robertofalcongonzalez/robertofalcongonzalez.github.io.git` y
estado inicial limpio, desde `c19c797`. No se editó el código del estudio ni se
publicó en ChatGPT Sites.

Archivos de producto: `index.html`, `landing.css`, `assets/el-mensaje.webm`,
`assets/el-mensaje-poster.jpg`. Documentación: `README.md`,
`docs/homepage-guide.md`, este informe. Prueba: `tests/verify_homepage.py`.

La sección `#exemplos` integra el ejemplo y sustituye el tutorial genérico por
cinco pasos verificables. Conserva la captura, FAQ, enlaces legales y acceso
sin clave. La navegación «Guia prática» también aparece en móvil.

## Procedencia del clip

Exportado el 2026-12-05 desde
https://cineforge-studio.robertofalcon-social.chatgpt.site/ en un contexto
aislado de Edge/Playwright sin clave, con proyecto inicial «Lucas & Pedro ·
Primer rodaje», escena «El mensaje» y `Modo Demo · sin API`.

Se usó el control real `Exportar vídeo`; la descarga original se llamó
`cineforge-scene_1.webm` (4.291.217 bytes). Antes de grabar se restauró el plano
`medium` original, después de probar `close_up`. No es una grabación inventada,
una recreación ni un vídeo del cambio antes/después: es la escena original
de referencia. El cambio de encuadre se explica en el texto.

Se remultiplexó con FFmpeg `-c copy` para añadir duración e índice, sin cambiar
los fotogramas ni recodificar. FFprobe y la decodificación completa confirman
VP9, 1280×720, 179 fotogramas y 6,84 s efectivos para la escena programada de
7 s. Hay una sola pista de vídeo y ninguna de audio. El poster es un fotograma
extraído del WebM alrededor de 3,4 s, no una ilustración generada.

SHA-256 WebM: `AC135A741E48F64ABD0107460DB14806FDFDAD71E62CCD22EBB4B1201925019D`.

SHA-256 poster: `C0E3CE5E2E846312993C0CC1356A2D31245848E26838F408C4E6B23CF0A966BD`.

## Comprobaciones locales

Ejecutado `python tests/verify_homepage.py`, con HTTP real en loopback y Edge
headless. El servidor de prueba implementa rangos de bytes para el WebM.
El primer intento con el servidor simple de Python permitió reproducir pero
no buscar en el vídeo; se corrigió el entorno de prueba y se repitió con Range.

- Diseño a 1440, 390 y 320 px, sin desbordamiento horizontal; capturas de
  escritorio y móvil inspeccionadas visualmente.
- Teclado: enlace para saltar al contenido, foco visible, enlace de guía y FAQ.
- Sin JavaScript: guía completa, cinco pasos, enlace de navegación y controles
  nativos del vídeo presentes en escritorio y móvil. Publicidad oculta.
- Recursos HTTP 200: CSS, favicon, captura, WebM, poster y `ads.txt`.
- Vídeo: controles nativos, sin autoplay, reproducción/pausa mediante Espacio,
  búsqueda a 3,4 s y reproducción hasta el final; resolución/duración correctas.
- Meta `google-adsense-account` e identificadores preservados.
- `data-adsense-ready="false"`; orden `storage-cleanup.js` → `adsense.js`.
- Limpieza de una clave antigua ficticia verificada y proyecto ficticio
  preservado. No se usaron credenciales reales.
- Captura de solicitudes de red: cero intentos publicitarios en `/`,
  `/index.html`, contacto, privacidad, términos, `/404.html` y ruta inexistente.
  También se probó `/cineforge-3d-studio/` local: devuelve 404 porque esa ruta
  vive en otro repositorio publicado. El servidor local devuelve su 404 estándar
  para rutas ausentes; se comprobó además el archivo real `404.html` del sitio.
- Sin errores JS ni fallos inesperados de recursos. Se excluye únicamente la
  cancelación normal de la descarga del WebM al abandonar una página.
- Simulación aislada del cargador actual, interceptando la inserción del script
  sin hacer solicitudes externas: solo `/` y `/index.html` permiten cargar con
  bandera y limpieza verdaderas. Contacto, privacidad, términos, 404, ruta
  ausente, migración, editor y subdirectorios quedan bloqueados. Bandera falsa
  o limpieza falsa bloquean incluso la portada. No se activaron anuncios reales.
- `adsense.js`, `storage-cleanup.js`, `ads.txt`, captura original y páginas
  auxiliares conservan sus bytes respecto al commit base.

Artefactos de la ejecución final:
`C:/Users/rober/AppData/Local/Temp/cineforge-homepage-5mpyxwfn/`:
`results.json`, capturas `homepage-1440.png`, `homepage-390.png`,
`homepage-320.png` y `video.png`.

## Editor y migración públicos — observación de la versión actual

Se abrió el enlace real al editor y se verificaron etiquetas, modo local,
reproducción/pausa, barra temporal a 3,4 s, cambio de `shotType` mediante
`Validar y aplicar`, mensaje de validación y conservación de la definición de
personajes. La exportación WebM funcionó. Las etiquetas PNG y proyecto JSON se
contrastaron con el DOM y el código local de referencia; sus descargas no se
volvieron a probar en esta revisión.

Se abrió también https://robertofalcongonzalez.github.io/cineforge-3d-studio/:
respondió la página «CineForge tiene nueva dirección», con aviso de limpieza,
descarga de proyecto y enlace al estudio. No se probaron descargas de proyectos
antiguos reales. No se observaron solicitudes publicitarias al abrir el editor
y esa migración en el contexto aislado. Estas observaciones no prueban todos
los estados posibles ni sustituyen revisar el panel de AdSense.

## Pendiente tras una publicación autorizada

No se hizo push, despliegue, activación publicitaria ni solicitud de revisión.
La portada modificada todavía no está en la URL pública.

1. Repetir en la URL pública las comprobaciones de navegación, móvil, teclado,
   contenido sin JS, meta y `ads.txt`.
2. Verificar MIME `video/webm`, respuesta HTTP Range/206, duración, controles y
   carga del poster desde el hosting público y su caché.
3. Comprobar que una URL inexistente sirve el `404.html` previsto por GitHub
   Pages, y repetir la captura de red en portada, auxiliares, migración y editor.
4. Revisar por separado anuncios automáticos y mensajes de consentimiento en el
   panel de AdSense. No hubo acceso al panel y no se verificó su configuración.

La política consultada es
https://support.google.com/publisherpolicies/answer/11112688.
El aviso no identifica una URL; no se atribuye a una página concreta. La guía
añade contenido útil, pero no garantiza aprobación ni resolución del aviso.
