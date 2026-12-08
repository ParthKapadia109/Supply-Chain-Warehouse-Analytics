"""Render a static dashboard from the SQLite analysis exports."""
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parent
NAVY, MUTED, TEAL, ORANGE = '#142938', '#4b6575', '#007f78', '#b65229'


def read(name):
    with (ROOT / 'outputs' / f'{name}.csv').open(newline='', encoding='utf-8') as file:
        return list(csv.DictReader(file))


def horizontal(ax, rows, category, metric, title, subtitle, color, limit, percentage=False):
    labels = [r[category].title() for r in rows]
    values = [float(r[metric]) for r in rows]
    ax.barh(labels, values, height=.49, color=color)
    ax.set_xlim(0, limit)
    ax.invert_yaxis()
    ax.set_title(title, fontsize=15, color=NAVY, loc='left', pad=25, fontweight='bold')
    ax.text(0, 1.035, subtitle, transform=ax.transAxes, fontsize=9, color=MUTED)
    for index, value in enumerate(values):
        label = f'{value:.1f}%' if percentage else f'{int(value):,}'
        ax.text(value + limit * .027, index, label, fontsize=9, va='center', color=NAVY)
    if percentage:
        ax.xaxis.set_major_formatter(PercentFormatter(100))
    ax.tick_params(axis='both', length=0, labelcolor=MUTED, labelsize=9)
    ax.set_axisbelow(True)
    ax.grid(axis='x', color='#dae5e7')
    for spine in ax.spines.values():
        spine.set_visible(False)


def main():
    metrics = read('overview')[0]
    demand = read('product_demand')
    carriers = read('carrier_performance')
    locations = sorted(read('location_inventory'), key=lambda r: -int(r['low_stock_skus']))
    fig = plt.figure(figsize=(12.8, 8), facecolor='#f4f8f8')
    fig.patches.append(plt.Rectangle((0, .825), 1, .175, transform=fig.transFigure,
                                     color=NAVY, zorder=-1))
    fig.text(.055, .947, 'DA04  /  OPERATIONS ANALYTICS', color='#8ce1d2', fontsize=11, weight='bold')
    fig.text(.055, .889, 'Supply Chain & Warehouse Analytics', color='white', fontsize=27, weight='bold')
    fig.text(.055, .849, 'Inventory exposure, reported demand and shipping performance',
             color='#d7e7ec', fontsize=11)
    cards = [
        (metrics['sku_count'], 'Unique SKUs'),
        (f"{int(metrics['stock_units']):,}", 'Stock units'),
        (metrics['low_stock_skus'], 'Low-stock SKUs'),
        (f"{float(metrics['slow_shipping_pct']):.0f}%", 'Slow shipping share'),
    ]
    for index, (value, label) in enumerate(cards):
        x = .055 + .23 * index
        fig.patches.append(plt.Rectangle((x, .697), .2, .095, transform=fig.transFigure,
                                         color='white', zorder=-1))
        fig.text(x + .014, .741, value, color=NAVY, fontsize=23, weight='bold')
        fig.text(x + .014, .713, label, color=MUTED, fontsize=10)
    specs = [
        ([.15, .418, .35, .176], demand, 'product_type', 'units_sold', 'Demand by product type',
         'Reported units sold', TEAL, 25000, False),
        ([.638, .418, .3, .176], carriers, 'carrier', 'slow_shipping_pct', 'Slow shipping by carrier',
         'Share of SKU records above seven days', ORANGE, 55, True),
        ([.15, .124, .35, .169], locations, 'location', 'low_stock_skus', 'Low stock by location',
         'SKU count with 10 stock units or fewer', TEAL, 6, False),
    ]
    for position, *args in specs:
        horizontal(fig.add_axes(position, facecolor='white'), *args)
    fig.text(.638, .306, 'Inventory watchlist', color=NAVY, fontsize=15, weight='bold')
    watch = read('inventory_watchlist')
    zero = next((r for r in watch if int(r['stock_levels']) == 0), None)
    if zero:
        fig.text(.638, .255, f"{zero['sku']}  ·  {zero['location']}  ·  0 stock units", fontsize=11, color=NAVY)
    positive = [r for r in watch if int(r['stock_levels']) > 0]
    if positive:
        priority = max(positive, key=lambda r: int(r['units_sold']))
        fig.text(.638, .218,
                 f"{priority['sku']}  ·  {priority['stock_levels']} stock units  ·  {int(priority['units_sold']):,} sold",
                 fontsize=11, color=NAVY)
        fig.text(.638, .169, 'Sales period is unspecified.', fontsize=9, color=MUTED)
    fig.text(.055, .039, 'Source  /  Supplied SKU snapshot   •   Shipping duration uses a benchmark because delivery commitments are unavailable.',
             fontsize=9, color=MUTED)
    fig.savefig(ROOT.parent / 'DA04_Dashboard_Preview.png', dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == '__main__':
    main()
