"""Contrasta la API con agregaciones SQL independientes sobre PostgreSQL real."""
import sys
import json
import math
import csv
from pathlib import Path
from datetime import datetime, timezone
import psycopg

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))
from app import app

SQL = '''WITH p AS (
 SELECT *, (promedio_usd<=%s AND proporcion_alta>=%s) ok
 FROM reto_bi.resultados WHERE escenario=%s AND (%s='' OR categoria=%s) AND libros>=%s
), v AS (SELECT * FROM p WHERE %s='' OR ok=(%s='yes'))
SELECT count(*),count(*) FILTER(WHERE ok),
 100.0*count(*) FILTER(WHERE ok)/NULLIF(count(*),0),
 COALESCE(sum(libros),0),sum(promedio_usd*libros)/NULLIF(sum(libros),0),
 100.0*sum(alta_valoracion)/NULLIF(sum(libros),0)
FROM v'''

def run():
    cases = [dict(scenario=s) for s in ['base','cambio_precio','duplicado']]
    cases += [dict(scenario='base',minimum=40),dict(scenario='base',maximum=45),
              dict(scenario='cambio_precio',maximum=55),dict(scenario='base',category='MYSTERY'),
              dict(scenario='base',status='yes'),dict(scenario='base',status='no'),
              dict(scenario='base',books=30),dict(scenario='base',books=999),
              dict(scenario='base',category='TRAVEL',maximum=0,minimum=100),
              dict(scenario='base',category='CLASSICS',status='yes')]
    client = app.test_client()
    evidence = []
    keys = ['entities','selected','compliance','books','mean_usd','high_pct']
    with psycopg.connect() as conn:
        before = conn.execute('SELECT * FROM reto_bi.resultados ORDER BY escenario,categoria').fetchall()
        for case in cases:
            response=client.get('/api/dashboard',query_string=case)
            assert response.status_code==200
            actual=response.json['kpis']
            maximum=case.get('maximum',50); minimum=case.get('minimum',35)/100
            category=case.get('category',''); status=case.get('status','')
            expected=conn.execute(SQL,(maximum,minimum,case['scenario'],category,category,case.get('books',0),status,status)).fetchone()
            expected=dict(zip(keys,expected))
            for key,value in expected.items():
                assert actual[key] is None if value is None else math.isclose(actual[key],float(value),rel_tol=1e-10), (case,key,actual[key],value)
            evidence.append(dict(condicion=case,esperado={k:float(v) if v is not None else None for k,v in expected.items()},observado=actual,resultado='CORRECTO'))
        for scenario,n in [('base',4),('cambio_precio',3),('duplicado',4)]:
            result=client.get('/api/dashboard',query_string={'scenario':scenario}).json
            assert result['kpis']['selected']==n and result['kpis']['books']==174
        base=conn.execute("SELECT categoria,libros,suma_gbp,promedio_gbp,alta_valoracion,proporcion_alta,promedio_usd,seleccionada,prioridad FROM reto_bi.resultados WHERE escenario='base' ORDER BY categoria").fetchall()
        duplicate=conn.execute("SELECT categoria,libros,suma_gbp,promedio_gbp,alta_valoracion,proporcion_alta,promedio_usd,seleccionada,prioridad FROM reto_bi.resultados WHERE escenario='duplicado' ORDER BY categoria").fetchall()
        assert base==duplicate
        original=list(csv.DictReader((ROOT/'database/consulta_escenarios.csv').open(encoding='utf-8-sig')))
        for r in original:
            row=conn.execute('SELECT promedio_usd,proporcion_alta,seleccionada,prioridad FROM reto_bi.resultados WHERE escenario=%s AND categoria=%s',(r['escenario'],r['categoria'])).fetchone()
            assert math.isclose(row[0],float(r['promedio_usd']),rel_tol=1e-12)
            assert math.isclose(row[1],float(r['proporcion_alta']),rel_tol=1e-12)
            assert row[2] == (r['seleccionada']=='True')
            assert row[3] == (int(float(r['prioridad_sql'])) if r['prioridad_sql'] else None)
        assert before==conn.execute('SELECT * FROM reto_bi.resultados ORDER BY escenario,categoria').fetchall()
        version=conn.execute('select version()').fetchone()[0]
    for query in [{'scenario':'inexistente'},{'maximum':'nan'},{'minimum':101},{'books':-1},{'status':'error'}]:
        assert client.get('/api/dashboard',query_string=query).status_code==400
    output=dict(fecha=datetime.now(timezone.utc).isoformat(),postgresql=version,casos=evidence,
                controles=['18 filas coinciden con el extracto ETL','Base y duplicado idénticos','Simulaciones no alteran datos','5 parámetros inválidos rechazados'],resultado='TODAS LAS VERIFICACIONES CORRECTAS')
    (ROOT/'docs/evidencia_sql.json').write_text(json.dumps(output,indent=2,ensure_ascii=False),encoding='utf-8')
    print(output['resultado'],len(cases),'casos de seis KPI; 18 filas cotejadas.')

if __name__=='__main__':
    run()
