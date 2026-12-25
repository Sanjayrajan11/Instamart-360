"""Turns the raw workbook extracts into clean, keyed tables."""
from __future__ import annotations

import datetime as dt

import pandas as pd

from Automation import config
from Transformation.reference import COMPANIES, METRICS, quarter

I, B, Z = "Swiggy Instamart", "Blinkit (Eternal)", "Zepto"


def read_raw() -> dict[str, pd.DataFrame]:
    r = lambda p: pd.read_csv(p, encoding="utf-8-sig")
    return {
        "facts": r(config.RAW / "quarterly_long.csv"), "costs": r(config.RAW / "cost_benchmarks.csv"),
        "sources": r(config.RAW / "sources.csv"), "sources_added": r(config.SOURCES / "sources_added.csv"),
        "official": r(config.SOURCES / "official_extract.csv"), "cities": r(config.SOURCES / "city_indicators.csv"),
        "holidays": r(config.SOURCES / "holidays_2027.csv"),
    }


def dimensions(raw: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    company = pd.DataFrame(COMPANIES, columns=["company_key", "company", "short_name", "order_value_basis", "basis_note", "colour", "sort_order"])
    metric = pd.DataFrame(METRICS, columns=["metric", "display_name", "unit", "definition", "good_direction"])
    metric.insert(0, "metric_key", range(1, len(metric) + 1))
    labels = sorted(set(raw["facts"].fiscal_quarter), key=lambda x: quarter(x)["quarter_index"])
    s = pd.concat([raw["sources"], raw["sources_added"]]).rename(columns={"company": "publisher", "type": "source_type"})
    s["published"] = s["published"].astype(str)
    official = ("Company", "Regulator", "Government order", "Public API")
    s["authority"] = ["Official" if str(t).startswith(official) else "Secondary" for t in s.source_type]
    return {"dim_company": company, "dim_metric": metric, "dim_quarter": pd.DataFrame([quarter(q) for q in labels]), "dim_source": s, "dim_city": raw["cities"]}


def facts(raw: dict[str, pd.DataFrame], dims: dict[str, pd.DataFrame], loaded_at: str) -> pd.DataFrame:
    """Applies the audit findings, adds the discount series and keys every row."""
    f = raw["facts"].copy()
    q2 = (f.company == I) & (f.metric == "revenue") & (f.fiscal_quarter == "Q2FY27")
    # The workbook cited news for Q2FY27 revenue. Swiggy's own segment note prints the same number.
    f.loc[q2, ["value_type", "source_ids", "note"]] = ["reported", "S1;S6", "Confirmed in the segment note of the Q2FY27 letter"]
    share = raw["official"].query("metric == 'nov_pct_of_gov'")
    extra = pd.DataFrame({"company": I, "fiscal_quarter": share.fiscal_quarter, "metric": "nov_pct_of_gov", "value": share.official_value,
                          "value_type": "reported", "source_ids": share.source_id, "note": "Printed as a whole percentage"})
    have = set(f[(f.company == I) & (f.metric == "order_value_nov")].fiscal_quarter)
    gov = f[(f.company == I) & (f.metric == "order_value_gov")].set_index("fiscal_quarter")["value"]
    nov = [(q, round(gov[q] * v / 100), s) for q, v, s in zip(share.fiscal_quarter, share.official_value, share.source_id) if q not in have]
    extra2 = pd.DataFrame({"company": I, "fiscal_quarter": [n[0] for n in nov], "metric": "order_value_nov", "value": [n[1] for n in nov],
                           "value_type": "derived", "source_ids": [n[2] for n in nov], "note": "GOV x reported NOV share, rounded share gives about 0.7% precision"})
    f = pd.concat([f, extra, extra2], ignore_index=True)
    f = apply_letters(f, raw["official"], dims["dim_quarter"])
    names = {"reported": "Officially reported", "derived": "Derived from reported", "secondary": "External secondary source"}
    out = pd.DataFrame({
        "company_key": f.company.map(dims["dim_company"].set_index("company").company_key),
        "quarter_key": f.fiscal_quarter.map(dims["dim_quarter"].set_index("fiscal_quarter").quarter_key),
        "metric_key": f.metric.map(dims["dim_metric"].set_index("metric").metric_key),
        "value": pd.to_numeric(f.value, errors="coerce"), "classification": f.value_type.map(names),
        "source_ids": f.source_ids, "note": f.note, "loaded_at": loaded_at})
    bad = out[["company_key", "quarter_key", "metric_key", "value", "classification"]].isna().any(axis=1)
    if bad.any():
        raise ValueError(f"{int(bad.sum())} fact rows have an unknown company, quarter, metric, value or type")
    return out.astype({"company_key": int, "quarter_key": int, "metric_key": int})


def apply_letters(f: pd.DataFrame, official: pd.DataFrame, quarters: pd.DataFrame) -> pd.DataFrame:
    """Puts the figures of Eternal's own KPI tables in place of tracker values, and adds quarters that the workbook left blank.

    The workbook is never edited. Each change is written into the note of the row that it affects.
    """
    keys = ["company", "fiscal_quarter", "metric"]
    letters = official[(official.company == B) & (official.authority == "Official")]
    f = f.set_index(keys, drop=False)
    new = []
    for r in letters.itertuples():
        k, v = (r.company, r.fiscal_quarter, r.metric), float(r.official_value)
        if k in f.index:
            old = float(f.loc[k, "value"])
            note = f.loc[k, "note"] if f.loc[k, "value_type"] == "reported" else None
            if abs(old - v) > 1e-9:
                note = f"Corrected from {old:g} to {v:g}, the figure in the company letter"
            f.loc[[k], ["value", "value_type", "source_ids", "note"]] = [v, "reported", r.source_id, note]
        else:
            new.append((*k, v, "reported", r.source_id, "Added from the KPI table of the company letter"))
    f = pd.concat([f.reset_index(drop=True), pd.DataFrame(new, columns=[*keys, "value", "value_type", "source_ids", "note"])], ignore_index=True)
    # two derived measures for the added quarters, with the same formulas as the workbook
    w = f[f.company == B].pivot(index="fiscal_quarter", columns="metric", values="value")
    q = quarters.sort_values("quarter_index")
    days, prev = dict(zip(q.fiscal_quarter, q.days_in_quarter)), dict(zip(q.fiscal_quarter[1:], q.fiscal_quarter[:-1]))
    have, add = set(map(tuple, f[keys].values)), []
    for name, r in w.iterrows():
        if (B, name, "adj_ebitda_per_order") not in have and pd.notna(r.orders):
            add.append((B, name, "adj_ebitda_per_order", round(10 * r.adj_ebitda / r.orders, 1), "derived", "see inputs", "adj_ebitda / orders"))
        p = prev.get(name)
        if (B, name, "orders_per_store_per_day") not in have and pd.notna(r.orders) and p in w.index and pd.notna(w.loc[p, "dark_stores_end"]):
            rate = r.orders * 1e6 / days[name] / ((r.dark_stores_end + w.loc[p, "dark_stores_end"]) / 2)
            add.append((B, name, "orders_per_store_per_day", round(rate), "derived", "see inputs", "orders / days / avg(opening, closing stores); not the same method as Swiggy's"))
    return pd.concat([f, pd.DataFrame(add, columns=[*keys, "value", "value_type", "source_ids", "note"])], ignore_index=True)


def costs(raw: dict[str, pd.DataFrame]) -> pd.DataFrame:
    c = raw["costs"].copy()
    c.insert(0, "benchmark_id", range(1, len(c) + 1))
    return c


def recompute(wide: pd.DataFrame, days: dict[str, int], previous: dict[str, str]) -> pd.DataFrame:
    """Independent recalculation of every derived metric from its inputs."""
    rows = []

    def put(c, q, m, v):
        if v is not None and pd.notna(v):
            rows.append((c, q, m, float(v)))

    for (c, q), r in wide.iterrows():
        g = lambda m: r[m] if m in r and pd.notna(r[m]) else None
        base = {I: g("order_value_gov"), B: g("order_value_nov") or g("order_value_gov"), Z: g("order_value_nrv")}[c]
        net = {I: g("order_value_nov"), B: g("order_value_nov"), Z: g("order_value_nrv")}[c]
        o, e, rev, st, ar = g("orders"), g("adj_ebitda"), g("revenue"), g("dark_stores_end"), g("store_area")
        if c == I and o and g("aov_gross"): put(c, q, "order_value_gov", o * g("aov_gross") / 10)
        if c == I and base and g("nov_pct_of_gov"): put(c, q, "order_value_nov", base * g("nov_pct_of_gov") / 100)
        if net and o: put(c, q, "aov_net", net * 10 / o)
        if e is not None and base: put(c, q, "adj_ebitda_pct_of_order_value", 100 * e / base)
        if e is not None and net and c == I: put(c, q, "adj_ebitda_pct_of_nov", 100 * e / net)
        if e is not None and o: put(c, q, "adj_ebitda_per_order", 10 * e / o)
        if rev and o: put(c, q, "revenue_per_order", 10 * rev / o)
        if rev and base and c == I: put(c, q, "take_rate_pct_of_gov", 100 * rev / base)
        if c == Z and o: put(c, q, "orders_per_day", o * 1e6 / days[q])
        if ar and st: put(c, q, "avg_store_size", ar * 1e6 / st)
        cm = g("contribution_margin_pct")
        if cm is not None and base and c == I:
            put(c, q, "contribution_margin", base * cm / 100)
            if o: put(c, q, "contribution_per_order", base * cm / 10 / o)
        p = previous.get(q)
        if c == B and o and st and p and (c, p) in wide.index and pd.notna(wide.loc[(c, p)].get("dark_stores_end")):
            put(c, q, "orders_per_store_per_day", o * 1e6 / days[q] / ((st + wide.loc[(c, p)]["dark_stores_end"]) / 2))
        elif c == I and o and st and p and (c, p) in wide.index:
            put(c, q, "orders_per_store_per_day", o * 1e6 / days[q] / ((st + wide.loc[(c, p)]["dark_stores_end"]) / 2))
    return pd.DataFrame(rows, columns=["company", "fiscal_quarter", "metric", "recalculated"])


TOLERANCE = {"contribution_margin": 6, "contribution_per_order": 0.7, "order_value_nov": 45, "order_value_gov": 25, "orders_per_store_per_day": 45}


def audit(raw, dims, fact: pd.DataFrame, checked_on: str) -> pd.DataFrame:
    """Compares each stored value with the official figure, or with a recalculation when it is derived."""
    d = fact.merge(dims["dim_company"][["company_key", "company"]]).merge(dims["dim_quarter"][["quarter_key", "fiscal_quarter", "days_in_quarter", "quarter_index"]]).merge(dims["dim_metric"][["metric_key", "metric"]])
    off = raw["official"].drop_duplicates(["company", "fiscal_quarter", "metric"])
    d = d.merge(off, on=["company", "fiscal_quarter", "metric"], how="left")
    wide = d.pivot(index=["company", "fiscal_quarter"], columns="metric", values="value")
    qs = dims["dim_quarter"].sort_values("quarter_index")
    prev = dict(zip(qs.fiscal_quarter[1:], qs.fiscal_quarter[:-1]))
    d = d.merge(recompute(wide, dict(zip(qs.fiscal_quarter, qs.days_in_quarter)), prev), on=["company", "fiscal_quarter", "metric"], how="left")
    rows = []
    for r in d.itertuples():
        if pd.notna(r.official_value):
            ref, tol = r.official_value, max(0.6, abs(r.official_value) * 0.006)
            method = "Compared with company document" if r.authority == "Official" else "Compared with secondary source"
            ok = "VERIFIED" if r.authority == "Official" else "SECONDARY ONLY"
            src, page, url = r.source_id, r.page_ref, r.url
        elif pd.notna(r.recalculated):
            ref, tol = r.recalculated, max(TOLERANCE.get(r.metric, 0.6), abs(r.recalculated) * 0.006)
            method, ok, src, page, url = "Recalculated from inputs", "RECALCULATED", None, None, None
        else:
            rows.append((r.company_key, r.quarter_key, r.metric_key, r.value, None, None, "No independent value available", "NOT VERIFIED", None, None, None, checked_on))
            continue
        diff = round(r.value - ref, 4)
        rows.append((r.company_key, r.quarter_key, r.metric_key, r.value, round(ref, 4), diff, method, ok if abs(diff) <= tol else "MISMATCH", src, page, url, checked_on))
    return pd.DataFrame(rows, columns=["company_key", "quarter_key", "metric_key", "dataset_value", "check_value", "difference", "check_method", "status", "source_id", "page_ref", "url", "checked_on"])


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
