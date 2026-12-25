"""Data quality checks. Every result is counted from the database, never assumed."""
from __future__ import annotations

import pandas as pd

from Automation.db import query

CHECKS = [
    ("DQ01", "Uniqueness", "One value per company, quarter and metric", "SELECT COUNT(*) FROM fact_company_quarterly",
     "SELECT COUNT(*) FROM (SELECT 1 AS x FROM fact_company_quarterly GROUP BY company_key, quarter_key, metric_key HAVING COUNT(*)>1) t"),
    ("DQ02", "Validity", "Volume, revenue, store and area values are positive", "SELECT COUNT(*) FROM fact_company_quarterly f JOIN dim_metric m ON m.metric_key=f.metric_key WHERE m.metric IN ('orders','revenue','dark_stores_end','store_area')",
     "SELECT COUNT(*) FROM fact_company_quarterly f JOIN dim_metric m ON m.metric_key=f.metric_key WHERE m.metric IN ('orders','revenue','dark_stores_end','store_area') AND f.value<=0"),
    ("DQ03", "Consistency", "Instamart GOV agrees with orders x AOV within 1%", "SELECT COUNT(*) FROM vw_company_wide WHERE short_name='Instamart' AND gov_cr IS NOT NULL",
     "SELECT COUNT(*) FROM vw_company_wide v JOIN dim_quarter q ON q.quarter_key=v.quarter_key JOIN fact_company_quarterly a ON a.quarter_key=v.quarter_key AND a.company_key=1 JOIN dim_metric m ON m.metric_key=a.metric_key AND m.metric='aov_gross' WHERE v.short_name='Instamart' AND ABS(v.gov_cr - v.orders_mn*a.value/10) > 0.01*v.gov_cr"),
    ("DQ04", "Accuracy", "Values that disagree with the official or recalculated figure", "SELECT COUNT(*) FROM fact_metric_audit", "SELECT COUNT(*) FROM fact_metric_audit WHERE status='MISMATCH'"),
    ("DQ05", "Traceability", "Every fact cites a listed source or its inputs", "SELECT COUNT(*) FROM fact_company_quarterly",
     "SELECT COUNT(*) FROM fact_company_quarterly WHERE source_ids IS NULL OR source_ids=''"),
    ("DQ06", "Completeness", "Core Instamart metrics present in each of the last 8 quarters", "SELECT 8*6",
     "SELECT 8*6 - COUNT(*) FROM fact_company_quarterly f JOIN dim_metric m ON m.metric_key=f.metric_key JOIN dim_quarter q ON q.quarter_key=f.quarter_key WHERE f.company_key=1 AND m.metric IN ('orders','order_value_gov','revenue','adj_ebitda','dark_stores_end','orders_per_store_per_day') AND q.quarter_index > (SELECT MAX(quarter_index)-8 FROM dim_quarter)"),
    ("DQ07", "Verification", "Values with no independent check available", "SELECT COUNT(*) FROM fact_metric_audit", "SELECT COUNT(*) FROM fact_metric_audit WHERE status='NOT VERIFIED'"),
    ("DQ08", "Verification", "Values confirmed only by a secondary source", "SELECT COUNT(*) FROM fact_metric_audit", "SELECT COUNT(*) FROM fact_metric_audit WHERE status='SECONDARY ONLY'"),
]
WARN_ONLY = {"DQ07", "DQ08"}


def run_checks(engine, run_id: str) -> pd.DataFrame:
    rows = []
    one = lambda sql: int(query(engine, sql).iloc[0, 0])
    for cid, dim, desc, total_sql, bad_sql in CHECKS:
        total, bad = one(total_sql), one(bad_sql)
        status = "PASS" if bad == 0 else ("WARN" if cid in WARN_ONLY else "FAIL")
        rows.append((run_id, cid, dim, desc, total, bad, status, None))
    return pd.DataFrame(rows, columns=["run_id", "check_id", "dimension", "description", "records_checked", "exceptions", "status", "detail"])
