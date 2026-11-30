# Diseño de Libris

## Decisión y audiencia

La aplicación está dirigida a una persona encargada de planificar una compra académica de libros. Su tarea es seleccionar y ordenar categorías que ofrezcan un precio medio aceptable y una proporción mínima de libros bien valorados. El alcance es táctico: ayuda a distribuir la atención entre categorías, no a emitir órdenes de compra ni a recomendar títulos individuales.

Se consultaría antes de cada revisión de compra o cuando se disponga de una nueva carga del ETL. En esta entrega se conserva una captura fija de noviembre de 2026; pulsar **Actualizar datos** vuelve a consultar PostgreSQL, pero no descarga nuevas fuentes ni actualiza la tasa de cambio.

## Preguntas de negocio

1. ¿Qué categorías cumplen simultáneamente el precio máximo y la proporción mínima de valoraciones altas?
2. ¿Cuál tiene el menor precio medio entre las categorías seleccionadas?
3. ¿Qué categoría deja de cumplir cuando cambia el precio de entrada y cómo se reorganiza la prioridad?
4. ¿Cuánto cambia la selección al exigir una proporción mayor de libros con cuatro o cinco estrellas?
5. ¿La limpieza evita que un registro duplicado cambie el resultado?

## Organización prevista

![Wireframe del dashboard](wireframe.png)

La cabecera identifica el propósito, la conexión y la carga. Después aparecen escenario y filtros, seis indicadores y un mensaje que resume la selección. El bloque central combina comparación de precios, relación precio-valoración, composición y simulador. La comparación de escenarios y la tabla cierran la exploración. El detalle explica por qué una categoría cumple o no cada condición.

El verde identifica selección; el gris identifica categorías fuera de la regla en las barras. La dispersión usa ámbar para los puntos que requieren revisar un umbral. La decisión también aparece por escrito para no depender únicamente del color. En pantallas pequeñas las columnas pasan a una sola y las tablas permiten desplazamiento dentro de su contenedor.

## Justificación de gráficos

| Visualización | Pregunta que responde | Criterio de diseño |
|---|---|---|
| Barras horizontales ordenadas | ¿Qué categoría cuesta menos? | Longitud proporcional al precio, origen cero, etiquetas en USD y orden ascendente. |
| Dispersión | ¿Qué combinación de precio y valoración permite entrar? | Eje X en USD, eje Y como proporción; límites visibles y zona de cumplimiento sombreada. |
| Barras apiladas al 100% | ¿Qué proporción de libros recibe valoraciones altas? | Compara 4–5 estrellas frente a 1–3 sin confundir tamaño de categoría con calidad relativa. |
| Barras de cumplimiento por escenario | ¿Qué variante altera el resultado? | Misma población y regla original; nunca suma variantes ni las presenta como períodos. |

No hay gráfico temporal: solo se dispone de una fecha de tasa y de variantes independientes. La tabla de cambios muestra el precio y la prioridad antes y después; así se distingue una salida de una simple reorganización.

## Datos y arquitectura

Navegador (HTML, CSS, JavaScript y SVG) → API Flask → clasificación y agregaciones Python → PostgreSQL.

El servidor consulta `reto_bi.resultados`, con clave `(escenario, categoria)`. La granularidad es **una categoría por escenario**: seis categorías y tres escenarios, 18 filas en total. `reto_bi.carga` registra cuándo se inicializó la copia analítica. No se utilizan vistas. Las consultas efectivas están en `backend/app.py`; las de contraste están en `database/validaciones.sql` y `tests/validate.py`.

Los CSV de salida del ETL anterior se preservan y se cargan con `database/datos.sql`. La API no lee esos CSV durante la navegación: cada actualización ejecuta consultas reales a PostgreSQL en una transacción de solo lectura. Las credenciales se toman del entorno del servidor y no llegan al navegador. El simulador aplica parámetros en memoria; no ejecuta `UPDATE`, `INSERT` ni `DELETE`.

Flask y psycopg permiten mantener pequeña la capa de servidor y conectarla directamente a PostgreSQL. HTML, CSS y JavaScript permiten personalizar la interfaz sin introducir una plataforma de dashboards. SVG cubre cuatro gráficos sencillos con elementos accesibles y sin dependencias de red. La solución puede ejecutarse con Python y PostgreSQL o con Compose. La separación entre datos, API e interfaz facilita cambiar una regla o un gráfico sin rehacer el resto.

## Interacciones y OLAP

| Interacción | Operación asociada | Alcance real |
|---|---|---|
| Elegir un escenario | Slice | Fija una variante; no mezcla sus filas con las otras. |
| Combinar categoría, clasificación y mínimo de libros | Dice | Restringe simultáneamente la población con varias condiciones. |
| Pulsar una barra o un punto y abrir la categoría | Drill-down | Pasa del agregado a la explicación de una categoría; no llega al libro individual. |
| Restablecer filtros | Roll-up funcional | Regresa al resumen de categorías. No existe una jerarquía geográfica o temporal formal. |

La prioridad se calcula después de categoría y mínimo de libros, pero antes de clasificación. En un subconjunto expresa la posición dentro de ese subconjunto. El simulador compara la selección original y simulada antes del filtro de clasificación, evitando ocultar las categorías que salen. La comparación entre escenarios ignora tanto ese filtro como los umbrales simulados y lo indica junto al gráfico.

## Regla original

Una categoría se selecciona si `promedio_usd <= 50` **y** `proporcion_alta >= 0.35`. Entre las seleccionadas se ordena por precio ascendente, proporción alta descendente y categoría. La precisión completa se usa en las decisiones; los valores de pantalla se redondean solo para lectura.
