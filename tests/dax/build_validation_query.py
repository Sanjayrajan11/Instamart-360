"""Writes Validate_All_Measures.dax. Every expected value is worked out here from the CSV files,
without using any measure, so the query compares two separate calculations.
Run: python build_validation_query.py   then paste the .dax file into DAX query view."""
import json, math, sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[2]; P = ROOT / "data" / "processed"
sys.path.insert(0, str(ROOT / "python" / "Analysis"))
import simulator as sim

f = pd.read_csv(P / "fact_company_quarterly.csv").merge(pd.read_csv(P / "dim_metric.csv")[["metric_key", "metric"]]).merge(pd.read_csv(P / "dim_quarter.csv")[["quarter_key", "quarter_index", "days_in_quarter"]])
v = {(r.company_key, r.metric, r.quarter_index): r.value for r in f.itertuples()}
bim = json.loads((ROOT / "powerbi/Instamart_360.SemanticModel/model.bim").read_text(encoding="utf-8"))["model"]
names = [m["name"] for m in bim["tables"][0]["measures"]]
QS = sorted({q for c, m, q in v if c == 1}); last = QS[-1]
s = lambda x: '"' + str(x).replace('"', '""') + '"'
def table(cols, rows): return "DATATABLE(" + ", ".join(f'"{n}", {t}' for n, t in cols) + ", {" + ", ".join("{" + ", ".join(s(x) if isinstance(x, str) else repr(x) for x in r) + "}" for r in rows) + "})"
blocks, results = [], []
def check(i, title, cols, rows, expr, tol):
    """rows: keys then the expected number. expr: DAX for the measure in the row's context."""
    if "CALCULATE(" in expr and "[k]" in expr: expr = "VAR kk = [k] " + expr.replace("[k]", "kk")  # CALCULATE hides the row's own columns
    blocks.append(f"VAR T{i} = {table(cols, rows)}\nVAR C{i} = ADDCOLUMNS(T{i}, \"@a\", {expr})")
    results.append(f'ROW("Check", {s(title)}, "Compared", COUNTROWS(C{i}), "Mismatches", COUNTROWS(FILTER(C{i}, ISBLANK([@a]) || ABS([@a] - [v]) > {tol:.9f})) + 0, "Largest difference", ROUND(MAXX(C{i}, ABS([@a] - [v])), 6))')
def own(i, title, n, bad): results.append(f'ROW("Check", {s(title)}, "Compared", {n}, "Mismatches", {bad}, "Largest difference", BLANK())')

