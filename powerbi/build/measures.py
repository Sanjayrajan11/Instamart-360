# Measure definitions. Each entry: name, DAX, format string, display folder, description, extra properties.
MEASURES = []
LIVE = globals().get("EDITION", "portfolio") == "live"  # live: weather through DirectQuery. portfolio: everything imported, weather is a snapshot
def M(name, expr, fmt=None, folder="", desc="", **extra): MEASURES.append((name, expr, fmt, folder, desc, extra))
CR, RS, RS1, PCT1, N0, N1, LK, LK2 = '"₹"#,0" Cr";"-₹"#,0" Cr";"₹0 Cr"', '"₹"#,0;"-₹"#,0;"₹"0', '"₹"#,0.0;"-₹"#,0.0;"₹"0.0', '0.0"%";-0.0"%";0.0"%"', "#,0", "#,0.0", "#,0.0;-#,0.0;0", "#,0.00;-#,0.00;0.00"
# Obsidian Emerald palette. The report builder and the theme file use the same values
GREEN, RED, AMBER, ORANGE, BLUE, CYAN, PURPLE, GREY, WHITE = "#38D996", "#FF726F", "#F2C14E", "#FF7816", "#5FB4D8", "#55D6A5", "#B79AE8", "#B9C8C1", "#F7F8F5"
GOLD, MUTE, WATCH = "#E9C88B", "#9BAC9F", "#93A69B"
ADDITIVE = {"orders", "order_value_gov", "order_value_nov", "order_value_nrv", "revenue", "contribution_margin", "adj_ebitda", "net_loss"}  # flows. Everything else is a level, a rate or a ratio

# ---------- 1 Selection ----------
F = "1 Selection"
M("Metric Value", "IF(COUNTROWS(FactCompanyQuarterly) = 1 || SELECTEDVALUE(DimMetric[Aggregation]) = \"Sum\", SUM(FactCompanyQuarterly[Value]))", "#,0.##", F, "One fact, or a sum when the metric is a flow. Blank for store counts, averages, rates and ratios over several quarters or companies, because adding them has no meaning.")
M("Latest Index", "MAXX(ALL(DimQuarter), DimQuarter[Quarter Index])", "0", F, "Index of the newest quarter in the data.")
M("Selected Index", "VAR Pick = SELECTEDVALUE(QuarterPick[Pick Index], 9999)\nRETURN IF(Pick = 9999, [Latest Index], Pick)", "0", F, "Quarter chosen in the header. 'Latest' follows new data automatically.")
M("Selected Quarter", "VAR i = [Selected Index]\nRETURN CALCULATE(SELECTEDVALUE(DimQuarter[Quarter]), ALL(DimQuarter), DimQuarter[Quarter Index] = i)", None, F, "Label of the selected quarter.")
M("Previous Quarter", "VAR i = [Selected Index] - 1\nRETURN CALCULATE(SELECTEDVALUE(DimQuarter[Quarter]), ALL(DimQuarter), DimQuarter[Quarter Index] = i)", None, F, "Label of the quarter before the selected one.")
M("Header Status", 'VAR r = MAX(RefreshInfo[Refreshed At])\nVAR e = CALCULATE(MAX(DimQuarter[Quarter End]), ALL(DimQuarter))\nRETURN IF(COUNTROWS(ALLSELECTED(QuarterPick)) > 1 && ISFILTERED(QuarterPick[Reporting quarter]), "Choose one quarter. ", "") & "Showing " & [Selected Quarter] & "  |  Newest filing period ends " & FORMAT(e, "d MMM yyyy") & "  |  %%IMPORTED%% " & FORMAT(r, "d MMM yyyy, HH:mm") & " IST"', None, F, "Header line. The timestamp is taken by Power Query during the refresh.")

# ---------- 2 Company KPIs (Instamart) ----------
F = "2 Instamart KPIs"
def at(metric, shift=0, co=1): return f'VAR i = [Selected Index]{f" - {shift}" if shift else ""}\nRETURN CALCULATE([Metric Value], DimMetric[Metric] = "{metric}", DimCompany[Company Key] = {co}, ALL(DimQuarter), DimQuarter[Quarter Index] = i)'
Q_IN = "VAR i = [Selected Index]\nVAR q = FILTER(VALUES(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i)\n"
mv = lambda m, co=1: f'CALCULATE([Metric Value], DimMetric[Metric] = "{m}", DimCompany[Company Key] = {co})'
WEIGHT = {"aov_gross": ("order_value_gov", "orders", 10), "take_rate_pct_of_gov": ("revenue", "order_value_gov", 100), "revenue_per_order": ("revenue", "orders", 10), "adj_ebitda_per_order": ("adj_ebitda", "orders", 10),
          "contribution_per_order": ("contribution_margin", "orders", 10), "contribution_margin_pct": ("contribution_margin", "order_value_gov", 100)}  # numerator, denominator, scale: ₹ crore over million orders gives ₹ x 10
def trend(metric, co=1):
    """Up to the selected quarter. One quarter returns its reported value. Several quarters are added only when the metric is a flow."""
    if metric in ADDITIVE: return Q_IN + f'RETURN CALCULATE([Metric Value], DimMetric[Metric] = "{metric}", DimCompany[Company Key] = {co}, q)'
    if metric in WEIGHT:
        n, d, k = WEIGHT[metric]
        return Q_IN + f'VAR t = ADDCOLUMNS(q, "@v", {mv(metric, co)}, "@n", {mv(n, co)}, "@d", {mv(d, co)})\nVAR both = FILTER(t, NOT ISBLANK([@n]) && NOT ISBLANK([@d]))\nRETURN IF(COUNTROWS(q) = 1, MAXX(t, [@v]), {k} * DIVIDE(SUMX(both, [@n]), SUMX(both, [@d])))'
    if metric == "orders_per_store_per_day":  # weighted by store days, which are orders divided by the reported rate
        return Q_IN + f'VAR t = FILTER(ADDCOLUMNS(q, "@v", {mv(metric, co)}, "@o", {mv("orders", co)}), NOT ISBLANK([@v]))\nRETURN IF(COUNTROWS(q) = 1, MAXX(t, [@v]), DIVIDE(SUMX(t, [@o]), SUMX(t, DIVIDE([@o], [@v]))))'
    return Q_IN + f'VAR t = FILTER(ADDCOLUMNS(q, "@v", {mv(metric, co)}), NOT ISBLANK([@v]))\nRETURN MAXX(TOPN(1, t, DimQuarter[Quarter Index], DESC), [@v])'  # a level at quarter end: the newest one
K = [("GOV","order_value_gov",CR,"Gross order value of Instamart"),("NOV","order_value_nov",CR,"Net order value after all discounts"),("Revenue","revenue",CR,"Segment revenue from operations"),("Orders","orders",'#,0.0" M"',"Orders in millions"),
 ("AOV","aov_gross",RS,"Average order value on GOV"),("Stores","dark_stores_end",N0,"Active dark stores at quarter end"),("EBITDA","adj_ebitda",CR,"Adjusted EBITDA"),("Contribution","contribution_margin",CR,"Contribution in Rs crore, from the reported percentage"),
 ("Contribution Margin","contribution_margin_pct",PCT1,"Reported contribution margin, % of GOV"),("Realisation","take_rate_pct_of_gov",PCT1,"Revenue divided by GOV"),("Revenue per Order","revenue_per_order",RS1,"Revenue divided by orders"),
 ("EBITDA per Order","adj_ebitda_per_order",RS1,"Adjusted EBITDA divided by orders"),("Contribution per Order","contribution_per_order",RS1,"Reported contribution divided by orders"),("Productivity","orders_per_store_per_day",N0,"Orders per dark store per day"),("Store Size","avg_store_size",'#,0" sq ft"',"Average dark store size")]
for n, m, f, d in K:
    M(n, at(m), f, F, d + " in the selected quarter.")
    if n not in ("Contribution", "Store Size"): M(n + " Trend", trend(m), f, F + "\\Trends", d + ", for charts by quarter up to the selected quarter." + ("" if m in ADDITIVE else " Over several quarters it is weighted, never added." if m in WEIGHT or m == "orders_per_store_per_day" else " Over several quarters it returns the newest quarter end."))
for n, m in [("GOV","order_value_gov"),("Revenue","revenue"),("Orders","orders"),("AOV","aov_gross"),("Stores","dark_stores_end"),("EBITDA","adj_ebitda"),("NOV","order_value_nov"),("Contribution","contribution_margin"),("Productivity","orders_per_store_per_day"),("Contribution Margin","contribution_margin_pct"),("Realisation","take_rate_pct_of_gov"),("Revenue per Order","revenue_per_order"),("EBITDA per Order","adj_ebitda_per_order")]:
    M(n + " Previous", at(m, 1), None, F + "\\Previous", n + " in the quarter before the selected one.")
def delta(n, kind):
    e = f'VAR c = [{n}]\nVAR p = [{n} Previous]\nRETURN IF(ISBLANK(c) || ISBLANK(p), "No earlier quarter", IF(c >= p, "▲ ", "▼ ") & '
    return e + {"pct": 'FORMAT(ABS(DIVIDE(c - p, p)), "0.0%")', "num": 'FORMAT(ABS(c - p), "#,0")', "pp": 'FORMAT(ABS(c - p), "0.0") & " pts"', "rs": '"₹" & FORMAT(ABS(c - p), "0.0")'}[kind] + ' & " vs " & [Previous Quarter])'
for n, k in [("GOV","pct"),("Revenue","pct"),("Orders","pct"),("AOV","pct"),("Stores","num"),("NOV","pct"),("Productivity","pct"),("Contribution Margin","pp"),("Realisation","pp"),("Revenue per Order","rs")]:
    M(n + " Change", delta(n, k), None, F + "\\Change", "Change against the previous quarter, as text.")
    M(n + " Colour", f'VAR c = [{n}]\nVAR p = [{n} Previous]\nRETURN SWITCH(TRUE(), ISBLANK(c) || ISBLANK(p), "{GREY}", c >= p, "{GREEN}", "{RED}")', None, F + "\\Change", "Green when the change is favourable, red when it is not.")
M("EBITDA Change", 'VAR c = [EBITDA]\nVAR p = [EBITDA Previous]\nVAR gap = "₹" & FORMAT(ABS(c - p), "#,0") & " Cr"\nRETURN SWITCH(TRUE(), ISBLANK(c) || ISBLANK(p), "No earlier quarter", c < 0 && c < p, "▼ Loss widened " & gap, c < 0, "▲ Loss narrowed " & gap, c >= p, "▲ Profit up " & gap, "▼ Profit down " & gap)', None, F + "\\Change", "States whether a loss widened or narrowed. A larger negative number is never shown as growth.")
M("EBITDA Colour", f'SWITCH(TRUE(), ISBLANK([EBITDA]) || ISBLANK([EBITDA Previous]), "{GREY}", [EBITDA] >= [EBITDA Previous], "{GREEN}", "{RED}")', None, F + "\\Change", "Red when the loss widened.")
M("EBITDA per Order Change", 'VAR c = [EBITDA per Order]\nVAR p = [EBITDA per Order Previous]\nRETURN IF(ISBLANK(c) || ISBLANK(p), "No earlier quarter", IF(c < p, "▼ Loss per order up ₹", "▲ Loss per order down ₹") & FORMAT(ABS(c - p), "0.0"))', None, F + "\\Change", "Direction of the loss per order.")
M("EBITDA per Order Colour", f'SWITCH(TRUE(), ISBLANK([EBITDA per Order]) || ISBLANK([EBITDA per Order Previous]), "{GREY}", [EBITDA per Order] >= [EBITDA per Order Previous], "{GREEN}", "{RED}")', None, F + "\\Change", "Red when the loss per order grew.")
M("EBITDA Bar Colour", f'IF([EBITDA Trend] < 0, "{RED}", "{GREEN}")', None, F + "\\Change", "Bar colour for profit and loss columns.")
M("EBITDA Bars", "[EBITDA Trend]", "#,0;-#,0", F, "Adjusted EBITDA by quarter for chart labels. The chart title gives the unit.")
M("Productivity Peak", "VAR i = [Selected Index]\nRETURN MAXX(FILTER(ALL(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i), CALCULATE([Productivity Trend]))", N0, F, "Best orders per store per day up to the selected quarter.")
M("EBITDA Bridge", 'IF(NOT ISBLANK([Contribution]) && NOT ISBLANK([Contribution Previous]), SWITCH(SELECTEDVALUE(EbitdaBridge[Driver Order]),\n    1, [EBITDA Previous],\n    2, [Contribution] - [Contribution Previous],\n    3, ([EBITDA] - [Contribution]) - ([EBITDA Previous] - [Contribution Previous])))', CR, F, "Reconciles last quarter's adjusted EBITDA to this quarter's: change in contribution plus change in cost below contribution. Blank when either quarter has no reported contribution.")
M("Bridge Note", 'IF(ISBLANK([Contribution]) || ISBLANK([Contribution Previous]), "Needs contribution in two quarters: from Q3 FY25", "Total equals the selected quarter")', None, F, "Line under the bridge title.")

