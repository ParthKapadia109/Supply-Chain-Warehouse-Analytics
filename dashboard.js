"use strict";

const get = id => document.getElementById(id);
const rows = JSON.parse(get("sku-data").textContent);
const filters = ["product_type", "location", "carrier", "mode", "supplier"];
const colors = ["#007e76", "#4079ad", "#b45b32", "#7868a5"];
const number = (value, digits = 0) => new Intl.NumberFormat("en", {
  minimumFractionDigits: digits, maximumFractionDigits: digits,
}).format(value);
const sum = (items, field) => items.reduce((total, row) => total + row[field], 0);
const average = (items, field) => items.length ? sum(items, field) / items.length : null;
const display = (value, digits = 0) => value === null ? "—" : number(value, digits);
const low = row => row.stock_levels <= 10;
const zero = row => row.stock_levels === 0;
const slow = row => row.shipping_days > 7;
const count = (items, predicate) => items.filter(predicate).length;
const ratio = (part, total) => total ? 100 * part / total : null;
const percent = value => value === null ? "—" : number(value, 1) + "%";
const title = value => value.charAt(0).toUpperCase() + value.slice(1);
const esc = value => String(value).replace(/[&<>"']/g, char => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
})[char]);
const empty = '<p class="empty">No SKUs match these filters.</p>';
const state = { visible: rows };

function groups(items, key) {
  const grouped = new Map();
  for (const row of items) {
    const label = key(row);
    if (!grouped.has(label)) grouped.set(label, []);
    grouped.get(label).push(row);
  }
  return [...grouped];
}

function bars(id, values) {
  const max = Math.max(1, ...values.map(([, value]) => value));
  get(id).innerHTML = values.map(([label, value]) => (
    `<div class="bar"><span>${esc(title(label))}</span><div class="track" aria-hidden="true">` +
    `<i style="width:${100 * value / max}%"></i></div><strong>${number(value)}</strong></div>`
  )).join("") || empty;
}

function table(id, heading, records, highlight = () => false) {
  const head = heading.map(label => `<th scope="col">${esc(label)}</th>`).join("");
  const body = records.map(record => `<tr>${record.map((value, index) =>
    `<td${highlight(record, index) ? ' class="flag"' : ""}>${esc(value)}</td>`).join("")}</tr>`).join("");
  get(id).innerHTML = records.length ?
    `<table><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table>` : empty;
}

function shipping(items) {
  return [number(items.length), display(average(items, "shipping_days"), 2),
    number(count(items, slow)), percent(ratio(count(items, slow), items.length)),
    display(average(items, "shipping_cost"), 2)];
}

function scorecard() {
  const search = get("search").value.trim().toLowerCase();
  const stock = get("stock").value;
  const rank = get("rank").value;
  const matches = state.visible.filter(row =>
    (stock === "all" || (stock === "low" ? low(row) : zero(row))) &&
    (!search || `${row.sku} ${row.location}`.toLowerCase().includes(search)));
  const direction = rank === "stock_levels" ? 1 : -1;
  matches.sort((a, b) => direction * (a[rank] - b[rank]) || a.sku.localeCompare(b.sku, "en", {numeric: true}));
  get("sku-status").textContent = `${number(matches.length)} matching SKU records`;
  table("scorecard", ["SKU", "Product type", "Location", "Stock", "Stock status", "Units sold",
    "Reported revenue", "Shipping days", "Carrier", "Supplier lead days"],
  matches.map(row => [row.sku, title(row.product_type), row.location, number(row.stock_levels),
    zero(row) ? "Zero stock" : low(row) ? "Low stock" : "Above threshold",
    number(row.units_sold), number(row.revenue, 2), number(row.shipping_days),
    row.carrier, number(row.supplier_lead_days)]),
  (record, index) => index === 4 && record[4] !== "Above threshold");
}