# 1 reported KPIs, each quarter
K = [("GOV", "order_value_gov"), ("NOV", "order_value_nov"), ("Revenue", "revenue"), ("Orders", "orders"), ("AOV", "aov_gross"), ("Stores", "dark_stores_end"), ("EBITDA", "adj_ebitda"), ("Contribution", "contribution_margin"), ("Contribution Margin", "contribution_margin_pct"), ("Realisation", "take_rate_pct_of_gov"), ("Revenue per Order", "revenue_per_order"), ("EBITDA per Order", "adj_ebitda_per_order"), ("Contribution per Order", "contribution_per_order"), ("Productivity", "orders_per_store_per_day"), ("Store Size", "avg_store_size")]
pick = lambda n, items: "SWITCH([k], " + ", ".join(f"{i}, [{m}]" for i, m in enumerate(items)) + ")"
rows = [(k, q, float(v[1, m, q])) for k, (_, m) in enumerate(K) for q in QS if (1, m, q) in v]
check(1, "KPI cards, every quarter", [("k", "INTEGER"), ("q", "INTEGER"), ("v", "DOUBLE")], rows, f"VAR z = [q] RETURN CALCULATE({pick('k', [a for a, _ in K])}, QuarterPick[Pick Index] = z)", 1e-6)
# 2 trends for the same quarters
T = [("GOV Trend", "order_value_gov"), ("NOV Trend", "order_value_nov"), ("Revenue Trend", "revenue"), ("Orders Trend", "orders"), ("AOV Trend", "aov_gross"), ("Stores Trend", "dark_stores_end"), ("EBITDA Trend", "adj_ebitda"), ("Contribution Margin Trend", "contribution_margin_pct"), ("Realisation Trend", "take_rate_pct_of_gov"), ("Revenue per Order Trend", "revenue_per_order"), ("EBITDA per Order Trend", "adj_ebitda_per_order"), ("Contribution per Order Trend", "contribution_per_order"), ("Productivity Trend", "orders_per_store_per_day")]
rows = [(k, q, float(v[1, m, q])) for k, (_, m) in enumerate(T) for q in QS if (1, m, q) in v]
check(2, "Trend charts, every quarter", [("k", "INTEGER"), ("q", "INTEGER"), ("v", "DOUBLE")], rows, f"VAR z = [q] RETURN CALCULATE({pick('k', [a for a, _ in T])}, DimQuarter[Quarter Index] = z)", 1e-6)
# 3 previous quarter
B = [("GOV Previous", "order_value_gov"), ("Revenue Previous", "revenue"), ("Orders Previous", "orders"), ("AOV Previous", "aov_gross"), ("Stores Previous", "dark_stores_end"), ("EBITDA Previous", "adj_ebitda"), ("NOV Previous", "order_value_nov"), ("Contribution Previous", "contribution_margin"), ("Productivity Previous", "orders_per_store_per_day"), ("Contribution Margin Previous", "contribution_margin_pct"), ("Realisation Previous", "take_rate_pct_of_gov"), ("Revenue per Order Previous", "revenue_per_order"), ("EBITDA per Order Previous", "adj_ebitda_per_order")]
rows = [(k, q, float(v[1, m, q - 1])) for k, (_, m) in enumerate(B) for q in QS if (1, m, q - 1) in v]
check(3, "Previous quarter values", [("k", "INTEGER"), ("q", "INTEGER"), ("v", "DOUBLE")], rows, f"VAR z = [q] RETURN CALCULATE({pick('k', [a for a, _ in B])}, QuarterPick[Pick Index] = z)", 1e-6)
# 4 growth heatmap, QoQ and YoY
G = ["orders", "order_value_gov", "order_value_nov", "revenue", "adj_ebitda", "dark_stores_end", "orders_per_store_per_day"]
rows = [(g, m, q, (v[1, m, q] - v[1, m, q - lag]) / abs(v[1, m, q - lag])) for g, lag in ((1, 1), (2, 4)) for m in G for q in QS if (1, m, q) in v and (1, m, q - lag) in v]
check(4, "Growth heatmap, QoQ and YoY", [("g", "INTEGER"), ("m", "STRING"), ("q", "INTEGER"), ("v", "DOUBLE")], rows, "VAR y = [g] VAR n = [m] VAR z = [q] RETURN CALCULATE([Growth], GrowthMode[Growth Order] = y, DimMetric[Metric] = n, DimQuarter[Quarter Index] = z)", 1e-9)
# 5 per-order figures rebuilt from reported totals (reported figures are rounded, so tolerance is Rs 1 an order)
rows = [(k, q, 10 * v[1, m, q] / v[1, "orders", q]) for k, m in enumerate(["revenue", "adj_ebitda", "contribution_margin"]) for q in QS if (1, m, q) in v]
check(5, "Per order figures against totals (tolerance ₹1)", [("k", "INTEGER"), ("q", "INTEGER"), ("v", "DOUBLE")], rows, f"VAR z = [q] RETURN CALCULATE({pick('k', ['Revenue per Order', 'EBITDA per Order', 'Contribution per Order'])}, QuarterPick[Pick Index] = z)", 1)
# 6 simulator scenarios against the Python store model
dax = {"Basket +50": "Basket +₹50", "Basket -50": "Basket -₹50"}; rows = []
for n, m in sim.SCENARIOS.items():
    n = dax.get(n, n); rows += [(n, 0, m.contribution), (n, 1, float(m.break_even)), (n, 2, m.result), (n, 3, m.result / 1e5), (n, 4, m.margin_of_safety)] + ([(n, 5, m.payback_months())] if m.result > 0 else [])
check(6, "Simulator, 8 scenarios", [("n", "STRING"), ("k", "INTEGER"), ("v", "DOUBLE")], rows, f"VAR z = [n] RETURN CALCULATE({pick('k', ['Unit Contribution', 'Break-even Orders', 'Monthly Result', 'Scenario Result', 'Margin of Safety', 'Payback Months'])}, ScenarioPreset[Scenario] = z)", 1e-4)
# 7 slider values
R = [(780, 1192, 44.0), (650, 1500, 40.0), (900, 800, 60.0), (708, 2000, 30.0)]; rows = []
for a, o, d in R:
    m = sim.replace(sim.BASE, aov=a, orders=o, delivery=d); rows += [(a, o, d, 0, m.result), (a, o, d, 1, float(m.break_even))]
