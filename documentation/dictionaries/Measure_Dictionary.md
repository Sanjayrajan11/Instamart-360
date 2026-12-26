# DAX measure dictionary

306 measures, grouped by display folder. Generated from the semantic model.


## 1 Selection

**Metric Value**: One fact, or a sum when the metric is a flow. Blank for store counts, averages, rates and ratios over several quarters or companies, because adding them has no meaning.

```dax
IF(COUNTROWS(FactCompanyQuarterly) = 1 || SELECTEDVALUE(DimMetric[Aggregation]) = "Sum", SUM(FactCompanyQuarterly[Value]))
```

**Latest Index**: Index of the newest quarter in the data.

```dax
MAXX(ALL(DimQuarter), DimQuarter[Quarter Index])
```

**Selected Index**: Quarter chosen in the header. 'Latest' follows new data automatically.

```dax
VAR Pick = SELECTEDVALUE(QuarterPick[Pick Index], 9999)
RETURN IF(Pick = 9999, [Latest Index], Pick)
```

**Selected Quarter**: Label of the selected quarter.

```dax
VAR i = [Selected Index]
RETURN CALCULATE(SELECTEDVALUE(DimQuarter[Quarter]), ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**Previous Quarter**: Label of the quarter before the selected one.

```dax
VAR i = [Selected Index] - 1
RETURN CALCULATE(SELECTEDVALUE(DimQuarter[Quarter]), ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**Header Status**: Header line. The timestamp is taken by Power Query during the refresh.

```dax
VAR r = MAX(RefreshInfo[Refreshed At])
VAR e = CALCULATE(MAX(DimQuarter[Quarter End]), ALL(DimQuarter))
RETURN IF(COUNTROWS(ALLSELECTED(QuarterPick)) > 1 && ISFILTERED(QuarterPick[Reporting quarter]), "Choose one quarter. ", "") & "Showing " & [Selected Quarter] & "  |  Newest filing period ends " & FORMAT(e, "d MMM yyyy") & "  |  Refreshed " & FORMAT(r, "d MMM yyyy, HH:mm") & " IST"
```


## 2 Instamart KPIs

**GOV**: Gross order value of Instamart in the selected quarter.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "order_value_gov", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```


## 2 Instamart KPIs / Trends

**GOV Trend**: Gross order value of Instamart, for charts by quarter up to the selected quarter.

```dax
VAR i = [Selected Index]
VAR q = FILTER(VALUES(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i)
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "order_value_gov", DimCompany[Company Key] = 1, q)
```


## 2 Instamart KPIs

**NOV**: Net order value after all discounts in the selected quarter.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "order_value_nov", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```


## 2 Instamart KPIs / Trends

**NOV Trend**: Net order value after all discounts, for charts by quarter up to the selected quarter.

```dax
VAR i = [Selected Index]
VAR q = FILTER(VALUES(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i)
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "order_value_nov", DimCompany[Company Key] = 1, q)
```


## 2 Instamart KPIs

**Revenue**: Segment revenue from operations in the selected quarter.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "revenue", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```


## 2 Instamart KPIs / Trends

**Revenue Trend**: Segment revenue from operations, for charts by quarter up to the selected quarter.

```dax
VAR i = [Selected Index]
VAR q = FILTER(VALUES(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i)
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "revenue", DimCompany[Company Key] = 1, q)
```


## 2 Instamart KPIs

**Orders**: Orders in millions in the selected quarter.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "orders", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```


## 2 Instamart KPIs / Trends

**Orders Trend**: Orders in millions, for charts by quarter up to the selected quarter.

```dax
VAR i = [Selected Index]
VAR q = FILTER(VALUES(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i)
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "orders", DimCompany[Company Key] = 1, q)
```


## 2 Instamart KPIs

**AOV**: Average order value on GOV in the selected quarter.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "aov_gross", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```


## 2 Instamart KPIs / Trends

**AOV Trend**: Average order value on GOV, for charts by quarter up to the selected quarter. Over several quarters it is weighted, never added.

```dax
VAR i = [Selected Index]
VAR q = FILTER(VALUES(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i)
VAR t = ADDCOLUMNS(q, "@v", CALCULATE([Metric Value], DimMetric[Metric] = "aov_gross", DimCompany[Company Key] = 1), "@n", CALCULATE([Metric Value], DimMetric[Metric] = "order_value_gov", DimCompany[Company Key] = 1), "@d", CALCULATE([Metric Value], DimMetric[Metric] = "orders", DimCompany[Company Key] = 1))
VAR both = FILTER(t, NOT ISBLANK([@n]) && NOT ISBLANK([@d]))
RETURN IF(COUNTROWS(q) = 1, MAXX(t, [@v]), 10 * DIVIDE(SUMX(both, [@n]), SUMX(both, [@d])))
```


## 2 Instamart KPIs

**Stores**: Active dark stores at quarter end in the selected quarter.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "dark_stores_end", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```


## 2 Instamart KPIs / Trends

**Stores Trend**: Active dark stores at quarter end, for charts by quarter up to the selected quarter. Over several quarters it returns the newest quarter end.

```dax
VAR i = [Selected Index]
VAR q = FILTER(VALUES(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i)
VAR t = FILTER(ADDCOLUMNS(q, "@v", CALCULATE([Metric Value], DimMetric[Metric] = "dark_stores_end", DimCompany[Company Key] = 1)), NOT ISBLANK([@v]))
RETURN MAXX(TOPN(1, t, DimQuarter[Quarter Index], DESC), [@v])
```


## 2 Instamart KPIs

**EBITDA**: Adjusted EBITDA in the selected quarter.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "adj_ebitda", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```


## 2 Instamart KPIs / Trends

**EBITDA Trend**: Adjusted EBITDA, for charts by quarter up to the selected quarter.

```dax
VAR i = [Selected Index]
VAR q = FILTER(VALUES(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i)
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "adj_ebitda", DimCompany[Company Key] = 1, q)
```


## 2 Instamart KPIs

**Contribution**: Contribution in Rs crore, from the reported percentage in the selected quarter.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "contribution_margin", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**Contribution Margin**: Reported contribution margin, % of GOV in the selected quarter.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "contribution_margin_pct", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```


## 2 Instamart KPIs / Trends

**Contribution Margin Trend**: Reported contribution margin, % of GOV, for charts by quarter up to the selected quarter. Over several quarters it is weighted, never added.

```dax
VAR i = [Selected Index]
VAR q = FILTER(VALUES(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i)
VAR t = ADDCOLUMNS(q, "@v", CALCULATE([Metric Value], DimMetric[Metric] = "contribution_margin_pct", DimCompany[Company Key] = 1), "@n", CALCULATE([Metric Value], DimMetric[Metric] = "contribution_margin", DimCompany[Company Key] = 1), "@d", CALCULATE([Metric Value], DimMetric[Metric] = "order_value_gov", DimCompany[Company Key] = 1))
VAR both = FILTER(t, NOT ISBLANK([@n]) && NOT ISBLANK([@d]))
RETURN IF(COUNTROWS(q) = 1, MAXX(t, [@v]), 100 * DIVIDE(SUMX(both, [@n]), SUMX(both, [@d])))
```


## 2 Instamart KPIs

**Realisation**: Revenue divided by GOV in the selected quarter.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "take_rate_pct_of_gov", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```


## 2 Instamart KPIs / Trends

**Realisation Trend**: Revenue divided by GOV, for charts by quarter up to the selected quarter. Over several quarters it is weighted, never added.

```dax
VAR i = [Selected Index]
VAR q = FILTER(VALUES(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i)
VAR t = ADDCOLUMNS(q, "@v", CALCULATE([Metric Value], DimMetric[Metric] = "take_rate_pct_of_gov", DimCompany[Company Key] = 1), "@n", CALCULATE([Metric Value], DimMetric[Metric] = "revenue", DimCompany[Company Key] = 1), "@d", CALCULATE([Metric Value], DimMetric[Metric] = "order_value_gov", DimCompany[Company Key] = 1))
VAR both = FILTER(t, NOT ISBLANK([@n]) && NOT ISBLANK([@d]))
RETURN IF(COUNTROWS(q) = 1, MAXX(t, [@v]), 100 * DIVIDE(SUMX(both, [@n]), SUMX(both, [@d])))
```


## 2 Instamart KPIs

**Revenue per Order**: Revenue divided by orders in the selected quarter.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "revenue_per_order", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```


## 2 Instamart KPIs / Trends

**Revenue per Order Trend**: Revenue divided by orders, for charts by quarter up to the selected quarter. Over several quarters it is weighted, never added.

```dax
VAR i = [Selected Index]
VAR q = FILTER(VALUES(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i)
VAR t = ADDCOLUMNS(q, "@v", CALCULATE([Metric Value], DimMetric[Metric] = "revenue_per_order", DimCompany[Company Key] = 1), "@n", CALCULATE([Metric Value], DimMetric[Metric] = "revenue", DimCompany[Company Key] = 1), "@d", CALCULATE([Metric Value], DimMetric[Metric] = "orders", DimCompany[Company Key] = 1))
VAR both = FILTER(t, NOT ISBLANK([@n]) && NOT ISBLANK([@d]))
RETURN IF(COUNTROWS(q) = 1, MAXX(t, [@v]), 10 * DIVIDE(SUMX(both, [@n]), SUMX(both, [@d])))
```


## 2 Instamart KPIs

**EBITDA per Order**: Adjusted EBITDA divided by orders in the selected quarter.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "adj_ebitda_per_order", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```


## 2 Instamart KPIs / Trends

**EBITDA per Order Trend**: Adjusted EBITDA divided by orders, for charts by quarter up to the selected quarter. Over several quarters it is weighted, never added.

```dax
VAR i = [Selected Index]
VAR q = FILTER(VALUES(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i)
VAR t = ADDCOLUMNS(q, "@v", CALCULATE([Metric Value], DimMetric[Metric] = "adj_ebitda_per_order", DimCompany[Company Key] = 1), "@n", CALCULATE([Metric Value], DimMetric[Metric] = "adj_ebitda", DimCompany[Company Key] = 1), "@d", CALCULATE([Metric Value], DimMetric[Metric] = "orders", DimCompany[Company Key] = 1))
VAR both = FILTER(t, NOT ISBLANK([@n]) && NOT ISBLANK([@d]))
RETURN IF(COUNTROWS(q) = 1, MAXX(t, [@v]), 10 * DIVIDE(SUMX(both, [@n]), SUMX(both, [@d])))
```


## 2 Instamart KPIs

**Contribution per Order**: Reported contribution divided by orders in the selected quarter.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "contribution_per_order", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```


## 2 Instamart KPIs / Trends

**Contribution per Order Trend**: Reported contribution divided by orders, for charts by quarter up to the selected quarter. Over several quarters it is weighted, never added.

```dax
VAR i = [Selected Index]
VAR q = FILTER(VALUES(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i)
VAR t = ADDCOLUMNS(q, "@v", CALCULATE([Metric Value], DimMetric[Metric] = "contribution_per_order", DimCompany[Company Key] = 1), "@n", CALCULATE([Metric Value], DimMetric[Metric] = "contribution_margin", DimCompany[Company Key] = 1), "@d", CALCULATE([Metric Value], DimMetric[Metric] = "orders", DimCompany[Company Key] = 1))
VAR both = FILTER(t, NOT ISBLANK([@n]) && NOT ISBLANK([@d]))
RETURN IF(COUNTROWS(q) = 1, MAXX(t, [@v]), 10 * DIVIDE(SUMX(both, [@n]), SUMX(both, [@d])))
```


## 2 Instamart KPIs

**Productivity**: Orders per dark store per day in the selected quarter.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "orders_per_store_per_day", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```


## 2 Instamart KPIs / Trends

**Productivity Trend**: Orders per dark store per day, for charts by quarter up to the selected quarter. Over several quarters it is weighted, never added.

```dax
VAR i = [Selected Index]
VAR q = FILTER(VALUES(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i)
VAR t = FILTER(ADDCOLUMNS(q, "@v", CALCULATE([Metric Value], DimMetric[Metric] = "orders_per_store_per_day", DimCompany[Company Key] = 1), "@o", CALCULATE([Metric Value], DimMetric[Metric] = "orders", DimCompany[Company Key] = 1)), NOT ISBLANK([@v]))
RETURN IF(COUNTROWS(q) = 1, MAXX(t, [@v]), DIVIDE(SUMX(t, [@o]), SUMX(t, DIVIDE([@o], [@v]))))
```


## 2 Instamart KPIs

**Store Size**: Average dark store size in the selected quarter.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "avg_store_size", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```


## 2 Instamart KPIs / Previous

**GOV Previous**: GOV in the quarter before the selected one.

```dax
VAR i = [Selected Index] - 1
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "order_value_gov", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**Revenue Previous**: Revenue in the quarter before the selected one.

```dax
VAR i = [Selected Index] - 1
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "revenue", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**Orders Previous**: Orders in the quarter before the selected one.

```dax
VAR i = [Selected Index] - 1
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "orders", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**AOV Previous**: AOV in the quarter before the selected one.

```dax
VAR i = [Selected Index] - 1
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "aov_gross", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**Stores Previous**: Stores in the quarter before the selected one.

```dax
VAR i = [Selected Index] - 1
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "dark_stores_end", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**EBITDA Previous**: EBITDA in the quarter before the selected one.

```dax
VAR i = [Selected Index] - 1
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "adj_ebitda", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**NOV Previous**: NOV in the quarter before the selected one.

```dax
VAR i = [Selected Index] - 1
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "order_value_nov", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**Contribution Previous**: Contribution in the quarter before the selected one.

```dax
VAR i = [Selected Index] - 1
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "contribution_margin", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**Productivity Previous**: Productivity in the quarter before the selected one.

```dax
VAR i = [Selected Index] - 1
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "orders_per_store_per_day", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**Contribution Margin Previous**: Contribution Margin in the quarter before the selected one.

```dax
VAR i = [Selected Index] - 1
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "contribution_margin_pct", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**Realisation Previous**: Realisation in the quarter before the selected one.

```dax
VAR i = [Selected Index] - 1
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "take_rate_pct_of_gov", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**Revenue per Order Previous**: Revenue per Order in the quarter before the selected one.

```dax
VAR i = [Selected Index] - 1
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "revenue_per_order", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**EBITDA per Order Previous**: EBITDA per Order in the quarter before the selected one.

```dax
VAR i = [Selected Index] - 1
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "adj_ebitda_per_order", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```


## 2 Instamart KPIs / Change

**GOV Change**: Change against the previous quarter, as text.

```dax
VAR c = [GOV]
VAR p = [GOV Previous]
RETURN IF(ISBLANK(c) || ISBLANK(p), "No earlier quarter", IF(c >= p, "▲ ", "▼ ") & FORMAT(ABS(DIVIDE(c - p, p)), "0.0%") & " vs " & [Previous Quarter])
```

**GOV Colour**: Green when the change is favourable, red when it is not.

```dax
VAR c = [GOV]
VAR p = [GOV Previous]
RETURN SWITCH(TRUE(), ISBLANK(c) || ISBLANK(p), "#B9C8C1", c >= p, "#38D996", "#FF726F")
```

**Revenue Change**: Change against the previous quarter, as text.

```dax
VAR c = [Revenue]
VAR p = [Revenue Previous]
RETURN IF(ISBLANK(c) || ISBLANK(p), "No earlier quarter", IF(c >= p, "▲ ", "▼ ") & FORMAT(ABS(DIVIDE(c - p, p)), "0.0%") & " vs " & [Previous Quarter])
```

**Revenue Colour**: Green when the change is favourable, red when it is not.

```dax
VAR c = [Revenue]
VAR p = [Revenue Previous]
RETURN SWITCH(TRUE(), ISBLANK(c) || ISBLANK(p), "#B9C8C1", c >= p, "#38D996", "#FF726F")
```

**Orders Change**: Change against the previous quarter, as text.

```dax
VAR c = [Orders]
VAR p = [Orders Previous]
RETURN IF(ISBLANK(c) || ISBLANK(p), "No earlier quarter", IF(c >= p, "▲ ", "▼ ") & FORMAT(ABS(DIVIDE(c - p, p)), "0.0%") & " vs " & [Previous Quarter])
```

**Orders Colour**: Green when the change is favourable, red when it is not.

```dax
VAR c = [Orders]
VAR p = [Orders Previous]
RETURN SWITCH(TRUE(), ISBLANK(c) || ISBLANK(p), "#B9C8C1", c >= p, "#38D996", "#FF726F")
```

**AOV Change**: Change against the previous quarter, as text.

```dax
VAR c = [AOV]
VAR p = [AOV Previous]
RETURN IF(ISBLANK(c) || ISBLANK(p), "No earlier quarter", IF(c >= p, "▲ ", "▼ ") & FORMAT(ABS(DIVIDE(c - p, p)), "0.0%") & " vs " & [Previous Quarter])
```

**AOV Colour**: Green when the change is favourable, red when it is not.

```dax
VAR c = [AOV]
VAR p = [AOV Previous]
RETURN SWITCH(TRUE(), ISBLANK(c) || ISBLANK(p), "#B9C8C1", c >= p, "#38D996", "#FF726F")
```

**Stores Change**: Change against the previous quarter, as text.

```dax
VAR c = [Stores]
VAR p = [Stores Previous]
RETURN IF(ISBLANK(c) || ISBLANK(p), "No earlier quarter", IF(c >= p, "▲ ", "▼ ") & FORMAT(ABS(c - p), "#,0") & " vs " & [Previous Quarter])
```

**Stores Colour**: Green when the change is favourable, red when it is not.

```dax
VAR c = [Stores]
VAR p = [Stores Previous]
RETURN SWITCH(TRUE(), ISBLANK(c) || ISBLANK(p), "#B9C8C1", c >= p, "#38D996", "#FF726F")
```

**NOV Change**: Change against the previous quarter, as text.

```dax
VAR c = [NOV]
VAR p = [NOV Previous]
RETURN IF(ISBLANK(c) || ISBLANK(p), "No earlier quarter", IF(c >= p, "▲ ", "▼ ") & FORMAT(ABS(DIVIDE(c - p, p)), "0.0%") & " vs " & [Previous Quarter])
```

**NOV Colour**: Green when the change is favourable, red when it is not.

```dax
VAR c = [NOV]
VAR p = [NOV Previous]
RETURN SWITCH(TRUE(), ISBLANK(c) || ISBLANK(p), "#B9C8C1", c >= p, "#38D996", "#FF726F")
```

**Productivity Change**: Change against the previous quarter, as text.

```dax
VAR c = [Productivity]
VAR p = [Productivity Previous]
RETURN IF(ISBLANK(c) || ISBLANK(p), "No earlier quarter", IF(c >= p, "▲ ", "▼ ") & FORMAT(ABS(DIVIDE(c - p, p)), "0.0%") & " vs " & [Previous Quarter])
```

**Productivity Colour**: Green when the change is favourable, red when it is not.

```dax
VAR c = [Productivity]
VAR p = [Productivity Previous]
RETURN SWITCH(TRUE(), ISBLANK(c) || ISBLANK(p), "#B9C8C1", c >= p, "#38D996", "#FF726F")
```

**Contribution Margin Change**: Change against the previous quarter, as text.

```dax
VAR c = [Contribution Margin]
VAR p = [Contribution Margin Previous]
RETURN IF(ISBLANK(c) || ISBLANK(p), "No earlier quarter", IF(c >= p, "▲ ", "▼ ") & FORMAT(ABS(c - p), "0.0") & " pts" & " vs " & [Previous Quarter])
```

**Contribution Margin Colour**: Green when the change is favourable, red when it is not.

```dax
VAR c = [Contribution Margin]
VAR p = [Contribution Margin Previous]
RETURN SWITCH(TRUE(), ISBLANK(c) || ISBLANK(p), "#B9C8C1", c >= p, "#38D996", "#FF726F")
```

**Realisation Change**: Change against the previous quarter, as text.

```dax
VAR c = [Realisation]
VAR p = [Realisation Previous]
RETURN IF(ISBLANK(c) || ISBLANK(p), "No earlier quarter", IF(c >= p, "▲ ", "▼ ") & FORMAT(ABS(c - p), "0.0") & " pts" & " vs " & [Previous Quarter])
```

**Realisation Colour**: Green when the change is favourable, red when it is not.

```dax
VAR c = [Realisation]
VAR p = [Realisation Previous]
RETURN SWITCH(TRUE(), ISBLANK(c) || ISBLANK(p), "#B9C8C1", c >= p, "#38D996", "#FF726F")
```

**Revenue per Order Change**: Change against the previous quarter, as text.

```dax
VAR c = [Revenue per Order]
VAR p = [Revenue per Order Previous]
RETURN IF(ISBLANK(c) || ISBLANK(p), "No earlier quarter", IF(c >= p, "▲ ", "▼ ") & "₹" & FORMAT(ABS(c - p), "0.0") & " vs " & [Previous Quarter])
```

**Revenue per Order Colour**: Green when the change is favourable, red when it is not.

```dax
VAR c = [Revenue per Order]
VAR p = [Revenue per Order Previous]
RETURN SWITCH(TRUE(), ISBLANK(c) || ISBLANK(p), "#B9C8C1", c >= p, "#38D996", "#FF726F")
```

**EBITDA Change**: States whether a loss widened or narrowed. A larger negative number is never shown as growth.

```dax
VAR c = [EBITDA]
VAR p = [EBITDA Previous]
VAR gap = "₹" & FORMAT(ABS(c - p), "#,0") & " Cr"
RETURN SWITCH(TRUE(), ISBLANK(c) || ISBLANK(p), "No earlier quarter", c < 0 && c < p, "▼ Loss widened " & gap, c < 0, "▲ Loss narrowed " & gap, c >= p, "▲ Profit up " & gap, "▼ Profit down " & gap)
```

**EBITDA Colour**: Red when the loss widened.

```dax
SWITCH(TRUE(), ISBLANK([EBITDA]) || ISBLANK([EBITDA Previous]), "#B9C8C1", [EBITDA] >= [EBITDA Previous], "#38D996", "#FF726F")
```

**EBITDA per Order Change**: Direction of the loss per order.

```dax
VAR c = [EBITDA per Order]
VAR p = [EBITDA per Order Previous]
RETURN IF(ISBLANK(c) || ISBLANK(p), "No earlier quarter", IF(c < p, "▼ Loss per order up ₹", "▲ Loss per order down ₹") & FORMAT(ABS(c - p), "0.0"))
```

**EBITDA per Order Colour**: Red when the loss per order grew.

```dax
SWITCH(TRUE(), ISBLANK([EBITDA per Order]) || ISBLANK([EBITDA per Order Previous]), "#B9C8C1", [EBITDA per Order] >= [EBITDA per Order Previous], "#38D996", "#FF726F")
```

**EBITDA Bar Colour**: Bar colour for profit and loss columns.

```dax
IF([EBITDA Trend] < 0, "#FF726F", "#38D996")
```


## 2 Instamart KPIs

**EBITDA Bars**: Adjusted EBITDA by quarter for chart labels. The chart title gives the unit.

```dax
[EBITDA Trend]
```

**Productivity Peak**: Best orders per store per day up to the selected quarter.

```dax
VAR i = [Selected Index]
RETURN MAXX(FILTER(ALL(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i), CALCULATE([Productivity Trend]))
```

**EBITDA Bridge**: Reconciles last quarter's adjusted EBITDA to this quarter's: change in contribution plus change in cost below contribution. Blank when either quarter has no reported contribution.

```dax
IF(NOT ISBLANK([Contribution]) && NOT ISBLANK([Contribution Previous]), SWITCH(SELECTEDVALUE(EbitdaBridge[Driver Order]),
    1, [EBITDA Previous],
    2, [Contribution] - [Contribution Previous],
    3, ([EBITDA] - [Contribution]) - ([EBITDA Previous] - [Contribution Previous])))
```

**Bridge Note**: Line under the bridge title.

```dax
IF(ISBLANK([Contribution]) || ISBLANK([Contribution Previous]), "Needs contribution in two quarters: from Q3 FY25", "Total equals the selected quarter")
```


## 3 Growth

**Growth**: Growth against the quarter before or the same quarter last year. Divides by the absolute base, so a widening loss is negative.

```dax
VAR vLag = IF(SELECTEDVALUE(GrowthMode[Growth Order], 1) = 1, 1, 4)
VAR q = SELECTEDVALUE(DimQuarter[Quarter Index])
VAR vTop = [Selected Index]
VAR c = CALCULATE([Metric Value], DimCompany[Company Key] = 1)
VAR p = CALCULATE([Metric Value], DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = q - vLag)
RETURN IF(q <= vTop && NOT ISBLANK(c) && NOT ISBLANK(p), DIVIDE(c - p, ABS(p)))
```

**Growth Fill**: Background for the growth heatmap.

```dax
VAR g = [Growth]
RETURN SWITCH(TRUE(), ISBLANK(g), "#1A211F", g >= 0.3, "#1B7F57", g >= 0.1, "#1C614A", g >= 0, "#1F4A3C", g > -0.1, "#4A3432", g > -0.3, "#7C3B39", "#A9443F")
```


## 4 Simulator / Baseline

**Base Basket**: Latest reported average order value.

```dax
VAR i = [Latest Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "aov_gross", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**Base Orders**: Latest reported orders per store per day.

```dax
VAR i = [Latest Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "orders_per_store_per_day", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**Base Area**: Latest average store size.

```dax
VAR i = [Latest Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "avg_store_size", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**Base Rate**: Latest revenue divided by GOV.

```dax
VAR i = [Latest Index]
RETURN DIVIDE(CALCULATE([Metric Value], DimMetric[Metric] = "revenue", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i), CALCULATE([Metric Value], DimMetric[Metric] = "order_value_gov", DimCompany[Company Key] = 1, ALL(DimQuarter), DimQuarter[Quarter Index] = i))
```

**Base Delivery**: Last-mile delivery cost per order. JM Financial estimate, February 2024.

```dax
CALCULATE(MAX(FactCostBenchmark[Point Estimate]), ALL(FactCostBenchmark), FactCostBenchmark[Benchmark ID] = 1)
```

**Base Supply**: Mid-mile and warehousing cost per order. JM Financial estimate, February 2024.

```dax
CALCULATE(MAX(FactCostBenchmark[Point Estimate]), ALL(FactCostBenchmark), FactCostBenchmark[Benchmark ID] = 5)
```

**Base Packaging**: Packaging, wastage, support and payment cost per order. JM Financial estimate, February 2024.

```dax
CALCULATE(MAX(FactCostBenchmark[Point Estimate]), ALL(FactCostBenchmark), FactCostBenchmark[Benchmark ID] = 6)
```

**Base Staff**: Staff per store. JM Financial estimate, February 2024.

```dax
CALCULATE(MAX(FactCostBenchmark[Point Estimate]), ALL(FactCostBenchmark), FactCostBenchmark[Benchmark ID] = 10)
```

**Base Salary**: Average monthly salary. JM Financial estimate, February 2024.

```dax
CALCULATE(MAX(FactCostBenchmark[Point Estimate]), ALL(FactCostBenchmark), FactCostBenchmark[Benchmark ID] = 12)
```

**Base Rent**: Rent per sq ft a month. JM Financial estimate, February 2024.

```dax
CALCULATE(MAX(FactCostBenchmark[Point Estimate]), ALL(FactCostBenchmark), FactCostBenchmark[Benchmark ID] = 13)
```

**Base Utilities**: Utilities per sq ft a month. JM Financial estimate, February 2024.

```dax
CALCULATE(MAX(FactCostBenchmark[Point Estimate]), ALL(FactCostBenchmark), FactCostBenchmark[Benchmark ID] = 15)
```

**Investment**: Midpoint of the benchmark capex and rental deposit for one store.

```dax
(CALCULATE(MAX(FactCostBenchmark[Low]), ALL(FactCostBenchmark), FactCostBenchmark[Benchmark ID] = 19) + CALCULATE(MAX(FactCostBenchmark[High]), ALL(FactCostBenchmark), FactCostBenchmark[Benchmark ID] = 19)) / 2 + (CALCULATE(MAX(FactCostBenchmark[Low]), ALL(FactCostBenchmark), FactCostBenchmark[Benchmark ID] = 20) + CALCULATE(MAX(FactCostBenchmark[High]), ALL(FactCostBenchmark), FactCostBenchmark[Benchmark ID] = 20)) / 2
```


## 4 Simulator / Preset

**Preset Basket**: Basket value of the selected scenario.

```dax
[Base Basket] + SELECTEDVALUE(ScenarioPreset[Basket Change], 0)
```

**Preset Delivery**: Delivery cost of the selected scenario.

```dax
[Base Delivery] * (1 + SELECTEDVALUE(ScenarioPreset[Delivery Change Pct], 0))
```

**Preset Orders**: Daily orders of the selected scenario.

```dax
VAR fixedOrders = SELECTEDVALUE(ScenarioPreset[Orders Fixed])
RETURN IF(ISBLANK(fixedOrders), ROUND([Base Orders] * SELECTEDVALUE(ScenarioPreset[Orders Factor], 1), 0), fixedOrders)
```


## 4 Simulator / Drivers

**Sim Basket**: Slider value when moved, otherwise the selected scenario or baseline.

```dax
SELECTEDVALUE('Set Basket'[Basket value (₹)], [Preset Basket])
```

**Sim Orders**: Slider value when moved, otherwise the selected scenario or baseline.

```dax
SELECTEDVALUE('Set Orders'[Daily orders], [Preset Orders])
```

**Sim Delivery**: Slider value when moved, otherwise the selected scenario or baseline.

```dax
SELECTEDVALUE('Set Delivery'[Delivery cost (₹)], [Preset Delivery])
```

**Sim Area**: Slider value when moved, otherwise the selected scenario or baseline.

```dax
SELECTEDVALUE('Set Area'[Store area (sq ft)], [Base Area])
```

**Sim Rent**: Slider value when moved, otherwise the selected scenario or baseline.

```dax
SELECTEDVALUE('Set Rent'[Rent (₹ per sq ft)], [Base Rent])
```

**Sim Staff**: Slider value when moved, otherwise the selected scenario or baseline.

```dax
SELECTEDVALUE('Set Staff'[Employees], [Base Staff])
```

**Sim Salary**: Slider value when moved, otherwise the selected scenario or baseline.

```dax
SELECTEDVALUE('Set Salary'[Salary (₹ a month)], [Base Salary])
```

**Sim Packaging**: Slider value when moved, otherwise the selected scenario or baseline.

```dax
SELECTEDVALUE('Set Packaging'[Packaging and support (₹)], [Base Packaging])
```

**Sim Supply**: Slider value when moved, otherwise the selected scenario or baseline.

```dax
SELECTEDVALUE('Set Supply'[Supply chain (₹)], [Base Supply])
```

**Sim Utilities**: Slider value when moved, otherwise the selected scenario or baseline.

```dax
SELECTEDVALUE('Set Utilities'[Utilities (₹ per sq ft)], [Base Utilities])
```

**Sim Rate**: Realisation rate in force.

```dax
VAR s = SELECTEDVALUE('Set Realisation'[Realisation rate (%)])
RETURN IF(ISBLANK(s), [Base Rate], s / 100)
```

**Sim Wastage**: Extra wastage beyond the benchmark, which already includes normal wastage.

```dax
SELECTEDVALUE('Set Wastage'[Extra wastage (% basket)], 0) / 100
```


## 4 Simulator / Slider labels

**Slider Labels**: Value in force above each slider. Orange marks a change from the base case.

```dax
"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 382 697' font-family='Segoe UI, sans-serif' font-size='13' font-weight='600' fill='#F7F8F5'>"
    & "<text x='3' y='13'>Basket value  <tspan fill='" & IF(ABS([Sim Basket] - [Base Basket]) > 0.0001, "#FF7816", "#F7F8F5") & "' font-weight='700'>" & FORMAT([Sim Basket], "₹#,0") & "</tspan></text><text x='101' y='46' font-size='11' font-weight='400' fill='#B9C8C1'>300 to 1,200</text>"
    & "<text x='197' y='13'>Daily orders  <tspan fill='" & IF(ABS([Sim Orders] - [Base Orders]) > 0.0001, "#FF7816", "#F7F8F5") & "' font-weight='700'>" & FORMAT([Sim Orders], "#,0") & "</tspan></text><text x='295' y='46' font-size='11' font-weight='400' fill='#B9C8C1'>200 to 4,000</text>"
    & "<text x='3' y='130'>Delivery cost  <tspan fill='" & IF(ABS([Sim Delivery] - [Base Delivery]) > 0.0001, "#FF7816", "#F7F8F5") & "' font-weight='700'>" & FORMAT([Sim Delivery], "₹0.0") & "</tspan></text><text x='101' y='163' font-size='11' font-weight='400' fill='#B9C8C1'>15 to 90</text>"
    & "<text x='197' y='130'>Realisation rate  <tspan fill='" & IF(ABS([Sim Rate] - [Base Rate]) > 0.0001, "#FF7816", "#F7F8F5") & "' font-weight='700'>" & FORMAT([Sim Rate], "0.0%") & "</tspan></text><text x='295' y='163' font-size='11' font-weight='400' fill='#B9C8C1'>5 to 30</text>"
    & "<text x='3' y='247'>Supply chain  <tspan fill='" & IF(ABS(
-- shortened here, full text in measures.py
```

**Curve Note**: Reads out the two reference lines on the break-even chart.

```dax
"Orange line: now, " & FORMAT([Sim Orders], "#,0") & " a day. White line: break-even, " & IF(ISBLANK([Break-even Orders]), "not possible", FORMAT([Break-even Orders], "#,0"))
```


## 4 Simulator / Results

**Unit Revenue**: Revenue per order.

```dax
[Sim Basket] * [Sim Rate]
```

**Unit Variable Cost**: Variable cost per order.

```dax
[Sim Delivery] + [Sim Supply] + [Sim Packaging] + [Sim Basket] * [Sim Wastage]
```

**Unit Contribution**: Modelled store contribution per order. Different from the contribution margin that Swiggy reports.

```dax
[Unit Revenue] - [Unit Variable Cost]
```

**Monthly Fixed Cost**: Staff, rent and utilities.

```dax
[Sim Staff] * [Sim Salary] + [Sim Area] * ([Sim Rent] + [Sim Utilities])
```

**Monthly Revenue**: Thirty day month.

```dax
30 * [Sim Orders] * [Unit Revenue]
```

**Monthly Variable Cost**: Thirty day month.

```dax
30 * [Sim Orders] * [Unit Variable Cost]
```

**Monthly Result**: Modelled monthly profit or loss of one store.

```dax
[Monthly Revenue] - [Monthly Variable Cost] - [Monthly Fixed Cost]
```

**Break-even Orders**: Daily orders needed to cover fixed cost. Blank when an order contributes nothing, because no volume can then break even.

```dax
VAR c = [Unit Contribution]
RETURN IF(c > 0, ROUNDUP(DIVIDE([Monthly Fixed Cost], 30 * c), 0))
```

**Extra Orders Needed**: Break-even orders less current orders. Negative means headroom.

```dax
VAR b = [Break-even Orders]
RETURN IF(NOT ISBLANK(b), b - [Sim Orders])
```

**Margin of Safety**: Share of volume that can be lost before the store makes a loss.

```dax
VAR b = [Break-even Orders]
RETURN IF(NOT ISBLANK(b), DIVIDE([Sim Orders] - b, [Sim Orders]))
```

**Payback Months**: Investment divided by monthly profit. Blank for a loss.

```dax
VAR r = [Monthly Result]
RETURN IF(r > 0, DIVIDE([Investment], r))
```


## 4 Simulator / Results / Text

**Result Text**: Amount with Indian digit grouping.

```dax
VAR v = [Monthly Result]
VAR n = ROUND(ABS(v), 0)
VAR a = MOD(n, 1000)
VAR b = MOD(INT(n / 1000), 100)
VAR c = MOD(INT(n / 100000), 100)
VAR d = INT(n / 10000000)
VAR t = SWITCH(TRUE(),
    n < 1000, FORMAT(n, "0"),
    n < 100000, FORMAT(b, "0") & "," & FORMAT(a, "000"),
    n < 10000000, FORMAT(c, "0") & "," & FORMAT(b, "00") & "," & FORMAT(a, "000"),
    FORMAT(d, "0") & "," & FORMAT(c, "00") & "," & FORMAT(b, "00") & "," & FORMAT(a, "000"))
RETURN IF(ISBLANK(v), "N/A", IF(v < 0 && n > 0, "-", "") & "₹" & t)
```

**Revenue Text**: Amount with Indian digit grouping.

```dax
VAR v = [Monthly Revenue]
VAR n = ROUND(ABS(v), 0)
VAR a = MOD(n, 1000)
VAR b = MOD(INT(n / 1000), 100)
VAR c = MOD(INT(n / 100000), 100)
VAR d = INT(n / 10000000)
VAR t = SWITCH(TRUE(),
    n < 1000, FORMAT(n, "0"),
    n < 100000, FORMAT(b, "0") & "," & FORMAT(a, "000"),
    n < 10000000, FORMAT(c, "0") & "," & FORMAT(b, "00") & "," & FORMAT(a, "000"),
    FORMAT(d, "0") & "," & FORMAT(c, "00") & "," & FORMAT(b, "00") & "," & FORMAT(a, "000"))
RETURN IF(ISBLANK(v), "N/A", IF(v < 0 && n > 0, "-", "") & "₹" & t)
```

**Variable Text**: Amount with Indian digit grouping.

```dax
VAR v = [Monthly Variable Cost]
VAR n = ROUND(ABS(v), 0)
VAR a = MOD(n, 1000)
VAR b = MOD(INT(n / 1000), 100)
VAR c = MOD(INT(n / 100000), 100)
VAR d = INT(n / 10000000)
VAR t = SWITCH(TRUE(),
    n < 1000, FORMAT(n, "0"),
    n < 100000, FORMAT(b, "0") & "," & FORMAT(a, "000"),
    n < 10000000, FORMAT(c, "0") & "," & FORMAT(b, "00") & "," & FORMAT(a, "000"),
    FORMAT(d, "0") & "," & FORMAT(c, "00") & "," & FORMAT(b, "00") & "," & FORMAT(a, "000"))
RETURN IF(ISBLANK(v), "N/A", IF(v < 0 && n > 0, "-", "") & "₹" & t)
```

**Fixed Text**: Amount with Indian digit grouping.

```dax
VAR v = [Monthly Fixed Cost]
VAR n = ROUND(ABS(v), 0)
VAR a = MOD(n, 1000)
VAR b = MOD(INT(n / 1000), 100)
VAR c = MOD(INT(n / 100000), 100)
VAR d = INT(n / 10000000)
VAR t = SWITCH(TRUE(),
    n < 1000, FORMAT(n, "0"),
    n < 100000, FORMAT(b, "0") & "," & FORMAT(a, "000"),
    n < 10000000, FORMAT(c, "0") & "," & FORMAT(b, "00") & "," & FORMAT(a, "000"),
    FORMAT(d, "0") & "," & FORMAT(c, "00") & "," & FORMAT(b, "00") & "," & FORMAT(a, "000"))
RETURN IF(ISBLANK(v), "N/A", IF(v < 0 && n > 0, "-", "") & "₹" & t)
```

**Break-even Text**: Break-even orders a day, or a clear statement that none exists.

```dax
VAR b = [Break-even Orders]
RETURN IF(ISBLANK(b), "Not possible", FORMAT(b, "#,0"))
```

**Gap Text**: Orders short of, or above, break-even.

```dax
VAR g = [Extra Orders Needed]
RETURN SWITCH(TRUE(), ISBLANK(g), "Not possible", g > 0, FORMAT(g, "#,0") & " short", g = 0, "At break-even", FORMAT(-g, "#,0") & " spare")
```

**Safety Text**: Margin of safety.

```dax
VAR s = [Margin of Safety]
RETURN IF(ISBLANK(s), "N/A", FORMAT(s, "+0.0%;-0.0%;0.0%"))
```

**Payback Text**: Simple payback on benchmark investment.

```dax
VAR p = [Payback Months]
RETURN SWITCH(TRUE(), ISBLANK(p), "None (loss)", p > 120, "Over 10 years", FORMAT(p, "0") & " months")
```

**Result Colour**: Profit green, loss red.

```dax
IF([Monthly Result] >= 0, "#38D996", "#FF726F")
```


## 4 Simulator / Charts

**Curve Revenue**: Revenue line of the break-even chart, in ₹ lakh.

```dax
30 * SELECTEDVALUE('Axis Orders'[Orders a day]) * [Unit Revenue] / 100000
```

**Curve Total Cost**: Total cost line of the break-even chart, in ₹ lakh.

```dax
([Monthly Fixed Cost] + 30 * SELECTEDVALUE('Axis Orders'[Orders a day]) * [Unit Variable Cost]) / 100000
```

**Curve Fixed Cost**: Fixed cost line of the break-even chart, in ₹ lakh.

```dax
IF(NOT ISBLANK(SELECTEDVALUE('Axis Orders'[Orders a day])), [Monthly Fixed Cost] / 100000)
```

**Grid Value**: Break-even orders at each basket value and delivery cost.

```dax
VAR a = SELECTEDVALUE('Grid Basket'[Basket])
VAR d = SELECTEDVALUE('Grid Delivery'[Delivery])
VAR c = a * [Sim Rate] - d - [Sim Supply] - [Sim Packaging] - a * [Sim Wastage]
RETURN IF(c > 0, ROUNDUP(DIVIDE([Monthly Fixed Cost], 30 * c), 0))
```

**Grid Text**: Heatmap label. 'none' means no volume breaks even.

```dax
IF(HASONEVALUE('Grid Basket'[Basket]) && HASONEVALUE('Grid Delivery'[Delivery]), VAR g = [Grid Value] RETURN IF(ISBLANK(g), "none", FORMAT(g, "#,0")))
```

**Grid Fill**: Green when current volume already covers break-even.

```dax
VAR g = [Grid Value]
VAR r = DIVIDE([Sim Orders], g)
RETURN SWITCH(TRUE(), ISBLANK(g), "#7E2F2D", r >= 1.25, "#178A5C", r >= 1.1, "#1A7050", r >= 1, "#1E5A47", r >= 0.9, "#6B4A2A", r >= 0.7, "#7C3B35", "#8F3A35")
```

**Scenario Result**: Monthly result of each preset, in ₹ lakh. Sliders do not change it.

```dax
(30 * [Preset Orders] * ([Preset Basket] * [Base Rate] - [Preset Delivery] - [Base Supply] - [Base Packaging]) - ([Base Staff] * [Base Salary] + [Base Area] * ([Base Rent] + [Base Utilities]))) / 100000
```

**Scenario Colour**: Bar colour.

```dax
IF([Scenario Result] >= 0, "#38D996", "#FF726F")
```

**Bridge Value**: Changes one driver at a time from the base case to the current case. The steps add up to the current monthly result, in ₹ lakh.

```dax
VAR n = SELECTEDVALUE(BridgeStep[Step Order])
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
RETURN IF(NOT ISBLANK(n), IF(n = 0, vThis, vThis - vPrior) / 100000)
```

**Gauge Max**: Upper end of the break-even gauge.

```dax
MAX(MAX([Sim Orders], COALESCE([Break-even Orders], [Sim Orders])) * 1.25, 1000)
```


## 5 Store economics

**Component Cost**: Cost per order of one component. Fixed costs are spread over current volume.

```dax
SWITCH(SELECTEDVALUE(CostComponent[Component Order]),
    1, [Sim Delivery],
    2, [Sim Supply],
    3, [Sim Packaging],
    4, DIVIDE([Sim Staff] * [Sim Salary], 30 * [Sim Orders]),
    5, DIVIDE([Sim Area] * [Sim Rent], 30 * [Sim Orders]),
    6, DIVIDE([Sim Area] * [Sim Utilities], 30 * [Sim Orders]))
```

**Cost per Order**: Total estimated cost per order. Every rupee is counted once.

```dax
SUMX(VALUES(CostComponent[Component Order]), [Component Cost])
```

**Cost Colour**: Colour of the store zone. Other bars fade when a cost is chosen.

```dax
VAR k = [Cost In View]
RETURN IF(k <> "all" && SELECTEDVALUE(CostComponent[Scene Key]) <> k, "#3A4A43", SWITCH(SELECTEDVALUE(CostComponent[Component Order]), 1, "#FF7816", 2, "#55D6A5", 3, "#B79AE8", 4, "#F2C14E", 5, "#DDE3DC", 6, "#5FB4D8"))
```

**Unit Bridge Value**: Revenue per order down to the estimated operating result per order.

```dax
SWITCH(SELECTEDVALUE(UnitBridge[Line Order]),
    1, [Unit Revenue],
    2, -[Sim Delivery],
    3, -[Sim Supply],
    4, -[Sim Packaging],
    5, -DIVIDE([Sim Staff] * [Sim Salary], 30 * [Sim Orders]),
    6, -DIVIDE([Sim Area] * [Sim Rent], 30 * [Sim Orders]),
    7, -DIVIDE([Sim Area] * [Sim Utilities], 30 * [Sim Orders]))
```


## 6 Competitors

**Comparable Index**: Newest quarter, up to the selected one, in which all three companies report orders.

```dax
VAR s = [Selected Index]
VAR t = ADDCOLUMNS(FILTER(ALL(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= s), "@n", CALCULATE(DISTINCTCOUNT(FactCompanyQuarterly[Company Key]), DimMetric[Metric] = "orders", ALL(DimCompany), ALLEXCEPT(DimQuarter, DimQuarter[Quarter Index])))
RETURN MAXX(FILTER(t, [@n] = 3), DimQuarter[Quarter Index])
```

**Comparable Quarter**: Label of the comparable quarter.

```dax
VAR i = [Comparable Index]
RETURN CALCULATE(SELECTEDVALUE(DimQuarter[Quarter]), ALL(DimQuarter), DimQuarter[Quarter Index] = i)
```

**Peer Orders**: Orders by company and quarter. Blank when the company does not report it.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "orders", KEEPFILTERS(DimQuarter[Quarter Index] <= i && DimQuarter[Quarter Index] > i - 11))
```

**Peer Stores**: Stores by company and quarter. Blank when the company does not report it.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "dark_stores_end", KEEPFILTERS(DimQuarter[Quarter Index] <= i && DimQuarter[Quarter Index] > i - 11))
```

**Peer Productivity**: Productivity by company and quarter. Blank when the company does not report it.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "orders_per_store_per_day", KEEPFILTERS(DimQuarter[Quarter Index] <= i && DimQuarter[Quarter Index] > i - 11))
```

**Peer EBITDA**: EBITDA by company and quarter. Blank when the company does not report it.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] = "adj_ebitda", KEEPFILTERS(DimQuarter[Quarter Index] <= i && DimQuarter[Quarter Index] > i - 6))
```

**Peer Net Value**: NOV for Instamart and Blinkit, NRV for Zepto. NRV also includes fees, advertising and taxes, so read it as a close, not exact, match.

```dax
VAR i = [Selected Index]
RETURN CALCULATE([Metric Value], DimMetric[Metric] IN {"order_value_nov", "order_value_nrv"}, KEEPFILTERS(DimQuarter[Quarter Index] <= i && DimQuarter[Quarter Index] > i - 11))
```

**Bench Number**: Benchmark value at the comparable quarter.

```dax
VAR k = SELECTEDVALUE(BenchmarkRow[Row Key])
VAR i = [Comparable Index]
VAR v = CALCULATE([Metric Value], DimMetric[Metric] = k, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
VAR net = CALCULATE([Metric Value], DimMetric[Metric] IN {"order_value_nov", "order_value_nrv"}, ALL(DimQuarter), DimQuarter[Quarter Index] = i)
VAR e = CALCULATE([Metric Value], DimMetric[Metric] = "adj_ebitda", ALL(DimQuarter), DimQuarter[Quarter Index] = i)
RETURN SWITCH(k, "net", net, "margin", DIVIDE(100 * e, net), v)
```

**Bench Rank**: Rank among companies that report the measure.

```dax
IF(HASONEVALUE(DimCompany[Brand]) && NOT ISBLANK([Bench Number]), RANKX(ALL(DimCompany[Brand], DimCompany[Brand Order]), CALCULATE([Bench Number]), , DESC))
```

**Bench Text**: Value and rank. N/A when the company does not disclose it. GOV is not ranked because peers do not report it.

```dax
VAR v = [Bench Number]
VAR k = SELECTEDVALUE(BenchmarkRow[Row Key])
VAR f = SWITCH(k, "orders", "#,0.0", "adj_ebitda_per_order", "#,0.0", "margin", "0.0", "#,0")
RETURN IF(HASONEVALUE(BenchmarkRow[Row Key]) && HASONEVALUE(DimCompany[Brand]), IF(ISBLANK(v), "N/A", FORMAT(v, f) & IF(k = "margin", "%") & IF(k <> "order_value_gov", "   #" & [Bench Rank])))
```

**Bench Colour**: Leader green, third place red.

```dax
VAR r = [Bench Rank]
RETURN SWITCH(TRUE(), ISBLANK([Bench Number]), "#7C8D84", SELECTEDVALUE(BenchmarkRow[Row Key]) = "order_value_gov", "#F7F8F5", r = 1, "#38D996", r = 3, "#FF726F", "#F7F8F5")
```

**Peer EBITDA Colour**: Profit green, loss red.

```dax
IF([Peer EBITDA] >= 0, "#38D996", "#FF726F")
```


## 1 Selection

**Quarter Tooltip**: Tooltip for one quarter. Without a quarter it shows a labelled preview, in which store counts are never added and averages are weighted.

```dax
VAR i = [Selected Index]
VAR q = FILTER(VALUES(DimQuarter[Quarter Index]), DimQuarter[Quarter Index] <= i && NOT ISBLANK(CALCULATE([Metric Value], DimMetric[Metric] = "orders", DimCompany[Company Key] = 1)))
VAR n = COUNTROWS(q)
VAR one = n = 1
VAR a = MINX(q, DimQuarter[Quarter Index]) VAR b = MAXX(q, DimQuarter[Quarter Index])
VAR qa = CALCULATE(SELECTEDVALUE(DimQuarter[Quarter]), ALL(DimQuarter), DimQuarter[Quarter Index] = a)
VAR qb = CALCULATE(SELECTEDVALUE(DimQuarter[Quarter]), ALL(DimQuarter), DimQuarter[Quarter Index] = b)
VAR e = CALCULATE(MAX(DimQuarter[Quarter End]), ALL(DimQuarter), DimQuarter[Quarter Index] = b)
RETURN "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 360 240' font-family='Segoe UI, sans-serif' font-size='13' fill='#B9C8C1'><defs><radialGradient id='e' cx='.95' cy='0' r='1'><stop offset='0' stop-color='#17483D' stop-opacity='.75'/><stop offset='1' stop-color='#17483D' stop-opacity='0'/></radialGradient></defs><rect width='360' height='240' fill='#121614'/><rect width='360' height='240' fill='url(#e)'/><rect x='.75' y='.75' width='358.5' height='238.5' fill='none' stroke='#33433D' stroke-width='1.5'/><rect width='360' height='3' fill='#FF7816'/>" & IF(ISBLANK(n), "<text x='180' y='124' text-anchor='middle'>No Instamart figures for this quarter</text>", "<text x='16' y='28' font-size='17' font-weight='700' fill='#F7F8F5'>"
-- shortened here, full text in measures.py
```


## 7 Expansion / Weights

**W Size**: Weight of market size. Default 30.

```dax
SELECTEDVALUE('Weight Size'[Market size], 30)
```

**W Growth**: Weight of population growth. Default 15.

```dax
SELECTEDVALUE('Weight Growth'[Population growth], 15)
```

**W Density**: Weight of density. Default 20.

```dax
SELECTEDVALUE('Weight Density'[Density], 20)
```

**W Digital**: Weight of internet homes. Default 20.

```dax
SELECTEDVALUE('Weight Digital'[Internet homes], 20)
```

**W Income**: Weight of state income. Default 15.

```dax
SELECTEDVALUE('Weight Income'[State income], 15)
```

**Weight Labels**: Weight in force above each slider. Orange marks a change from the default.

```dax
"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 450 214' font-family='Segoe UI, sans-serif' font-size='13' font-weight='600' fill='#F7F8F5'>"
    & "<text x='3' y='13'>Market size  <tspan fill='" & IF(ABS([W Size] - 30) > 0.0001, "#FF7816", "#F7F8F5") & "' font-weight='700'>" & FORMAT([W Size], "0") & "</tspan></text><text x='104' y='46' font-size='11' font-weight='400' fill='#B9C8C1'>0 to 100</text>"
    & "<text x='155' y='13'>Density  <tspan fill='" & IF(ABS([W Density] - 20) > 0.0001, "#FF7816", "#F7F8F5") & "' font-weight='700'>" & FORMAT([W Density], "0") & "</tspan></text><text x='256' y='46' font-size='11' font-weight='400' fill='#B9C8C1'>0 to 100</text>"
    & "<text x='307' y='13'>Internet homes  <tspan fill='" & IF(ABS([W Digital] - 20) > 0.0001, "#FF7816", "#F7F8F5") & "' font-weight='700'>" & FORMAT([W Digital], "0") & "</tspan></text><text x='408' y='46' font-size='11' font-weight='400' fill='#B9C8C1'>0 to 100</text>"
    & "<text x='3' y='121'>Growth  <tspan fill='" & IF(ABS([W Growth] - 15) > 0.0001, "#FF7816", "#F7F8F5") & "' font-weight='700'>" & FORMAT([W Growth], "0") & "</tspan></text><text x='104' y='154' font-size='11' font-weight='400' fill='#B9C8C1'>0 to 100</text>"
    & "<text x='155' y='121'>State income  <tspan fill='" & IF(ABS([W Income] - 15) > 0.0001, "#FF7816", "#F7F8F5") & "' font-weight='700'>" & FORMAT([W Income]
-- shortened here, full text in measures.py
```


## 7 Expansion / Indices

**Index Size**: Urban Population 2011 scaled from 0 to 100 across the 30 cities on a log scale.

```dax
VAR lo = MINX(ALL(DimCity), LN(DimCity[Urban Population 2011]))
VAR hi = MAXX(ALL(DimCity), LN(DimCity[Urban Population 2011]))
VAR v = IF(HASONEVALUE(DimCity[City]), LN(SELECTEDVALUE(DimCity[Urban Population 2011])))
RETURN IF(NOT ISBLANK(v), 100 * DIVIDE(v - lo, hi - lo))
```

**Index Growth**: Population Growth % scaled from 0 to 100 across the 30 cities.

```dax
VAR lo = MINX(ALL(DimCity), DimCity[Population Growth %])
VAR hi = MAXX(ALL(DimCity), DimCity[Population Growth %])
VAR v = IF(HASONEVALUE(DimCity[City]), SELECTEDVALUE(DimCity[Population Growth %]))
RETURN IF(NOT ISBLANK(v), 100 * DIVIDE(v - lo, hi - lo))
```

**Index Density**: Density per sq km scaled from 0 to 100 across the 30 cities on a log scale.

```dax
VAR lo = MINX(ALL(DimCity), LN(DimCity[Density per sq km]))
VAR hi = MAXX(ALL(DimCity), LN(DimCity[Density per sq km]))
VAR v = IF(HASONEVALUE(DimCity[City]), LN(SELECTEDVALUE(DimCity[Density per sq km])))
RETURN IF(NOT ISBLANK(v), 100 * DIVIDE(v - lo, hi - lo))
```

**Index Digital**: Internet Households % scaled from 0 to 100 across the 30 cities.

```dax
VAR lo = MINX(ALL(DimCity), DimCity[Internet Households %])
VAR hi = MAXX(ALL(DimCity), DimCity[Internet Households %])
VAR v = IF(HASONEVALUE(DimCity[City]), SELECTEDVALUE(DimCity[Internet Households %]))
RETURN IF(NOT ISBLANK(v), 100 * DIVIDE(v - lo, hi - lo))
```

**Index Income**: State Income per Person scaled from 0 to 100 across the 30 cities.

```dax
VAR lo = MINX(ALL(DimCity), DimCity[State Income per Person])
VAR hi = MAXX(ALL(DimCity), DimCity[State Income per Person])
VAR v = IF(HASONEVALUE(DimCity[City]), SELECTEDVALUE(DimCity[State Income per Person]))
RETURN IF(NOT ISBLANK(v), 100 * DIVIDE(v - lo, hi - lo))
```


## 7 Expansion

**Market Score**: Weighted market opportunity score. It uses public demographics, not Instamart sales.

```dax
IF(HASONEVALUE(DimCity[City]), DIVIDE([W Size] * [Index Size] + [W Growth] * [Index Growth] + [W Density] * [Index Density] + [W Digital] * [Index Digital] + [W Income] * [Index Income], [W Size] + [W Growth] + [W Density] + [W Digital] + [W Income]))
```

**Market Rank**: Rank among the 30 cities.

```dax
IF(HASONEVALUE(DimCity[City]), RANKX(ALL(DimCity), CALCULATE([Market Score]), , DESC))
```

**Market Tier**: First eight cities, next ten, then the rest.

```dax
VAR r = [Market Rank]
RETURN IF(NOT ISBLANK(r), SWITCH(TRUE(), r <= 8, "Test first", r <= 18, "Study", "Watch"))
```

**Tier Colour**: Colour of the tier.

```dax
SWITCH([Market Tier], "Test first", "#FF7816", "Study", "#E9C88B", "#93A69B")
```

**City Longitude**: Map position.

```dax
AVERAGE(DimCity[Longitude])
```

**City Latitude**: Map position.

```dax
AVERAGE(DimCity[Latitude])
```

**Urban Population**: Census 2011 urban agglomeration population.

```dax
SUM(DimCity[Urban Population 2011])
```

**City Density**: Census 2011 district population per sq km.

```dax
AVERAGE(DimCity[Density per sq km])
```

**City Income**: State per capita NSDP, 2024-25.

```dax
AVERAGE(DimCity[State Income per Person])
```

**City Internet**: Households with internet, Census 2011.

```dax
AVERAGE(DimCity[Internet Households %])
```


## 8 Live market

**Weather Fetched**: Time of the last real API reply.

```dax
MAX(LiveCurrent[Fetched At])
```

**Model Time**: Time of the newest weather model value, IST.

```dax
MAXX(ALL(LiveCurrent), LiveCurrent[Observed At])
```

**Database Updated**: Not used in this edition, because it has no database connection.

```dax
BLANK()
```

**Queried At**: Not used in this edition, because no visual sends a query to a database.

```dax
BLANK()
```

**Freshness**: Snapshot when the last import received weather.

```dax
IF(ISBLANK(CALCULATE(COUNTROWS(LiveCurrent), REMOVEFILTERS(DimCity))), "No data", "Snapshot")
```

**Weather Status**: Based on whether the last refresh received data. Never assumed.

```dax
VAR n = CALCULATE(COUNTROWS(LiveCurrent), REMOVEFILTERS(DimCity))
RETURN IF(ISBLANK(n), "Not connected at last refresh", "Snapshot. " & n & " cities received " & FORMAT([Weather Fetched], "d MMM yyyy, HH:mm") & " IST")
```

**Weather Status Colour**: Red when the last import received no weather.

```dax
IF([Freshness] = "Snapshot", "#55D6A5", "#FF726F")
```

**Update Times**: Keeps weather model time, API reply, database update, visual query and financial period apart.

```dax
VAR e = CALCULATE(MAX(DimQuarter[Quarter End]), ALL(DimQuarter))
RETURN "Weather model time " & FORMAT([Model Time], "HH:mm") & " IST. It does not update by itself. Company figures run to " & FORMAT(e, "d MMM yyyy")
```

**Temperature**: Current temperature from the weather model.

```dax
AVERAGE(LiveCurrent[Temperature C])
```

**Feels Like**: Apparent temperature.

```dax
AVERAGE(LiveCurrent[Feels Like C])
```

**Rain Now**: Precipitation in the latest interval.

```dax
SUM(LiveCurrent[Rain Now mm])
```

**Wind**: Wind speed at 10 m.

```dax
AVERAGE(LiveCurrent[Wind kmh])
```

**Humidity**: Relative humidity.

```dax
AVERAGE(LiveCurrent[Humidity Pct])
```

**Hourly Temperature**: Hourly model temperature.

```dax
AVERAGE(LiveHourly[Temperature C])
```

**Rain Next 6h**: Forecast rain in the six hours after the fetch.

```dax
VAR t = MAXX(ALL(LiveCurrent), LiveCurrent[Fetched At])
RETURN CALCULATE(SUM(LiveHourly[Rain mm]), KEEPFILTERS(LiveHourly[Hour] > t && LiveHourly[Hour] <= t + 0.25))
```

**Rain Last 24h**: Model rain in the 24 hours before the fetch.

```dax
VAR t = MAXX(ALL(LiveCurrent), LiveCurrent[Fetched At])
RETURN CALCULATE(SUM(LiveHourly[Rain mm]), KEEPFILTERS(LiveHourly[Hour] > t - 1 && LiveHourly[Hour] <= t))
```

**Delivery Risk**: Analytical index from 0 to 100: rain up to 50, wind up to 25, heat up to 25. Not an Instamart performance measure.

```dax
IF(NOT ISBLANK([Temperature]), MIN(50, 10 * [Rain Now] + 5 * [Rain Next 6h]) + MIN(25, MAX(0, 1.25 * ([Wind] - 20))) + MIN(25, MAX(0, 2.5 * ([Feels Like] - 35))))
```

**Risk Level**: Low under 20, moderate under 50, high from 50.

```dax
VAR r = [Delivery Risk]
RETURN IF(NOT ISBLANK(r), SWITCH(TRUE(), r >= 50, "High", r >= 20, "Moderate", "Low"))
```

**Risk Colour**: Colour of the risk level.

```dax
SWITCH([Risk Level], "High", "#FF726F", "Moderate", "#F2C14E", "#38D996")
```

**Days to Holiday**: Days from the last refresh to the holiday.

```dax
VAR t = MAX(RefreshInfo[Refreshed At])
VAR d = MIN(FactHoliday[Date])
RETURN IF(INT(d) >= INT(t), INT(d) - INT(t))
```

**Weather Cards**: City weather cards drawn from the last API reply.

```dax
VAR w = 189
VAR cards = CONCATENATEX(FILTER(ADDCOLUMNS(CALCULATETABLE(SUMMARIZE(DimCity, DimCity[City], DimCity[Longitude]), DimCity[Weather City] = 1), "@t", [Temperature], "@f", [Feels Like], "@r", [Rain Now], "@h", [Humidity], "@k", CALCULATE(MAX(LiveCurrent[Weather Code])), "@o", CALCULATE(MAX(LiveCurrent[Observed At])), "@risk", [Risk Level], "@col", [Risk Colour], "@i", VAR thisCity = DimCity[City] RETURN COUNTROWS(FILTER(ALL(DimCity), DimCity[Weather City] = 1 && DimCity[City] < thisCity)) + 0), NOT ISBLANK([@t])),
    VAR x = [@i] * (w + 8.16)
    VAR night = HOUR([@o]) < 6 || HOUR([@o]) >= 18
    VAR k = "icon|" & SWITCH(TRUE(), [@k] <= 1, IF(night, "moon", "sun"), [@k] = 2, IF(night, "partlynight", "partly"), [@k] = 3, "cloud", [@k] <= 48, "fog", [@k] >= 95, "storm", "rain")
    VAR pic = CONCATENATEX(FILTER(ALL('Scene Image'), 'Scene Image'[Scene] = k), 'Scene Image'[Chunk], "", 'Scene Image'[Part], ASC)
    VAR isOn = DimCity[City] = [WX City]
    RETURN "<rect x='" & x + 1 & "' y='1' width='" & w - 2 & "' height='112' rx='12' fill='#1A211F' stroke='" & IF(isOn, "#FF7816", "#33433D") & "' stroke-width='" & IF(isOn, "2", "1.3") & "'/><text x='" & x + 14 & "' y='25' font-size='14' font-weight='600' fill='#F7F8F5'>" & DimCity[City] & "</text><text x='" & x + 14 & "' y='61' font-size='31' font-weight='700' fill='#F7F8F5'>" & FORMAT([@t], "0") & "°C</text><image x='" & x
-- shortened here, full text in measures.py
```


## 9 Data health

**Fact Rows**: Company facts in the model.

```dax
COUNTROWS(FactCompanyQuarterly)
```

**Source Count**: Sources in the register.

```dax
COUNTROWS(DimSource)
```

**Audited Values**: Values checked by the audit step.

```dax
COUNTROWS(FactMetricAudit)
```

**Verified Share**: Share matched to a company document or recalculated from its inputs.

```dax
DIVIDE(CALCULATE([Audited Values], FactMetricAudit[Audit Status] IN {"VERIFIED", "RECALCULATED"}), CALCULATE([Audited Values], ALL(FactMetricAudit[Audit Status])))
```

**Latest Run**: Identifier of the newest pipeline run.

```dax
VAR t = CALCULATE(MAX(PipelineRun[Started]), ALL(PipelineRun))
RETURN CALCULATE(MAX(PipelineRun[Run ID]), ALL(PipelineRun), PipelineRun[Started] = t)
```

**Last Run Time**: Start of the newest pipeline run, IST.

```dax
VAR r = [Latest Run]
RETURN IF(ISBLANK(r), "Status unavailable", "Started " & FORMAT(CALCULATE(MAX(PipelineRun[Started]), PipelineRun[Run ID] = r), "d MMM yyyy, HH:mm") & " IST")
```

**Last Run Status**: Status written by the pipeline.

```dax
VAR r = [Latest Run]
RETURN CALCULATE(MAX(PipelineRun[Run Status]), PipelineRun[Run ID] = r)
```

**Failed Steps Total**: Failed steps, including failed API requests.

```dax
IF(COUNTROWS(PipelineRun) > 0, SUM(PipelineRun[Failed Steps]) + 0)
```

**Exceptions**: Exceptions in the newest run.

```dax
VAR r = [Latest Run]
RETURN CALCULATE(SUM(DataQuality[Exceptions Found]), PipelineRun[Run ID] = r)
```

**Records Checked**: Records checked in the newest run.

```dax
VAR r = [Latest Run]
RETURN CALCULATE(SUM(DataQuality[Records Checked]), PipelineRun[Run ID] = r)
```

**Failed Checks**: Checks that failed in the newest run. Blank when no check was logged.

```dax
VAR r = [Latest Run]
VAR n = CALCULATE(COUNTROWS(DataQuality), PipelineRun[Run ID] = r)
RETURN IF(n > 0, CALCULATE(COUNTROWS(DataQuality), PipelineRun[Run ID] = r, DataQuality[Check Status] = "FAIL") + 0)
```

**Duplicate Rows**: Duplicate company, quarter and metric rows. Blank when no check was logged.

```dax
VAR r = [Latest Run]
RETURN CALCULATE(CALCULATE(SUM(DataQuality[Exceptions Found]), DataQuality[Check ID] = "DQ01"), PipelineRun[Run ID] = r)
```

**Step Rows**: Rows written by each step of the newest run.

```dax
VAR r = [Latest Run]
RETURN CALCULATE(SUM(PipelineStep[Rows Written]), PipelineRun[Run ID] = r)
```

**Step State**: State of each step in the newest run.

```dax
VAR r = [Latest Run]
RETURN CALCULATE(MAX(PipelineStep[Step Status]), PipelineRun[Run ID] = r)
```

**Check State**: Result of each check in the newest run.

```dax
VAR r = [Latest Run]
RETURN CALCULATE(MAX(DataQuality[Check Status]), PipelineRun[Run ID] = r)
```

**Step Colour**: Colour of a step state.

```dax
SWITCH([Step State], "SUCCESS", "#38D996", "PASS", "#38D996", "PARTIAL", "#F2C14E", "WARN", "#F2C14E", "SKIPPED", "#B9C8C1", "FAILED", "#FF726F", "FAIL", "#FF726F", "#B9C8C1")
```

**Check Colour**: Colour of a check state.

```dax
SWITCH([Check State], "SUCCESS", "#38D996", "PASS", "#38D996", "PARTIAL", "#F2C14E", "WARN", "#F2C14E", "SKIPPED", "#B9C8C1", "FAILED", "#FF726F", "FAIL", "#FF726F", "#B9C8C1")
```

**Audit Colour**: Colour of an audit class.

```dax
SWITCH(SELECTEDVALUE('Audit Class'[Class Order]), 1, "#38D996", 2, "#E9C88B", 3, "#F2C14E", "#FF726F")
```

**Class Values**: Values in each audit class. A class without values shows 0.

```dax
VAR k = SELECTEDVALUE('Audit Class'[Class Code])
RETURN IF(NOT ISBLANK(k), CALCULATE([Audited Values], FactMetricAudit[Audit Status] = k) + 0)
```

**Verified Note**: Counts behind the verified share.

```dax
VAR a = CALCULATE([Audited Values], FactMetricAudit[Audit Status] = "VERIFIED") + 0
VAR b = CALCULATE([Audited Values], FactMetricAudit[Audit Status] = "RECALCULATED") + 0
RETURN FORMAT(a, "#,0") & " official, " & FORMAT(b, "#,0") & " derived"
```

**Audit Title**: Title of the audit chart.

```dax
"How each of the " & FORMAT(CALCULATE([Audited Values], ALL(FactMetricAudit)), "#,0") & " values was verified"
```

**History Hours**: Weather hours stored by the pipeline.

```dax
COUNTROWS(WeatherHistory) + 0
```

**Source Uses**: Facts that cite the source.

```dax
VAR s = SELECTEDVALUE(DimSource[Source ID])
RETURN COUNTROWS(FILTER(FactCompanyQuarterly, CONTAINSSTRING(";" & FactCompanyQuarterly[Source IDs] & ";", ";" & s & ";"))) + 0
```


## 10 Narrative

**Insight Text**: One generated sentence per insight slot.

```dax
VAR q = [Selected Quarter]
VAR pq = [Previous Quarter]
VAR e = [EBITDA] VAR ep = [EBITDA Previous]
VAR below = e - [Contribution]
VAR og = DIVIDE([Orders] - [Orders Previous], [Orders Previous])
VAR be = [Break-even Orders]
RETURN SWITCH(SELECTEDVALUE(Insight[Key]),
"OV1", IF(ISBLANK([Orders Previous]), "Orders were " & FORMAT([Orders], "0.0") & " million in " & q & " and the adjusted EBITDA loss was " & "₹" & FORMAT(ABS(e), "#,0") & " Cr" & ". This is the first quarter in the report.", "Orders " & IF(og >= 0, "rose ", "fell ") & FORMAT(ABS(og), "0.0%") & " to " & FORMAT([Orders], "0.0") & " million in " & q & ". The adjusted EBITDA " & IF(e < 0, "loss " & IF(e < ep, "widened", "narrowed"), "profit moved") & " by " & "₹" & FORMAT(ABS(e - ep), "#,0") & " Cr" & " to " & "₹" & FORMAT(ABS(e), "#,0") & " Cr" & "."),
"OV2", IF(ISBLANK([Contribution]), "Swiggy reports contribution margin from Q2 FY25, so this loss cannot be split into store and central costs.", "Contribution was " & IF([Contribution] < 0, "-", "") & "₹" & FORMAT(ABS([Contribution]), "#,0") & " Cr" & ". Costs below contribution were " & "₹" & FORMAT(ABS(below), "#,0") & " Cr" & ", which is " & FORMAT(DIVIDE(below, e), "0%") & " of the loss." & IF(DIVIDE(below, e) > 0.5, " Most of the loss sits outside the store.", "")),
"OV3", IF(ISBLANK([Stores Previous]), "There were " & FORMAT([Stores], "#,0") & " active stores. Eac
-- shortened here, full text in measures.py
```

**Insight Colour**: Colour of the insight type.

```dax
SWITCH(SELECTEDVALUE(Insight[Kind]), "FACT", "#5FB4D8", "DRIVER", "#FF7816", "LEVER", "#FF7816", "CAUTION", "#F2C14E", "RULE", "#55D6A5", "#38D996")
```

**Weather Reading**: Readings of the weather pages. Kept apart from Insight Text, so the other pages never wait for the weather database.

```dax
SWITCH(SELECTEDVALUE(Insight[Key]),
"LV1", [Weather Status] & ". " & [Update Times] & ". Source: Open-Meteo.",
"LV2", "Past hours are weather model values, not station readings. The risk level describes weather only, not Instamart delays or orders.")
```


## 11 3D scenes

**Cost In View**: Cost chosen by a tile, or all costs.

```dax
SELECTEDVALUE('Cost Choice'[Cost Key], "all")
```

**Chosen Cost**: Cost per order of the chosen component, or of all components.

```dax
VAR k = [Cost In View]
RETURN IF(k = "all", CALCULATE([Cost per Order], ALL(CostComponent)), CALCULATE([Cost per Order], ALL(CostComponent), CostComponent[Scene Key] = k))
```

**Store Scene**: Pre-rendered 3D dark store for the chosen camera and cost.

```dax
VAR k = "store|" & SELECTEDVALUE('Store View'[Camera Key], "iso") & "|" & [Cost In View]
VAR pic = CONCATENATEX(FILTER(ALL('Scene Image'), 'Scene Image'[Scene] = k), 'Scene Image'[Chunk], "", 'Scene Image'[Part], ASC)
RETURN "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1000 665' font-family='Segoe UI, sans-serif'>" & IF(k = "store|iso|all", "", IF(ISBLANK(pic), "<text x='500' y='24' text-anchor='middle' font-size='22' fill='#B9C8C1'>Highlight not loaded. Select Refresh.</text>", "<image width='1000' height='665' href='data:image/avif;base64," & pic & "'/>")) & "</svg>"
```

**Pipeline Scene**: Pre-rendered 3D pipeline for the chosen stage.

```dax
VAR k = "pipe|main|" & SELECTEDVALUE('Pipeline Stage'[Stage Key], "all")
VAR pic = CONCATENATEX(FILTER(ALL('Scene Image'), 'Scene Image'[Scene] = k), 'Scene Image'[Chunk], "", 'Scene Image'[Part], ASC)
RETURN "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1600 345' font-family='Segoe UI, sans-serif'>" & IF(k = "pipe|main|all", "", IF(ISBLANK(pic), "<text x='800' y='24' text-anchor='middle' font-size='22' fill='#B9C8C1'>Highlight not loaded. Select Refresh.</text>", "<image width='1600' height='345' href='data:image/avif;base64," & pic & "'/>")) & "</svg>"
```

**City Scene**: Pre-rendered illustrative 3D city for the chosen part.

```dax
VAR k = "city|main|" & SELECTEDVALUE('City Zone'[Part Key], "all")
VAR pic = CONCATENATEX(FILTER(ALL('Scene Image'), 'Scene Image'[Scene] = k), 'Scene Image'[Chunk], "", 'Scene Image'[Part], ASC)
RETURN "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1240 792' font-family='Segoe UI, sans-serif'>" & IF(k = "city|main|all", "", IF(ISBLANK(pic), "<text x='620' y='24' text-anchor='middle' font-size='22' fill='#B9C8C1'>Highlight not loaded. Select Refresh.</text>", "<image width='1240' height='792' href='data:image/avif;base64," & pic & "'/>")) & "</svg>"
```

**Zone Name**: Name of the highlighted store zone.

```dax
SWITCH([Cost In View], "delivery", "Delivery and dispatch", "supply", "Inventory and storage", "packaging", "Picking and packing", "staff", "Staffing", "rent", "Rent and infrastructure", "utilities", "Cold storage, lighting", "Complete store")
```

**Zone Cost**: Cost per order of the chosen component, or of all components.

```dax
FORMAT([Chosen Cost], "₹#,0.0")
```

**Zone Share**: Share of the total cost per order.

```dax
FORMAT(DIVIDE([Chosen Cost], CALCULATE([Cost per Order], ALL(CostComponent))), "0%") & " of cost per order"
```

**Zone Month**: Monthly cost of the chosen component at current volume.

```dax
FORMAT(30 * [Sim Orders] * [Chosen Cost] / 100000, "₹#,0.00") & " lakh a month"
```

**Zone Evidence**: Evidence behind the cost.

```dax
SWITCH([Cost In View], "delivery", "Blinkit, Oct to Dec 2023", "supply", "Blinkit, Oct to Dec 2023", "packaging", "Includes wastage and fees", "staff", "25 staff, ₹17,500 a month", "rent", "₹95 per sq ft a month", "utilities", "₹40 per sq ft a month", "JM Financial, February 2024")
```

**Zone Kind**: Fixed or variable.

```dax
VAR k = [Cost In View]
RETURN IF(k = "all", "Fixed and variable", CALCULATE(SELECTEDVALUE(CostComponent[Behaviour]), ALL(CostComponent), CostComponent[Scene Key] = k) & " cost")
```


## 12 Pipeline stages

**Read Rows**: Rows read from source files in the newest full run.

```dax
VAR r = CALCULATE(MAX(PipelineStep[Run ID]), REMOVEFILTERS(PipelineStep), PipelineStep[Step] = "Read source files")
RETURN CALCULATE(MAX(PipelineStep[Rows Written]), REMOVEFILTERS(PipelineStep), PipelineStep[Run ID] = r, PipelineStep[Step] = "Read source files")
```

**Weather Step State**: State of the weather step in the newest run that has one.

```dax
VAR r = CALCULATE(MAX(PipelineStep[Run ID]), REMOVEFILTERS(PipelineStep), PipelineStep[Step] = "Fetch weather API")
RETURN CALCULATE(MAX(PipelineStep[Step Status]), REMOVEFILTERS(PipelineStep), PipelineStep[Run ID] = r, PipelineStep[Step] = "Fetch weather API")
```

**Last Run Start**: Start of the newest pipeline run.

```dax
VAR r = [Latest Run]
RETURN CALCULATE(MAX(PipelineRun[Started]), PipelineRun[Run ID] = r)
```

**Refreshed At**: Written by Power Query during a successful refresh.

```dax
MAX(RefreshInfo[Refreshed At])
```

**Checks Text**: Results of the data quality checks in the newest run.

```dax
VAR r = [Latest Run]
VAR t = CALCULATE(COUNTROWS(DataQuality), DataQuality[Run ID] = r)
VAR p = CALCULATE(COUNTROWS(DataQuality), DataQuality[Run ID] = r, DataQuality[Check Status] = "PASS") + 0
VAR w = CALCULATE(COUNTROWS(DataQuality), DataQuality[Run ID] = r, DataQuality[Check Status] = "WARN") + 0
VAR f = CALCULATE(COUNTROWS(DataQuality), DataQuality[Run ID] = r, DataQuality[Check Status] = "FAIL") + 0
RETURN IF(NOT ISBLANK(t), p & " passed, " & w & " warnings, " & f & " failed")
```

**Stage Detail**: Facts about the chosen pipeline stage, read from logs and loaded rows. Shows Status unavailable when nothing was recorded.

```dax
VAR s = SELECTEDVALUE('Pipeline Stage'[Stage Order], 0)
VAR k = SELECTEDVALUE('Stage Line'[Line Key])
VAR shown = SELECTEDVALUE('Stage Line'[Line Stage]) = s
VAR apiRows = CALCULATE(COUNTROWS(LiveHourly), REMOVEFILTERS(DimCity))
VAR refreshed = IF(NOT ISBLANK([Refreshed At]), FORMAT([Refreshed At], "d MMM yyyy, HH:mm") & " IST")
VAR runTime = IF(NOT ISBLANK([Last Run Start]), FORMAT([Last Run Start], "d MMM yyyy, HH:mm") & " IST")
VAR t = SWITCH(k,
    1, [Source Count] & " sources registered",
    2, IF(NOT ISBLANK([Last Run Status]), [Last Run Status] & ", " & runTime),
    3, IF(NOT ISBLANK([Fact Rows]), FORMAT([Fact Rows], "#,0")) & " company facts",
    4, "Loaded " & refreshed,
    5, "Refreshed " & refreshed,
    11, IF(NOT ISBLANK([Read Rows]), IF(NOT ISBLANK([Read Rows]), FORMAT([Read Rows], "#,0")) & " rows in the newest full run"),
    12, IF(NOT ISBLANK([Source Count]), FORMAT([Source Count], "#,0")),
    13, "Open-Meteo, model time " & FORMAT([Model Time], "HH:mm") & " IST",
    14, IF(NOT ISBLANK([Weather Fetched]), FORMAT([Weather Fetched], "d MMM yyyy, HH:mm") & " IST"),
    15, IF(NOT ISBLANK(apiRows), FORMAT(apiRows, "#,0") & " hourly rows"),
    21, runTime,
    22, [Last Run Status],
    23, VAR r = [Latest Run] VAR n = CALCULATE(SUM(PipelineRun[Rows Written]), PipelineRun[Run ID] = r) RETURN IF(NOT ISBLANK(n), FORMAT(n, "#,0")),
    24, [Checks Text],
    2
-- shortened here, full text in measures.py
```

**Stage Colour**: Colour of a stage detail.

```dax
VAR d = [Stage Detail]
RETURN SWITCH(TRUE(), d = "Status unavailable", "#B9C8C1", CONTAINSSTRINGEXACT(d, "FAIL") || CONTAINSSTRING(d, "Not connected") || d IN {"Stale", "No data"}, "#FF726F", CONTAINSSTRING(d, "SUCCESS") || d IN {"Connected at last refresh", "Fresh"}, "#38D996", d IN {"SKIPPED", "None collected yet", "Last attempt failed"}, "#F2C14E", "#F7F8F5")
```

**Stage Title**: Chosen pipeline stage.

```dax
SELECTEDVALUE('Pipeline Stage'[Stage], "All stages")
```


## 13 City matrix

**City In Scope**: 1 when the city is shown on the matrix.

```dax
VAR cityLimit = SELECTEDVALUE('City Scope'[Top N], 30)
RETURN IF(HASONEVALUE(DimCity[City]), IF([Market Rank] <= cityLimit || SELECTEDVALUE(DimCity[City]) = SELECTEDVALUE('City Focus'[Choose a city]), 1))
```

**Matrix Income**: State income per person of the cities in view.

```dax
IF([City In Scope] = 1, [City Income])
```

**Matrix Density**: People per sq km of the cities in view.

```dax
IF([City In Scope] = 1, [City Density])
```

**Median Income**: Median of the 30 cities.

```dax
MEDIANX(ALL(DimCity), DimCity[State Income per Person])
```

**Median Density**: Median of the 30 cities.

```dax
MEDIANX(ALL(DimCity), DimCity[Density per sq km])
```

**Matrix Colour**: Class colour. Other cities fade when one city is in focus.

```dax
VAR f = SELECTEDVALUE('City Focus'[Choose a city])
RETURN IF(NOT ISBLANK(f) && SELECTEDVALUE(DimCity[City]) <> f, SWITCH([Market Tier], "Test first", "#6B4530", "Study", "#5E553F", "#3F4E47"), [Tier Colour])
```

**Matrix Overlay**: Quadrants, medians, axes and city names drawn behind the matrix dots.

```dax
VAR focus = SELECTEDVALUE('City Focus'[Choose a city])
VAR medX = [Median Income]
VAR medY = [Median Density]
VAR mx = (72 + (medX - 40000) / 520000 * 960)
VAR my = (8 + (LN(50000) - LN(medY)) / (LN(50000) - LN(250)) * 624)
VAR cityLimit = SELECTEDVALUE('City Scope'[Top N], 30)
VAR big = MAXX(ALL(DimCity), DimCity[Urban Population 2011])
VAR pts = FILTER(ADDCOLUMNS(ALL(DimCity[City], DimCity[Urban Population 2011]), "@i", CALCULATE([Matrix Income]), "@d", CALCULATE([Matrix Density]), "@r", CALCULATE([Market Rank]), "@dx", LOOKUPVALUE('City Label'[Dx], 'City Label'[City Name], DimCity[City]), "@dy", LOOKUPVALUE('City Label'[Dy], 'City Label'[City Name], DimCity[City]), "@a", LOOKUPVALUE('City Label'[Anchor], 'City Label'[City Name], DimCity[City])), NOT ISBLANK([@i]))
VAR i0 = MINX(pts, [@i]) VAR i1 = MAXX(pts, [@i]) VAR d0 = MINX(pts, [@d]) VAR d1 = MAXX(pts, [@d])
VAR names = CONCATENATEX(FILTER(pts, cityLimit < 30 || [@r] <= 10 || DimCity[City] = focus || [@i] = i0 || [@i] = i1 || [@d] = d0 || [@d] = d1),
    VAR x = (72 + ([@i] - 40000) / 520000 * 960)
    VAR y = (8 + (LN(50000) - LN([@d])) / (LN(50000) - LN(250)) * 624)
    VAR isOn = DimCity[City] = focus
    VAR ring = 6.5 + 21 * SQRT(DIVIDE(DimCity[Urban Population 2011], big))
    VAR dx = IF(isOn, SWITCH([@a], "start", MAX([@dx], ring + 6), "end", MIN([@dx], -ring - 6), [@dx]), [@dx])
    VAR dy = IF(isOn && [@a] = "m
-- shortened here, full text in measures.py
```

**Focus City Card**: Details of the city in focus, or of the city with the highest score.

```dax
VAR c = COALESCE(SELECTEDVALUE('City Focus'[Choose a city]), MAXX(TOPN(1, ALL(DimCity[City]), CALCULATE([Market Score]), DESC), DimCity[City]))
VAR st = LOOKUPVALUE(DimCity[State], DimCity[City], c)
VAR po = CALCULATE([Urban Population], ALL(DimCity), DimCity[City] = c)
VAR de = CALCULATE([City Density], ALL(DimCity), DimCity[City] = c)
VAR inc = CALCULATE([City Income], ALL(DimCity), DimCity[City] = c)
VAR sc = CALCULATE([Market Score], ALL(DimCity), DimCity[City] = c)
VAR rk = CALCULATE([Market Rank], ALL(DimCity), DimCity[City] = c)
VAR tr = CALCULATE([Market Tier], ALL(DimCity), DimCity[City] = c)
VAR tc = CALCULATE([Tier Colour], ALL(DimCity), DimCity[City] = c)
VAR ov = IF(ISBLANK(SELECTEDVALUE('City Focus'[Choose a city])), "HIGHEST MARKET SCORE", "CITY IN FOCUS")
RETURN "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 300 278' font-family='Segoe UI, sans-serif' font-size='13'>" & IF(ISBLANK(c), "<text x='150.0' y='139.0' text-anchor='middle' fill='#B9C8C1'>Choose a city to see its details</text>",
    "<text x='16' y='20' font-size='11' font-weight='600' fill='#9BAC9F'>" & ov & "</text><text x='16' y='43' font-size='19' font-weight='700' fill='#F7F8F5'>" & c & "</text><rect x='194' y='17' width='90' height='23' rx='11.5' fill='" & tc & "' fill-opacity='.2'/><text x='239' y='33' text-anchor='middle' font-size='12' font-weight='600' fill='" & 
-- shortened here, full text in measures.py
```

**Tooltip City Card**: Tooltip with the details of one city. Without a city it shows a labelled preview of the city with the highest score.

```dax
VAR picked = SELECTEDVALUE(DimCity[City])
VAR c = COALESCE(picked, MAXX(TOPN(1, ALL(DimCity[City]), CALCULATE([Market Score], ALLEXCEPT(DimCity, DimCity[City])), DESC), DimCity[City]))
VAR st = LOOKUPVALUE(DimCity[State], DimCity[City], c)
VAR po = CALCULATE([Urban Population], ALL(DimCity), DimCity[City] = c)
VAR de = CALCULATE([City Density], ALL(DimCity), DimCity[City] = c)
VAR inc = CALCULATE([City Income], ALL(DimCity), DimCity[City] = c)
VAR sc = CALCULATE([Market Score], ALL(DimCity), DimCity[City] = c)
VAR rk = CALCULATE([Market Rank], ALL(DimCity), DimCity[City] = c)
VAR tr = CALCULATE([Market Tier], ALL(DimCity), DimCity[City] = c)
VAR tc = CALCULATE([Tier Colour], ALL(DimCity), DimCity[City] = c)
RETURN "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 360 240' font-family='Segoe UI, sans-serif' font-size='13' fill='#B9C8C1'><defs><radialGradient id='e' cx='.95' cy='0' r='1'><stop offset='0' stop-color='#17483D' stop-opacity='.75'/><stop offset='1' stop-color='#17483D' stop-opacity='0'/></radialGradient></defs><rect width='360' height='240' fill='#121614'/><rect width='360' height='240' fill='url(#e)'/><rect x='.75' y='.75' width='358.5' height='238.5' fill='none' stroke='#33433D' stroke-width='1.5'/><rect width='360' height='3' fill='#FF7816'/>" & "<text x='16' y='28' font-size='17' font-weight='700' fill='#F7F8F5'>" & c & "</text><text x
-- shortened here, full text in measures.py
```


## 14 City explorer

**City In View**: City from the list, else from the drill-through, else Chennai.

```dax
COALESCE(SELECTEDVALUE('City Focus'[Choose a city]), SELECTEDVALUE(DimCity[City]), "Chennai")
```

**View Score**: Market score of the city in view.

```dax
VAR c = [City In View]
RETURN CALCULATE([Market Score], ALL(DimCity), DimCity[City] = c)
```

**View Rank**: Rank among 30 cities of the city in view.

```dax
VAR c = [City In View]
RETURN CALCULATE([Market Rank], ALL(DimCity), DimCity[City] = c)
```

**View Population**: Urban population, Census 2011 of the city in view.

```dax
VAR c = [City In View]
RETURN CALCULATE([Urban Population], ALL(DimCity), DimCity[City] = c)
```

**View Density**: People per sq km, Census 2011 of the city in view.

```dax
VAR c = [City In View]
RETURN CALCULATE([City Density], ALL(DimCity), DimCity[City] = c)
```

**View Income**: State income per person, 2024-25 of the city in view.

```dax
VAR c = [City In View]
RETURN CALCULATE([City Income], ALL(DimCity), DimCity[City] = c)
```

**View Internet**: Households with internet, Census 2011 of the city in view.

```dax
VAR c = [City In View]
RETURN CALCULATE([City Internet], ALL(DimCity), DimCity[City] = c)
```

**View Tier**: Class of the city in view.

```dax
VAR c = [City In View]
RETURN CALCULATE([Market Tier], ALL(DimCity), DimCity[City] = c)
```

**View State**: State of the city in view.

```dax
LOOKUPVALUE(DimCity[State], DimCity[City], [City In View])
```

**City Source Note**: Says where the city in view comes from.

```dax
VAR a = SELECTEDVALUE('City Focus'[Choose a city])
VAR b = SELECTEDVALUE(DimCity[City])
RETURN SWITCH(TRUE(), NOT ISBLANK(a) && NOT ISBLANK(b) && a <> b, "Chosen in the list. Press Reset to see " & b & " from the drill-through.", NOT ISBLANK(a), "Chosen in the list.", NOT ISBLANK(b), "Opened from another page.", "Default city. Choose another in the list.")
```

**View Indicator**: Indicator of the city in view, scaled from 0 to 100 across the 30 cities.

```dax
VAR c = [City In View]
RETURN CALCULATE(SWITCH(SELECTEDVALUE(Indicator[Indicator Order]), 1, [Index Size], 2, [Index Density], 3, [Index Digital], 4, [Index Growth], 5, [Index Income]), ALL(DimCity), DimCity[City] = c)
```

**Average Indicator**: Average of the 30 cities on the same scale.

```dax
AVERAGEX(ALL(DimCity[City]), CALCULATE(SWITCH(SELECTEDVALUE(Indicator[Indicator Order]), 1, [Index Size], 2, [Index Density], 3, [Index Digital], 4, [Index Growth], 5, [Index Income])))
```

**City Bars Title**: Title of the indicator chart.

```dax
"Strengths and gaps: " & [City In View]
```

**City Part Text**: Public fact linked to the chosen part of the illustrative city.

```dax
VAR c = [City In View]
RETURN SWITCH(SELECTEDVALUE('City Zone'[Part Key], "all"),
"warehouse", "A model store needs " & FORMAT([Break-even Orders], "#,0") & " orders a day to cover its own costs. This is an estimate from 2024 broker costs, not a figure for " & c & ".",
"residential", c & " had " & FORMAT([View Population] / 100000, "#,0.0") & " lakh urban residents and " & FORMAT([View Density], "#,0") & " people per sq km in Census 2011.",
"commercial", "Income per person in " & [View State] & " was ₹" & FORMAT([View Income], "#,0") & " in 2024-25. This is the state average. No city figure is published.",
"routes", "Last-mile delivery is about ₹" & FORMAT([Sim Delivery], "0.0") & " per order in the store model. Dense cities allow shorter routes, but no route data is public.",
"expansion", c & " scores " & FORMAT([View Score], "0.0") & " of 100 and ranks " & FORMAT([View Rank], "0") & " of 30. Class: " & [View Tier] & ". The score picks where to test, not where to sign.",
"Choose a part of the model to see the public indicator behind it.")
```


## 15 Weather intelligence

**WX City**: Main city of the weather page.

```dax
SELECTEDVALUE('Weather Pick'[Weather city], "Chennai")
```

**WX City B**: First comparison city.

```dax
VAR b = SELECTEDVALUE('Compare 1'[First comparison])
RETURN IF(b <> [WX City], b)
```

**WX City C**: Second comparison city.

```dax
VAR c = SELECTEDVALUE('Compare 2'[Second comparison])
RETURN IF(c <> [WX City] && c <> COALESCE([WX City B], ""), c)
```

**WX Now**: Time of the last API reply, IST.

```dax
MAXX(ALL(LiveCurrent), LiveCurrent[Fetched At])
```

**WX From**: Start of the time range.

```dax
[WX Now] + SELECTEDVALUE('Time Range'[From Day], -2)
```

**WX To**: End of the time range.

```dax
[WX Now] + SELECTEDVALUE('Time Range'[To Day], 2)
```

**WX Last Hour**: Newest hour that has already passed.

```dax
CALCULATE(MAX(LiveHourly[Hour]), REMOVEFILTERS(LiveHourly), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimDate), LiveHourly[Period] = "Past")
```

**WX In Range**: 1 when the hour is inside the time range.

```dax
VAR h = MAX(LiveHourly[Hour])
RETURN IF(h >= [WX From] - 1 / 24 && h <= [WX To], 1)
```

**WX City Past**: Past hours of the weather model.

```dax
VAR c = [WX City]
RETURN IF([WX In Range] = 1 && NOT ISBLANK(c), CALCULATE(AVERAGE(LiveHourly[Temperature C]), REMOVEFILTERS(DimCity), LiveHourly[City] = c, KEEPFILTERS(LiveHourly[Period] = "Past")))
```

**WX City Forecast**: Forecast hours. Starts at the newest past hour so that the lines join.

```dax
VAR c = [WX City]
VAR h = MAX(LiveHourly[Hour])
RETURN IF([WX In Range] = 1 && NOT ISBLANK(c) && [WX To] > [WX Now] && h >= [WX Last Hour], CALCULATE(AVERAGE(LiveHourly[Temperature C]), REMOVEFILTERS(DimCity), LiveHourly[City] = c))
```

**WX B Past**: Past hours of the weather model.

```dax
VAR c = [WX City B]
RETURN IF([WX In Range] = 1 && NOT ISBLANK(c), CALCULATE(AVERAGE(LiveHourly[Temperature C]), REMOVEFILTERS(DimCity), LiveHourly[City] = c, KEEPFILTERS(LiveHourly[Period] = "Past")))
```

**WX B Forecast**: Forecast hours. Starts at the newest past hour so that the lines join.

```dax
VAR c = [WX City B]
VAR h = MAX(LiveHourly[Hour])
RETURN IF([WX In Range] = 1 && NOT ISBLANK(c) && [WX To] > [WX Now] && h >= [WX Last Hour], CALCULATE(AVERAGE(LiveHourly[Temperature C]), REMOVEFILTERS(DimCity), LiveHourly[City] = c))
```

**WX C Past**: Past hours of the weather model.

```dax
VAR c = [WX City C]
RETURN IF([WX In Range] = 1 && NOT ISBLANK(c), CALCULATE(AVERAGE(LiveHourly[Temperature C]), REMOVEFILTERS(DimCity), LiveHourly[City] = c, KEEPFILTERS(LiveHourly[Period] = "Past")))
```

**WX C Forecast**: Forecast hours. Starts at the newest past hour so that the lines join.

```dax
VAR c = [WX City C]
VAR h = MAX(LiveHourly[Hour])
RETURN IF([WX In Range] = 1 && NOT ISBLANK(c) && [WX To] > [WX Now] && h >= [WX Last Hour], CALCULATE(AVERAGE(LiveHourly[Temperature C]), REMOVEFILTERS(DimCity), LiveHourly[City] = c))
```

**WX High**: Highest hourly temperature in the time range.

```dax
VAR c = [WX City]
VAR lo = [WX From] - 1 / 24
VAR hi = [WX To]
VAR t = FILTER(CALCULATETABLE(SUMMARIZE(LiveHourly, LiveHourly[Hour], LiveHourly[Temperature C], LiveHourly[Period]), REMOVEFILTERS(LiveHourly), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimDate), LiveHourly[City] = c), LiveHourly[Hour] >= lo && LiveHourly[Hour] <= hi)
RETURN MAXX(t, LiveHourly[Temperature C])
```

**WX Low**: Lowest hourly temperature in the time range.

```dax
VAR c = [WX City]
VAR lo = [WX From] - 1 / 24
VAR hi = [WX To]
VAR t = FILTER(CALCULATETABLE(SUMMARIZE(LiveHourly, LiveHourly[Hour], LiveHourly[Temperature C], LiveHourly[Period]), REMOVEFILTERS(LiveHourly), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimDate), LiveHourly[City] = c), LiveHourly[Hour] >= lo && LiveHourly[Hour] <= hi)
RETURN MINX(t, LiveHourly[Temperature C])
```

**WX High Hour**: Hour of the highest temperature.

```dax
VAR c = [WX City]
VAR lo = [WX From] - 1 / 24
VAR hi = [WX To]
VAR t = FILTER(CALCULATETABLE(SUMMARIZE(LiveHourly, LiveHourly[Hour], LiveHourly[Temperature C], LiveHourly[Period]), REMOVEFILTERS(LiveHourly), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimDate), LiveHourly[City] = c), LiveHourly[Hour] >= lo && LiveHourly[Hour] <= hi)
VAR v = MAXX(t, LiveHourly[Temperature C])
RETURN MINX(FILTER(t, LiveHourly[Temperature C] = v), LiveHourly[Hour])
```

**WX High Point**: Marker on the chart.

```dax
IF(MAX(LiveHourly[Hour]) = [WX High Hour], [WX High])
```

**WX High Note**: When it happens.

```dax
VAR h = [WX High Hour]
RETURN IF(ISBLANK(h), "No data", FORMAT(h, "d MMM, h AM/PM") & IF(h > [WX Now], ", forecast", ""))
```

**WX Low Hour**: Hour of the lowest temperature.

```dax
VAR c = [WX City]
VAR lo = [WX From] - 1 / 24
VAR hi = [WX To]
VAR t = FILTER(CALCULATETABLE(SUMMARIZE(LiveHourly, LiveHourly[Hour], LiveHourly[Temperature C], LiveHourly[Period]), REMOVEFILTERS(LiveHourly), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimDate), LiveHourly[City] = c), LiveHourly[Hour] >= lo && LiveHourly[Hour] <= hi)
VAR v = MINX(t, LiveHourly[Temperature C])
RETURN MINX(FILTER(t, LiveHourly[Temperature C] = v), LiveHourly[Hour])
```

**WX Low Point**: Marker on the chart.

```dax
IF(MAX(LiveHourly[Hour]) = [WX Low Hour], [WX Low])
```

**WX Low Note**: When it happens.

```dax
VAR h = [WX Low Hour]
RETURN IF(ISBLANK(h), "No data", FORMAT(h, "d MMM, h AM/PM") & IF(h > [WX Now], ", forecast", ""))
```

**WX Axis Low**: Lower end of the temperature axis. Leaves room for the label of the lowest point.

```dax
VAR a = [WX City]
VAR b = COALESCE([WX City B], a)
VAR c = COALESCE([WX City C], a)
VAR lo = [WX From] - 1 / 24
VAR hi = [WX To]
VAR v = CALCULATE(MIN(LiveHourly[Temperature C]), REMOVEFILTERS(LiveHourly), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimDate), LiveHourly[City] IN {a, b, c}, LiveHourly[Hour] >= lo && LiveHourly[Hour] <= hi)
RETURN FLOOR(v - 1.5, 1)
```

**WX Axis High**: Upper end of the temperature axis.

```dax
VAR a = [WX City]
VAR b = COALESCE([WX City B], a)
VAR c = COALESCE([WX City C], a)
VAR lo = [WX From] - 1 / 24
VAR hi = [WX To]
VAR v = CALCULATE(MAX(LiveHourly[Temperature C]), REMOVEFILTERS(LiveHourly), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimDate), LiveHourly[City] IN {a, b, c}, LiveHourly[Hour] >= lo && LiveHourly[Hour] <= hi)
RETURN CEILING(v + 1.5, 1)
```

**WX Now Point**: Marker at the newest past hour.

```dax
IF(MAX(LiveHourly[Hour]) = [WX Last Hour], COALESCE([WX City Past], [WX City Forecast]))
```

**WX Temperature**: Temperature of the main city at the last API reply.

```dax
VAR c = [WX City]
RETURN CALCULATE([Temperature], ALL(DimCity), DimCity[City] = c)
```

**WX Humidity**: Humidity of the main city at the last API reply.

```dax
VAR c = [WX City]
RETURN CALCULATE([Humidity], ALL(DimCity), DimCity[City] = c)
```

**WX Rain**: Rain Last 24h of the main city at the last API reply.

```dax
VAR c = [WX City]
RETURN CALCULATE([Rain Last 24h], ALL(DimCity), DimCity[City] = c)
```

**WX Wind**: Wind of the main city at the last API reply.

```dax
VAR c = [WX City]
RETURN CALCULATE([Wind], ALL(DimCity), DimCity[City] = c)
```

**WX Feels**: Feels Like of the main city at the last API reply.

```dax
VAR c = [WX City]
RETURN CALCULATE([Feels Like], ALL(DimCity), DimCity[City] = c)
```

**WX Feels Note**: Apparent temperature.

```dax
IF(ISBLANK([WX Feels]), "No reading", "Feels like " & FORMAT([WX Feels], "0.0") & "°C")
```

**WX Read Note**: Time of the current reading.

```dax
VAR c = [WX City]
VAR o = CALCULATE(MAX(LiveCurrent[Observed At]), ALL(DimCity), DimCity[City] = c)
RETURN IF(ISBLANK(o), "No reading", "Reading at " & FORMAT(o, "h:mm AM/PM") & " IST")
```

**WX Title**: Title of the temperature chart.

```dax
IF(COUNTROWS(ALLSELECTED('Weather Pick')) > 1 && ISFILTERED('Weather Pick'[Weather city]), "Choose one city. Showing ", "Hourly temperature trends: ") & [WX City] & IF(NOT ISBLANK([WX City B]), " against " & [WX City B]) & IF(NOT ISBLANK([WX City C]), IF(ISBLANK([WX City B]), " against ", " and ") & [WX City C])
```

**WX Legend**: Legend of the temperature chart.

```dax
VAR a = [WX City] VAR b = [WX City B] VAR c = [WX City C]
VAR w = 34 + 7.4 * LEN(a)
VAR wb = IF(ISBLANK(b), 0, 34 + 7.4 * LEN(b))
VAR wc = IF(ISBLANK(c), 0, 34 + 7.4 * LEN(c))
RETURN "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 820 22' font-family='Segoe UI, sans-serif' font-size='13' fill='#D9E0DA'><line x1='2' x2='22' y1='11' y2='11' stroke='#FF7816' stroke-width='4' stroke-linecap='round'/><text x='28' y='15.5'>" & a & "</text>"
    & IF(wb > 0, "<line x1='" & w + 2 & "' x2='" & w + 22 & "' y1='11' y2='11' stroke='#55D6A5' stroke-width='4' stroke-linecap='round'/><text x='" & w + 28 & "' y='15.5'>" & b & "</text>", "")
    & IF(wc > 0, "<line x1='" & w + wb + 2 & "' x2='" & w + wb + 22 & "' y1='11' y2='11' stroke='#B79AE8' stroke-width='4' stroke-linecap='round'/><text x='" & w + wb + 28 & "' y='15.5'>" & c & "</text>", "")
    & "<g transform='translate(" & w + wb + wc + 14 & " 0)' fill='#B9C8C1'><line x1='0' x2='22' y1='11' y2='11' stroke='#B9C8C1' stroke-width='3'/><text x='28' y='15.5'>Past hours</text><line x1='112' x2='134' y1='11' y2='11' stroke='#B9C8C1' stroke-width='3' stroke-dasharray='5 4'/><text x='140' y='15.5'>Forecast</text><circle cx='216' cy='11' r='5' fill='#FF726F'/><text x='226' y='15.5'>High</text><circle cx='272' cy='11' r='5' fill='#5FB4D8'/><text x='282' y='15.5'>Low</text><circle cx='324' cy='11' r='5' fill='#F7F8F5'
-- shortened here, full text in measures.py
```

**WX Rain Past**: Model rain in past hours.

```dax
VAR c = [WX City]
RETURN CALCULATE(SUM(LiveHourly[Rain mm]), REMOVEFILTERS(DimCity), LiveHourly[City] = c, LiveHourly[Period] = "Past")
```

**WX Rain Forecast**: Forecast rain.

```dax
VAR c = [WX City]
RETURN CALCULATE(SUM(LiveHourly[Rain mm]), REMOVEFILTERS(DimCity), LiveHourly[City] = c, LiveHourly[Period] = "Forecast")
```

**WX Rain Title**: Title of the rain chart.

```dax
"Daily rain in " & [WX City] & " (mm)"
```

**All Past**: Past hours, for the seven city panels.

```dax
IF([WX In Range] = 1, CALCULATE([Hourly Temperature], KEEPFILTERS(LiveHourly[Period] = "Past")))
```

**All Forecast**: Forecast hours, for the seven city panels.

```dax
IF([WX In Range] = 1 && [WX To] > [WX Now] && MAX(LiveHourly[Hour]) >= [WX Last Hour], [Hourly Temperature])
```

**All High**: Highest hourly temperature of each city in the time range.

```dax
VAR lo = [WX From] - 1 / 24
VAR hi = [WX To]
RETURN CALCULATE(MAX(LiveHourly[Temperature C]), KEEPFILTERS(LiveHourly[Hour] >= lo && LiveHourly[Hour] <= hi))
```

**All Low**: Lowest hourly temperature of each city in the time range.

```dax
VAR lo = [WX From] - 1 / 24
VAR hi = [WX To]
RETURN CALCULATE(MIN(LiveHourly[Temperature C]), KEEPFILTERS(LiveHourly[Hour] >= lo && LiveHourly[Hour] <= hi))
```

**WX Tooltip**: Tooltip for one hour of the weather model. Without an hour it shows a labelled preview of the newest past hour.

```dax
VAR hovered = HASONEVALUE(LiveHourly[Hour])
VAR h = IF(hovered, MAX(LiveHourly[Hour]), [WX Last Hour])
VAR c = COALESCE(SELECTEDVALUE(DimCity[City]), [WX City])
VAR te = CALCULATE(AVERAGE(LiveHourly[Temperature C]), REMOVEFILTERS(LiveHourly), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimDate), LiveHourly[City] = c, LiveHourly[Hour] = h)
VAR hu = CALCULATE(AVERAGE(LiveHourly[Humidity Pct]), REMOVEFILTERS(LiveHourly), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimDate), LiveHourly[City] = c, LiveHourly[Hour] = h)
VAR ra = CALCULATE(SUM(LiveHourly[Rain mm]), REMOVEFILTERS(LiveHourly), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimDate), LiveHourly[City] = c, LiveHourly[Hour] = h)
VAR wi = CALCULATE(AVERAGE(LiveHourly[Wind kmh]), REMOVEFILTERS(LiveHourly), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimDate), LiveHourly[City] = c, LiveHourly[Hour] = h)
VAR fc = CALCULATE(MAX(LiveHourly[Period]), REMOVEFILTERS(LiveHourly), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimDate), LiveHourly[City] = c, LiveHourly[Hour] = h) = "Forecast"
VAR b = IF(ISFILTERED(DimCity[City]), BLANK(), [WX City B]) VAR d = IF(ISFILTERED(DimCity[City]), BLANK(), [WX City C])
VAR tb = CALCULATE(AVERAGE(LiveHourly[Temperature C]), REMOVEFILTERS(LiveHourly), REMOVEFILTERS(DimCity), REMOVEFILTERS(DimDate), LiveHourly[City] = b, LiveHourly[Hour] = h)
VAR td = CALCULATE(AVERAGE(LiveHourly[Temperature C]), REMOVEFILTERS(LiveHourly), REMOVEF
-- shortened here, full text in measures.py
```

