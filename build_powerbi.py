"""Generate an editable Power BI Project from the validated CSV."""
import base64
import json

FABRIC = 'https://developer.microsoft.com/json-schemas/fabric/item'
MODEL = 'SupplyChain.SemanticModel'
REPORT = 'SupplyChain.Report'
TABLE = 'Supply Chain'
MEASURES = {
    'SKU Count': ('Overview', '#,0', 'COUNTROWS({t})'),
    'Units Sold': ('Demand', '#,0', 'SUM({t}[units_sold])'),
    'Stock Units': ('Inventory', '#,0', 'SUM({t}[stock_levels])'),
    'Reported Revenue': ('Demand', '#,0.00', 'SUM({t}[revenue])'),
    'Low-stock SKUs': ('Inventory', '#,0', 'COALESCE(CALCULATE([SKU Count], KEEPFILTERS({t}[stock_levels] <= 10)), 0)'),
    'Zero-stock SKUs': ('Inventory', '#,0', 'COALESCE(CALCULATE([SKU Count], KEEPFILTERS({t}[stock_levels] = 0)), 0)'),
    'Slow Shipping SKUs': ('Logistics', '#,0', 'COALESCE(CALCULATE([SKU Count], KEEPFILTERS({t}[shipping_days] > 7)), 0)'),
    'Slow Shipping Share': ('Logistics', '0.0%', 'DIVIDE([Slow Shipping SKUs], [SKU Count])'),
    'Avg Shipping Days': ('Logistics', '0.00', 'AVERAGE({t}[shipping_days])'),
    'Avg Shipping Cost': ('Logistics', '0.00', 'AVERAGE({t}[shipping_cost])'),
    'Avg Supplier Lead Days': ('Suppliers', '0.00', 'AVERAGE({t}[supplier_lead_days])'),
    'Avg Reported Defect Rate': ('Suppliers', '0.00', 'AVERAGE({t}[defect_rate])'),
}


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def definition(path, schema, revision, **data):
    write_json(path, {'$schema': f'{FABRIC}/report/definition/{schema}/{revision}/schema.json', **data})


def projection(name):
    kind = 'Measure' if name in MEASURES else 'Column'
    return {
        'field': {kind: {'Expression': {'SourceRef': {'Entity': TABLE}}, 'Property': name}},
        'queryRef': f'{TABLE}.{name}', 'nativeQueryRef': name, 'active': True,
    }


def visual(path, name, kind, position, roles, sort=None):
    query = {'queryState': {role: {'projections': [projection(field) for field in fields]}
                            for role, fields in roles.items()}}
    if sort:
        query['sortDefinition'] = {
            'sort': [{'field': projection(sort)['field'], 'direction': 'Descending'}],
            'isDefaultSort': False,
        }
    x, y, width, height = position
    definition(path / 'visuals' / name / 'visual.json', 'visualContainer', '2.0.0',
               name=name, position={'x': x, 'y': y, 'width': width, 'height': height},
               visual={'visualType': kind, 'query': query, 'drillFilterOtherVisuals': True})


def page(path, name, title, metrics, slicer, charts, columns):
    folder = path / name
    definition(folder / 'page.json', 'page', '2.0.0', name=name, displayName=title,
               displayOption='FitToPage', width=1280, height=720)
    for index, measure in enumerate(metrics):
        visual(folder, f'card{index}', 'card', (24 + 245 * index, 20, 230, 100),
               {'Values': [measure]})
    visual(folder, 'filter', 'slicer', (1004, 20, 252, 100), {'Values': [slicer]})
    for index, (category, measure) in enumerate(charts):
        visual(folder, f'chart{index}', 'clusteredBarChart',
               (24 + 624 * index, 136, 608, 300),
               {'Category': [category], 'Y': [measure]}, sort=measure)
    visual(folder, 'detail', 'tableEx', (24, 452, 1232, 245), {'Values': columns})


