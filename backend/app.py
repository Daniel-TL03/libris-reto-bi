"""API de análisis: cada consulta lee PostgreSQL; la simulación es transitoria."""
import os
import math
from datetime import datetime, timezone
from pathlib import Path
import psycopg
from psycopg.rows import dict_row
from flask import Flask, jsonify, request, send_from_directory

ROOT = Path(__file__).resolve().parents[1]
app = Flask(__name__, static_folder=str(ROOT / 'frontend'), static_url_path='/static')
SCENARIOS = ['base', 'cambio_precio', 'duplicado']

def connect():
    return psycopg.connect(connect_timeout=5, row_factory=dict_row)

def classify(rows, maximum, minimum):
    result = []
    for row in rows:
        r = dict(row)
        r['selected'] = r['promedio_usd'] <= maximum and r['proporcion_alta'] >= minimum
        r['original'] = r['promedio_usd'] <= r['max_usd'] and r['proporcion_alta'] >= r['min_proporcion']
        r['event'] = ('Entra' if r['selected'] else 'Sale') if r['selected'] != r['original'] else 'Sin cambio'
        r['rank'] = None
        result.append(r)
    chosen = sorted((r for r in result if r['selected']), key=lambda r: (r['promedio_usd'], -r['proporcion_alta'], r['categoria']))
    for i, r in enumerate(chosen, 1):
        r['rank'] = i
    return sorted(result, key=lambda r: r['promedio_usd'])

def kpis(rows):
    n = len(rows)
    books = sum(r['libros'] for r in rows)
    selected = sum(r['selected'] for r in rows)
    original = sum(r['original'] for r in rows)
    return dict(entities=n, selected=selected, compliance=100*selected/n if n else None,
                books=books, mean_usd=sum(r['promedio_usd']*r['libros'] for r in rows)/books if books else None,
                high_pct=100*sum(r['alta_valoracion'] for r in rows)/books if books else None,
                original=original, delta=selected-original)

@app.get('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.get('/api/dashboard')
def dashboard():
    try:
        scenario = request.args.get('scenario', 'base')
        if scenario not in SCENARIOS:
            raise ValueError('Escenario no válido.')
        maximum = float(request.args.get('maximum', 50))
        minimum = float(request.args.get('minimum', 35)) / 100
        books = int(request.args.get('books', 0))
        if not math.isfinite(maximum) or not math.isfinite(minimum) or not 0 <= maximum <= 1000 or not 0 <= minimum <= 1 or not 0 <= books <= 10000:
            raise ValueError('Los umbrales están fuera del rango permitido.')
        category = request.args.get('category', '')
        status = request.args.get('status', '')
        if status not in ['', 'yes', 'no']:
            raise ValueError('Estado no válido.')
        with connect() as conn:
            conn.execute('SET TRANSACTION READ ONLY')
            all_rows = conn.execute('SELECT * FROM reto_bi.resultados ORDER BY escenario,categoria').fetchall()
            metadata = conn.execute('SELECT * FROM reto_bi.carga').fetchone()
        if len(all_rows) != 18 or metadata is None:
            return jsonify(error='Inicializa la base con database/datos.sql antes de consultar.'), 503
        def population(s):
            return [r for r in all_rows if r['escenario'] == s and (not category or r['categoria'] == category) and r['libros'] >= books]
        evaluated = classify(population(scenario), maximum, minimum)
        visible = [r for r in evaluated if not status or r['selected'] == (status == 'yes')]
        comparison = []
        base = {r['categoria']: r for r in classify(population('base'), 50, .35)}
        for s in SCENARIOS:
            for r in classify(population(s), 50, .35):
                b = base[r['categoria']]
                r['delta_usd'] = r['promedio_usd'] - b['promedio_usd']
                r['base_usd'], r['base_rank'], r['base_selected'] = b['promedio_usd'], b['rank'], b['selected']
                r['change'] = ('Entra' if r['selected'] else 'Sale') if r['selected'] != b['selected'] else ('Cambia de puesto' if r['rank'] != b['rank'] else 'Se conserva')
                comparison.append(r)
        return jsonify(rows=visible, kpis=kpis(visible), simulation=kpis(evaluated), comparison=comparison,
                       categories=sorted({r['categoria'] for r in all_rows}), scenario=scenario,
                       maximum=maximum, minimum=minimum, metadata=metadata,
                       queried_at=datetime.now(timezone.utc).isoformat())
    except (ValueError, OverflowError):
        return jsonify(error='Parámetros inválidos. Revisa escenario, filtros y umbrales.'), 400
    except psycopg.Error:
        app.logger.warning('No se pudo consultar PostgreSQL.')
        return jsonify(error='No se pudo consultar PostgreSQL. Comprueba el servicio y la configuración del servidor.'), 503

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=int(os.environ.get('PORT', 8050)), debug=False)
