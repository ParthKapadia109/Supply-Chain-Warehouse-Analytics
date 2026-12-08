# DA04 — Supply Chain & Warehouse Analytics

This project analyzes inventory, demand, shipping performance, and suppliers using a dataset of 100 SKUs. It uses Python, SQLite, and Power BI.

## Dashboard Preview

![DA04 supply chain dashboard preview](outputs/dashboard-preview.png)

To use the **interactive dashboard**, download the repository with **Code → Download ZIP**, extract it, and open `outputs/dashboard.html` in your browser. The prebuilt dashboard works offline without Python.

The dashboard includes KPI cards, demand and inventory charts, carrier and route comparisons, and a searchable SKU scorecard. You can filter by product type, location, carrier, transport mode, and supplier.

## Skills & Tools

| Skill or tool | How it was used |
| --- | --- |
| Python | CSV validation, data transformation, automation, and report generation |
| SQL and SQLite | Data modeling, aggregation, and eight reusable analytical views |
| Power BI Desktop, DAX, and Power Query (M) | Interactive reporting, KPI measures, and importing the SKU snapshot |
| HTML, CSS, and JavaScript | Standalone offline dashboard, responsive layout, filters, charts, and SKU search |
| Matplotlib | Static dashboard preview generation |
| Data analytics | Inventory risk, demand mix, carrier and route performance, and supplier analysis |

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

Open a terminal in the extracted repository folder containing `run_dashboard.py` and run:

    python run_dashboard.py

Use `py run_dashboard.py` on Windows if `python` is unavailable. The launcher requires Python 3.9 or newer and opens the generated dashboard automatically.

### Open the SQL database or Power BI report

- **SQL:** Open `outputs/da04.sqlite` in a SQLite client. The view definitions are in `sql/analysis.sql`.
- **Power BI:** Open `powerbi/SupplyChain.pbip` in Power BI Desktop on Windows and select **Refresh**.