function refresh() {
  const items = rows.filter(row => filters.every(field => !get(field).value || get(field).value === row[field]));
  state.visible = items;
  get("status").textContent = `Showing ${number(items.length)} of ${number(rows.length)} SKU records`;
  const totalRevenue = sum(items, "revenue");
  const cards = [
    ["Reported revenue", number(totalRevenue, 2)],
    ["Units sold", number(sum(items, "units_sold"))],
    ["Stock units", number(sum(items, "stock_levels"))],
    ["Low-stock SKUs", number(count(items, low)), true],
    ["Zero-stock SKUs", number(count(items, zero)), true],
    ["Avg. shipping days", display(average(items, "shipping_days"), 2)],
    ["Shipping over 7 days", percent(ratio(count(items, slow), items.length)), true],
  ];
  get("kpis").innerHTML = cards.map(([label, value, alert]) =>
    `<div class="card ${alert ? "alert" : ""}"><dt>${label}</dt><dd>${value}</dd></div>`).join("");

  const products = groups(items, row => row.product_type);
  const demand = products.map(([label, group]) => [label, sum(group, "units_sold")]).sort((a, b) => b[1] - a[1]);
  bars("demand", demand);
  const revenue = products.map(([label, group]) => [label, sum(group, "revenue")]).sort((a, b) => b[1] - a[1]);
  let start = 0;
  const segments = revenue.map(([label, value], index) => {
    const share = ratio(value, totalRevenue);
    const color = colors[index % colors.length];
    const gradient = `${color} ${start}% ${start + share}%`;
    start += share;
    return { label, share, color, gradient };
  });
  get("mix").innerHTML = totalRevenue ?
    `<div class="donut" aria-hidden="true" style="background:conic-gradient(${segments.map(x => x.gradient).join(",")})"><span>Revenue</span></div>` +
    `<div class="legend">${segments.map(x => `<div><i class="swatch" style="background:${x.color}"></i>${esc(title(x.label))} <strong>${percent(x.share)}</strong></div>`).join("")}</div>` :
    '<p class="empty">No reported revenue in this selection.</p>';

  bars("inventory", groups(items, row => row.location).map(([label, group]) =>
    [label, count(group, low)]).sort((a, b) => b[1] - a[1]));
  const shippingHeaders = ["SKUs", "Avg. days", "Over 7 days", "Over 7 days %", "Avg. ship cost"];
  const shippingRank = (a, b) => ratio(count(b[1], slow), b[1].length) - ratio(count(a[1], slow), a[1].length);
  table("carriers", ["Carrier", ...shippingHeaders], groups(items, row => row.carrier)
    .sort(shippingRank).map(([label, group]) => [label, ...shipping(group)]));
  table("routes", ["Mode and route", ...shippingHeaders], groups(items, row => `${row.mode} · ${row.route}`)
    .sort(shippingRank).map(([label, group]) => [label, ...shipping(group)]));
  table("suppliers", ["Supplier", "SKUs", "Avg. lead days", "Failed", "Pending", "Avg. defect rate"],
    groups(items, row => row.supplier).sort((a, b) => average(b[1], "supplier_lead_days") - average(a[1], "supplier_lead_days"))
      .map(([label, group]) => [label, number(group.length), display(average(group, "supplier_lead_days"), 2),
        number(count(group, row => row.inspection === "Fail")),
        number(count(group, row => row.inspection === "Pending")), display(average(group, "defect_rate"), 2)]));
  scorecard();
}

for (const field of filters) {
  const select = get(field);
  select.add(new Option("All", ""));
  for (const value of [...new Set(rows.map(row => row[field]))].sort()) select.add(new Option(title(value), value));
  select.addEventListener("change", refresh);
}
get("filters").addEventListener("reset", () => {
  get("search").value = "";
  get("stock").value = "all";
  get("rank").value = "stock_levels";
  requestAnimationFrame(refresh);
});
get("search").addEventListener("input", scorecard);
get("rank").addEventListener("change", scorecard);
get("stock").addEventListener("change", scorecard);
refresh();