# ---------- 3 Growth and matrix ----------
F = "3 Growth"
M("Growth", 'VAR vLag = IF(SELECTEDVALUE(GrowthMode[Growth Order], 1) = 1, 1, 4)\nVAR q = SELECTEDVALUE(DimQuarter[Quarter Index])\nVAR vTop = [Selected Index]\nVAR c = CALCULATE([Metric Value], DimCompany[Company Key] = 1)\nVAR p = CALCULATE([Metric Value], DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = q - vLag)\nRETURN IF(q <= vTop && NOT ISBLANK(c) && NOT ISBLANK(p), DIVIDE(c - p, ABS(p)))', None, F, "Growth against the quarter before or the same quarter last year. Divides by the absolute base, so a widening loss is negative.", formatStringDefinition={"expression": "IF(ABS([Growth]) >= 0.995, \"+0%;-0%\", \"+0.0%;-0.0%;0.0%\")"})
M("Growth Fill", 'VAR g = [Growth]\nRETURN SWITCH(TRUE(), ISBLANK(g), "#1A211F", g >= 0.3, "#1B7F57", g >= 0.1, "#1C614A", g >= 0, "#1F4A3C", g > -0.1, "#4A3432", g > -0.3, "#7C3B39", "#A9443F")', None, F, "Background for the growth heatmap.")
unit = 'SWITCH(SELECTEDVALUE(DimMetric[Unit]), "Rs crore", """₹""#,0"" Cr"";""-₹""#,0"" Cr""", "%", "0.0""%"";-0.0""%""", "Rs", """₹""#,0.0;""-₹""#,0.0", "million", "#,0.0"" M""", "#,0")'
def ci(name, body, fmt, i): return {"name": name, "ordinal": i, "expression": f"IF(ISSELECTEDMEASURE([Metric Value]), {body}, SELECTEDMEASURE())", "formatStringDefinition": {"expression": f"IF(ISSELECTEDMEASURE([Metric Value]), {fmt}, SELECTEDMEASUREFORMATSTRING())"}}
def pv(s): return f"CALCULATE(SELECTEDMEASURE(), DimCompany[Company Key] = 1, FILTER(ALL(DimQuarter), DimQuarter[Quarter Index] = [Selected Index] - {s}))"
g = 'IF(SELECTEDVALUE(DimMetric[Unit]) = "%", "+0.0"" pts"";-0.0"" pts"";0.0"" pts""", "+0.0%;-0.0%;0.0%")'
def gr(s): return f'VAR c = {pv(0)} VAR p = {pv(s)} RETURN IF(ISBLANK(c) || ISBLANK(p), BLANK(), IF(SELECTEDVALUE(DimMetric[Unit]) = "%", c - p, DIVIDE(c - p, ABS(p))))'
CALC = [ci("Selected", pv(0), unit, 0), ci("Previous quarter", pv(1), unit, 1), ci("QoQ", f"({gr(1)})", g, 2), ci("Same quarter last year", pv(4), unit, 3), ci("YoY", f"({gr(4)})", g, 4)]

# ---------- 4 Simulator ----------
F = "4 Simulator"
B = F + "\\Baseline"
def bench(i, c="Point Estimate"): return f"CALCULATE(MAX(FactCostBenchmark[{c}]), ALL(FactCostBenchmark), FactCostBenchmark[Benchmark ID] = {i})"
def lat(metric): return f'VAR i = [Latest Index]\nRETURN CALCULATE([Metric Value], DimMetric[Metric] = "{metric}", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)'
M("Base Basket", lat("aov_gross"), RS, B, "Latest reported average order value.")
M("Base Orders", lat("orders_per_store_per_day"), N0, B, "Latest reported orders per store per day.")
M("Base Area", lat("avg_store_size"), N0, B, "Latest average store size.")
M("Base Rate", 'VAR i = [Latest Index]\nRETURN DIVIDE(CALCULATE([Metric Value], DimMetric[Metric] = "revenue", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i), CALCULATE([Metric Value], DimMetric[Metric] = "order_value_gov", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i))', "0.0000%", B, "Latest revenue divided by GOV.")
for n, i, d in [("Base Delivery",1,"Last-mile delivery cost per order"),("Base Supply",5,"Mid-mile and warehousing cost per order"),("Base Packaging",6,"Packaging, wastage, support and payment cost per order"),("Base Staff",10,"Staff per store"),("Base Salary",12,"Average monthly salary"),("Base Rent",13,"Rent per sq ft a month"),("Base Utilities",15,"Utilities per sq ft a month")]:
    M(n, bench(i), "#,0.##", B, d + ". JM Financial estimate, February 2024.")
M("Investment", f"({bench(19,'Low')} + {bench(19,'High')}) / 2 + ({bench(20,'Low')} + {bench(20,'High')}) / 2", RS, B, "Midpoint of the benchmark capex and rental deposit for one store.")
R = F + "\\Preset"
M("Preset Basket", "[Base Basket] + SELECTEDVALUE(ScenarioPreset[Basket Change], 0)", RS, R, "Basket value of the selected scenario.")
M("Preset Delivery", "[Base Delivery] * (1 + SELECTEDVALUE(ScenarioPreset[Delivery Change Pct], 0))", RS1, R, "Delivery cost of the selected scenario.")
M("Preset Orders", "VAR fixedOrders = SELECTEDVALUE(ScenarioPreset[Orders Fixed])\nRETURN IF(ISBLANK(fixedOrders), ROUND([Base Orders] * SELECTEDVALUE(ScenarioPreset[Orders Factor], 1), 0), fixedOrders)", N0, R, "Daily orders of the selected scenario.")
D = F + "\\Drivers"
for n, t, c, dflt, f, sc in [("Sim Basket","Set Basket","Basket value (₹)","[Preset Basket]",RS,""),("Sim Orders","Set Orders","Daily orders","[Preset Orders]",N0,""),("Sim Delivery","Set Delivery","Delivery cost (₹)","[Preset Delivery]",RS1,""),("Sim Area","Set Area","Store area (sq ft)","[Base Area]",N0,""),("Sim Rent","Set Rent","Rent (₹ per sq ft)","[Base Rent]",RS,""),
  ("Sim Staff","Set Staff","Employees","[Base Staff]",N0,""),("Sim Salary","Set Salary","Salary (₹ a month)","[Base Salary]",RS,""),("Sim Packaging","Set Packaging","Packaging and support (₹)","[Base Packaging]",RS1,""),("Sim Supply","Set Supply","Supply chain (₹)","[Base Supply]",RS1,""),("Sim Utilities","Set Utilities","Utilities (₹ per sq ft)","[Base Utilities]",RS,"")]:
    M(n, f"SELECTEDVALUE('{t}'[{c}], {dflt})", f, D, "Slider value when moved, otherwise the selected scenario or baseline.")
M("Sim Rate", "VAR s = SELECTEDVALUE('Set Realisation'[Realisation rate (%)])\nRETURN IF(ISBLANK(s), [Base Rate], s / 100)", "0.0%", D, "Realisation rate in force.")
M("Sim Wastage", "SELECTEDVALUE('Set Wastage'[Extra wastage (% basket)], 0) / 100", "0.0%", D, "Extra wastage beyond the benchmark, which already includes normal wastage.")
U = F + "\\Slider labels"
def slider_svg(items, w, h, dx, dy, cols, rx_):
    """One transparent picture that writes the value in force above each slider. Orange means it differs from the base case."""
    parts = []
    for k, (lab, cur, base, fmt, rng) in enumerate(items):
        x, y = k % cols * dx + 3, k // cols * dy + 13
        parts.append(f"""\"<text x='{x}' y='{y}'>{lab}  <tspan fill='" & IF(ABS({cur} - {base}) > 0.0001, "{ORANGE}", "{WHITE}") & "' font-weight='700'>" & FORMAT({cur}, "{fmt}") & "</tspan></text><text x='{x + rx_}' y='{y + 33}' font-size='11' font-weight='400' fill='{GREY}'>{rng}</text>\"""")
    return f"""\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' font-family='Segoe UI, sans-serif' font-size='13' font-weight='600' fill='{WHITE}'>\"\n    & """ + "\n    & ".join(parts) + '\n    & "</svg>"'
M("Slider Labels", slider_svg([("Basket value","[Sim Basket]","[Base Basket]","₹#,0","300 to 1,200"),("Daily orders","[Sim Orders]","[Base Orders]","#,0","200 to 4,000"),("Delivery cost","[Sim Delivery]","[Base Delivery]","₹0.0","15 to 90"),("Realisation rate","[Sim Rate]","[Base Rate]","0.0%","5 to 30"),
  ("Supply chain","[Sim Supply]","[Base Supply]","₹0.0","0 to 50"),("Packaging, support","[Sim Packaging]","[Base Packaging]","₹0.0","0 to 40"),("Store area (sq ft)","[Sim Area]","[Base Area]","#,0","1,500 to 8,000"),("Rent per sq ft","[Sim Rent]","[Base Rent]","₹0","20 to 250"),
  ("Employees","[Sim Staff]","[Base Staff]","0","5 to 80"),("Monthly salary","[Sim Salary]","[Base Salary]","₹#,0","10,000 to 45,000"),("Utilities per sq ft","[Sim Utilities]","[Base Utilities]","₹0","5 to 120"),("Extra wastage","[Sim Wastage]","0","0.0%","0 to 10")], 382, 697, 194, 117, 2, 98), None, U, "Value in force above each slider. Orange marks a change from the base case.", dataCategory="ImageUrl")
M("Curve Note", '"Orange line: now, " & FORMAT([Sim Orders], "#,0") & " a day. White line: break-even, " & IF(ISBLANK([Break-even Orders]), "not possible", FORMAT([Break-even Orders], "#,0"))', None, U, "Reads out the two reference lines on the break-even chart.")
O = F + "\\Results"
M("Unit Revenue", "[Sim Basket] * [Sim Rate]", RS1, O, "Revenue per order.")
M("Unit Variable Cost", "[Sim Delivery] + [Sim Supply] + [Sim Packaging] + [Sim Basket] * [Sim Wastage]", RS1, O, "Variable cost per order.")
M("Unit Contribution", "[Unit Revenue] - [Unit Variable Cost]", RS1, O, "Modelled store contribution per order. Different from the contribution margin that Swiggy reports.")
M("Monthly Fixed Cost", "[Sim Staff] * [Sim Salary] + [Sim Area] * ([Sim Rent] + [Sim Utilities])", RS, O, "Staff, rent and utilities.")
M("Monthly Revenue", "30 * [Sim Orders] * [Unit Revenue]", RS, O, "Thirty day month.")
M("Monthly Variable Cost", "30 * [Sim Orders] * [Unit Variable Cost]", RS, O, "Thirty day month.")
M("Monthly Result", "[Monthly Revenue] - [Monthly Variable Cost] - [Monthly Fixed Cost]", RS, O, "Modelled monthly profit or loss of one store.")
M("Break-even Orders", "VAR c = [Unit Contribution]\nRETURN IF(c > 0, ROUNDUP(DIVIDE([Monthly Fixed Cost], 30 * c), 0))", N0, O, "Daily orders needed to cover fixed cost. Blank when an order contributes nothing, because no volume can then break even.")
M("Extra Orders Needed", "VAR b = [Break-even Orders]\nRETURN IF(NOT ISBLANK(b), b - [Sim Orders])", '#,0;-#,0;0', O, "Break-even orders less current orders. Negative means headroom.")
M("Margin of Safety", "VAR b = [Break-even Orders]\nRETURN IF(NOT ISBLANK(b), DIVIDE([Sim Orders] - b, [Sim Orders]))", "+0.0%;-0.0%;0.0%", O, "Share of volume that can be lost before the store makes a loss.")
M("Payback Months", "VAR r = [Monthly Result]\nRETURN IF(r > 0, DIVIDE([Investment], r))", "#,0", O, "Investment divided by monthly profit. Blank for a loss.")
def inr(x): return f'VAR v = {x}\nVAR n = ROUND(ABS(v), 0)\nVAR a = MOD(n, 1000)\nVAR b = MOD(INT(n / 1000), 100)\nVAR c = MOD(INT(n / 100000), 100)\nVAR d = INT(n / 10000000)\nVAR t = SWITCH(TRUE(),\n    n < 1000, FORMAT(n, "0"),\n    n < 100000, FORMAT(b, "0") & "," & FORMAT(a, "000"),\n    n < 10000000, FORMAT(c, "0") & "," & FORMAT(b, "00") & "," & FORMAT(a, "000"),\n    FORMAT(d, "0") & "," & FORMAT(c, "00") & "," & FORMAT(b, "00") & "," & FORMAT(a, "000"))\nRETURN IF(ISBLANK(v), "N/A", IF(v < 0 && n > 0, "-", "") & "₹" & t)'
for n, x in [("Result Text","[Monthly Result]"),("Revenue Text","[Monthly Revenue]"),("Variable Text","[Monthly Variable Cost]"),("Fixed Text","[Monthly Fixed Cost]")]:
    M(n, inr(x), None, O + "\\Text", "Amount with Indian digit grouping.")
