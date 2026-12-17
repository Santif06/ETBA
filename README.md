Contexto del Proyecto — Pieza 3 (Incremento 1)
Objetivo de la Pieza 3: implementar la carga de data/torneo.json y el renderizado dinámico en el DOM usando JavaScript Vanilla modular (ES Modules), reemplazando los placeholders de index.html por los datos reales del torneo.

Archivos objetivo (ya creados en js/):

js/data-loader.js: hacer fetch('./data/torneo.json'), manejar errores de carga con un mensaje claro en pantalla y devolver el objeto normalizado.

js/render-home.js: completar el resumen de competencia del hero (EQUIPOS, ZONAS, FECHAS, y fecha/hora de actualización desde actualizacion).

js/render-fixture.js: renderizar los partidos agrupados o filtrables por fecha (FECHA 01 a FECHA 07), mostrando zona (A, B, INTERZONAL), equipos (local vs visitante), marcador (GL/GV cuando esté finalizado), estado (FINALIZADO / PENDIENTE) y MVP si existe.

js/render-posiciones.js: renderizar las tablas Zona A, Zona B y Tabla general respetando exactamente el orden y los valores que ya trae data/torneo.json (sin recalcular puntos, diferencia de gol ni desempates). Incluir todas las columnas del contrato (POS., EQUIPO, PG, PE, PP, GF, GC, DG, PUNTOS, CLASIF.).

js/render-equipos.js: listar los 14 equipos con su zona y plantel (jugadores), manejando escuelaTecnica: null (y los campos de institucional en null) sin mostrar "null" ni "undefined" en pantalla.

js/app.js: orquestar la carga inicial, invocar cada módulo de renderizado, activar la navegación/tabs (por ejemplo, cambiar entre Zona A, Zona B y General o filtrar fechas) y actualizar index.html si hace falta enlazar <script type="module" src="./js/app.js"></script>.

Detalles de robustez y estética:

Mantener el diseño minimalista en blanco y negro de alto contraste ya definido en css/tokens.css y css/styles.css.

Manejar siempre valores nulos/vacíos de forma limpia (ej. "—" o texto sutil en lugar de null).

Si tocás css/styles.css, que sea únicamente para ajustes mínimos de renderizado (por ejemplo, que el nav en 400 px de ancho no recorte "El club").

Restricción de alcance para esta pieza:

No modificar scripts/build_torneo.py, tests/test_build_torneo.py ni data/torneo.json.

Mantener JavaScript Vanilla puro, sin librerías ni frameworks externos.