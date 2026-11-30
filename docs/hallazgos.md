# Hallazgos y recomendación de compra

## 1. El cambio de precio excluye a Mystery

Con todas las categorías, mínimo de libros en cero y umbrales originales de 50 USD y 35%, la base selecciona **4 de 6 categorías (66,67%)**. En cambio_precio selecciona **3 de 6 (50%)**: una categoría menos y una reducción de **16,67 puntos porcentuales**.

Mystery pasa de **41,713739 a 52,077549 USD** de precio medio: una diferencia de **10,363810 USD**. Su proporción de valoraciones altas se mantiene en **37,50%**. Sale por exceder el precio máximo, no por un cambio de valoración. Philosophy pasa del puesto 2 al 1 sin cambiar su precio de **44,132365 USD**. La tabla comparativa permite distinguir el cambio de elegibilidad de los movimientos de prioridad.

Este es un cambio controlado del ETL; no permite afirmar que los precios reales del mercado hayan subido. Los datos de Books to Scrape son ficticios y la tasa de cambio corresponde a una sola captura.

## 2. Exigir 40% de valoración alta reduce mucho las alternativas

En el escenario base, sin filtros adicionales y con máximo de **50 USD**, al subir el mínimo del **35% al 40%**, la selección pasa de **4 a 1 categoría**. El cambio neto es **−3** y el cumplimiento baja de **66,67% a 16,67%**.

Solo **Historical Fiction** permanece seleccionada: **12 de 26 libros** tienen cuatro o cinco estrellas (**46,15%**), con precio medio de **44,245528 USD**. Mystery (37,50%), Philosophy (36,36%) y Sequential Art (38,67%) dejan de cumplir la proporción mínima. El simulador y la columna de cambios explican esas salidas.

Las estrellas no constituyen una medición validada de calidad académica. Además, las categorías tienen tamaños distintos; no se deben promediar sus porcentajes sin ponderar por número de libros.

## 3. El duplicado no aumenta la cobertura

Con la regla original y sin filtros, el escenario duplicado conserva **174 libros únicos**, **6 categorías**, **4 seleccionadas**, sus precios y sus prioridades. La auditoría registra **175 filas de entrada y un duplicado eliminado**. Los indicadores de las seis categorías coinciden exactamente con la base.

El resultado demuestra la conservación para el registro repetido incluido en esta prueba. No demuestra que cualquier error de una fuente futura vaya a resolverse automáticamente: una misma URL con atributos contradictorios necesita revisión.

## Acción recomendada

El encargado de compras puede preparar una lista preliminar con **Mystery, Philosophy, Historical Fiction y Sequential Art** bajo los criterios originales. Antes de confirmar, debe revisar la vigencia del precio de Mystery: en la variante de precio queda fuera y **Philosophy** pasa a encabezar la prioridad. Si la política académica exige al menos 40% de libros con valoración alta, debe reducir la lista a **Historical Fiction**, sin presentar esa reducción como un error del sistema.

Para una compra real, el responsable tendría que sustituir el catálogo de práctica por un catálogo verificable, confirmar disponibilidad e incorporar impuestos, envío y criterios académicos. Esta aplicación es una demostración de selección por reglas sobre seis categorías; no determina causalidad, rentabilidad ni conveniencia de títulos individuales.