def build_powerbi(path, columns, csv_bytes):
    report = path / REPORT
    model = path / MODEL
    root_schema = 'https://developer.microsoft.com/json-schemas/fabric/pbip'
    write_json(path / 'SupplyChain.pbip', {
        '$schema': f'{root_schema}/pbipProperties/1.0.0/schema.json', 'version': '1.0',
        'artifacts': [{'report': {'path': REPORT}}], 'settings': {'enableAutoRecovery': True},
    })
    write_json(report / 'definition.pbir', {
        '$schema': f'{FABRIC}/report/definitionProperties/2.0.0/schema.json', 'version': '4.0',
        'datasetReference': {'byPath': {'path': f'../{MODEL}'}},
    })
    write_json(model / 'definition.pbism', {
        '$schema': f'{FABRIC}/semanticModel/definitionProperties/1.0.0/schema.json',
        'version': '1.0', 'settings': {},
    })
    dax = [{'name': name, 'expression': formula.format(t=f"'{TABLE}'"), 'formatString': fmt,
            'displayFolder': folder}
           for name, (folder, fmt, formula) in MEASURES.items()]
    encoded = base64.b64encode(csv_bytes).decode('ascii')
    m_types = {str: 'type text', int: 'Int64.Type', float: 'type number'}
    tabular_types = {str: 'string', int: 'int64', float: 'double'}
    types = ', '.join(f'{{"{name}", {m_types[kind]}}}' for _, name, kind in columns)
    expression = [
        'let',
        f'    Data = Binary.FromText("{encoded}", BinaryEncoding.Base64),',
        '    Raw = Csv.Document(Data, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        '    Headers = Table.PromoteHeaders(Raw, [PromoteAllScalars=true]),',
        f'    Typed = Table.TransformColumnTypes(Headers, {{{types}}}, "en-US")',
        'in',
        '    Typed',
    ]
    table = {
        'name': TABLE,
        'columns': [{'name': name, 'dataType': tabular_types[kind], 'sourceColumn': name,
                     'summarizeBy': 'none'} for _, name, kind in columns],
        'measures': dax,
        'partitions': [{'name': 'SKU snapshot', 'mode': 'import',
                        'source': {'type': 'm', 'expression': expression}}],
    }
    write_json(model / 'model.bim', {
        'name': 'SupplyChain', 'compatibilityLevel': 1567,
        'model': {'culture': 'en-US', 'defaultPowerBIDataSourceVersion': 'powerBI_V3', 'tables': [table]},
    })
    layout = report / 'definition'
    definition(layout / 'version.json', 'versionMetadata', '1.0.0', version='1.0.0')
    definition(layout / 'report.json', 'report', '2.0.0',
               themeCollection={'baseTheme': {'name': 'CY24SU06', 'reportVersionAtImport': '5.55',
                                              'type': 'SharedResources'}})
    pages = layout / 'pages'
    page(pages, 'Inventory', 'Inventory',
         ['SKU Count', 'Stock Units', 'Low-stock SKUs', 'Zero-stock SKUs'], 'location',
         [('location', 'Stock Units'), ('product_type', 'Low-stock SKUs')],
         ['sku', 'product_type', 'location', 'stock_levels', 'units_sold', 'supplier_lead_days'])
    page(pages, 'Demand', 'Demand mix',
         ['Units Sold', 'Reported Revenue', 'SKU Count', 'Low-stock SKUs'], 'product_type',
         [('product_type', 'Units Sold'), ('product_type', 'Reported Revenue')],
         ['product_type', 'customer_demographics', 'SKU Count', 'Units Sold', 'Reported Revenue'])
    page(pages, 'Logistics', 'Logistics',
         ['Avg Shipping Days', 'Slow Shipping Share', 'Slow Shipping SKUs', 'Avg Shipping Cost'], 'carrier',
         [('carrier', 'Slow Shipping Share'), ('mode', 'Avg Shipping Days')],
         ['mode', 'route', 'SKU Count', 'Avg Shipping Days', 'Slow Shipping Share', 'Avg Shipping Cost'])
    page(pages, 'Suppliers', 'Supplier performance',
         ['SKU Count', 'Avg Supplier Lead Days', 'Avg Reported Defect Rate', 'Low-stock SKUs'], 'supplier',
         [('supplier', 'Avg Supplier Lead Days'), ('supplier', 'Avg Reported Defect Rate')],
         ['supplier', 'inspection', 'SKU Count', 'Avg Supplier Lead Days', 'Avg Reported Defect Rate'])
    definition(pages / 'pages.json', 'pagesMetadata', '1.0.0',
               pageOrder=['Inventory', 'Demand', 'Logistics', 'Suppliers'], activePageName='Inventory')
