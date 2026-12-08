-- SQLite. One row per SKU. All averages are SKU-weighted.
CREATE VIEW overview AS
SELECT COUNT(*) AS sku_count, SUM(stock_levels) AS stock_units,
       SUM(units_sold) AS units_sold, ROUND(SUM(revenue), 2) AS reported_revenue,
       SUM(stock_levels = 0) AS zero_stock_skus,
       SUM(stock_levels <= 10) AS low_stock_skus,
       ROUND(AVG(shipping_days), 2) AS avg_shipping_days,
       SUM(shipping_days > 7) AS slow_shipping_skus,
       ROUND(100.0 * AVG(shipping_days > 7), 2) AS slow_shipping_pct
FROM sku;

CREATE VIEW product_demand AS
SELECT product_type, COUNT(*) AS sku_count, SUM(units_sold) AS units_sold,
       ROUND(100.0 * SUM(units_sold) / SUM(SUM(units_sold)) OVER (), 2) AS unit_share_pct,
       ROUND(SUM(revenue), 2) AS reported_revenue,
       SUM(stock_levels) AS stock_units, SUM(stock_levels <= 10) AS low_stock_skus
FROM sku GROUP BY product_type;

CREATE VIEW inventory_watchlist AS
SELECT sku, product_type, location, stock_levels, units_sold, availability,
       operational_lead_days, supplier_lead_days
FROM sku WHERE stock_levels <= 10;

CREATE VIEW carrier_performance AS
SELECT carrier, COUNT(*) AS sku_count, ROUND(AVG(shipping_days), 2) AS avg_shipping_days,
       SUM(shipping_days > 7) AS slow_shipping_skus,
       ROUND(100.0 * AVG(shipping_days > 7), 2) AS slow_shipping_pct,
       ROUND(AVG(shipping_cost), 2) AS avg_shipping_cost
FROM sku GROUP BY carrier;

CREATE VIEW route_performance AS
SELECT mode, route, COUNT(*) AS sku_count, ROUND(AVG(shipping_days), 2) AS avg_shipping_days,
       ROUND(100.0 * AVG(shipping_days > 7), 2) AS slow_shipping_pct,
       ROUND(AVG(shipping_cost), 2) AS avg_shipping_cost,
       ROUND(AVG(reported_cost), 2) AS avg_reported_cost
FROM sku GROUP BY mode, route;

CREATE VIEW supplier_performance AS
SELECT supplier, COUNT(*) AS sku_count,
       ROUND(AVG(supplier_lead_days), 2) AS avg_supplier_lead_days,
       ROUND(AVG(defect_rate), 2) AS avg_reported_defect_rate,
       SUM(inspection = 'Fail') AS failed_inspections,
       SUM(inspection = 'Pending') AS pending_inspections
FROM sku GROUP BY supplier;

CREATE VIEW location_inventory AS
SELECT location, COUNT(*) AS sku_count, SUM(stock_levels) AS stock_units,
       SUM(stock_levels <= 10) AS low_stock_skus, SUM(stock_levels = 0) AS zero_stock_skus
FROM sku GROUP BY location;

CREATE VIEW shipping_distribution AS
SELECT shipping_days, COUNT(*) AS sku_count FROM sku GROUP BY shipping_days;