M("Break-even Text", 'VAR b = [Break-even Orders]\nRETURN IF(ISBLANK(b), "Not possible", FORMAT(b, "#,0"))', None, O + "\\Text", "Break-even orders a day, or a clear statement that none exists.")
M("Gap Text", 'VAR g = [Extra Orders Needed]\nRETURN SWITCH(TRUE(), ISBLANK(g), "Not possible", g > 0, FORMAT(g, "#,0") & " short", g = 0, "At break-even", FORMAT(-g, "#,0") & " spare")', None, O + "\\Text", "Orders short of, or above, break-even.")
M("Safety Text", 'VAR s = [Margin of Safety]\nRETURN IF(ISBLANK(s), "N/A", FORMAT(s, "+0.0%;-0.0%;0.0%"))', None, O + "\\Text", "Margin of safety.")
M("Payback Text", 'VAR p = [Payback Months]\nRETURN SWITCH(TRUE(), ISBLANK(p), "None (loss)", p > 120, "Over 10 years", FORMAT(p, "0") & " months")', None, O + "\\Text", "Simple payback on benchmark investment.")
M("Result Colour", f'IF([Monthly Result] >= 0, "{GREEN}", "{RED}")', None, O + "\\Text", "Profit green, loss red.")
C = F + "\\Charts"
M("Curve Revenue", "30 * SELECTEDVALUE('Axis Orders'[Orders a day]) * [Unit Revenue] / 100000", LK, C, "Revenue line of the break-even chart, in ₹ lakh.")
M("Curve Total Cost", "([Monthly Fixed Cost] + 30 * SELECTEDVALUE('Axis Orders'[Orders a day]) * [Unit Variable Cost]) / 100000", LK, C, "Total cost line of the break-even chart, in ₹ lakh.")
M("Curve Fixed Cost", "IF(NOT ISBLANK(SELECTEDVALUE('Axis Orders'[Orders a day])), [Monthly Fixed Cost] / 100000)", LK, C, "Fixed cost line of the break-even chart, in ₹ lakh.")
M("Grid Value", "VAR a = SELECTEDVALUE('Grid Basket'[Basket])\nVAR d = SELECTEDVALUE('Grid Delivery'[Delivery])\nVAR c = a * [Sim Rate] - d - [Sim Supply] - [Sim Packaging] - a * [Sim Wastage]\nRETURN IF(c > 0, ROUNDUP(DIVIDE([Monthly Fixed Cost], 30 * c), 0))", N0, C, "Break-even orders at each basket value and delivery cost.")
M("Grid Text", "IF(HASONEVALUE('Grid Basket'[Basket]) && HASONEVALUE('Grid Delivery'[Delivery]), VAR g = [Grid Value] RETURN IF(ISBLANK(g), \"none\", FORMAT(g, \"#,0\")))", None, C, "Heatmap label. 'none' means no volume breaks even.")
M("Grid Fill", "VAR g = [Grid Value]\nVAR r = DIVIDE([Sim Orders], g)\nRETURN SWITCH(TRUE(), ISBLANK(g), \"#7E2F2D\", r >= 1.25, \"#178A5C\", r >= 1.1, \"#1A7050\", r >= 1, \"#1E5A47\", r >= 0.9, \"#6B4A2A\", r >= 0.7, \"#7C3B35\", \"#8F3A35\")", None, C, "Green when current volume already covers break-even.")
M("Scenario Result", "(30 * [Preset Orders] * ([Preset Basket] * [Base Rate] - [Preset Delivery] - [Base Supply] - [Base Packaging]) - ([Base Staff] * [Base Salary] + [Base Area] * ([Base Rent] + [Base Utilities]))) / 100000", LK2, C, "Monthly result of each preset, in ₹ lakh. Sliders do not change it.")
M("Scenario Colour", f'IF([Scenario Result] >= 0, "{GREEN}", "{RED}")', None, C, "Bar colour.")
M("Bridge Value", '''VAR n = SELECTEDVALUE(BridgeStep[Step Order])
VAR a0 = [Base Basket] VAR a1 = [Sim Basket]
VAR r0 = [Base Rate] VAR r1 = [Sim Rate]
VAR d0 = [Base Delivery] VAR d1 = [Sim Delivery]
VAR v0 = [Base Supply] + [Base Packaging] VAR v1 = [Sim Supply] + [Sim Packaging]
VAR w1 = [Sim Wastage]
VAR o0 = [Base Orders] VAR o1 = [Sim Orders]
VAR f0 = [Base Staff] * [Base Salary] + [Base Area] * ([Base Rent] + [Base Utilities]) VAR f1 = [Monthly Fixed Cost]
VAR Steps = ADDCOLUMNS({n - 1, n}, "@Result",
    VAR k = [Value]
    VAR a = IF(k >= 1, a1, a0)
    RETURN 30 * IF(k >= 5, o1, o0) * (a * IF(k >= 2, r1, r0) - IF(k >= 3, d1, d0) - IF(k >= 4, v1 + a * w1, v0)) - IF(k >= 6, f1, f0))
VAR vThis = MAXX(FILTER(Steps, [Value] = n), [@Result])
VAR vPrior = MAXX(FILTER(Steps, [Value] = n - 1), [@Result])
RETURN IF(NOT ISBLANK(n), IF(n = 0, vThis, vThis - vPrior) / 100000)''', LK2, C, "Changes one driver at a time from the base case to the current case. The steps add up to the current monthly result, in ₹ lakh.")
M("Gauge Max", "MAX(MAX([Sim Orders], COALESCE([Break-even Orders], [Sim Orders])) * 1.25, 1000)", N0, C, "Upper end of the break-even gauge.")

# ---------- 5 Store economics (always the base case, unaffected by the simulator page) ----------
F = "5 Store economics"
M("Component Cost", "SWITCH(SELECTEDVALUE(CostComponent[Component Order]),\n    1, [Sim Delivery],\n    2, [Sim Supply],\n    3, [Sim Packaging],\n    4, DIVIDE([Sim Staff] * [Sim Salary], 30 * [Sim Orders]),\n    5, DIVIDE([Sim Area] * [Sim Rent], 30 * [Sim Orders]),\n    6, DIVIDE([Sim Area] * [Sim Utilities], 30 * [Sim Orders]))", RS1, F, "Cost per order of one component. Fixed costs are spread over current volume.")
M("Cost per Order", "SUMX(VALUES(CostComponent[Component Order]), [Component Cost])", RS1, F, "Total estimated cost per order. Every rupee is counted once.")
M("Cost Colour", f'VAR k = [Cost In View]\nRETURN IF(k <> "all" && SELECTEDVALUE(CostComponent[Scene Key]) <> k, "#3A4A43", SWITCH(SELECTEDVALUE(CostComponent[Component Order]), 1, "{ORANGE}", 2, "{CYAN}", 3, "{PURPLE}", 4, "{AMBER}", 5, "#DDE3DC", 6, "{BLUE}"))', None, F, "Colour of the store zone. Other bars fade when a cost is chosen.")
M("Unit Bridge Value", "SWITCH(SELECTEDVALUE(UnitBridge[Line Order]),\n    1, [Unit Revenue],\n    2, -[Sim Delivery],\n    3, -[Sim Supply],\n    4, -[Sim Packaging],\n    5, -DIVIDE([Sim Staff] * [Sim Salary], 30 * [Sim Orders]),\n    6, -DIVIDE([Sim Area] * [Sim Rent], 30 * [Sim Orders]),\n    7, -DIVIDE([Sim Area] * [Sim Utilities], 30 * [Sim Orders]))", RS1, F, "Revenue per order down to the estimated operating result per order.")

# ---------- 6 Competitors ----------
F = "6 Competitors"
M("Comparable Index", 'VAR s = [Selected Index]\nVAR t = ADDCOLUMNS(FILTER(ALL(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= s), "@n", CALCULATE(DISTINCTCOUNT(FactCompanyQuarterly[Company Key]), DimMetric[Metric] = "orders", ALL(DimCompany), ALLEXCEPT(DimQuarter, DimQuarter[Quarter Index])))\nRETURN MAXX(FILTER(t, [@n] = 3), DimQuarter[Quarter Index])', "0", F, "Newest quarter, up to the selected one, in which all three companies report orders.")
M("Comparable Quarter", "VAR i = [Comparable Index]\nRETURN CALCULATE(SELECTEDVALUE(DimQuarter[Quarter]), ALL(DimQuarter), DimQuarter[Quarter Index] = i)", None, F, "Label of the comparable quarter.")
def peer(metric, n=11): return f'VAR i = [Selected Index]\nRETURN CALCULATE([Metric Value], DimMetric[Metric] = "{metric}", KEEPFILTERS(DimQuarter[Quarter Index] <= i && DimQuarter[Quarter Index] > i - {n}))'
for n, m, f in [("Peer Orders","orders",'#,0.0" M"'),("Peer Stores","dark_stores_end",N0),("Peer Productivity","orders_per_store_per_day",N0),("Peer EBITDA","adj_ebitda",CR)]:
    M(n, peer(m, 6 if m == "adj_ebitda" else 11), f, F, n[5:] + " by company and quarter. Blank when the company does not report it.")
M("Peer Net Value", 'VAR i = [Selected Index]\nRETURN CALCULATE([Metric Value], DimMetric[Metric] IN {"order_value_nov", "order_value_nrv"}, KEEPFILTERS(DimQuarter[Quarter Index] <= i && DimQuarter[Quarter Index] > i - 11))', CR, F, "NOV for Instamart and Blinkit, NRV for Zepto. NRV also includes fees, advertising and taxes, so read it as a close, not exact, match.")
M("Bench Number", '''VAR k = SELECTEDVALUE(BenchmarkRow[Row Key])
VAR i = [Comparable Index]
VAR v = CALCULATE([Metric Value], DimMetric[Metric] = k, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
VAR net = CALCULATE([Metric Value], DimMetric[Metric] IN {"order_value_nov", "order_value_nrv"}, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
VAR e = CALCULATE([Metric Value], DimMetric[Metric] = "adj_ebitda", ALL(DimQuarter), DimQuarter[Quarter Index] = i)
RETURN SWITCH(k, "net", net, "margin", DIVIDE(100 * e, net), v)''', "#,0.0", F, "Benchmark value at the comparable quarter.")
M("Bench Rank", "IF(HASONEVALUE(DimCompany[Brand]) && NOT ISBLANK([Bench Number]), RANKX(ALL(DimCompany[Brand], DimCompany[Brand Order]), CALCULATE([Bench Number]), , DESC))", "0", F, "Rank among companies that report the measure.")
M("Bench Text", 'VAR v = [Bench Number]\nVAR k = SELECTEDVALUE(BenchmarkRow[Row Key])\nVAR f = SWITCH(k, "orders", "#,0.0", "adj_ebitda_per_order", "#,0.0", "margin", "0.0", "#,0")\nRETURN IF(HASONEVALUE(BenchmarkRow[Row Key]) && HASONEVALUE(DimCompany[Brand]), IF(ISBLANK(v), "N/A", FORMAT(v, f) & IF(k = "margin", "%") & IF(k <> "order_value_gov", "   #" & [Bench Rank])))', None, F, "Value and rank. N/A when the company does not disclose it. GOV is not ranked because peers do not report it.")
M("Bench Colour", f'VAR r = [Bench Rank]\nRETURN SWITCH(TRUE(), ISBLANK([Bench Number]), "#7C8D84", SELECTEDVALUE(BenchmarkRow[Row Key]) = "order_value_gov", "{WHITE}", r = 1, "{GREEN}", r = 3, "{RED}", "{WHITE}")', None, F, "Leader green, third place red.")

M("Peer EBITDA Colour", f'IF([Peer EBITDA] >= 0, "{GREEN}", "{RED}")', None, F, "Profit green, loss red.")

# ---------- Tooltip cards: one frame for all three pages, 360 x 240 ----------
TW, TH = 360, 240
def tip_svg(body): return f"\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {TW} {TH}' font-family='Segoe UI, sans-serif' font-size='13' fill='{GREY}'><defs><radialGradient id='e' cx='.95' cy='0' r='1'><stop offset='0' stop-color='#17483D' stop-opacity='.75'/><stop offset='1' stop-color='#17483D' stop-opacity='0'/></radialGradient></defs><rect width='{TW}' height='{TH}' fill='#121614'/><rect width='{TW}' height='{TH}' fill='url(#e)'/><rect x='.75' y='.75' width='{TW - 1.5}' height='{TH - 1.5}' fill='none' stroke='#33433D' stroke-width='1.5'/><rect width='{TW}' height='3' fill='{ORANGE}'/>\" & {body} & \"</svg>\""
def tip_head(title, sub, right=None): return f"\"<text x='16' y='28' font-size='17' font-weight='700' fill='{WHITE}'>\" & {title} & \"</text><text x='16' y='46' font-size='12'>\" & {sub} & \"</text>\"" + (f' & {right}' if right else "")
def tip_pill(text, colour): return f"\"<rect x='236' y='14' width='108' height='22' rx='11' fill='\" & {colour} & \"' fill-opacity='.18'/><text x='290' y='29.5' text-anchor='middle' font-size='12' font-weight='600' fill='\" & {colour} & \"'>\" & {text} & \"</text>\""
def tip_rows(rows, y0, step): return " & ".join(f"\"<line x1='16' x2='{TW - 16}' y1='{y0 + i * step - 16}' y2='{y0 + i * step - 16}' stroke='#33433D'/><text x='16' y='{y0 + i * step}'>\" & {l} & \"</text><text x='{TW - 16}' y='{y0 + i * step}' text-anchor='end' font-weight='600' fill='\" & {c} & \"'>\" & {v} & \"</text>\"" for i, (l, v, c) in enumerate(rows))
def quarter_tip():
    w = f'"{WHITE}"'; t = lambda one, many: f'IF(one, "{one}", "{one}, {many}")'; val = lambda m, f: f'IF(ISBLANK({m}), "Not reported", FORMAT({m}, "{f}"))'
    rows = [(t("Gross order value", "total"), val("[GOV Trend]", "₹#,0") + ' & IF(ISBLANK([GOV Trend]), "", " Cr")', w), (t("Revenue", "total"), val("[Revenue Trend]", "₹#,0") + ' & IF(ISBLANK([Revenue Trend]), "", " Cr")', w), (t("Orders", "total"), val("[Orders Trend]", "#,0.0") + ' & IF(ISBLANK([Orders Trend]), "", " million")', w),
            (t("Average order value", "weighted"), val("[AOV Trend]", "₹#,0"), w), (t("Active stores", "newest quarter end"), val("[Stores Trend]", "#,0"), w), (t("Orders per store a day", "weighted"), val("[Productivity Trend]", "#,0"), w),
            (t("Adjusted EBITDA", "total"), 'IF(ISBLANK([EBITDA Trend]), "Not reported", IF([EBITDA Trend] < 0, "-", "") & "₹" & FORMAT(ABS([EBITDA Trend]), "#,0") & " Cr")', f'IF([EBITDA Trend] < 0, "{RED}", "{GREEN}")')]
    return f'''VAR i = [Selected Index]
VAR q = FILTER(VALUES(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i && NOT ISBLANK(CALCULATE([Metric Value], DimMetric[Metric] = "orders", DimCompany[Company Key] = 1)))
VAR n = COUNTROWS(q)
VAR one = n = 1
VAR a = MINX(q, DimQuarter[Quarter Index]) VAR b = MAXX(q, DimQuarter[Quarter Index])
VAR qa = CALCULATE(SELECTEDVALUE(DimQuarter[Quarter]), ALL(DimQuarter), DimQuarter[Quarter Index] = a)
VAR qb = CALCULATE(SELECTEDVALUE(DimQuarter[Quarter]), ALL(DimQuarter), DimQuarter[Quarter Index] = b)
VAR e = CALCULATE(MAX(DimQuarter[Quarter End]), ALL(DimQuarter), DimQuarter[Quarter Index] = b)
RETURN {tip_svg("IF(ISBLANK(n), " + '"<text x=\'180\' y=\'124\' text-anchor=\'middle\'>No Instamart figures for this quarter</text>"' + ", " + tip_head('IF(one, qb, qa & " to " & qb)', 'IF(one, "Instamart, " & FORMAT(EDATE(e, -2), "MMM") & " to " & FORMAT(e, "MMM yyyy"), "Preview of " & n & " quarters. Point at a chart for one quarter")', tip_pill('IF(one, "Reported", "Preview")', f'IF(one, "{CYAN}", "{GOLD}")')) + " & " + tip_rows(rows, 76, 25) + ")")}'''
M("Quarter Tooltip", quarter_tip(), None, "1 Selection", "Tooltip for one quarter. Without a quarter it shows a labelled preview, in which store counts are never added and averages are weighted.", dataCategory="ImageUrl")

# ---------- 7 Expansion ----------
F = "7 Expansion"
for n, t, c, d in [("Size","Weight Size","Market size",30),("Growth","Weight Growth","Population growth",15),("Density","Weight Density","Density",20),("Digital","Weight Digital","Internet homes",20),("Income","Weight Income","State income",15)]:
    M("W " + n, f"SELECTEDVALUE('{t}'[{c}], {d})", "0", F + "\\Weights", f"Weight of {c.lower()}. Default {d}.")