check(7, "Simulator, typed slider values", [("a", "INTEGER"), ("o", "INTEGER"), ("d", "DOUBLE"), ("k", "INTEGER"), ("v", "DOUBLE")], rows, "VAR z = [a] VAR y = [o] VAR w = [d] RETURN CALCULATE(SWITCH([k], 0, [Monthly Result], 1, [Break-even Orders]), TREATAS({z}, 'Set Basket'[Basket value (₹)]), TREATAS({y}, 'Set Orders'[Daily orders]), FILTER(ALL('Set Delivery'[Delivery cost (₹)]), ABS('Set Delivery'[Delivery cost (₹)] - w) < 0.001))", 1e-4)
# 8 break-even grid
rows = [(a, d, float(sim.replace(sim.BASE, aov=a, delivery=d).break_even)) for a in range(550, 901, 50) for d in range(32, 57, 4) if sim.replace(sim.BASE, aov=a, delivery=d).break_even]
check(8, "Break-even grid", [("a", "INTEGER"), ("d", "INTEGER"), ("v", "DOUBLE")], rows, "VAR z = [a] VAR y = [d] RETURN CALCULATE([Grid Value], 'Grid Basket'[Basket] = z, 'Grid Delivery'[Delivery] = y)", 1e-6)
# 9 cost per order
b = sim.BASE; parts = [44.0, 19.0, 13.0, b.staff * b.salary / 30 / b.orders, b.area * b.rent / 30 / b.orders, b.area * b.utilities / 30 / b.orders]
keys = ["delivery", "supply", "packaging", "staff", "rent", "utilities"]
rows = [(k, 0, parts[i]) for i, k in enumerate(keys)] + [("none", 0, sum(parts))]
check(9, "Cost per order and the 3D store card", [("n", "STRING"), ("k", "INTEGER"), ("v", "DOUBLE")], rows, "VAR z = [n] RETURN IF(z = \"none\", [Chosen Cost], CALCULATE([Chosen Cost], 'Cost Choice'[Cost Key] = z))", 1e-6)
# 10 and 11 cities
c = pd.read_csv(P / "dim_city.csv"); lg = lambda x: x.map(math.log); sc = lambda x: 100 * (x - x.min()) / (x.max() - x.min())
c["i0"], c["i1"], c["i2"], c["i3"], c["i4"] = sc(lg(c.ua_population_2011)), sc(c.ua_growth_pct_2001_2011), sc(lg(c.district_density_per_sqkm)), sc(c.internet_household_pct), sc(c.state_nsdp_per_capita_2024_25)
c["i5"] = (30 * c.i0 + 15 * c.i1 + 20 * c.i2 + 20 * c.i3 + 15 * c.i4) / 100; c["i6"] = c.i5.rank(ascending=False)
rows = [(r["city"], k, float(r[f"i{k}"])) for _, r in c.iterrows() for k in range(7)]
check(10, "City indices, score and rank, 30 cities", [("n", "STRING"), ("k", "INTEGER"), ("v", "DOUBLE")], rows, f"VAR z = [n] RETURN CALCULATE({pick('k', ['Index Size', 'Index Growth', 'Index Density', 'Index Digital', 'Index Income', 'Market Score', 'Market Rank'])}, DimCity[City] = z)", 1e-6)
check(11, "City matrix medians", [("k", "INTEGER"), ("v", "DOUBLE")], [(0, float(c.state_nsdp_per_capita_2024_25.median())), (1, float(c.district_density_per_sqkm.median()))], "SWITCH([k], 0, [Median Income], 1, [Median Density])", 1e-6)
# 12 competitors
rows = []
for k, ms in enumerate([["orders"], ["dark_stores_end"], ["orders_per_store_per_day"], ["order_value_nov", "order_value_nrv"], ["adj_ebitda"]]):
    for (co, m, q), x in v.items():
        if m in ms and q <= last and q > last - (6 if k == 4 else 11): rows.append((co, k, q, float(x)))
