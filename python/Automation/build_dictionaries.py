"""Writes the data dictionary and measure dictionary from the live definitions, so they never drift from the model."""
import json
from pathlib import Path
from Automation import config, db

def run():
    bim = json.loads((config.ROOT / "powerbi/Instamart_360.SemanticModel/model.bim").read_text(encoding="utf-8"))["model"]
    out = config.ROOT / "documentation/dictionaries"; out.mkdir(parents=True, exist_ok=True)
    e = db.connect(db_url := config.database_url(config.load()))
    m = db.query(e, "SELECT metric, display_name, unit, definition FROM dim_metric ORDER BY metric_key")
    n = db.query(e, "SELECT m.metric, f.classification, COUNT(*) AS n FROM fact_company_quarterly f JOIN dim_metric m ON m.metric_key=f.metric_key GROUP BY m.metric, f.classification")
    L = ["# KPI dictionary", "", "Company metrics held in the database. The last column counts values by evidence class.", "", "| Metric | Unit | Definition | Evidence in the data |", "|---|---|---|---|"]
    for r in m.itertuples():
        ev = ", ".join(f"{x.n} {x.classification.lower()}" for x in n[n.metric == r.metric].itertuples()) or "none loaded"
        L.append(f"| {r.display_name} | {r.unit} | {r.definition} | {ev} |")
    L += ["", "## Scenario assumptions", "", "User-controlled values. The baseline comes from the latest filing or a broker benchmark.", "", "| Input | Baseline | Evidence |", "|---|---|---|",
          "| Basket value | ₹708 | Reported, Q2FY27 |", "| Orders per store a day | 1,192 | Reported, Q2FY27 |", "| Realisation rate | 14.15% | Derived: ₹1,306 Cr ÷ ₹9,230 Cr |", "| Store area | 4,202 sq ft | Derived: 5.21 mn sq ft ÷ 1,240 stores |", "| Delivery cost | ₹44 per order | External benchmark (JM Financial, 3QFY24 Blinkit) |", "| Supply chain | ₹19 per order | External benchmark |", "| Packaging and support | ₹13 per order | External benchmark, includes normal wastage |", "| Staff and salary | 25 at ₹17,500 | External benchmark |", "| Rent and utilities | ₹95 and ₹40 per sq ft | External benchmark |"]
    (out / "KPI_Dictionary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    ms = bim["tables"][0]["measures"]; L = ["# DAX measure dictionary", "", f"{len(ms)} measures, grouped by display folder. Generated from the semantic model.", ""]; last = None
    for x in ms:
        if x["displayFolder"] != last: last = x["displayFolder"]; L += ["", f"## {last.replace(chr(92), ' / ')}", ""]
        ex = x["expression"]; ex = "\n".join(ex) if isinstance(ex, list) else ex
        L += [f"**{x['name']}**: {x['description']}", "", "```dax", ex if len(ex) < 1400 else ex[:1400] + "\n-- shortened here, full text in measures.py", "```", ""]
    (out / "Measure_Dictionary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    L = ["# Data dictionary", "", "Tables in the Power BI model. Hidden columns support sorting, joins and calculations.", ""]
    for t in bim["tables"][1:]:
        s = t["partitions"][0]["source"]; kind = {"m": "Power Query", "calculated": "DAX calculated table", "calculationGroup": "Calculation group"}[s["type"]]
        L += [f"## {t['name']}", "", f"Loaded by: {kind}", "", "| Column | Type | Visible |", "|---|---|---|"] + [f"| {c['name']} | {c['dataType']} | {'no' if c.get('isHidden') else 'yes'} |" for c in t["columns"]] + [""]
    L += ["## Relationships", "", "| From (many) | To (one) |", "|---|---|"] + [f"| {r['fromTable']}[{r['fromColumn']}] | {r['toTable']}[{r['toColumn']}] |" for r in bim["relationships"]]
    (out / "Data_Dictionary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("dictionaries written:", len(ms), "measures,", len(bim["tables"]) - 1, "tables")

if __name__ == "__main__":
    run()