M("Weight Labels", slider_svg([("Market size","[W Size]","30","0","0 to 100"),("Density","[W Density]","20","0","0 to 100"),("Internet homes","[W Digital]","20","0","0 to 100"),("Growth","[W Growth]","15","0","0 to 100"),("State income","[W Income]","15","0","0 to 100")], 450, 214, 152, 108, 3, 101), None, F + "\\Weights", "Weight in force above each slider. Orange marks a change from the default.", dataCategory="ImageUrl")
def norm(c, log): 
    f = (lambda x: f"LN({x})") if log else (lambda x: x)
    return f"VAR lo = MINX(ALL(DimCity), {f('DimCity['+c+']')})\nVAR hi = MAXX(ALL(DimCity), {f('DimCity['+c+']')})\nVAR v = IF(HASONEVALUE(DimCity[City]), {f('SELECTEDVALUE(DimCity['+c+'])')})\nRETURN IF(NOT ISBLANK(v), 100 * DIVIDE(v - lo, hi - lo))"
for n, c, lg in [("Size","Urban Population 2011",1),("Growth","Population Growth %",0),("Density","Density per sq km",1),("Digital","Internet Households %",0),("Income","State Income per Person",0)]:
    M("Index " + n, norm(c, lg), "0", F + "\\Indices", f"{c} scaled from 0 to 100 across the 30 cities{' on a log scale' if lg else ''}.")
M("Market Score", "IF(HASONEVALUE(DimCity[City]), DIVIDE([W Size] * [Index Size] + [W Growth] * [Index Growth] + [W Density] * [Index Density] + [W Digital] * [Index Digital] + [W Income] * [Index Income], [W Size] + [W Growth] + [W Density] + [W Digital] + [W Income]))", "0.0", F, "Weighted market opportunity score. It uses public demographics, not Instamart sales.")
M("Market Rank", "IF(HASONEVALUE(DimCity[City]), RANKX(ALL(DimCity), CALCULATE([Market Score]), , DESC))", "0", F, "Rank among the 30 cities.")
M("Market Tier", 'VAR r = [Market Rank]\nRETURN IF(NOT ISBLANK(r), SWITCH(TRUE(), r <= 8, "Test first", r <= 18, "Study", "Watch"))', None, F, "First eight cities, next ten, then the rest.")
M("Tier Colour", f'SWITCH([Market Tier], "Test first", "{ORANGE}", "Study", "{GOLD}", "{WATCH}")', None, F, "Colour of the tier.")
M("City Longitude", "AVERAGE(DimCity[Longitude])", "0.00", F, "Map position."); M("City Latitude", "AVERAGE(DimCity[Latitude])", "0.00", F, "Map position.")
M("Urban Population", "SUM(DimCity[Urban Population 2011])", N0, F, "Census 2011 urban agglomeration population.")
M("City Density", "AVERAGE(DimCity[Density per sq km])", N0, F, "Census 2011 district population per sq km."); M("City Income", "AVERAGE(DimCity[State Income per Person])", RS, F, "State per capita NSDP, 2024-25.")
M("City Internet", "AVERAGE(DimCity[Internet Households %])", PCT1, F, "Households with internet, Census 2011.")

# ---------- 8 Live market ----------
F = "8 Live market"
M("Weather Fetched", "MAX(LiveCurrent[Fetched At])", "dd MMM yyyy, HH:mm", F, "Time of the last real API reply.")
M("Model Time", "MAXX(ALL(LiveCurrent), LiveCurrent[Observed At])", "dd MMM yyyy, HH:mm", F, "Time of the newest weather model value, IST.")
if LIVE:
    M("Database Updated", "MAXX(ALL(PipelineStatus), PipelineStatus[Database Updated At])", "dd MMM yyyy, HH:mm:ss", F, "Time PostgreSQL last stored current weather, IST.")
    M("Queried At", "MAXX(ALL(PipelineStatus), PipelineStatus[Queried At])", "dd MMM yyyy, HH:mm:ss", F, "Database clock when Power BI last asked for the weather status, IST. It moves with each page refresh.")
    M("Freshness", "MAXX(ALL(PipelineStatus), PipelineStatus[Freshness])", None, F, "Worked out by PostgreSQL at query time: Fresh, Last attempt failed, Stale after 40 minutes, or No data.")
    M("Weather Status", """VAR s = [Freshness]
VAR n = MAXX(ALL(PipelineStatus), PipelineStatus[Cities])
VAR stored = FORMAT([Database Updated], "d MMM, HH:mm") & " IST"
RETURN SWITCH(s, "Fresh", "Up to date. " & n & " cities stored " & stored, "Last attempt failed", "Last update failed. Showing values stored " & stored, "Stale", "Old data. Last stored " & stored, "No weather in the database")""", None, F, "Read from the ingestion log in PostgreSQL. Never assumed.")
    M("Weather Status Colour", f'SWITCH([Freshness], "Fresh", "{GREEN}", "Last attempt failed", "{AMBER}", "{RED}")', None, F, "Green only when the newest ingestion succeeded and is under 40 minutes old.")
else:
    M("Database Updated", "BLANK()", "dd MMM yyyy, HH:mm:ss", F, "Not used in this edition, because it has no database connection.")
    M("Queried At", "BLANK()", "dd MMM yyyy, HH:mm:ss", F, "Not used in this edition, because no visual sends a query to a database.")
    M("Freshness", 'IF(ISBLANK(CALCULATE(COUNTROWS(LiveCurrent), REMOVEFILTERS(DimCity))), "No data", "Snapshot")', None, F, "Snapshot when the last import received weather.")
    M("Weather Status", 'VAR n = CALCULATE(COUNTROWS(LiveCurrent), REMOVEFILTERS(DimCity))\nRETURN IF(ISBLANK(n), "Not connected at last refresh", "Snapshot. " & n & " cities received " & FORMAT([Weather Fetched], "d MMM yyyy, HH:mm") & " IST")', None, F, "Based on whether the last refresh received data. Never assumed.")
    M("Weather Status Colour", f'IF([Freshness] = "Snapshot", "{CYAN}", "{RED}")', None, F, "Red when the last import received no weather.")
M("Update Times", ("""VAR e = CALCULATE(MAX(DimQuarter[Quarter End]), ALL(DimQuarter))
RETURN "Weather model " & FORMAT([Model Time], "HH:mm") & " | API reply " & FORMAT([Weather Fetched], "HH:mm:ss") & " | Database " & FORMAT([Database Updated], "HH:mm:ss") & " | This view queried " & FORMAT([Queried At], "HH:mm:ss") & " IST | Company figures to " & FORMAT(e, "d MMM yyyy")""" if LIVE else """VAR e = CALCULATE(MAX(DimQuarter[Quarter End]), ALL(DimQuarter))
RETURN "Weather model time " & FORMAT([Model Time], "HH:mm") & " IST. It does not update by itself. Company figures run to " & FORMAT(e, "d MMM yyyy")"""), None, F, "Keeps weather model time, API reply, database update, visual query and financial period apart.")
M("Temperature", "AVERAGE(LiveCurrent[Temperature C])", '0.0"°C"', F, "Current temperature from the weather model."); M("Feels Like", "AVERAGE(LiveCurrent[Feels Like C])", '0.0"°C"', F, "Apparent temperature.")
M("Rain Now", "SUM(LiveCurrent[Rain Now mm])", '0.0" mm"', F, "Precipitation in the latest interval."); M("Wind", "AVERAGE(LiveCurrent[Wind kmh])", '0" km/h"', F, "Wind speed at 10 m."); M("Humidity", "AVERAGE(LiveCurrent[Humidity Pct])", '0"%"', F, "Relative humidity.")
M("Hourly Temperature", "AVERAGE(LiveHourly[Temperature C])", "0.0", F, "Hourly model temperature."); M("Rain Total", "SUM(LiveHourly[Rain mm])", "0.0", F, "Rain total for the hours in view.")
M("Rain Next 6h", "VAR t = MAXX(ALL(LiveCurrent), LiveCurrent[Fetched At])\nRETURN CALCULATE(SUM(LiveHourly[Rain mm]), KEEPFILTERS(LiveHourly[Hour] > t && LiveHourly[Hour] <= t + 0.25))", '0.0" mm"', F, "Forecast rain in the six hours after the fetch.")
M("Rain Last 24h", "VAR t = MAXX(ALL(LiveCurrent), LiveCurrent[Fetched At])\nRETURN CALCULATE(SUM(LiveHourly[Rain mm]), KEEPFILTERS(LiveHourly[Hour] > t - 1 && LiveHourly[Hour] <= t))", '0.0" mm"', F, "Model rain in the 24 hours before the fetch.")
M("Delivery Risk", "IF(NOT ISBLANK([Temperature]), MIN(50, 10 * [Rain Now] + 5 * [Rain Next 6h]) + MIN(25, MAX(0, 1.25 * ([Wind] - 20))) + MIN(25, MAX(0, 2.5 * ([Feels Like] - 35))))", "0", F, "Analytical index from 0 to 100: rain up to 50, wind up to 25, heat up to 25. Not an Instamart performance measure.")
M("Risk Level", 'VAR r = [Delivery Risk]\nRETURN IF(NOT ISBLANK(r), SWITCH(TRUE(), r >= 50, "High", r >= 20, "Moderate", "Low"))', None, F, "Low under 20, moderate under 50, high from 50.")
M("Risk Colour", f'SWITCH([Risk Level], "High", "{RED}", "Moderate", "{AMBER}", "{GREEN}")', None, F, "Colour of the risk level.")
M("Days to Holiday", "VAR t = MAX(RefreshInfo[Refreshed At])\nVAR d = MIN(FactHoliday[Date])\nRETURN IF(INT(d) >= INT(t), INT(d) - INT(t))", "0", F, "Days from the last refresh to the holiday.")
M("Weather Cards", '''VAR w = 189
VAR cards = CONCATENATEX(FILTER(ADDCOLUMNS(CALCULATETABLE(SUMMARIZE(DimCity, DimCity[City], DimCity[Longitude]), DimCity[Weather City] = 1), "@t", [Temperature], "@f", [Feels Like], "@r", [Rain Now], "@h", [Humidity], "@k", CALCULATE(MAX(LiveCurrent[Weather Code])), "@o", CALCULATE(MAX(LiveCurrent[Observed At])), "@risk", [Risk Level], "@col", [Risk Colour], "@i", VAR thisCity = DimCity[City] RETURN COUNTROWS(FILTER(ALL(DimCity), DimCity[Weather City] = 1 && DimCity[City] < thisCity)) + 0), NOT ISBLANK([@t])),
    VAR x = [@i] * (w + 8.16)
    VAR night = HOUR([@o]) < 6 || HOUR([@o]) >= 18
    VAR k = "icon|" & SWITCH(TRUE(), [@k] <= 1, IF(night, "moon", "sun"), [@k] = 2, IF(night, "partlynight", "partly"), [@k] = 3, "cloud", [@k] <= 48, "fog", [@k] >= 95, "storm", "rain")
    VAR pic = CONCATENATEX(FILTER(ALL('Scene Image'), 'Scene Image'[Scene] = k), 'Scene Image'[Chunk], "", 'Scene Image'[Part], ASC)
    VAR isOn = DimCity[City] = [WX City]
    RETURN "<rect x='" & x + 1 & "' y='1' width='" & w - 2 & "' height='112' rx='12' fill='#1A211F' stroke='" & IF(isOn, "#FF7816", "#33433D") & "' stroke-width='" & IF(isOn, "2", "1.3") & "'/><text x='" & x + 14 & "' y='25' font-size='14' font-weight='600' fill='#F7F8F5'>" & DimCity[City] & "</text><text x='" & x + 14 & "' y='61' font-size='31' font-weight='700' fill='#F7F8F5'>" & FORMAT([@t], "0") & "°C</text><image x='" & x + 122 & "' y='8' width='60' height='60' href='data:image/png;base64," & pic & "'/>"
        & "<text x='" & x + 14 & "' y='82' font-size='12' fill='#B9C8C1'>Feels " & FORMAT([@f], "0") & "°C, humidity " & FORMAT([@h], "0") & "%</text><circle cx='" & x + 19 & "' cy='98' r='4.5' fill='" & [@col] & "'/><text x='" & x + 30 & "' y='102' font-size='12' font-weight='600' fill='" & [@col] & "'>" & [@risk] & " risk</text><text x='" & x + 175 & "' y='102' font-size='12' text-anchor='end' fill='#B9C8C1'>Rain " & FORMAT([@r], "0.0") & " mm</text>", "")
RETURN "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1372 114' font-family='Segoe UI, sans-serif'>" & IF(ISBLANK(COUNTROWS(LiveCurrent)), "<rect x='1' y='1' width='1370' height='112' rx='12' fill='#1A211F' stroke='#FF726F'/><text x='686' y='62' font-size='18' fill='#F7F8F5' text-anchor='middle'>%%NOWEATHER%%</text>", cards) & "</svg>"''', None, F, "City weather cards drawn from the last API reply.", dataCategory="ImageUrl")