check(12, "Competitor charts", [("c", "INTEGER"), ("k", "INTEGER"), ("q", "INTEGER"), ("v", "DOUBLE")], rows, f"VAR z = [c] VAR y = [q] RETURN CALCULATE({pick('k', ['Peer Orders', 'Peer Stores', 'Peer Productivity', 'Peer Net Value', 'Peer EBITDA'])}, DimCompany[Company Key] = z, DimQuarter[Quarter Index] = y)", 1e-6)
# 13 bridges add up
results.append('''ROW("Check", "EBITDA bridge equals reported EBITDA", "Compared", 1, "Mismatches", IF(ABS(SUMX(VALUES(EbitdaBridge[Driver Order]), CALCULATE([EBITDA Bridge])) - [EBITDA]) > 0.001, 1, 0), "Largest difference", ROUND(ABS(SUMX(VALUES(EbitdaBridge[Driver Order]), CALCULATE([EBITDA Bridge])) - [EBITDA]), 6))''')
results.append('''ROW("Check", "Scenario bridge equals monthly result", "Compared", 1, "Mismatches", IF(ABS(CALCULATE(SUMX(VALUES(BridgeStep[Step Order]), CALCULATE([Bridge Value])) - [Monthly Result] / 100000, ScenarioPreset[Scenario] = "Best case")) > 0.000001, 1, 0), "Largest difference", BLANK())''')
# 14 weather, against the loaded rows
results.append('''ROW("Check", "Weather cards against loaded rows, 7 cities", "Compared", 28, "Mismatches", SUMX(ALL(LiveCurrent), VAR z = LiveCurrent[City] VAR t = LiveCurrent[Fetched At] RETURN IF(CALCULATE([Temperature], ALL(DimCity), DimCity[City] = z) <> LiveCurrent[Temperature C], 1, 0) + IF(CALCULATE([Humidity], ALL(DimCity), DimCity[City] = z) <> LiveCurrent[Humidity Pct], 1, 0) + IF(CALCULATE([Wind], ALL(DimCity), DimCity[City] = z) <> LiveCurrent[Wind kmh], 1, 0) + IF(ABS(CALCULATE([Rain Last 24h], ALL(DimCity), DimCity[City] = z) - SUMX(FILTER(ALL(LiveHourly), LiveHourly[City] = z && LiveHourly[Hour] > t - 1 && LiveHourly[Hour] <= t), LiveHourly[Rain mm])) > 0.0001, 1, 0)), "Largest difference", BLANK())''')
results.append('''ROW("Check", "Hourly rows: 7 cities with 240 hours each, no gaps or repeats", "Compared", COUNTROWS(LiveHourly), "Mismatches", COUNTROWS(FILTER(SUMMARIZE(LiveHourly, LiveHourly[City], "@n", COUNTROWS(LiveHourly), "@d", DISTINCTCOUNT(LiveHourly[Hour]), "@b", COUNTBLANK(LiveHourly[Temperature C])), [@n] <> 240 || [@d] <> 240 || [@b] > 0)) + 0, "Largest difference", BLANK())''')
# 15 model integrity
results.append('''ROW("Check", "Company facts: repeated keys or blank values", "Compared", COUNTROWS(FactCompanyQuarterly), "Mismatches", COUNTROWS(FactCompanyQuarterly) - COUNTROWS(SUMMARIZE(FactCompanyQuarterly, FactCompanyQuarterly[Company Key], FactCompanyQuarterly[Quarter Key], FactCompanyQuarterly[Metric Key])) + COUNTBLANK(FactCompanyQuarterly[Value]), "Largest difference", BLANK())''')
rel = [(r["fromTable"], r["fromColumn"], r["toTable"], r["toColumn"]) for r in bim["relationships"]]
results.append(f'ROW("Check", "Relationships: rows with no matching parent", "Compared", {len(rel)}, "Mismatches", ' + " + ".join(f"COUNTROWS(EXCEPT(VALUES('{a}'[{x}]), ALLNOBLANKROW('{b_}'[{y}])))" for a, x, b_, y in rel) + ' + 0, "Largest difference", BLANK())')
# 17 several quarters at once: flows are added, store counts take the newest quarter, averages and ratios are weighted
def total(m, qs): x = [v[1, m, q] for q in qs if (1, m, q) in v]; return sum(x) if x else None
def weighted(n, d, k, qs): z = [q for q in qs if (1, n, q) in v and (1, d, q) in v]; return k * sum(v[1, n, q] for q in z) / sum(v[1, d, q] for q in z)
def productivity(qs): z = [q for q in qs if (1, "orders_per_store_per_day", q) in v]; return sum(v[1, "orders", q] for q in z) / sum(v[1, "orders", q] / v[1, "orders_per_store_per_day", q] for q in z)
AGG = [("GOV Trend", lambda z: total("order_value_gov", z)), ("NOV Trend", lambda z: total("order_value_nov", z)), ("Revenue Trend", lambda z: total("revenue", z)), ("Orders Trend", lambda z: total("orders", z)), ("EBITDA Trend", lambda z: total("adj_ebitda", z)),
       ("Stores Trend", lambda z: v[1, "dark_stores_end", max(q for q in z if (1, "dark_stores_end", q) in v)]), ("AOV Trend", lambda z: weighted("order_value_gov", "orders", 10, z)), ("Productivity Trend", productivity),
       ("Realisation Trend", lambda z: weighted("revenue", "order_value_gov", 100, z)), ("Contribution Margin Trend", lambda z: weighted("contribution_margin", "order_value_gov", 100, z)), ("Revenue per Order Trend", lambda z: weighted("revenue", "orders", 10, z)),
       ("EBITDA per Order Trend", lambda z: weighted("adj_ebitda", "orders", 10, z)), ("Contribution per Order Trend", lambda z: weighted("contribution_margin", "orders", 10, z))]
