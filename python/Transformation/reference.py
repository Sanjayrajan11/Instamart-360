"""Reference data: companies, quarters and metric definitions."""
from __future__ import annotations

import calendar
import datetime as dt

COMPANIES = [
    (1, "Swiggy Instamart", "Instamart", "GOV and NOV", "GOV is gross of discounts. NOV is GOV less all discounts.", "#FC8019", 1),
    (2, "Blinkit (Eternal)", "Blinkit", "NOV", "GOV stopped after Q1FY26. NOV is net of discounts.", "#F5C518", 2),
    (3, "Zepto", "Zepto", "NRV", "Goods net of discounts plus fees, subscription and advertising income, including taxes.", "#A78BFA", 3),
]

METRICS = [
    ("orders", "Orders", "million", "Completed orders in the quarter.", "Higher"),
    ("order_value_gov", "Gross order value (GOV)", "Rs crore", "Order value at MRP before discounts, plus delivery, packaging and user fees and taxes.", "Higher"),
    ("order_value_nov", "Net order value (NOV)", "Rs crore", "GOV less all platform and partner funded discounts.", "Higher"),
    ("order_value_nrv", "Net receipt value (NRV)", "Rs crore", "Zepto measure: goods net of discounts plus fees, subscription and advertising income, including taxes.", "Higher"),
    ("nov_pct_of_gov", "NOV as % of GOV", "%", "Share of gross order value left after discounts.", "Higher"),
    ("revenue", "Revenue", "Rs crore", "Segment revenue from operations. Blinkit moved to owned inventory in FY26, so its revenue now includes goods sold.", "Higher"),
    ("take_rate_pct_of_gov", "Revenue realisation", "%", "Revenue divided by GOV.", "Higher"),
    ("contribution_margin", "Contribution", "Rs crore", "Contribution margin % multiplied by GOV. Rounded percentages limit precision to about Rs 5 crore.", "Higher"),
    ("contribution_margin_pct", "Contribution margin", "%", "Company-reported contribution as % of GOV (Instamart) or NOV (Blinkit).", "Higher"),
    ("contribution_per_order", "Contribution per order", "Rs", "Contribution divided by orders.", "Higher"),
    ("adj_ebitda", "Adjusted EBITDA", "Rs crore", "Company-defined adjusted EBITDA of the quick commerce business.", "Higher"),
    ("adj_ebitda_pct_of_order_value", "Adjusted EBITDA margin", "%", "Adjusted EBITDA divided by GOV (Instamart), NOV (Blinkit) or NRV (Zepto).", "Higher"),
    ("adj_ebitda_pct_of_nov", "Adjusted EBITDA % of NOV", "%", "Adjusted EBITDA divided by NOV.", "Higher"),
    ("adj_ebitda_per_order", "Adjusted EBITDA per order", "Rs", "Adjusted EBITDA divided by orders.", "Higher"),
    ("net_loss", "Net loss", "Rs crore", "Restated loss for the period (Zepto offer document).", "Higher"),
    ("aov_gross", "Average order value (gross)", "Rs", "GOV divided by orders.", "Higher"),
    ("aov_net", "Average order value (net)", "Rs", "NOV or NRV divided by orders.", "Higher"),
    ("revenue_per_order", "Revenue per order", "Rs", "Revenue divided by orders.", "Higher"),
    ("dark_stores_end", "Active dark stores", "count", "Active dark stores at quarter end.", "Higher"),
    ("store_area", "Dark store area", "million sq ft", "Active dark store area at quarter end.", "Context"),
    ("avg_store_size", "Average store size", "sq ft", "Area divided by stores at quarter end.", "Context"),
    ("orders_per_store_per_day", "Orders per store per day", "count", "Company basis for Instamart and Zepto. Blinkit is derived from orders, days and average stores.", "Higher"),
    ("orders_per_day", "Orders per day", "count", "Average daily orders.", "Higher"),
    ("mtu", "Monthly transacting users", "million", "Average monthly transacting users (Instamart).", "Higher"),
    ("mtc", "Monthly transacting customers", "million", "Average monthly transacting customers (Blinkit).", "Higher"),
    ("atu", "Annual transacting users", "million", "Users with at least one order in the last twelve months (Zepto). Not comparable with monthly users.", "Higher"),
]


def quarter(label: str) -> dict:
    """Q2FY27 is July to September 2026: Indian fiscal years start in April."""
    q, fy = int(label[1]), int(label[4:])
    month = {1: 4, 2: 7, 3: 10, 4: 1}[q]
    year = 2000 + fy - (0 if q == 4 else 1)
    start = dt.date(year, month, 1)
    end = dt.date(year, month + 2, calendar.monthrange(year, month + 2)[1])
    return {
        "quarter_key": 200000 + fy * 100 + q if fy < 100 else 0, "fiscal_quarter": label, "quarter_label": f"Q{q} FY{fy}",
        "fiscal_year": f"FY{fy}", "quarter_no": q, "quarter_start": start.isoformat(), "quarter_end": end.isoformat(),
        "days_in_quarter": (end - start).days + 1, "quarter_index": fy * 4 + q,
    }