# ---------- 9 Data health ----------
F = "9 Data health"
M("Fact Rows", "COUNTROWS(FactCompanyQuarterly)", N0, F, "Company facts in the model."); M("Source Count", "COUNTROWS(DimSource)", N0, F, "Sources in the register.")
M("Audited Values", "COUNTROWS(FactMetricAudit)", N0, F, "Values checked by the audit step.")
M("Verified Share", 'DIVIDE(CALCULATE([Audited Values], FactMetricAudit[Audit Status] IN {"VERIFIED", "RECALCULATED"}), CALCULATE([Audited Values], ALL(FactMetricAudit[Audit Status])))', "0.0%", F, "Share matched to a company document or recalculated from its inputs.")
M("Latest Run", "VAR t = CALCULATE(MAX(PipelineRun[Started]), ALL(PipelineRun))\nRETURN CALCULATE(MAX(PipelineRun[Run ID]), ALL(PipelineRun), PipelineRun[Started] = t)", None, F, "Identifier of the newest pipeline run.")
def lastrun(x, t="PipelineRun"): return f"VAR r = [Latest Run]\nRETURN CALCULATE({x}, PipelineRun[Run ID] = r)"
M("Last Run Time", "VAR r = [Latest Run]\nRETURN IF(ISBLANK(r), \"Status unavailable\", \"Started \" & FORMAT(CALCULATE(MAX(PipelineRun[Started]), PipelineRun[Run ID] = r), \"d MMM yyyy, HH:mm\") & \" IST\")", None, F, "Start of the newest pipeline run, IST."); M("Last Run Status", lastrun("MAX(PipelineRun[Run Status])"), None, F, "Status written by the pipeline.")
M("Last Run Seconds", lastrun("MAX(PipelineRun[Seconds])"), '0.0" s"', F, "Duration of the newest run.")
M("Run Seconds", "SUM(PipelineRun[Seconds])", "0.0", F, "Duration of each run."); M("Failed Steps Total", "IF(COUNTROWS(PipelineRun) > 0, SUM(PipelineRun[Failed Steps]) + 0)", N0, F, "Failed steps, including failed API requests.")
M("Exceptions", lastrun("SUM(DataQuality[Exceptions Found])"), N0, F, "Exceptions in the newest run."); M("Records Checked", lastrun("SUM(DataQuality[Records Checked])"), N0, F, "Records checked in the newest run.")
M("Failed Checks", 'VAR r = [Latest Run]\nVAR n = CALCULATE(COUNTROWS(DataQuality), PipelineRun[Run ID] = r)\nRETURN IF(n > 0, CALCULATE(COUNTROWS(DataQuality), PipelineRun[Run ID] = r, DataQuality[Check Status] = "FAIL") + 0)', N0, F, "Checks that failed in the newest run. Blank when no check was logged."); M("Duplicate Rows", lastrun('CALCULATE(SUM(DataQuality[Exceptions Found]), DataQuality[Check ID] = "DQ01")'), N0, F, "Duplicate company, quarter and metric rows. Blank when no check was logged.")
M("Step Rows", lastrun("SUM(PipelineStep[Rows Written])"), N0, F, "Rows written by each step of the newest run."); M("Step State", lastrun("MAX(PipelineStep[Step Status])"), None, F, "State of each step in the newest run.")
M("Check State", lastrun("MAX(DataQuality[Check Status])"), None, F, "Result of each check in the newest run.")
def state(x): return f'SWITCH({x}, "SUCCESS", "{GREEN}", "PASS", "{GREEN}", "PARTIAL", "{AMBER}", "WARN", "{AMBER}", "SKIPPED", "{GREY}", "FAILED", "{RED}", "FAIL", "{RED}", "{GREY}")'
M("Step Colour", state("[Step State]"), None, F, "Colour of a step state."); M("Check Colour", state("[Check State]"), None, F, "Colour of a check state."); M("Run Colour", state("SELECTEDVALUE(PipelineRun[Run Status])"), None, F, "Colour of a run state.")
M("Audit Colour", f"SWITCH(SELECTEDVALUE('Audit Class'[Class Order]), 1, \"{GREEN}\", 2, \"{GOLD}\", 3, \"{AMBER}\", \"{RED}\")", None, F, "Colour of an audit class.")
M("Class Values", "VAR k = SELECTEDVALUE('Audit Class'[Class Code])\nRETURN IF(NOT ISBLANK(k), CALCULATE([Audited Values], FactMetricAudit[Audit Status] = k) + 0)", N0, F, "Values in each audit class. A class without values shows 0.")
M("Verified Note", 'VAR a = CALCULATE([Audited Values], FactMetricAudit[Audit Status] = "VERIFIED") + 0\nVAR b = CALCULATE([Audited Values], FactMetricAudit[Audit Status] = "RECALCULATED") + 0\nRETURN FORMAT(a, "#,0") & " official, " & FORMAT(b, "#,0") & " derived"', None, F, "Counts behind the verified share.")
M("Audit Title", '"How each of the " & FORMAT(CALCULATE([Audited Values], ALL(FactMetricAudit)), "#,0") & " values was verified"', None, F, "Title of the audit chart.")
M("History Hours", "COUNTROWS(WeatherHistory) + 0", N0, F, "Weather hours stored by the pipeline."); M("Source Uses", "VAR s = SELECTEDVALUE(DimSource[Source ID])\nRETURN COUNTROWS(FILTER(FactCompanyQuarterly, CONTAINSSTRING(\";\" & FactCompanyQuarterly[Source IDs] & \";\", \";\" & s & \";\"))) + 0", N0, F, "Facts that cite the source.")

# ---------- 10 Narrative ----------
F = "10 Narrative"
cr = lambda x: f'"₹" & FORMAT({x}, "#,0") & " Cr"'
M("Insight Text", f'''VAR q = [Selected Quarter]
VAR pq = [Previous Quarter]
VAR e = [EBITDA] VAR ep = [EBITDA Previous]
VAR below = e - [Contribution]
VAR og = DIVIDE([Orders] - [Orders Previous], [Orders Previous])
VAR be = [Break-even Orders]
RETURN SWITCH(SELECTEDVALUE(Insight[Key]),
"OV1", IF(ISBLANK([Orders Previous]), "Orders were " & FORMAT([Orders], "0.0") & " million in " & q & " and the adjusted EBITDA loss was " & {cr("ABS(e)")} & ". This is the first quarter in the report.", "Orders " & IF(og >= 0, "rose ", "fell ") & FORMAT(ABS(og), "0.0%") & " to " & FORMAT([Orders], "0.0") & " million in " & q & ". The adjusted EBITDA " & IF(e < 0, "loss " & IF(e < ep, "widened", "narrowed"), "profit moved") & " by " & {cr("ABS(e - ep)")} & " to " & {cr("ABS(e)")} & "."),
"OV2", IF(ISBLANK([Contribution]), "Swiggy reports contribution margin from Q2 FY25, so this loss cannot be split into store and central costs.", "Contribution was " & IF([Contribution] < 0, "-", "") & {cr("ABS([Contribution])")} & ". Costs below contribution were " & {cr("ABS(below)")} & ", which is " & FORMAT(DIVIDE(below, e), "0%") & " of the loss." & IF(DIVIDE(below, e) > 0.5, " Most of the loss sits outside the store.", "")),
"OV3", IF(ISBLANK([Stores Previous]), "There were " & FORMAT([Stores], "#,0") & " active stores. Each store handled " & FORMAT([Productivity], "#,0") & " orders a day.", FORMAT(ABS([Stores] - [Stores Previous]), "#,0") & " net new stores were added. Each store handled " & FORMAT([Productivity], "#,0") & " orders a day" & IF([Productivity] < [Productivity Peak], ", still " & FORMAT([Productivity Peak] - [Productivity], "#,0") & " below the peak.", ", the best so far.")),
"OV4", "Model estimate: an average store needs " & FORMAT(be, "#,0") & " orders a day to cover its own costs, against " & FORMAT([Sim Orders], "#,0") & " today. Cost inputs are 2024 broker estimates.",
"FN1", IF(ISBLANK([Revenue]), "Instamart revenue is available in this report from Q3 FY25. Earlier quarters are left blank.", "Revenue was " & {cr("[Revenue]")} & ", or " & FORMAT([Realisation], "0.0") & "% of GOV" & IF(ISBLANK([Realisation Previous]), ".", ", against " & FORMAT([Realisation Previous], "0.0") & "% in " & pq & ".")),
"FN2", IF(ISBLANK([EBITDA per Order Previous]), "Each order lost ₹" & FORMAT(ABS([EBITDA per Order]), "0.0") & " at adjusted EBITDA level.", "Each order lost ₹" & FORMAT(ABS([EBITDA per Order]), "0.0") & " at adjusted EBITDA level, against ₹" & FORMAT(ABS([EBITDA per Order Previous]), "0.0") & " in " & pq & "."),
"FN3", IF(ISBLANK([Contribution Margin]), "Swiggy reports contribution margin from Q2 FY25, so it is blank here.", IF(ISBLANK([Contribution Margin Previous]), "Contribution margin was ", "Contribution margin moved from " & FORMAT([Contribution Margin Previous], "0.0") & "% to ") & FORMAT([Contribution Margin], "0.0") & "% of GOV. A negative margin means orders still cost more than they earn before central costs."),
"UE1", "One order earns ₹" & FORMAT([Unit Revenue], "0.0") & " and costs ₹" & FORMAT([Unit Variable Cost], "0.0") & " to serve, leaving ₹" & FORMAT([Unit Contribution], "0.0") & " for staff, rent and utilities.",
"UE2", "Delivery is the largest single cost at " & FORMAT(DIVIDE([Sim Delivery], CALCULATE([Cost per Order], ALL(CostComponent))), "0%") & " of cost per order. At current volume the store is " & [Gap Text] & " against break-even.",
"UE3", IF(ISBLANK([Contribution per Order]), "No contribution was reported for this quarter. The model gives ₹" & FORMAT([Unit Contribution], "0.0") & " per order and leaves out discounts, new store drag and other company costs.", "Swiggy reports a contribution of " & IF([Contribution per Order] < 0, "-", "") & "₹" & FORMAT(ABS([Contribution per Order]), "0.0") & " per order. The model gives ₹" & FORMAT([Unit Contribution], "0.0") & " because it leaves out discounts, new store drag and other company costs. Do not mix the two."),
"SM1", "At ₹" & FORMAT([Sim Basket], "#,0") & " basket, ₹" & FORMAT([Sim Delivery], "0.0") & " delivery cost and " & FORMAT([Sim Orders], "#,0") & " orders a day, the store " & IF([Monthly Result] >= 0, "earns ", "loses ") & SUBSTITUTE([Result Text], "-", "") & " a month.",
"SM2", IF([Unit Contribution] <= 0, "Every order loses money, so more volume makes the loss larger. Raise the basket or cut variable cost first.", "₹10 more basket adds ₹" & FORMAT(300 * [Sim Orders] * ([Sim Rate] - [Sim Wastage]), "#,0") & " a month. ₹1 less delivery cost adds ₹" & FORMAT(30 * [Sim Orders], "#,0") & ". 100 more orders a day add ₹" & FORMAT(3000 * [Unit Contribution], "#,0") & "."),
"SM3", "These are scenario outputs, not Swiggy store results. The model holds the realisation rate and demand constant when the basket changes.",
"CP1", IF(ISBLANK([Comparable Index]), "No quarter up to " & q & " has figures for all three companies. Blinkit starts in Q1 FY25 here.", "Last quarter reported by all three: " & [Comparable Quarter] & ". Positive adjusted EBITDA: " & COALESCE(CONCATENATEX(FILTER(ALL(DimCompany[Brand]), CALCULATE([Metric Value], DimMetric[Metric] = "adj_ebitda", FILTER(ALL(DimQuarter), DimQuarter[Quarter Index] = [Comparable Index])) > 0), DimCompany[Brand], ", "), "none") & "."),
"CP2", IF(ISBLANK([Comparable Index]), "Choose a later quarter to compare orders per store.", "Instamart handled " & FORMAT(CALCULATE([Metric Value], DimMetric[Metric] = "orders_per_store_per_day", ALL(DimCompany), DimCompany[Company Key] = 1, FILTER(ALL(DimQuarter), DimQuarter[Quarter Index] = [Comparable Index])), "#,0") & " orders per store a day, against " & FORMAT(CALCULATE([Metric Value], DimMetric[Metric] = "orders_per_store_per_day", ALL(DimCompany), DimCompany[Company Key] = 3, FILTER(ALL(DimQuarter), DimQuarter[Quarter Index] = [Comparable Index])), "#,0") & " at Zepto."),
"CP3", "NOV (Instamart, Blinkit) and NRV (Zepto) are defined differently. Blinkit's store productivity is derived. Market share is not shown because no complete market total exists.",
"EX1", "With the current weights, " & CONCATENATEX(TOPN(3, ALL(DimCity), [Market Score], DESC), DimCity[City], ", ", [Market Score], DESC) & " score highest among 30 large cities.",
"EX2", "Open a store only where local demand can pass " & FORMAT(be, "#,0") & " orders a day at the expected basket. The score picks where to test, not where to sign.",
"EX3", "Population, density and internet data come from Census 2011, the last completed census. Swiggy does not publish sales or store counts by city.",
"MX1", COUNTROWS(FILTER(ALL(DimCity), DimCity[State Income per Person] > [Median Income] && DimCity[Density per sq km] > [Median Density])) & " of 30 cities sit above both medians: " & CONCATENATEX(FILTER(ALL(DimCity), DimCity[State Income per Person] > [Median Income] && DimCity[Density per sq km] > [Median Density]), DimCity[City], ", ", DimCity[Density per sq km], DESC) & ".",
"MX2", "Colour shows the market score class. The score also uses city size, growth and internet homes, so a city can be Test first outside the top right.",
"MX3", "Income is a state average and density is from Census 2011. Neither proves demand, basket value or profit.",
"CT1", [City In View] & " scores " & FORMAT([View Score], "0.0") & " of 100 and ranks " & FORMAT([View Rank], "0") & " of 30 with the current weights. Class: " & [View Tier] & ".",
"CT2", "This is an illustrative city model. Its buildings, roads and routes are fictional. They are not Swiggy locations, routes or customer data.")''', None, F, "One generated sentence per insight slot.")
M("Insight Colour", f'SWITCH(SELECTEDVALUE(Insight[Kind]), "FACT", "{BLUE}", "DRIVER", "{ORANGE}", "LEVER", "{ORANGE}", "CAUTION", "{AMBER}", "RULE", "{CYAN}", "{GREEN}")', None, F, "Colour of the insight type.")

