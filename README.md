# DA04 — Supply Chain & Warehouse Analytics

This project analyzes inventory, demand, shipping performance, and suppliers using a dataset of 100 SKUs. It uses Python, SQLite, and Power BI.

## Dashboard Preview

![DA04 supply chain dashboard preview](outputs/dashboard-preview.png)

[Open the interactive dashboard](outputs/dashboard.html)

The dashboard includes KPI cards, demand and inventory charts, carrier and route comparisons, and a searchable SKU scorecard. You can filter by product type, location, carrier, transport mode, and supplier.

## Project Components

| Component | What it does |
| --- | --- |
| Python | Validates the source CSV and rebuilds the analysis and dashboard. |
| SQLite | Stores the SKU data and provides eight views for inventory, demand, shipping, and supplier analysis. |
| Browser dashboard | Shows interactive charts, filters, and a SKU scorecard. It works offline. |
| Power BI | Includes four editable pages for inventory, demand, logistics, and suppliers. |

## Key Findings

- **Inventory:** 17 SKUs had 10 or fewer units in stock. SKU68 in Bangalore had zero stock.
- **Demand:** Skincare accounted for 20,731 units, or 45% of reported units sold.
- **Shipping:** 33% of SKU records showed shipping times above seven days. The project uses seven days as a benchmark because the dataset has no promised delivery dates.

## How to Run

### View the dashboard without Python

Extract the project and double-click `outputs/dashboard.html` to open it in your browser.

### Rebuild the analysis and dashboard

Open a terminal in the `DA04` folder and run:

    python run_dashboard.py

Use `py run_dashboard.py` on Windows if `python` is unavailable. The launcher requires Python 3.9 or newer and opens the generated dashboard automatically.

### Open the SQL database or Power BI report

- **SQL:** Open `outputs/da04.sqlite` in a SQLite client. The view definitions are in `sql/analysis.sql`.
- **Power BI:** Open `powerbi/SupplyChain.pbip` in Power BI Desktop on Windows and select **Refresh**.