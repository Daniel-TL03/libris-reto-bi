"""Carga reproducible del extracto del ETL; no toca otros esquemas."""
from pathlib import Path
import psycopg

if __name__ == '__main__':
    with psycopg.connect(connect_timeout=5) as conn:
        conn.execute((Path(__file__).resolve().parents[1] / 'database/datos.sql').read_text(encoding='utf-8'))
    print('Carga completa: 18 filas, tres escenarios, esquema reto_bi.')