M("Weather Reading", '''SWITCH(SELECTEDVALUE(Insight[Key]),
"LV1", [Weather Status] & ". " & [Update Times] & ". Source: Open-Meteo.",
"LV2", "Past hours are weather model values, not station readings. The risk level describes weather only, not Instamart delays or orders.")''', None, F, "Readings of the weather pages. Kept apart from Insight Text, so the other pages never wait for the weather database.")
# ---------- 11 3D scenes ----------
F = "11 3D scenes"
def scene(keyexpr, w, h, base):
    # The sharp base picture is part of the page background. This measure returns the layer above it.
    # A visual cannot read a measure longer than about 32,766 characters (28,910 loaded in a test, 45,157 failed), so each layer is an AVIF file under 24 KB in an SVG frame
    return keyexpr + f'''\nVAR pic = CONCATENATEX(FILTER(ALL('Scene Image'), 'Scene Image'[Scene] = k), 'Scene Image'[Chunk], "", 'Scene Image'[Part], ASC)
RETURN "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' font-family='Segoe UI, sans-serif'>" & IF(k = "{base}", "", IF(ISBLANK(pic), "<text x='{w//2}' y='24' text-anchor='middle' font-size='22' fill='#B9C8C1'>Highlight not loaded. Select Refresh.</text>", "<image width='{w}' height='{h}' href='data:image/avif;base64," & pic & "'/>")) & "</svg>"'''
M("Cost In View", "SELECTEDVALUE('Cost Choice'[Cost Key], \"all\")", None, F, "Cost chosen by a tile, or all costs.")
M("Chosen Cost", 'VAR k = [Cost In View]\nRETURN IF(k = "all", CALCULATE([Cost per Order], ALL(CostComponent)), CALCULATE([Cost per Order], ALL(CostComponent), CostComponent[Scene Key] = k))', RS1, F, "Cost per order of the chosen component, or of all components.")
M("Store Scene", scene("VAR k = \"store|\" & SELECTEDVALUE('Store View'[Camera Key], \"iso\") & \"|\" & [Cost In View]", 1000, 665, "store|iso|all"), None, F, "Pre-rendered 3D dark store for the chosen camera and cost.", dataCategory="ImageUrl")
M("Pipeline Scene", scene("VAR k = \"pipe|main|\" & SELECTEDVALUE('Pipeline Stage'[Stage Key], \"all\")", 1600, 345, "pipe|main|all"), None, F, "Pre-rendered 3D pipeline for the chosen stage.", dataCategory="ImageUrl")
M("City Scene", scene("VAR k = \"city|main|\" & SELECTEDVALUE('City Zone'[Part Key], \"all\")", 1240, 792, "city|main|all"), None, F, "Pre-rendered illustrative 3D city for the chosen part.", dataCategory="ImageUrl")
M("Zone Name", '''SWITCH([Cost In View], "delivery", "Delivery and dispatch", "supply", "Inventory and storage", "packaging", "Picking and packing", "staff", "Staffing", "rent", "Rent and infrastructure", "utilities", "Cold storage, lighting", "Complete store")''', None, F, "Name of the highlighted store zone.")
M("Zone Cost", 'FORMAT([Chosen Cost], "₹#,0.0")', None, F, "Cost per order of the chosen component, or of all components.")
M("Zone Share", 'FORMAT(DIVIDE([Chosen Cost], CALCULATE([Cost per Order], ALL(CostComponent))), "0%") & " of cost per order"', None, F, "Share of the total cost per order.")
M("Zone Month", 'FORMAT(30 * [Sim Orders] * [Chosen Cost] / 100000, "₹#,0.00") & " lakh a month"', None, F, "Monthly cost of the chosen component at current volume.")
M("Zone Evidence", 'SWITCH([Cost In View], "delivery", "Blinkit, Oct to Dec 2023", "supply", "Blinkit, Oct to Dec 2023", "packaging", "Includes wastage and fees", "staff", "25 staff, ₹17,500 a month", "rent", "₹95 per sq ft a month", "utilities", "₹40 per sq ft a month", "JM Financial, February 2024")', None, F, "Evidence behind the cost.")
M("Zone Kind", 'VAR k = [Cost In View]\nRETURN IF(k = "all", "Fixed and variable", CALCULATE(SELECTEDVALUE(CostComponent[Behaviour]), ALL(CostComponent), CostComponent[Scene Key] = k) & " cost")', None, F, "Fixed or variable.")

# ---------- 12 Pipeline stages ----------
F = "12 Pipeline stages"
NA = '"Status unavailable"'
def laststep(step, c): return f'VAR r = CALCULATE(MAX(PipelineStep[Run ID]), REMOVEFILTERS(PipelineStep), PipelineStep[Step] = "{step}")\nRETURN CALCULATE(MAX(PipelineStep[{c}]), REMOVEFILTERS(PipelineStep), PipelineStep[Run ID] = r, PipelineStep[Step] = "{step}")'  # an hourly weather run has no file step, so the newest run with this step is used
M("Read Rows", laststep("Read source files", "Rows Written"), N0, F, "Rows read from source files in the newest full run."); M("Weather Step State", laststep("Fetch weather API", "Step Status"), None, F, "State of the weather step in the newest run that has one.")
M("Last Run Start", "VAR r = [Latest Run]\nRETURN CALCULATE(MAX(PipelineRun[Started]), PipelineRun[Run ID] = r)", "dd MMM yyyy, HH:mm", F, "Start of the newest pipeline run.")
M("Refreshed At", "MAX(RefreshInfo[Refreshed At])", "dd MMM yyyy, HH:mm", F, "Written by Power Query during a successful refresh.")
M("Checks Text", 'VAR r = [Latest Run]\nVAR t = CALCULATE(COUNTROWS(DataQuality), DataQuality[Run ID] = r)\nVAR p = CALCULATE(COUNTROWS(DataQuality), DataQuality[Run ID] = r, DataQuality[Check Status] = "PASS") + 0\nVAR w = CALCULATE(COUNTROWS(DataQuality), DataQuality[Run ID] = r, DataQuality[Check Status] = "WARN") + 0\nVAR f = CALCULATE(COUNTROWS(DataQuality), DataQuality[Run ID] = r, DataQuality[Check Status] = "FAIL") + 0\nRETURN IF(NOT ISBLANK(t), p & " passed, " & w & " warnings, " & f & " failed")', None, F, "Results of the data quality checks in the newest run.")
stamp = lambda m: f'IF(NOT ISBLANK({m}), FORMAT({m}, "d MMM yyyy, HH:mm") & " IST")'
num = lambda m: f'IF(NOT ISBLANK({m}), FORMAT({m}, "#,0"))'
M("Stage Detail", f'''VAR s = SELECTEDVALUE('Pipeline Stage'[Stage Order], 0)
VAR k = SELECTEDVALUE('Stage Line'[Line Key])
VAR shown = SELECTEDVALUE('Stage Line'[Line Stage]) = s
VAR apiRows = CALCULATE(COUNTROWS(LiveHourly), REMOVEFILTERS(DimCity))
VAR refreshed = {stamp("[Refreshed At]")}
VAR runTime = {stamp("[Last Run Start]")}
VAR t = SWITCH(k,
    1, [Source Count] & " sources registered",
    2, IF(NOT ISBLANK([Last Run Status]), [Last Run Status] & ", " & runTime),
    3, {num("[Fact Rows]")} & " company facts",
    4, "Loaded " & refreshed,
    5, "Refreshed " & refreshed,
    11, IF(NOT ISBLANK([Read Rows]), {num("[Read Rows]")} & " rows in the newest full run"),
    12, {num("[Source Count]")},
    13, "Open-Meteo, model time " & FORMAT([Model Time], "HH:mm") & " IST",
    14, {stamp("[Weather Fetched]")},
    15, IF(NOT ISBLANK(apiRows), FORMAT(apiRows, "#,0") & " hourly rows"),
    21, runTime,
    22, [Last Run Status],
    23, VAR r = [Latest Run] VAR n = CALCULATE(SUM(PipelineRun[Rows Written]), PipelineRun[Run ID] = r) RETURN {num("n")},
    24, [Checks Text],
    25, [Weather Step State],
    31, VAR r = [Latest Run] VAR d = CALCULATE(MAX(PipelineRun[Database]), PipelineRun[Run ID] = r) RETURN IF(d = "sqlite", "%%SQLITE%%", d),
    32, {num("[Fact Rows]")},
    33, {num("[Audited Values]")},
    34, %%DBTIME%%,
    35, IF([History Hours] = 0, "None collected yet", {num("[History Hours]")}),
    41, refreshed,
    42, {num("[Fact Rows]")},
    43, IF(NOT ISBLANK(apiRows), FORMAT(apiRows, "#,0")),
    44, %%APISTATE%%,
    45, "%%TABLES%%",
    51, refreshed,
    52, [Selected Quarter],
    53, %%REFRESHTYPE%%)
RETURN IF(shown, COALESCE(t, {NA}))''', None, F, "Facts about the chosen pipeline stage, read from logs and loaded rows. Shows Status unavailable when nothing was recorded.")
M("Stage Colour", f'VAR d = [Stage Detail]\nRETURN SWITCH(TRUE(), d = {NA}, "{GREY}", CONTAINSSTRINGEXACT(d, "FAIL") || CONTAINSSTRING(d, "Not connected") || d IN {{"Stale", "No data"}}, "{RED}", CONTAINSSTRING(d, "SUCCESS") || d IN {{"Connected at last refresh", "Fresh"}}, "{GREEN}", d IN {{"SKIPPED", "None collected yet", "Last attempt failed"}}, "{AMBER}", "{WHITE}")', None, F, "Colour of a stage detail.")
M("Stage Title", "SELECTEDVALUE('Pipeline Stage'[Stage], \"All stages\")", None, F, "Chosen pipeline stage.")

# ---------- 13 City matrix ----------
F = "13 City matrix"
PW, PH = 960, 624; X_LO, X_HI, Y_LO, Y_HI = 40000, 560000, 250, 50000; OX, OY = 72, 8
M("City In Scope", "VAR cityLimit = SELECTEDVALUE('City Scope'[Top N], 30)\nRETURN IF(HASONEVALUE(DimCity[City]), IF([Market Rank] <= cityLimit || SELECTEDVALUE(DimCity[City]) = SELECTEDVALUE('City Focus'[Choose a city]), 1))", "0", F, "1 when the city is shown on the matrix.")
M("Matrix Income", "IF([City In Scope] = 1, [City Income])", RS, F, "State income per person of the cities in view."); M("Matrix Density", "IF([City In Scope] = 1, [City Density])", N0, F, "People per sq km of the cities in view.")
M("Median Income", "MEDIANX(ALL(DimCity), DimCity[State Income per Person])", RS, F, "Median of the 30 cities."); M("Median Density", "MEDIANX(ALL(DimCity), DimCity[Density per sq km])", N0, F, "Median of the 30 cities.")
M("Matrix Colour", f'VAR f = SELECTEDVALUE(\'City Focus\'[Choose a city])\nRETURN IF(NOT ISBLANK(f) && SELECTEDVALUE(DimCity[City]) <> f, SWITCH([Market Tier], "Test first", "#6B4530", "Study", "#5E553F", "#3F4E47"), [Tier Colour])', None, F, "Class colour. Other cities fade when one city is in focus.")
def lakh(v): return f'"₹" & FORMAT({v} / 100000, "0.0#") & " lakh"'
def matrix_svg():
    px = lambda e: f"({OX} + ({e} - {X_LO}) / {X_HI - X_LO} * {PW})"
    py = lambda e: f"({OY} + (LN({Y_HI}) - LN({e})) / (LN({Y_HI}) - LN({Y_LO})) * {PH})"
    import math
    X = lambda v: OX + (v - X_LO) / (X_HI - X_LO) * PW; Y = lambda v: OY + (math.log(Y_HI) - math.log(v)) / (math.log(Y_HI) - math.log(Y_LO)) * PH
    g = "".join(f"<line x1='{X(v):.1f}' x2='{X(v):.1f}' y1='{OY}' y2='{OY+PH}' stroke='#33433D' stroke-opacity='.75'/><text x='{X(v):.1f}' y='{OY+PH+20}' text-anchor='middle'>₹{v//100000} lakh</text>" for v in range(100000, 600000, 100000))
    g += "".join(f"<line x1='{OX}' x2='{OX+PW}' y1='{Y(v):.1f}' y2='{Y(v):.1f}' stroke='#33433D' stroke-opacity='.75'/><text x='{OX-8}' y='{Y(v)+4:.1f}' text-anchor='end'>{v:,}</text>" for v in (300, 1000, 3000, 10000, 30000))
    g += f"<rect x='{OX}' y='{OY}' width='{PW}' height='{PH}' fill='none' stroke='#4A5C54'/><text x='{OX+PW/2}' y='{OY+PH+43}' text-anchor='middle' font-size='14' font-weight='600' fill='#E9EDE7'>State income per person, 2024-25 (₹ lakh a year). A state average, not a city figure</text><text transform='translate(13 {OY+PH/2}) rotate(-90)' text-anchor='middle' font-size='14' font-weight='600' fill='#E9EDE7'>People per sq km, Census 2011 (log scale)</text>"
    qs = ((f"mx", f"{OY}", f"({OX+PW} - mx)", f"(my - {OY})", "#38D996", ".085"), (f"{OX}", f"{OY}", f"(mx - {OX})", f"(my - {OY})", "#E9C88B", ".045"), ("mx", "my", f"({OX+PW} - mx)", f"({OY+PH} - my)", "#5FB4D8", ".05"), (f"{OX}", "my", f"(mx - {OX})", f"({OY+PH} - my)", "#93A69B", ".04"))
    rect = " & ".join(f"\"<rect x='\" & FORMAT({a}, \"0.0\") & \"' y='\" & FORMAT({b}, \"0.0\") & \"' width='\" & FORMAT({c}, \"0.0\") & \"' height='\" & FORMAT({d}, \"0.0\") & \"' fill='{col_}' fill-opacity='{o}'/>\"" for a, b, c, d, col_, o in qs)
    cap = f"<g font-size='13.5' font-weight='600'><text x='{OX+PW-12}' y='{OY+20}' text-anchor='end' fill='#8BE8C0'>Higher density, higher income</text><text x='{OX+12}' y='{OY+20}' fill='#EBD3A3'>Higher density, lower income</text><text x='{OX+PW-12}' y='{OY+PH-12}' text-anchor='end' fill='#9AD0E8'>Lower density, higher income</text><text x='{OX+12}' y='{OY+PH-12}' fill='#B9C8C1'>Lower density, lower income</text></g>"
    return f'''VAR focus = SELECTEDVALUE('City Focus'[Choose a city])
VAR medX = [Median Income]
VAR medY = [Median Density]
VAR mx = {px("medX")}
VAR my = {py("medY")}
VAR cityLimit = SELECTEDVALUE('City Scope'[Top N], 30)
VAR big = MAXX(ALL(DimCity), DimCity[Urban Population 2011])
VAR pts = FILTER(ADDCOLUMNS(ALL(DimCity[City], DimCity[Urban Population 2011]), "@i", CALCULATE([Matrix Income]), "@d", CALCULATE([Matrix Density]), "@r", CALCULATE([Market Rank]), "@dx", LOOKUPVALUE('City Label'[Dx], 'City Label'[City Name], DimCity[City]), "@dy", LOOKUPVALUE('City Label'[Dy], 'City Label'[City Name], DimCity[City]), "@a", LOOKUPVALUE('City Label'[Anchor], 'City Label'[City Name], DimCity[City])), NOT ISBLANK([@i]))
VAR i0 = MINX(pts, [@i]) VAR i1 = MAXX(pts, [@i]) VAR d0 = MINX(pts, [@d]) VAR d1 = MAXX(pts, [@d])
VAR names = CONCATENATEX(FILTER(pts, cityLimit < 30 || [@r] <= 10 || DimCity[City] = focus || [@i] = i0 || [@i] = i1 || [@d] = d0 || [@d] = d1),
    VAR x = {px("[@i]")}
    VAR y = {py("[@d]")}
    VAR isOn = DimCity[City] = focus
    VAR ring = 6.5 + 21 * SQRT(DIVIDE(DimCity[Urban Population 2011], big))
    VAR dx = IF(isOn, SWITCH([@a], "start", MAX([@dx], ring + 6), "end", MIN([@dx], -ring - 6), [@dx]), [@dx])
    VAR dy = IF(isOn && [@a] = "middle", IF([@dy] < 0, MIN([@dy], -ring - 9), MAX([@dy], ring + 11)), [@dy])
    VAR far = SQRT([@dx] * [@dx] + [@dy] * [@dy]) > ring + 15
    VAR c = IF(isOn, "#FFA45E", IF(NOT ISBLANK(focus), "{MUTE}", IF([@r] <= 8, "{WHITE}", "{GREY}")))
    RETURN IF(isOn, "<circle cx='" & FORMAT(x, "0.0") & "' cy='" & FORMAT(y, "0.0") & "' r='" & FORMAT(ring, "0.0") & "' fill='{ORANGE}' fill-opacity='.16' stroke='{ORANGE}' stroke-width='2.2'/>", "")
        & IF(far, "<line x1='" & FORMAT(x, "0.0") & "' y1='" & FORMAT(y, "0.0") & "' x2='" & FORMAT(x + dx, "0.0") & "' y2='" & FORMAT(y + dy, "0.0") & "' stroke='{MUTE}'/>", "")
        & "<text x='" & FORMAT(x + dx, "0.0") & "' y='" & FORMAT(y + dy + 4.5, "0.0") & "' text-anchor='" & [@a] & "' fill='" & c & "' font-weight='" & IF(isOn, "700", IF([@r] <= 8, "600", "500")) & "'" & IF(isOn, " font-size='15'", "") & ">" & DimCity[City] & "</text>", "")
RETURN "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {OX+PW+14} {OY+PH+50}' font-family='Segoe UI, sans-serif' font-size='12.5' fill='#B9C8C1'>" & {rect} & "{g}{cap}"
    & "<g stroke='#E9C88B' stroke-opacity='.8' stroke-width='1.4' stroke-dasharray='7 5'><line x1='" & FORMAT(mx, "0.0") & "' x2='" & FORMAT(mx, "0.0") & "' y1='{OY}' y2='{OY+PH}'/><line x1='{OX}' x2='{OX+PW}' y1='" & FORMAT(my, "0.0") & "' y2='" & FORMAT(my, "0.0") & "'/></g><text x='" & FORMAT(mx - 7, "0.0") & "' y='{OY+18}' text-anchor='end' font-weight='600' fill='#E9C88B'>Median " & {lakh("medX")} & "</text><text x='{OX+PW-10}' y='" & FORMAT(my - 7, "0.0") & "' text-anchor='end' font-weight='600' fill='#E9C88B'>Median " & FORMAT(medY, "#,0") & "</text><g font-size='13'>" & names & "</g></svg>"'''
