"""Rebuild the project and open its offline dashboard in the default browser."""
import argparse
import csv
import json
import webbrowser

from run_analysis import COLS, ROOT, main as run_analysis

OUTPUT = ROOT / 'outputs'


def render():
    with (OUTPUT / 'sku.csv').open(encoding='utf-8', newline='') as file:
        rows = [{name: convert(row[name]) for _, name, convert in COLS}
                for row in csv.DictReader(file)]
    template = (ROOT / 'dashboard_template.html').read_text(encoding='utf-8')
    script = (ROOT / 'dashboard.js').read_text(encoding='utf-8')
    data = json.dumps(rows, ensure_ascii=True).replace('<', '\\u003c')
    path = OUTPUT / 'dashboard.html'
    path.write_text(template.replace('/* DASHBOARD_SCRIPT */', script)
                    .replace('<!-- SKU_DATA -->', data), encoding='utf-8')
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-open', action='store_true', help='Generate the dashboard without opening it.')
    args = parser.parse_args()
    run_analysis()
    path = render()
    print(f'Dashboard ready: {path}')
    if not args.no_open:
        try:
            opened = webbrowser.open(path.as_uri())
        except (webbrowser.Error, OSError):
            opened = False
        if not opened:
            print('Open the dashboard file above in your browser.')


if __name__ == '__main__':
    main()
