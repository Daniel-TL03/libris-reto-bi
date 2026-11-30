-- Consulta independiente de los KPI. Cambiar los valores de parametros.
-- estado: '' = todas; 'yes' = cumplen; 'no' = no cumplen.
WITH parametros AS (
 SELECT 'base'::text escenario, ''::text categoria, 0::int libros_min,
        ''::text estado, 50.0::float8 maximo, 0.35::float8 minimo
), poblacion AS (
 SELECT r.*, (promedio_usd<=p.maximo AND proporcion_alta>=p.minimo) cumple
 FROM reto_bi.resultados r CROSS JOIN parametros p
 WHERE r.escenario=p.escenario AND (p.categoria='' OR r.categoria=p.categoria)
 AND r.libros>=p.libros_min
), visibles AS (
 SELECT r.* FROM poblacion r CROSS JOIN parametros p
 WHERE p.estado='' OR r.cumple=(p.estado='yes')
)
SELECT count(*) entidades, count(*) FILTER(WHERE cumple) seleccionadas,
 100.0*count(*) FILTER(WHERE cumple)/NULLIF(count(*),0) cumplimiento_pct,
 sum(promedio_usd*libros)/NULLIF(sum(libros),0) precio_medio_usd,
 100.0*sum(alta_valoracion)/NULLIF(sum(libros),0) alta_valoracion_pct,
 COALESCE(sum(libros),0) libros
FROM visibles;

-- Resultados esperados: base 6/174/4; cambio_precio 6/174/3; duplicado 6/174/4.
SELECT escenario,count(*) categorias,sum(libros) libros,
 count(*) FILTER(WHERE promedio_usd<=max_usd AND proporcion_alta>=min_proporcion) seleccionadas
FROM reto_bi.resultados GROUP BY escenario ORDER BY escenario;

-- Debe devolver cero filas: conservación exacta de los indicadores tras deduplicar.
SELECT categoria,libros,suma_gbp,promedio_gbp,alta_valoracion,proporcion_alta,
 promedio_usd,seleccionada,prioridad FROM reto_bi.resultados WHERE escenario='base'
EXCEPT
SELECT categoria,libros,suma_gbp,promedio_gbp,alta_valoracion,proporcion_alta,
 promedio_usd,seleccionada,prioridad FROM reto_bi.resultados WHERE escenario='duplicado';

-- Simulación: con 50 USD y 40%, únicamente HISTORICAL FICTION cumple en base.
SELECT categoria FROM reto_bi.resultados WHERE escenario='base'
 AND promedio_usd<=50 AND proporcion_alta>=0.40 ORDER BY promedio_usd;

-- Explicación del cambio de precio; variación de MYSTERY: 10.3638099375 USD.
SELECT b.categoria,b.promedio_usd base_usd,v.promedio_usd variante_usd,
 v.promedio_usd-b.promedio_usd diferencia,b.prioridad base_puesto,v.prioridad variante_puesto
FROM reto_bi.resultados b JOIN reto_bi.resultados v USING(categoria)
WHERE b.escenario='base' AND v.escenario='cambio_precio'
ORDER BY b.promedio_usd;