M("Matrix Overlay", matrix_svg(), None, F, "Quadrants, medians, axes and city names drawn behind the matrix dots.", dataCategory="ImageUrl")
def city_card(cityexpr, empty, w=300, tip=False, over='"CITY PROFILE"'):
    rows = [("State", "st"), ("Population, 2011", 'FORMAT(po / 100000, "#,0.0") & " lakh"'), ("Density, 2011", 'FORMAT(de, "#,0") & " per sq km"'), ("State income a person, 2024-25", '"₹" & FORMAT(inc / 100000, "0.00") & " lakh"'), ("Market score", 'FORMAT(sc, "0.0") & " of 100"'), ("Rank", 'FORMAT(rk, "0") & " of 30"')]
    body = " & ".join(f"\"<text x='16' y='{80+i*26}' fill='#B9C8C1'>{l}</text><text x='{w-16}' y='{80+i*26}' text-anchor='end' font-weight='600' fill='#F7F8F5'>\" & {v} & \"</text><line x1='16' x2='{w-16}' y1='{88+i*26}' y2='{88+i*26}' stroke='#33433D'/>\"" for i, (l, v) in enumerate(rows)); y = 78 + len(rows) * 26
    return f'''VAR c = {cityexpr}
VAR st = LOOKUPVALUE(DimCity[State], DimCity[City], c)
VAR po = CALCULATE([Urban Population], ALL(DimCity), DimCity[City] = c)
VAR de = CALCULATE([City Density], ALL(DimCity), DimCity[City] = c)
VAR inc = CALCULATE([City Income], ALL(DimCity), DimCity[City] = c)
VAR sc = CALCULATE([Market Score], ALL(DimCity), DimCity[City] = c)
VAR rk = CALCULATE([Market Rank], ALL(DimCity), DimCity[City] = c)
VAR tr = CALCULATE([Market Tier], ALL(DimCity), DimCity[City] = c)
VAR tc = CALCULATE([Tier Colour], ALL(DimCity), DimCity[City] = c)
VAR ov = {over}
RETURN "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {y+44}' font-family='Segoe UI, sans-serif' font-size='13'>" & {"\"<rect x='1' y='1' width='"+str(w-2)+"' height='"+str(y+42)+"' rx='12' fill='#121614' stroke='#FF7816'/>\" & " if tip else ""}IF(ISBLANK(c), "<text x='{w/2}' y='{(y+44)/2}' text-anchor='middle' fill='#B9C8C1'>{empty}</text>",
    "<text x='16' y='20' font-size='11' font-weight='600' fill='#9BAC9F'>" & ov & "</text><text x='16' y='43' font-size='19' font-weight='700' fill='#F7F8F5'>" & c & "</text><rect x='{w-106}' y='17' width='90' height='23' rx='11.5' fill='" & tc & "' fill-opacity='.2'/><text x='{w-61}' y='33' text-anchor='middle' font-size='12' font-weight='600' fill='" & tc & "'>" & tr & "</text>" & {body} & "<text x='16' y='{y+4}' font-size='11' fill='#9BAC9F'>Sources: Census 2011 (population, density)</text><text x='16' y='{y+20}' font-size='11' fill='#9BAC9F'>and state NSDP 2024-25 (income)</text>") & "</svg>"'''
M("Focus City Card", city_card("COALESCE(SELECTEDVALUE('City Focus'[Choose a city]), MAXX(TOPN(1, ALL(DimCity[City]), CALCULATE([Market Score]), DESC), DimCity[City]))", "Choose a city to see its details", over="IF(ISBLANK(SELECTEDVALUE('City Focus'[Choose a city])), \"HIGHEST MARKET SCORE\", \"CITY IN FOCUS\")"), None, F, "Details of the city in focus, or of the city with the highest score.", dataCategory="ImageUrl")
def city_tip():
    w = f'"{WHITE}"'
    rows = [('"Market score"', 'FORMAT(sc, "0.0") & " of 100"', w), ('"Rank"', 'FORMAT(rk, "0") & " of 30"', w), ('"Urban population"', 'FORMAT(po / 100000, "#,0.0") & " lakh"', w), ('"People per sq km"', 'FORMAT(de, "#,0")', w), ('"State income per person"', '"₹" & FORMAT(inc / 100000, "0.00") & " lakh"', w)]
    return f'''VAR picked = SELECTEDVALUE(DimCity[City])
VAR c = COALESCE(picked, MAXX(TOPN(1, ALL(DimCity[City]), CALCULATE([Market Score], ALLEXCEPT(DimCity, DimCity[City])), DESC), DimCity[City]))
VAR st = LOOKUPVALUE(DimCity[State], DimCity[City], c)
VAR po = CALCULATE([Urban Population], ALL(DimCity), DimCity[City] = c)
VAR de = CALCULATE([City Density], ALL(DimCity), DimCity[City] = c)
VAR inc = CALCULATE([City Income], ALL(DimCity), DimCity[City] = c)
VAR sc = CALCULATE([Market Score], ALL(DimCity), DimCity[City] = c)
VAR rk = CALCULATE([Market Rank], ALL(DimCity), DimCity[City] = c)
VAR tr = CALCULATE([Market Tier], ALL(DimCity), DimCity[City] = c)
VAR tc = CALCULATE([Tier Colour], ALL(DimCity), DimCity[City] = c)
RETURN {tip_svg(tip_head("c", 'st & IF(ISBLANK(picked), ". Preview: point at a city", "")', tip_pill("tr", "tc")) + " & " + tip_rows(rows, 76, 25) + f""" & "<g font-size='11' fill='{MUTE}'><line x1='16' x2='344' y1='185' y2='185' stroke='#33433D'/><text x='16' y='201'>Population and density: Census of India 2011</text><text x='16' y='215'>Income: state NSDP per person, 2024-25</text><text x='16' y='229'>Score: public indicators with the current weights</text></g>" """)}'''
M("Tooltip City Card", city_tip(), None, F, "Tooltip with the details of one city. Without a city it shows a labelled preview of the city with the highest score.", dataCategory="ImageUrl")

# ---------- 14 City explorer ----------
F = "14 City explorer"
M("City In View", "COALESCE(SELECTEDVALUE('City Focus'[Choose a city]), SELECTEDVALUE(DimCity[City]), \"Chennai\")", None, F, "City from the list, else from the drill-through, else Chennai.")
for n, m, f, d in [("Score", "Market Score", "0.0", "Market score"), ("Rank", "Market Rank", "0", "Rank among 30 cities"), ("Population", "Urban Population", N0, "Urban population, Census 2011"), ("Density", "City Density", N0, "People per sq km, Census 2011"), ("Income", "City Income", RS, "State income per person, 2024-25"), ("Internet", "City Internet", PCT1, "Households with internet, Census 2011")]:
    M("View " + n, f"VAR c = [City In View]\nRETURN CALCULATE([{m}], ALL(DimCity), DimCity[City] = c)", f, F, d + " of the city in view.")
M("View Tier", "VAR c = [City In View]\nRETURN CALCULATE([Market Tier], ALL(DimCity), DimCity[City] = c)", None, F, "Class of the city in view."); M("View Tier Colour", "VAR c = [City In View]\nRETURN CALCULATE([Tier Colour], ALL(DimCity), DimCity[City] = c)", None, F, "Colour of the class.")
M("View State", "LOOKUPVALUE(DimCity[State], DimCity[City], [City In View])", None, F, "State of the city in view.")
M("City Source Note", '''VAR a = SELECTEDVALUE('City Focus'[Choose a city])
VAR b = SELECTEDVALUE(DimCity[City])
RETURN SWITCH(TRUE(), NOT ISBLANK(a) && NOT ISBLANK(b) && a <> b, "Chosen in the list. Press Reset to see " & b & " from the drill-through.", NOT ISBLANK(a), "Chosen in the list.", NOT ISBLANK(b), "Opened from another page.", "Default city. Choose another in the list.")''', None, F, "Says where the city in view comes from.")
ind = 'SWITCH(SELECTEDVALUE(Indicator[Indicator Order]), 1, [Index Size], 2, [Index Density], 3, [Index Digital], 4, [Index Growth], 5, [Index Income])'
M("View Indicator", f"VAR c = [City In View]\nRETURN CALCULATE({ind}, ALL(DimCity), DimCity[City] = c)", "0", F, "Indicator of the city in view, scaled from 0 to 100 across the 30 cities.")
M("Average Indicator", f"AVERAGEX(ALL(DimCity[City]), CALCULATE({ind}))", "0", F, "Average of the 30 cities on the same scale.")
M("City Heading", '[City In View] & ", " & [View State]', None, F, "City and state in view.")
M("City Bars Title", '"Strengths and gaps: " & [City In View]', None, F, "Title of the indicator chart.")
M("City Part Text", '''VAR c = [City In View]
RETURN SWITCH(SELECTEDVALUE('City Zone'[Part Key], "all"),
"warehouse", "A model store needs " & FORMAT([Break-even Orders], "#,0") & " orders a day to cover its own costs. This is an estimate from 2024 broker costs, not a figure for " & c & ".",
"residential", c & " had " & FORMAT([View Population] / 100000, "#,0.0") & " lakh urban residents and " & FORMAT([View Density], "#,0") & " people per sq km in Census 2011.",
"commercial", "Income per person in " & [View State] & " was ₹" & FORMAT([View Income], "#,0") & " in 2024-25. This is the state average. No city figure is published.",
"routes", "Last-mile delivery is about ₹" & FORMAT([Sim Delivery], "0.0") & " per order in the store model. Dense cities allow shorter routes, but no route data is public.",
"expansion", c & " scores " & FORMAT([View Score], "0.0") & " of 100 and ranks " & FORMAT([View Rank], "0") & " of 30. Class: " & [View Tier] & ". The score picks where to test, not where to sign.",
"Choose a part of the model to see the public indicator behind it.")''', None, F, "Public fact linked to the chosen part of the illustrative city.")

