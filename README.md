# INSTAMART 360°

### Quick Commerce Intelligence & Competitive Analytics

An independent end-to-end analytics project exploring dark store profitability, competitive performance, market expansion and automated weather intelligence.

![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=flat-square) ![DAX](https://img.shields.io/badge/DAX-E66C37?style=flat-square) ![Power Query](https://img.shields.io/badge/Power%20Query-217346?style=flat-square) ![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white) ![SQL](https://img.shields.io/badge/SQL-336791?style=flat-square) ![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white) ![REST API](https://img.shields.io/badge/REST%20API-0A7E5C?style=flat-square) ![ETL](https://img.shields.io/badge/ETL-6B5B95?style=flat-square) ![DirectQuery](https://img.shields.io/badge/DirectQuery-C85F0A?style=flat-square)

![Executive overview of the Instamart 360 report](screenshots/01_Executive_Overview.jpg)

| Look at it | Read about it | Run it |
|---|---|---|
| **[Download the dashboard (PBIX, 4 MB)](https://github.com/Sanjayrajan11/Instamart-360/releases/download/v1.1.0/Instamart_360_Portfolio_v1.1.0.pbix)** | [Executive report (PDF)](https://github.com/Sanjayrajan11/Instamart-360/releases/download/v1.1.0/Instamart_360_Executive_Report.pdf) | [Installation guide](documentation/Project_Setup_Guide.md) |
| [Screenshots](screenshots) | [Presentation (PDF)](https://github.com/Sanjayrajan11/Instamart-360/releases/download/v1.1.0/Instamart_360_Presentation.pdf) | [Live architecture setup](documentation/Live_Weather_Guide.md) |
| | [Technical documentation](documentation/Technical_Design.md) | [Refresh guide](documentation/Refresh_and_Automation_Guide.md) |

The dashboard opens in the free Power BI Desktop for Windows. It needs no login, no database and no refresh. Its weather is a snapshot, marked with its real time.

Independent portfolio project by Sanjay ([Sanjayrajan11](https://github.com/Sanjayrajan11)). Built on public filings. Not affiliated with Swiggy, Eternal or Zepto.

## 1. Executive Summary

Swiggy Instamart handled 130.3 million orders in Q2 FY27 (July to September 2026), 13.8% more than the quarter before. Its adjusted EBITDA loss still grew, from ₹778 crore to ₹895 crore.

This project reads the public filings of Swiggy, Eternal and Zepto, checks every company figure, and models what one dark store needs to break even. The main advice: **test bigger baskets before opening more stores.**

## 2. Business Problem

The figures that explain the loss sit in separate quarterly letters, and each company defines order value in its own way. Nobody publishes the cost of one store. So a decision maker cannot easily see whether to open stores, raise the basket or cut delivery cost.

## 3. Key Business Questions

| Question | Page that answers it |
|---|---|
| What moved the loss this quarter? | Overview, Financial Analytics |
| What does one order cost, and which part of the store drives it? | Store Economics |
| What must change for a store to break even? | Profit Simulator |
| Who performs better on measures that can be compared? | Competitors |
| Where should demand be tested first? | Expansion, City Matrix, City Explorer |
| Can these numbers be trusted? | Data Health |

## 4. Key Insights

- **About 90% of the loss sits below contribution.** Contribution was about -₹92 crore. The other ₹803 crore covers costs that Swiggy does not split out for Instamart.
- **Estimate: a store needs 1,386 orders a day to cover its own costs.** Swiggy reported 1,192.
- **Estimate: basket value matters most.** A 10% bigger basket adds ₹3.58 lakh a month per store. A 10% lower delivery cost adds ₹1.57 lakh.
- **Fast expansion came with quieter stores.** Instamart added 316 net stores in Q4 FY25. Orders per store fell from 1,236 to 985 a day within two quarters and are now back to 1,192.

## 5. Dashboard Preview

| Store Economics: choose a cost and its zone lights up | Profit Simulator: eight scenarios and 12 inputs |
|---|---|
| ![Dark store with the delivery zone lit](screenshots/12_Interactive_Warehouse.jpg) | ![Profit simulator](screenshots/04_Profit_Simulator.jpg) |

| Competitors: Instamart, Blinkit and Zepto | City Matrix: density against income for 30 cities |
|---|---|
| ![Competitor intelligence](screenshots/05_Competitor_Intelligence.jpg) | ![City opportunity matrix](screenshots/07_City_Opportunity_Matrix.jpg) |

| Weather, Live edition: read from PostgreSQL | Data Health: logs, checks and sources |
|---|---|
| ![Weather intelligence in the Live edition](screenshots/09_Weather_Intelligence.jpg) | ![Data health](screenshots/10_Data_Health.jpg) |

| Expansion: a public data score for 30 cities |
|---|
| ![Expansion intelligence](screenshots/06_Expansion_Intelligence.jpg) |

All pictures are in [screenshots](screenshots). They are unedited captures of the running report.

## 6. Business Recommendations

1. Test basket bundles in matched stores. Pass mark: basket up ₹50 while orders stay above 1,072 a day.
2. Test delivery batching next. Pass mark: ₹39.60 per order with no more late orders.
3. Open a store only where a demand test supports more than 1,386 orders a day.

The pass marks come from a model with 2024 cost estimates. Replace those with real store costs before using them.

## 7. Project Architecture

![Two data paths: imported company figures and live weather](documentation/live_architecture.png)

Company figures change once a quarter, so they are imported. Weather changes every 15 minutes, so the Live edition reads it straight from PostgreSQL.

| | Portfolio edition | Live edition |
|---|---|---|
| File | [PBIX download](https://github.com/Sanjayrajan11/Instamart-360/releases/download/v1.1.0/Instamart_360_Portfolio_v1.1.0.pbix), `powerbi/Instamart_360.pbip` | `powerbi/Instamart_360_Live.pbip` |
| Weather | Snapshot with its time | From PostgreSQL, every 15 minutes while a weather page is open |
| Opens without a login | Yes | No, it needs your own local database |

## 8. Technology Stack

| Layer | Tools |
|---|---|
| Extraction, audit and tests | Python, pandas, requests, pdfplumber, pytest |
| Storage | SQLite for the project data, PostgreSQL for live weather |
| Analysis | SQL views with window functions, 306 DAX measures, a calculation group, 17 what-if parameters |
| Report | Power BI project files (PBIP), Power Query, Import and DirectQuery, 15 pages, original Blender renders |
| Automation | Windows Task Scheduler, Open-Meteo REST API |

## 9. Data Sources

| Source | Used for |
|---|---|
| Swiggy shareholder letters, Q4 FY25 to Q2 FY27 | Instamart figures |
| Eternal shareholder letters: Q1 FY26, Q1 FY27 and Q2 FY27 | Blinkit figures |
| Zepto draft abridged prospectus, June 2026 | Zepto figures to Q4 FY26 |
| JM Financial, February 2024 | Store cost estimates, based on Blinkit |
| Census 2011 and state income 2024-25, from published copies | City score |
| [Open-Meteo](https://open-meteo.com/) (CC BY 4.0) | Weather |
| [DataMeet](https://github.com/datameet/maps) (CC BY 4.0) | Map outline |

**Traceable is not the same as verified.** Every figure names its source. Of the 474 company figures, 316 match a company document and 158 were recalculated from their inputs. City data and store costs were not checked against an original.

The register with links is in [dim_source.csv](data/processed/dim_source.csv), and the checks are in the [verification report](documentation/dictionaries/Source_Verification_Report.md). The filings themselves are not copied here.

## 10. Data Modelling

A star schema: one fact row for each company, quarter and metric, with filters that run from dimension to fact only. Each row keeps its source and evidence class.

<details>
<summary>How the model avoids wrong totals</summary>

| Kind of metric | Over several quarters |
|---|---|
| Orders, order value, revenue, contribution, adjusted EBITDA | Added |
| Store count | Newest quarter |
| Averages, margins and results per order | Weighted |
| Anything else | Blank |

The Portfolio model has 64 tables, the Live model 65. Both have 306 measures and 13 relationships. The live weather tables join the imported city table across two sources, so measures never rely on the city table being part of the same query.

</details>

## 11. SQL Analysis

[SQL files](sql): table definitions, views for growth, rank and running totals, business questions and validation queries. The live weather database has its own [schema](sql/postgresql/100_weather_schema.sql) and [report views](sql/postgresql/110_report_views.sql).

<details>
<summary>What the PostgreSQL part does</summary>

- Primary keys on city and hour, so a repeated run never adds a second row.
- Check constraints that refuse impossible weather values.
- One transaction for each run. A reader sees the old rows or the new rows, never a mix.
- Two logins: one may write weather, the other may only read three views.
- A status view that works out freshness at the moment of the query.

</details>

## 12. Python Data Pipeline

One command loads the figures, compares each with the filing, runs eight quality checks and publishes the files that the report reads.

```
cd python
python -m Automation.run_pipeline
```

<details>
<summary>Safety features</summary>

- Upserts by primary key, a run lock, and files that are replaced in one move.
- A bounded number of attempts for each request, with growing pauses.
- A mismatch with a filing is flagged. Nothing is corrected silently.
- Every step is logged with its rows, time and message.

</details>

## 13. DAX Calculations

306 measures with descriptions, listed in the [measure dictionary](documentation/dictionaries/Measure_Dictionary.md). The [KPI dictionary](documentation/dictionaries/KPI_Dictionary.md) explains the business terms.

<details>
<summary>Example: break-even orders</summary>

Break-even orders a day = monthly fixed cost ÷ (30 × contribution per order), rounded up. When contribution is zero or negative the measure is blank, and the page says "Not possible" in place of an error.

</details>

## 14. Dark Store Profitability Simulator

A scenario sets the starting values, and a slider replaces one of them.

| Case | Break-even orders a day | Monthly result per store |
|---|---|---|
| Base: ₹708 basket, ₹44 delivery | 1,386 | -₹1,40,145 |
| Combined: ₹758 basket, ₹39.60 delivery | 940 | +₹2,70,192 |

These are model results from 2024 broker cost estimates. They do not describe a real store.

## 15. Competitor Benchmarking

Q4 FY26 is the last quarter that all three companies report.

| Measure | Instamart | Blinkit | Zepto |
|---|---|---|---|
| Orders, million | 112.6 | 273.9 | 210.0 |
| Orders per store a day | 1,093 | 1,425 | 2,140 |
| Adjusted EBITDA per order, ₹ | -76.2 | 1.4 | -59.4 |

Order value is defined differently by each company, so compare direction and not decimals. Market share is not shown, because no complete market total exists.

## 16. City Expansion Intelligence

A score from 0 to 100 for 30 large cities, from population, density, internet homes, growth and state income. You can change the weights. Delhi, Chennai and Mumbai lead with the default weights.

It shows where to test demand. It does not show where Instamart sells, because Swiggy does not publish that.

## 17. Automated Weather Intelligence

Current weather, a seven-day history and a forecast for Chennai, Bengaluru, Hyderabad, Delhi, Mumbai, Kolkata and Pune. A simple index turns rain, wind and heat into a risk level. It describes the weather, not Instamart delays.

The values are weather model output from Open-Meteo, not station readings.

## 18. Automatic Refresh Architecture

In the Live edition nobody has to press Refresh for weather:

1. A Windows task runs a Python script every 15 minutes, with no window.
2. The script checks the answer and stores it in PostgreSQL.
3. The open weather page asks the database again every 15 minutes.

| What | How it updates |
|---|---|
| Weather in the Live edition | Automatic, on the page that is open |
| Weather in the Portfolio edition | Snapshot. It never changes by itself |
| Company figures, costs and city data | By hand, once a quarter |

The page shows five times apart: weather model, API reply, database update, visual query and the end of the financial period. If nothing was stored for 40 minutes, it says "Old data".

The measured cycles are in the [refresh validation report](documentation/Refresh_Validation_Report.md). To build it on your computer, follow the [live setup guide](documentation/Live_Weather_Guide.md).

## 19. Testing and Validation

| Test | Result |
|---|---|
| DAX against a separate Python calculation, in both editions | 28 of 28 checks, 0 mismatches |
| Automated Python tests | 46 of 46 |
| Failure tests: service down, timeout, wrong answers, missing city, broken transaction, lost connection, stale data, database down | All passed, in a temporary database |
| Automatic updates with no click | 3 of 3 cycles seen, on 26 December 2026 |
| Refreshes in a row, Live edition | 21 of 21 |

The [QA report](documentation/QA_Report.md) also lists the open items and what was not tested.

## 20. Installation and Setup

**Just look:** download the [dashboard](https://github.com/Sanjayrajan11/Instamart-360/releases/download/v1.1.0/Instamart_360_Portfolio_v1.1.0.pbix) and open it in Power BI Desktop.

**Run the project** (Windows, Python 3.10 or newer, Power BI Desktop):

1. Download or clone the repository.
2. In `automation\scheduler`, run `1_setup_environment.bat`, then `2_run_pipeline.bat`.
3. Run `8_connect_report.bat`. It points the reports at your folder.
4. Open `powerbi\Instamart_360.pbip` and select **Refresh**. Choose **Anonymous** for the weather service.

**Add live weather** (PostgreSQL 14 or newer): run `9_setup_postgresql.bat`, then open `powerbi\Instamart_360_Live.pbip`. Passwords are typed in that window and kept in Windows Credential Manager, never in a file.

## 21. Project Structure

| Folder | Contents |
|---|---|
| `powerbi` | Both report projects, the theme and the scripts that build them |
| `data` | Raw input, sources with page numbers, and the files the report reads |
| `sql` | Tables, views, questions, validation queries and the PostgreSQL schema |
| `python` | Extraction, transformation, analysis and automation |
| `automation` | Windows .bat files and settings |
| `tests` | Python tests and the DAX validation query |
| `documentation` | Requirements, design, dictionaries, QA and guides |
| `assets`, `screenshots`, `presentation` | Pictures, 3D sources and slides |

## 22. Limitations

- Store costs are the weakest part. They are broker estimates from February 2024 for Blinkit.
- The store model leaves out discounts, new store losses, marketing and overhead. It does not reconcile to Swiggy's reported contribution.
- City indicators come mainly from Census 2011, and income is a state average.
- Live weather needs a computer that is on, online and signed in, with Power BI Desktop open on a weather page.
- Power BI Desktop now and then stops a refresh with a false "cyclic reference" error. It happened in development and was not seen again after two fixes, but the fault is inside Power BI.
- Nothing here was published to Power BI Service.
- The 3D store, pipeline and city are pre-rendered pictures. The city is fictional.

**Licence:** the code, report design and documents written for this project are under the [MIT licence](LICENSE). It does not cover company names, filings, broker estimates or other third-party material, which belong to their owners. Weather (Open-Meteo) and map data (DataMeet) are used under CC BY 4.0.

## 23. Author

Sanjay, 2026 graduate in Computer Science (AI and ML), Chennai Institute of Technology. Looking for entry-level Business Analyst and Data Analyst roles in India.

GitHub: [Sanjayrajan11](https://github.com/Sanjayrajan11)
