# Diccionario de indicadores

La unidad de decisión es la categoría. Cada consulta trabaja con un solo escenario. Los KPI de cabecera usan las filas visibles después de aplicar categoría, mínimo de libros, regla simulada y filtro de clasificación. Los promedios de precio y valoración se ponderan por libros; no se promedian porcentajes de categorías.

Sea **V** el conjunto visible; **n** su número de categorías; **B** la suma de libros; **S** las categorías que cumplen ambos umbrales; **A** la suma de libros con cuatro o cinco estrellas. Los seis indicadores se recalculan juntos. El responsable de interpretar y actuar es el encargado de compras académicas, salvo el control de volumen, que también corresponde al responsable de datos.

| Indicador | Significado, fórmula y unidad | Comparación y dirección esperada | Interpretación y acción |
|---|---|---|---|
| Categorías evaluadas | `COUNT(V)`. Categorías. Granularidad agregada del escenario filtrado. | Seis en el catálogo completo. No tiene dirección universal. | Compras verifica la cobertura antes de comparar resultados; si disminuye, revisar filtros. |
| Cumplen la regla | `SUM(precio <= máximo AND proporción >= mínimo)`. Categorías. | Comparar con la selección original para los mismos filtros; cuatro en base completa. Mayor cobertura puede ser útil, pero no justifica relajar criterios sin revisión. | Compras identifica las alternativas elegibles y prepara una lista priorizada. |
| Cumplimiento | `100 × S / n`. Porcentaje de categorías. | Base completa: 66,67%. Una subida significa mayor proporción elegible, no necesariamente mejor calidad. | Compras decide si los requisitos dejan suficientes alternativas. Con filtro “cumplen” puede llegar a 100% por construcción. |
| Precio medio por libro | `SUM(promedio_usd × libros) / B`. USD por libro. | Base completa: 45,23 USD. Se prefiere menor precio manteniendo la valoración requerida. | Compras compara el costo medio del conjunto; no es el total necesario para adquirir el catálogo. |
| Libros de 4–5 estrellas | `100 × A / B`. Porcentaje de libros. | Base completa: 36,78%. Se prefiere una proporción mayor, bajo las limitaciones de la fuente. | Compras revisa la composición del conjunto; no equivale al porcentaje de categorías seleccionadas. |
| Libros evaluados | `SUM(libros)`. Libros únicos dentro de V. | 174 en cualquiera de los escenarios completos. No tiene dirección de mejora por sí mismo. | Compras y responsable de datos comprueban cobertura y ausencia de doble conteo. |

**Filtros aplicables a los seis:** escenario, categoría, mínimo de libros y clasificación. Los umbrales afectan directamente selección y cumplimiento; al filtrar por clasificación también cambian la población de los demás indicadores. Una población vacía devuelve cero para conteos y “—” para medias y porcentajes sin denominador.

## Indicadores del simulador

| Indicador | Fórmula | Referencia, responsable y acción |
|---|---|---|
| Selección original | Cantidad de categorías con `precio <= max_usd` y `proporción >= min_proporcion`, sobre categoría y mínimo de libros activos. | Regla guardada del escenario: 50 USD y 35%. Compras conserva esta referencia antes de probar cambios. |
| Selección simulada | Cantidad con los dos parámetros de los controles. | Misma población, sin filtro de clasificación. Compras evalúa alternativas. |
| Cambio neto | Selección simulada menos original. Categorías. | Cero significa igual cantidad; consultar “Entra” y “Sale” para saber si son las mismas entidades. Compras revisa las categorías afectadas antes de cambiar su criterio. |

La dirección deseable del cambio neto depende del propósito: un filtro más exigente puede reducir alternativas y seguir siendo pertinente. Los tres indicadores del simulador no deben interpretarse como crecimiento temporal.