# ---------- 15 Weather intelligence ----------
F = "15 Weather intelligence"
M("WX City", "SELECTEDVALUE('Weather Pick'[Weather city], \"Chennai\")", None, F, "Main city of the weather page.")
M("WX City B", "VAR b = SELECTEDVALUE('Compare 1'[First comparison])\nRETURN IF(b <> [WX City], b)", None, F, "First comparison city."); M("WX City C", "VAR c = SELECTEDVALUE('Compare 2'[Second comparison])\nRETURN IF(c <> [WX City] && c <> COALESCE([WX City B], \"\"), c)", None, F, "Second comparison city.")
M("WX Now", "MAXX(ALL(LiveCurrent), LiveCurrent[Fetched At])", "dd MMM yyyy, HH:mm", F, "Time of the last API reply, IST.")
M("WX From", "[WX Now] + SELECTEDVALUE('Time Range'[From Day], -2)", "dd MMM yyyy, HH:mm", F, "Start of the time range."); M("WX To", "[WX Now] + SELECTEDVALUE('Time Range'[To Day], 2)", "dd MMM yyyy, HH:mm", F, "End of the time range.")
M("WX Last Hour", 'CALCULATE(MAX(LiveHourly[Hour]), REMOVEFILTERS(LiveHourly), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimDate), LiveHourly[Period] = "Past")', "dd MMM yyyy, HH:mm", F, "Newest hour that has already passed.")
M("WX In Range", "VAR h = MAX(LiveHourly[Hour])\nRETURN IF(h >= [WX From] - 1 / 24 && h <= [WX To], 1)", "0", F, "1 when the hour is inside the time range.")
def hist(c): return f'VAR c = {c}\nRETURN IF([WX In Range] = 1 && NOT ISBLANK(c), CALCULATE(AVERAGE(LiveHourly[Temperature C]), REMOVEFILTERS(DimCity), LiveHourly[City] = c, KEEPFILTERS(LiveHourly[Period] = "Past")))'
def fore(c): return f"VAR c = {c}\nVAR h = MAX(LiveHourly[Hour])\nRETURN IF([WX In Range] = 1 && NOT ISBLANK(c) && [WX To] > [WX Now] && h >= [WX Last Hour], CALCULATE(AVERAGE(LiveHourly[Temperature C]), REMOVEFILTERS(DimCity), LiveHourly[City] = c))"
for n, c in (("City", "[WX City]"), ("B", "[WX City B]"), ("C", "[WX City C]")):
    M(f"WX {n} Past", hist(c), '0.0"°C"', F, "Past hours of the weather model."); M(f"WX {n} Forecast", fore(c), '0.0"°C"', F, "Forecast hours. Starts at the newest past hour so that the lines join.")
rng = 'FILTER(CALCULATETABLE(SUMMARIZE(LiveHourly, LiveHourly[Hour], LiveHourly[Temperature C], LiveHourly[Period]), REMOVEFILTERS(LiveHourly), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimDate), LiveHourly[City] = c), LiveHourly[Hour] >= lo && LiveHourly[Hour] <= hi)'
head = "VAR c = [WX City]\nVAR lo = [WX From] - 1 / 24\nVAR hi = [WX To]\nVAR t = " + rng + "\n"
M("WX High", head + "RETURN MAXX(t, LiveHourly[Temperature C])", '0.0"°C"', F, "Highest hourly temperature in the time range."); M("WX Low", head + "RETURN MINX(t, LiveHourly[Temperature C])", '0.0"°C"', F, "Lowest hourly temperature in the time range.")
for n, w in (("High", "MAXX"), ("Low", "MINX")):
    M(f"WX {n} Hour", head + f"VAR v = {w}(t, LiveHourly[Temperature C])\nRETURN MINX(FILTER(t, LiveHourly[Temperature C] = v), LiveHourly[Hour])", "dd MMM yyyy, HH:mm", F, f"Hour of the {n.lower()}est temperature.")
    M(f"WX {n} Point", f"IF(MAX(LiveHourly[Hour]) = [WX {n} Hour], [WX {n}])", '0.0"°C"', F, "Marker on the chart.")
    M(f"WX {n} Note", f'VAR h = [WX {n} Hour]\nRETURN IF(ISBLANK(h), "No data", FORMAT(h, "d MMM, h AM/PM") & IF(h > [WX Now], ", forecast", ""))', None, F, "When it happens.")
def axis(fn, pad, rnd): return f"VAR a = [WX City]\nVAR b = COALESCE([WX City B], a)\nVAR c = COALESCE([WX City C], a)\nVAR lo = [WX From] - 1 / 24\nVAR hi = [WX To]\nVAR v = CALCULATE({fn}(LiveHourly[Temperature C]), REMOVEFILTERS(LiveHourly), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimDate), LiveHourly[City] IN {{a, b, c}}, LiveHourly[Hour] >= lo && LiveHourly[Hour] <= hi)\nRETURN {rnd}(v {pad}, 1)"
M("WX Axis Low", axis("MIN", "- 1.5", "FLOOR"), "0", F, "Lower end of the temperature axis. Leaves room for the label of the lowest point."); M("WX Axis High", axis("MAX", "+ 1.5", "CEILING"), "0", F, "Upper end of the temperature axis.")
M("WX Now Point", "IF(MAX(LiveHourly[Hour]) = [WX Last Hour], COALESCE([WX City Past], [WX City Forecast]))", '0.0"°C"', F, "Marker at the newest past hour.")
for n, m, f in (("Temperature", "Temperature", '0.0"°C"'), ("Humidity", "Humidity", '0"%"'), ("Rain", "Rain Last 24h", '0.0" mm"'), ("Wind", "Wind", '0" km/h"'), ("Feels", "Feels Like", '0.0"°C"')):
    M("WX " + n, f"VAR c = [WX City]\nRETURN CALCULATE([{m}], ALL(DimCity), DimCity[City] = c)", f, F, f"{m} of the main city at the last API reply.")
M("WX Feels Note", 'IF(ISBLANK([WX Feels]), "No reading", "Feels like " & FORMAT([WX Feels], "0.0") & "°C")', None, F, "Apparent temperature."); M("WX Read Note", 'VAR c = [WX City]\nVAR o = CALCULATE(MAX(LiveCurrent[Observed At]), ALL(DimCity), DimCity[City] = c)\nRETURN IF(ISBLANK(o), "No reading", "Reading at " & FORMAT(o, "h:mm AM/PM") & " IST")', None, F, "Time of the current reading.")
M("WX Title", 'IF(COUNTROWS(ALLSELECTED(\'Weather Pick\')) > 1 && ISFILTERED(\'Weather Pick\'[Weather city]), "Choose one city. Showing ", "Hourly temperature trends: ") & [WX City] & IF(NOT ISBLANK([WX City B]), " against " & [WX City B]) & IF(NOT ISBLANK([WX City C]), IF(ISBLANK([WX City B]), " against ", " and ") & [WX City C])', None, F, "Title of the temperature chart.")
M("WX Legend", f'''VAR a = [WX City] VAR b = [WX City B] VAR c = [WX City C]
VAR w = 34 + 7.4 * LEN(a)
VAR wb = IF(ISBLANK(b), 0, 34 + 7.4 * LEN(b))
VAR wc = IF(ISBLANK(c), 0, 34 + 7.4 * LEN(c))
RETURN "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 820 22' font-family='Segoe UI, sans-serif' font-size='13' fill='#D9E0DA'><line x1='2' x2='22' y1='11' y2='11' stroke='{ORANGE}' stroke-width='4' stroke-linecap='round'/><text x='28' y='15.5'>" & a & "</text>"
    & IF(wb > 0, "<line x1='" & w + 2 & "' x2='" & w + 22 & "' y1='11' y2='11' stroke='{CYAN}' stroke-width='4' stroke-linecap='round'/><text x='" & w + 28 & "' y='15.5'>" & b & "</text>", "")
    & IF(wc > 0, "<line x1='" & w + wb + 2 & "' x2='" & w + wb + 22 & "' y1='11' y2='11' stroke='{PURPLE}' stroke-width='4' stroke-linecap='round'/><text x='" & w + wb + 28 & "' y='15.5'>" & c & "</text>", "")
    & "<g transform='translate(" & w + wb + wc + 14 & " 0)' fill='#B9C8C1'><line x1='0' x2='22' y1='11' y2='11' stroke='#B9C8C1' stroke-width='3'/><text x='28' y='15.5'>Past hours</text><line x1='112' x2='134' y1='11' y2='11' stroke='#B9C8C1' stroke-width='3' stroke-dasharray='5 4'/><text x='140' y='15.5'>Forecast</text><circle cx='216' cy='11' r='5' fill='{RED}'/><text x='226' y='15.5'>High</text><circle cx='272' cy='11' r='5' fill='{BLUE}'/><text x='282' y='15.5'>Low</text><circle cx='324' cy='11' r='5' fill='#F7F8F5'/><text x='334' y='15.5'>Latest hour</text></g></svg>"''', None, F, "Legend of the temperature chart.", dataCategory="ImageUrl")
M("WX Rain Past", 'VAR c = [WX City]\nRETURN CALCULATE(SUM(LiveHourly[Rain mm]), REMOVEFILTERS(DimCity), LiveHourly[City] = c, LiveHourly[Period] = "Past")', '0.0', F, "Model rain in past hours."); M("WX Rain Forecast", 'VAR c = [WX City]\nRETURN CALCULATE(SUM(LiveHourly[Rain mm]), REMOVEFILTERS(DimCity), LiveHourly[City] = c, LiveHourly[Period] = "Forecast")', '0.0', F, "Forecast rain.")
M("WX Rain Title", '"Daily rain in " & [WX City] & " (mm)"', None, F, "Title of the rain chart.")
M("All Past", 'IF([WX In Range] = 1, CALCULATE([Hourly Temperature], KEEPFILTERS(LiveHourly[Period] = "Past")))', '0.0"°C"', F, "Past hours, for the seven city panels."); M("All Forecast", "IF([WX In Range] = 1 && [WX To] > [WX Now] && MAX(LiveHourly[Hour]) >= [WX Last Hour], [Hourly Temperature])", '0.0"°C"', F, "Forecast hours, for the seven city panels.")
M("All High", f"VAR lo = [WX From] - 1 / 24\nVAR hi = [WX To]\nRETURN CALCULATE(MAX(LiveHourly[Temperature C]), KEEPFILTERS(LiveHourly[Hour] >= lo && LiveHourly[Hour] <= hi))", '0.0"°C"', F, "Highest hourly temperature of each city in the time range."); M("All Low", f"VAR lo = [WX From] - 1 / 24\nVAR hi = [WX To]\nRETURN CALCULATE(MIN(LiveHourly[Temperature C]), KEEPFILTERS(LiveHourly[Hour] >= lo && LiveHourly[Hour] <= hi))", '0.0"°C"', F, "Lowest hourly temperature of each city in the time range.")
def wx_tip():
    w = f'"{WHITE}"'
    rows = [('"Humidity"', 'IF(ISBLANK(hu), "No value", FORMAT(hu, "0") & "%")', w), ('"Rain in the hour"', 'IF(ISBLANK(ra), "No value", FORMAT(ra, "0.0") & " mm")', w), ('"Wind at 10 m"', 'IF(ISBLANK(wi), "No value", FORMAT(wi, "0.0") & " km/h")', w)]
    at = lambda agg, column, city: f"CALCULATE({agg}(LiveHourly[{column}]), REMOVEFILTERS(LiveHourly), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimDate), LiveHourly[City] = {city}, LiveHourly[Hour] = h)"
    return f'''VAR hovered = HASONEVALUE(LiveHourly[Hour])
VAR h = IF(hovered, MAX(LiveHourly[Hour]), [WX Last Hour])
VAR c = COALESCE(SELECTEDVALUE(DimCity[City]), [WX City])
VAR te = {at("AVERAGE", "Temperature C", "c")}
VAR hu = {at("AVERAGE", "Humidity Pct", "c")}
VAR ra = {at("SUM", "Rain mm", "c")}
VAR wi = {at("AVERAGE", "Wind kmh", "c")}
VAR fc = {at("MAX", "Period", "c")} = "Forecast"
VAR b = IF(ISFILTERED(DimCity[City]), BLANK(), [WX City B]) VAR d = IF(ISFILTERED(DimCity[City]), BLANK(), [WX City C])
VAR tb = {at("AVERAGE", "Temperature C", "b")}
VAR td = {at("AVERAGE", "Temperature C", "d")}
VAR others = IF(NOT ISBLANK(b), b & " " & FORMAT(tb, "0.0") & "°C", "") & IF(NOT ISBLANK(b) && NOT ISBLANK(d), "   |   ", "") & IF(NOT ISBLANK(d), d & " " & FORMAT(td, "0.0") & "°C", "")
RETURN {tip_svg("IF(ISBLANK(te), " + '"<text x=\'180\' y=\'124\' text-anchor=\'middle\'>No weather value for this hour</text>"' + ", " + tip_head("c", 'FORMAT(h, "ddd, d MMM yyyy, h:mm AM/PM") & " IST" & IF(hovered, "", ". Preview")', tip_pill('IF(fc, "Forecast", "Past, modelled")', f'IF(fc, "{PURPLE}", "{CYAN}")')) + f""" & "<text x='16' y='85' font-size='31' font-weight='700' fill='{ORANGE}'>" & FORMAT(te, "0.0") & "°C</text><text x='344' y='82' text-anchor='end' font-size='12' font-weight='600' fill='{GOLD}'>" & others & "</text>" & """ + tip_rows(rows, 118, 26) + f""" & "<g font-size='11' fill='{MUTE}'><line x1='16' x2='344' y1='186' y2='186' stroke='#33433D'/><text x='16' y='204'>Source: Open-Meteo weather models, not station readings</text><text x='16' y='220'>Latest API update: " & FORMAT([Weather Fetched], "d MMM yyyy, HH:mm") & " IST</text></g>")""")}'''
M("WX Tooltip", wx_tip(), None, F, "Tooltip for one hour of the weather model. Without an hour it shows a labelled preview of the newest past hour.", dataCategory="ImageUrl")

TEXTS = {"%%SQLITE%%": "SQLite and PostgreSQL" if LIVE else "SQLite file", "%%IMPORTED%%": "Imported data refreshed" if LIVE else "Refreshed",
 "%%NOWEATHER%%": "The database holds no weather yet. Start the ingestion task once." if LIVE else "Weather API did not answer at the last refresh. Select Refresh to try again.",
 "%%DBTIME%%": 'IF(NOT ISBLANK([Database Updated]), FORMAT([Database Updated], "d MMM yyyy, HH:mm:ss") & " IST")' if LIVE else "runTime",
 "%%APISTATE%%": "[Freshness]" if LIVE else 'IF(ISBLANK(apiRows), "Not connected at last refresh", "Connected at last refresh")',
 "%%REFRESHTYPE%%": '"Weather 15 min, rest manual",\n    54, IF(NOT ISBLANK([Queried At]), FORMAT([Queried At], "d MMM yyyy, HH:mm:ss") & " IST"),\n    55, FORMAT(CALCULATE(MAX(DimQuarter[Quarter End]), ALL(DimQuarter)), "d MMM yyyy")' if LIVE else '"Manual, in Power BI Desktop"'}
def fill(x):
    for k, v in TEXTS.items(): x = x.replace(k, v)
    return x
MEASURES[:] = [(n, fill(e), *rest) for n, e, *rest in MEASURES]
