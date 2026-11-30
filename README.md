# Libris · Decisiones de catálogo

**Daniel Tomala Lainez · Inteligencia de Negocios · Reto BI**

Libris convierte los resultados del Reto ETL en una aplicación web para comparar categorías de libros y decidir cuáles cumplen un límite de precio y un mínimo de valoración. Consulta PostgreSQL desde el servidor y permite explorar tres escenarios y simular otros criterios sin modificar los datos originales.

![Vista general de Libris](screenshots/dashboard.png)

## Problema y objetivo

Una persona encargada de compras académicas necesita priorizar categorías. El criterio original selecciona las que tienen precio medio de hasta **50 USD** y al menos **35% de libros con cuatro o cinco estrellas**. El objetivo es explicar qué cumple, qué cambia entre escenarios y cómo afecta una modificación de los umbrales. El alcance es táctico; la consulta se realiza antes de una revisión de compra.

Los datos provienen del trabajo anterior: Books to Scrape y Frankfurter. Se incluyen seis categorías, 174 libros únicos por variante y tres escenarios independientes. Son datos de práctica y no un catálogo comercial vigente.

## Demostración

[Ver la demostración en video](https://daniel-tl03.github.io/libris-reto-bi/) · [Archivo MP4](docs/demostracion.mp4)

La página pública reproduce el video. Para utilizar la aplicación con su conexión real a PostgreSQL, sigue las instrucciones de instalación.

## Tecnologías y arquitectura

- Interfaz: HTML, CSS, JavaScript y gráficos SVG personalizados; adaptable a móvil.
- Servidor: Python 3.11, Flask, psycopg y Waitress.
- Base de datos: PostgreSQL 17; también se incluye una configuración Compose.
- Flujo: navegador → `GET /api/dashboard` → consultas PostgreSQL → clasificación y agregación → respuesta JSON → gráficos, indicadores y tabla.

El stack permite conectividad directa, una interfaz propia y pocas dependencias. Se separan frontend, backend, datos y documentación para facilitar mantenimiento. No se utilizan plataformas preconstruidas de BI. Las consultas de lectura acceden a `reto_bi.resultados` y `reto_bi.carga`; no hay arreglos de datos en el frontend que reemplacen la base.

## Instalación con Python y PostgreSQL

Requisitos: Python 3.11 o posterior, PostgreSQL iniciado y una base vacía llamada `reto_bi`. Crear la base con pgAdmin o `CREATE DATABASE reto_bi;`, usando una cuenta administrativa propia. Los comandos siguientes se ejecutan en PowerShell desde la raíz del repositorio.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:PGHOST = '127.0.0.1'
$env:PGPORT = '5432'
$env:PGDATABASE = 'reto_bi'
$env:PGUSER = Read-Host 'Usuario de PostgreSQL'
$claveBI = Read-Host 'Contraseña de PostgreSQL' -AsSecureString
$env:PGPASSWORD = [System.Net.NetworkCredential]::new('', $claveBI).Password
.\.venv\Scripts\python.exe backend/init_db.py
.\.venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8050 --call backend.serve:create_app
```

Abrir **http://127.0.0.1:8050**. Para detener la aplicación, pulsar `Ctrl+C` en la terminal. El servidor PostgreSQL debe permanecer activo. Las variables son propias de la sesión; `.env.example` es una referencia y no se carga automáticamente. No guardar contraseñas en el código ni publicar `.env`.

La inicialización crea el esquema `reto_bi` y carga las 18 filas preservadas del ETL. Repetirla reemplaza únicamente los datos de las tablas de ese esquema; no duplica filas ni modifica las tablas originales `reto_etl`. No ejecutarla sobre tablas personalizadas que se deseen conservar bajo el mismo nombre. No hace falta Internet para recargar los datos después de instalar las dependencias.

`Actualizar datos` vuelve a consultar la base y muestra la hora de consulta. La fecha de carga identifica la última inicialización; la tasa sigue siendo la de **19/11/2026**. No hay una actualización automática de las fuentes externas.

## Alternativa con Docker Compose

Con Docker Desktop iniciado, define una contraseña de desarrollo en la terminal y ejecuta:

```powershell
$claveBI = Read-Host 'Contraseña para la base del contenedor' -AsSecureString
$env:PGPASSWORD = [System.Net.NetworkCredential]::new('', $claveBI).Password
docker compose up --build
```

Abrir la misma dirección local. El contenedor web espera a PostgreSQL, inicializa la copia del extracto y sirve con Waitress. Cada arranque del contenedor web recarga el extracto fijo. El volumen conserva la base; `docker compose down` detiene los servicios. La ruta verificada en esta entrega es la instalación nativa con PostgreSQL 17.6; Compose se ofrece como alternativa y no fue ejecutado en esta máquina.

## Funcionalidades

1. Selector de base, cambio de precio y duplicado.
2. Filtros de categoría, clasificación y mínimo de libros; restablecimiento completo.
3. Seis KPI, barras de precio, dispersión, composición de valoraciones y comparación gráfica de escenarios.
4. Selección desde barras o puntos, explicación individual y exportación CSV de filas visibles.
5. Simulador con dos umbrales independientes, comparación contra la regla original y etiquetas de entrada o salida.
6. Estados de consulta, error recuperable y ausencia de resultados.

La prioridad se refiere al conjunto filtrado por categoría y mínimo de libros, antes de filtrar la clasificación. La comparación de escenarios siempre utiliza la regla original. Su población respeta categoría y mínimo de libros, pero no clasificación ni parámetros simulados. Esto evita comparar poblaciones elegidas por reglas distintas. Ningún escenario se suma a otro.

## Validación

Con las variables de PostgreSQL configuradas:

```powershell
.\.venv\Scripts\python.exe tests/validate.py
```

El script contrasta seis KPI con SQL independiente en 13 casos, coteja las 18 filas con el CSV del ETL, comprueba la igualdad base/duplicado, valida parámetros y verifica que la simulación no cambia las filas guardadas. La evidencia se guarda en `docs/evidencia_sql.json`. Las consultas para pgAdmin están en `database/validaciones.sql`.

Resultados originales: base **4** seleccionadas; cambio_precio **3**; duplicado **4**. Con 50 USD y 40% en base, queda **1**. Se documentan además las pruebas del navegador, filtros, errores, exportación y diseño a 390 px.

## Documentación y estructura

| Recurso | Contenido |
|---|---|
| [Diseño](docs/diseno.md) y [wireframe](docs/wireframe.png) | Audiencia, preguntas, arquitectura, justificación visual y operaciones OLAP. |
| [Diccionario de KPI](docs/indicadores.md) | Fórmulas, unidades, filtros, interpretación, responsable y acción. |
| [Validaciones](docs/validaciones.md) | Condiciones, resultados esperados y observados, y evidencias. |
| [Hallazgos](docs/hallazgos.md) | Interpretaciones numéricas, recomendación y límites. |
| [Procedencia](database/procedencia.json) | Fuentes y huellas de los CSV preservados del ETL anterior. |
| [Guion del video](docs/guion.md) | Recorrido de demostración. |

`backend/` contiene la API y la carga; `frontend/`, la interfaz; `database/`, el SQL reproducible y los extractos; `tests/`, la validación independiente; `screenshots/`, capturas reales; `docs/`, diseño y evidencias.

## Límites

El extracto está agregado por categoría y no ofrece detalle de libros individuales. Solo representa seis categorías de un portal de práctica. No hay dimensión temporal suficiente para tendencias; las variantes son escenarios de prueba. Los precios no incluyen costos adicionales y las estrellas no validan calidad académica. Los resultados apoyan una selección por reglas, no una afirmación causal ni una recomendación comercial real.
