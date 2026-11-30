# Validación de resultados

Se usó PostgreSQL 17.6 real y una instalación nueva de las dependencias del proyecto. La carga se ejecutó de nuevo y mantuvo 18 filas. Los resultados siguientes provienen de la ejecución de `tests/validate.py`; no son cifras de ejemplo.

## Indicadores contra SQL independiente

Cada caso verifica seis KPI: categorías, seleccionadas, cumplimiento, libros, precio ponderado y proporción ponderada de valoración alta. La consulta SQL no utiliza la función de clasificación ni la función de KPI de la aplicación. Las comparaciones numéricas usan tolerancia relativa de 1e-10.

| Condición | Seleccionadas: esperado / observado | Libros: esperado / observado | Seis KPI |
|---|---|---|---|
| scenario=base | 4 / 4 | 174 / 174 | Coinciden |
| scenario=cambio_precio | 3 / 3 | 174 / 174 | Coinciden |
| scenario=duplicado | 4 / 4 | 174 / 174 | Coinciden |
| scenario=base, minimum=40 | 1 / 1 | 174 / 174 | Coinciden |
| scenario=base, maximum=45 | 3 / 3 | 174 / 174 | Coinciden |
| scenario=cambio_precio, maximum=55 | 4 / 4 | 174 / 174 | Coinciden |
| scenario=base, category=MYSTERY | 1 / 1 | 32 / 32 | Coinciden |
| scenario=base, status=yes | 4 / 4 | 144 / 144 | Coinciden |
| scenario=base, status=no | 0 / 0 | 30 / 30 | Coinciden |
| scenario=base, books=30 | 2 / 2 | 107 / 107 | Coinciden |
| scenario=base, books=999 | 0 / 0 | 0 / 0 | Coinciden |
| scenario=base, category=TRAVEL, maximum=0, minimum=100 | 0 / 0 | 11 / 11 | Coinciden |
| scenario=base, category=CLASSICS, status=yes | 0 / 0 | 0 / 0 | Coinciden |

La evidencia completa, con valores esperados y observados para cada KPI, está en [evidencia_sql.json](evidencia_sql.json). Las consultas manuales equivalentes están en [validaciones.sql](../database/validaciones.sql).

## Escenarios y persistencia

| Condición | Esperado | Observado | Evidencia |
|---|---|---|---|
| Base, sin filtros, 50 USD / 35% | 6 categorías, 174 libros, 4 seleccionadas | 6 / 174 / 4 | CSV del ETL y prueba SQL |
| Cambio de precio, mismos criterios | 3 seleccionadas; Mystery sale | 3; Mystery 52,077549 USD | Captura escenarios.png y comparación SQL |
| Duplicado | Igualdad de precio, proporción, decisión y prioridad en 6 categorías | Igualdad exacta en 6 categorías | Comparación de filas en validate.py |
| Base, 50 USD / 40% | Solo Historical Fiction | Una seleccionada, Historical Fiction | Captura simulacion.png y consulta equivalente |
| Simulación con varios umbrales | Ninguna fila persistida cambia | Filas idénticas antes y después | Comparación completa de tabla en validate.py |
| Extracto importado | Coincidencia con las 18 filas del ETL | Precio, proporción, decisión y prioridad coinciden | consulta_escenarios.csv y validate.py |
| Parámetros inválidos | HTTP 400 | HTTP 400 en cinco casos | validate.py |

## Pruebas de interfaz

Las pruebas se ejecutaron con Microsoft Edge mediante Playwright sobre el servidor local. Se comprobó navegación, selección desde gráficos, filtros, independencia de umbrales, restauración, exportación CSV, recuperación ante error y diseño móvil. [evidencia_interfaz.json](evidencia_interfaz.json) contiene los resultados por operación.

| Condición | Esperado | Observado | Evidencia |
|---|---|---|---|
| Base al abrir | Seis tarjetas y cuatro seleccionadas | Seis tarjetas y cuatro | dashboard.png |
| Categorías seleccionadas, mínimo 30 libros | Mystery y Sequential Art | Dos filas | Prueba Dice del navegador |
| Pulsar Mystery y abrir detalle | Una categoría y explicación de los dos umbrales | Una fila y detalle visible | Prueba drill-down |
| Máximo 45 USD, mínimo 35% | Tres seleccionadas | Tres | Prueba del umbral de precio |
| Mínimo 999 libros | Cero entidades, medias sin denominador | Cero y guiones; tabla sin resultados | sin-resultados.png |
| Error HTTP 503 controlado | Mensaje y ocultación de resultados anteriores | Mensaje visible y contenido oculto | Prueba con respuesta de error interceptada |
| Reintentar tras el error | Recuperar datos reales | Dashboard visible otra vez | Prueba Actualizar datos |
| Ancho 390 px | Sin desbordamiento del documento | Ancho del documento no supera el viewport | movil.png |
| Exportar población visible | CSV con filas filtradas | Descarga libris-base.csv | Prueba de descarga |
| Consola JavaScript | Cero excepciones | Cero | Registro de pageerror |

La prueba del error 503 simula la respuesta en el navegador; no implica que se haya apagado el servidor PostgreSQL. Las capturas se encuentran en [screenshots](../screenshots/).

## Repetir las pruebas

1. Configurar PostgreSQL e inicializar la base siguiendo el README.
2. Ejecutar `python tests/validate.py` con las mismas variables de conexión.
3. Para las pruebas visuales, iniciar la aplicación en el puerto 8050, instalar `requirements-dev.txt` y ejecutar `python tests/browser.py`. El script utiliza Edge instalado en Windows y vuelve a generar las capturas y la evidencia de interfaz.

La instalación nativa y la reproducción en un entorno Python nuevo fueron verificadas. La alternativa Docker Compose no se ejecutó porque el motor Docker no estaba iniciado. Los resultados son de esta captura; una carga diferente requiere repetir los contrastes y revisar los hallazgos.