rows = [(k, a, b_, float(fn([q for q in QS if a <= q <= b_]))) for k, (_, fn) in enumerate(AGG) for a, b_ in ((last - 1, last), (last - 3, last), (last - 6, last - 3), (QS[0], last))]
check(17, "Several quarters at once: totals, newest store count, weighted averages", [("k", "INTEGER"), ("a", "INTEGER"), ("b", "INTEGER"), ("v", "DOUBLE")], rows, f"VAR y = [a] VAR z = [b] RETURN CALCULATE({pick('k', [a for a, _ in AGG])}, DimQuarter[Quarter Index] >= y && DimQuarter[Quarter Index] <= z)", 1e-6)
flows = {"orders", "order_value_gov", "order_value_nov", "order_value_nrv", "revenue", "contribution_margin", "adj_ebitda", "net_loss"}
levels = sorted({m for c, m, q in v if c == 1} - flows)
results.append(f'''ROW("Check", "Store counts, averages and ratios are never added", "Compared", {len(levels)}, "Mismatches", SUMX({{{", ".join(s(m) for m in levels)}}}, VAR n = [Value] RETURN IF(ISBLANK(CALCULATE([Metric Value], DimMetric[Metric] = n, DimCompany[Company Key] = 1)), 0, 1)), "Largest difference", BLANK())''')
# 18 tooltip pages: the text for each quarter, city and hour holds the right name and figure
lab = dict(pd.read_csv(P / "dim_quarter.csv")[["quarter_index", "quarter_label"]].values)
rows = [(lab[q], f">{v[1, 'dark_stores_end', q]:,.0f}<", f">{v[1, 'orders_per_store_per_day', q]:,.0f}<") for q in QS if (1, "dark_stores_end", q) in v and (1, "orders_per_store_per_day", q) in v]
blocks.append(f"VAR TQ = {table([('n', 'STRING'), ('s', 'STRING'), ('p', 'STRING')], rows)}")
results.append(f'''ROW("Check", "Quarter tooltip: name, stores and productivity of each quarter", "Compared", {3 * len(rows)}, "Mismatches", SUMX(TQ, VAR z = [n] VAR t = CALCULATE([Quarter Tooltip], DimQuarter[Quarter] = z) RETURN IF(CONTAINSSTRING(t, z), 0, 1) + IF(CONTAINSSTRING(t, [s]), 0, 1) + IF(CONTAINSSTRING(t, [p]), 0, 1)), "Largest difference", BLANK())''')
rows = [(r["city"], f">{r['district_density_per_sqkm']:,.0f}<", f">{int(r['i6'])} of 30<") for _, r in c.iterrows()]
blocks.append(f"VAR TC = {table([('n', 'STRING'), ('d', 'STRING'), ('r', 'STRING')], rows)}")
results.append(f'''ROW("Check", "City tooltip: name, density and rank of each city", "Compared", {3 * len(rows)}, "Mismatches", SUMX(TC, VAR z = [n] VAR t = CALCULATE([Tooltip City Card], DimCity[City] = z) RETURN IF(CONTAINSSTRING(t, z) && NOT CONTAINSSTRING(t, "Preview"), 0, 1) + IF(CONTAINSSTRING(t, [d]), 0, 1) + IF(CONTAINSSTRING(t, [r]), 0, 1)), "Largest difference", BLANK())''')
results.append('''ROW("Check", "Weather tooltip: temperature and class, 7 cities, every sixth hour", "Compared", COUNTROWS(FILTER(LiveHourly, MOD(HOUR(LiveHourly[Hour]), 6) = 0)), "Mismatches", SUMX(FILTER(LiveHourly, MOD(HOUR(LiveHourly[Hour]), 6) = 0), VAR z = LiveHourly[City] VAR h = LiveHourly[Hour] VAR x = FORMAT(LiveHourly[Temperature C], "0.0") VAR w = IF(LiveHourly[Period] = "Forecast", ">Forecast<", ">Past, modelled<") VAR t = CALCULATE([WX Tooltip], ALL(LiveHourly), DimCity[City] = z, LiveHourly[Hour] = h) RETURN IF(CONTAINSSTRING(t, x) && CONTAINSSTRING(t, w) && CONTAINSSTRING(t, z), 0, 1)), "Largest difference", BLANK())''')
# 19 audit classes
au = pd.read_csv(P / "fact_metric_audit.csv").status.value_counts()
check(19, "Audit classes against the audit file", [("n", "STRING"), ("v", "INTEGER")], [(k, int(au.get(k, 0))) for k in ("VERIFIED", "RECALCULATED", "SECONDARY ONLY", "NOT VERIFIED", "MISMATCH")], "VAR z = [n] RETURN CALCULATE([Class Values], 'Audit Class'[Class Code] = z)", 0.5)
# 20 generated sentences in every quarter. A missing number leaves a rupee sign without a digit, or a space before a space, a percent sign or a full stop.
# Characters are compared by code, because DAX text comparison ignores the rupee sign
results.append('''ROW("Check", "Insight sentences have no missing number, every quarter", "Compared", COUNTROWS(CROSSJOIN(ALL(QuarterPick[Pick Index]), ALL(Insight[Key]))), "Mismatches", SUMX(CROSSJOIN(ALL(QuarterPick[Pick Index]), ALL(Insight[Key])), VAR t = " " & [Insight Text] & [Weather Reading] & "#" RETURN IF(COUNTROWS(FILTER(GENERATESERIES(1, LEN(t) - 1), VAR x = UNICODE(MID(t, [Value], 1)) VAR y = UNICODE(MID(t, [Value] + 1, 1)) RETURN (x = 8377 && (y < 48 || y > 57)) || (x = 32 && y IN {32, 35, 37, 46}))) > 0, 1, 0)) + 0, "Largest difference", BLANK())''')
# 21 the bridge adds up wherever it is shown
results.append('''ROW("Check", "EBITDA bridge adds up in every quarter with contribution", "Compared", COUNTROWS(FILTER(ALL(QuarterPick[Pick Index]), NOT ISBLANK([Contribution Previous]))), "Mismatches", SUMX(FILTER(ALL(QuarterPick[Pick Index]), NOT ISBLANK([Contribution Previous])), IF(ABS(SUMX(VALUES(EbitdaBridge[Driver Order]), CALCULATE([EBITDA Bridge])) - [EBITDA]) > 0.001, 1, 0)), "Largest difference", BLANK())''')
# 22 the quarter list offers only quarters with Instamart figures
results.append(f'''ROW("Check", "Quarter list holds Instamart quarters only", "Compared", {len(QS) + 1}, "Mismatches", ABS(COUNTROWS(QuarterPick) - {len(QS) + 1}) + COUNTROWS(FILTER(ALL(QuarterPick[Pick Index]), ISBLANK([Orders]))) + 0, "Largest difference", BLANK())''')
# 16 every measure evaluates
bad = " & ".join(f'IF(ISERROR([{n}]), "{n}; ", "")' for n in names)
blocks.append(f"VAR ErrorList = {bad}")
results.append(f'ROW("Check", "Every measure evaluates. Errors: " & IF(ErrorList = "", "none", ErrorList), "Compared", {len(names)}, "Mismatches", LEN(ErrorList) - LEN(SUBSTITUTE(ErrorList, ";", "")), "Largest difference", BLANK())')
q = "EVALUATE\n" + "\n".join(blocks) + "\nRETURN UNION(\n    " + ",\n    ".join(results) + "\n)\n"
(Path(__file__).parent / "Validate_All_Measures.dax").write_text(q, encoding="utf-8")
print(len(q), "characters,", len(results), "checks,", len(names), "measures")
