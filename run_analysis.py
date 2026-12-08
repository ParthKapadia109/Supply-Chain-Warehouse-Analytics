"""Validate the source, rebuild SQLite and export the analysis and Power BI project."""
import csv
import math
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

from build_powerbi import build_powerbi

ROOT = Path(__file__).resolve().parent
COLS = [
    ('Product type', 'product_type', str), ('SKU', 'sku', str),
    ('Price', 'price', float), ('Availability', 'availability', int),
    ('Number of products sold', 'units_sold', int), ('Revenue generated', 'revenue', float),
    ('Customer demographics', 'customer_demographics', str), ('Stock levels', 'stock_levels', int),
    ('Lead times', 'operational_lead_days', int), ('Order quantities', 'order_quantity', int),
    ('Shipping times', 'shipping_days', int), ('Shipping carriers', 'carrier', str),
    ('Shipping costs', 'shipping_cost', float), ('Supplier name', 'supplier', str),
    ('Location', 'location', str), ('Lead time', 'supplier_lead_days', int),
    ('Production volumes', 'production_volume', int), ('Manufacturing lead time', 'manufacturing_lead_days', int),
    ('Manufacturing costs', 'manufacturing_cost', float), ('Inspection results', 'inspection', str),
    ('Defect rates', 'defect_rate', float), ('Transportation modes', 'mode', str),
    ('Routes', 'route', str), ('Costs', 'reported_cost', float),
]
EXPORTS = {
    'overview': 'sku_count', 'product_demand': 'units_sold DESC, product_type',
    'inventory_watchlist': 'stock_levels, units_sold DESC, sku',
    'carrier_performance': 'slow_shipping_pct DESC, carrier',
    'route_performance': 'mode, route', 'supplier_performance': 'avg_supplier_lead_days DESC, supplier',
    'location_inventory': 'stock_units DESC, location', 'shipping_distribution': 'shipping_days',
}


def load_source():
    with (ROOT / 'data/supply_chain_data.csv').open(encoding='utf-8-sig', newline='') as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != [header for header, _, _ in COLS]:
            raise ValueError('Source headers differ from the expected dataset.')
        rows = []
        seen = set()
        for row in reader:
            if None in row or any(value is None or not value.strip() for value in row.values()):
                raise ValueError(f'Missing or extra value on CSV line {reader.line_num}.')
            values = tuple(convert(row[header].strip()) for header, _, convert in COLS)
            if any(isinstance(v, (int, float)) and (not math.isfinite(v) or v < 0) for v in values):
                raise ValueError(f'Invalid numeric value on CSV line {reader.line_num}.')
            sku = values[1].casefold()
            if sku in seen:
                raise ValueError(f'Duplicate SKU on CSV line {reader.line_num}.')
            seen.add(sku)
            rows.append(values)
        if not rows:
            raise ValueError('The source has no records.')
        return rows


def write_csv(path, headers, rows):
    with path.open('w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(headers)
        writer.writerows(rows)


def main():
    rows = load_source()
    output = ROOT / 'outputs'
    output.mkdir(exist_ok=True)
    names = [name for _, name, _ in COLS]
    sql_types = {str: 'TEXT', int: 'INTEGER', float: 'REAL'}
    definitions = [f'{name} {sql_types[convert]} NOT NULL' for _, name, convert in COLS]
    with TemporaryDirectory(dir=output) as temp:
        staging = Path(temp)
        db = staging / 'da04.sqlite'
        connection = sqlite3.connect(db)
        try:
            with connection:
                connection.execute(f"CREATE TABLE sku ({', '.join(definitions)}, PRIMARY KEY (sku))")
                placeholders = ', '.join('?' for _ in names)
                connection.executemany(f'INSERT INTO sku VALUES ({placeholders})', rows)
                connection.executescript((ROOT / 'sql/analysis.sql').read_text(encoding='utf-8'))
            for view, order in EXPORTS.items():
                result = connection.execute(f'SELECT * FROM {view} ORDER BY {order}')
                write_csv(staging / f'{view}.csv', [column[0] for column in result.description], result)
            if connection.execute('PRAGMA integrity_check').fetchone() != ('ok',):
                raise RuntimeError('SQLite integrity check failed.')
        finally:
            connection.close()
        write_csv(staging / 'sku.csv', names, rows)
        build_powerbi(ROOT / 'powerbi', COLS, (staging / 'sku.csv').read_bytes())
        for file in staging.iterdir():
            file.replace(output / file.name)
    print(f'Processed {len(rows)} unique SKUs. SQL, CSV and Power BI outputs are ready.')


if __name__ == '__main__':
    main()
