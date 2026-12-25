# Instamart 360°

**Orders grew 13.8% in a quarter, and the loss grew too. This Power BI project finds out why.**

It reads the public filings of Swiggy, Eternal and Zepto, checks every company figure, and models what one Instamart dark store needs to break even.

![Instamart 360 executive overview](screenshots/01_Executive_Overview.jpg)

Independent portfolio project by Sanjay ([Sanjayrajan11](https://github.com/Sanjayrajan11)). Not affiliated with Swiggy, Eternal or Zepto.

## The business problem

Swiggy Instamart handled 130.3 million orders in Q2 FY27 (July to September 2026) and still lost ₹895 crore at adjusted EBITDA level. The figures that explain this sit in separate quarterly letters, and each company defines order value in its own way. Nobody publishes the cost of one store.

## Objectives and key questions

| Question | Where it is answered |
|---|---|
| What moved the loss this quarter? | Overview, Financial Analytics |
| What does one order cost, and which part of the store drives it? | Store Economics |
| What must change for a store to break even? | Profit Simulator |
| Who performs better on measures that can be compared? | Competitors |
| Where should demand be tested first? | Expansion, City Matrix, City Explorer |
| Can these numbers be trusted? | Data Health |

## What it found

- **About 90% of the loss sits below contribution.** Contribution was about -₹92 crore. The other ₹803 crore covers costs that Swiggy does not split out for Instamart.
- **Estimate: a store needs 1,386 orders a day to cover its own costs.** Swiggy reported 1,192.
- **Estimate: basket value matters most.** A 10% bigger basket adds ₹3.58 lakh a month per store. A 10% lower delivery cost adds ₹1.57 lakh.
- **Fast expansion came with quieter stores.** Instamart added 316 net stores in Q4 FY25. Orders per store fell from 1,236 to 985 a day within two quarters and are now back to 1,192.

## What I would recommend

1. Test basket bundles in matched stores. Pass mark: basket up ₹50 while orders stay above 1,072 a day.
2. Test delivery batching next. Pass mark: ₹39.60 per order with no more late orders.
3. Open a store only where a demand test supports more than 1,386 orders a day.

## The report

| Store Economics: choose a cost and its zone lights up | Profit Simulator: eight scenarios and 12 inputs |
|---|---|
| ![Dark store with the delivery zone lit](screenshots/12_Interactive_Warehouse.jpg) | ![Profit simulator](screenshots/04_Profit_Simulator.jpg) |

| City Matrix: density against income for 30 cities | Weather: past hours and forecast for seven cities |
|---|---|
| ![City opportunity matrix](screenshots/07_City_Opportunity_Matrix.jpg) | ![Weather intelligence](screenshots/09_Weather_Intelligence.jpg) |

| Competitors: Instamart, Blinkit and Zepto | Data Health: logs, checks and sources |
|---|---|
| ![Competitor intelligence](screenshots/05_Competitor_Intelligence.jpg) | ![Data health](screenshots/10_Data_Health.jpg) |

All 16 pictures are in [screenshots](screenshots). A nine-slide summary is in [presentation](presentation).

## How the profit simulator works

A scenario sets the starting values, and a slider replaces one of them. The model then works out:

- revenue per order = basket × revenue share of order value
- contribution per order = revenue less delivery, supply chain, packaging and wastage
- break-even orders = monthly fixed cost ÷ (30 × contribution per order)

| Case | Break-even orders a day | Monthly result per store |
|---|---|---|
| Base | 1,386 | -₹1,40,145 |
| Combined: ₹50 more basket and 10% lower delivery cost | 940 | +₹2,70,192 |

These are model results from 2024 broker cost estimates. They do not describe a real store.

## Architecture

![Data architecture](documentation/data_architecture.png)

| Layer | Tools |
|---|---|
| Extraction, audit and tests | Python, pandas, requests, pdfplumber, pytest |
| Storage | SQLite by default. PostgreSQL with one environment variable |
| Analysis | SQL views with window functions, 300 DAX measures, a calculation group, 17 what-if parameters |
| Report | Power BI project files (PBIP), 15 pages, custom Obsidian Emerald theme, original Blender renders |

**Python** loads each value by company, quarter and metric, compares it with the figure read from the filing, and logs every step. **SQL** holds the star schema and the views for growth, rank and running totals. **DAX** adds up orders and revenue, takes the newest quarter for store counts, and weights averages and ratios.

## Data sources

| Source | Used for |
|---|---|
| Swiggy shareholder letters, Q4 FY25 to Q2 FY27 | Instamart figures |
| Eternal shareholder letters: Q1 FY26, Q1 FY27 and Q2 FY27 | Blinkit figures |
| Zepto draft abridged prospectus, June 2026 | Zepto figures to Q4 FY26 |
| JM Financial, February 2024 | Store cost estimates, based on Blinkit |
| Census 2011 and state income 2024-25, from published copies | City score |
| [Open-Meteo](https://open-meteo.com/) (CC BY 4.0) | Weather, fetched at each refresh |
| [DataMeet](https://github.com/datameet/maps) (CC BY 4.0) | Map outline |

The full register with links is in [dim_source.csv](data/processed/dim_source.csv). The filings themselves are not copied here.

**Traceable is not the same as verified.** Every figure names its source. Of the 474 company figures, 316 match a company document and 158 were recalculated from their inputs. City data and store costs were not checked against an original. See the [verification report](documentation/dictionaries/Source_Verification_Report.md).

## Automation

- One command runs the pipeline: load, audit, weather, eight quality checks, publish.
- An optional Windows task stores hourly weather for seven cities. A second run adds no repeated rows.
- The task does not refresh an open report. Scheduled report refresh needs Power BI Service, a work or school account and a gateway, so it is not part of this project.

## Test results

| Test | Result |
|---|---|
| DAX against a separate Python calculation | 28 of 28 checks, 0 mismatches |
| Automated Python tests | 23 of 23 |
| Refreshes in a row on the final report | 41 of 41 |
| Refresh with no weather service | Company figures load, and the page says the weather is missing |
| Page opening on the author's laptop | 1.3 to 1.8 seconds |

Open items are listed in the [QA report](documentation/QA_Report.md).

## Limits

- The store costs are the weakest part. They are broker estimates from February 2024 for Blinkit.
- The store model leaves out discounts, new store losses, marketing and overhead. It does not reconcile to Swiggy's reported contribution.
- City indicators come mainly from Census 2011, and income is a state average. They show where to test, not where to open.
- The 3D store, pipeline and city are pre-rendered pictures with fixed cameras. The city is fictional.

## Run it

**Just look:** download [Instamart_360_Final.pbix](powerbi/Instamart_360_Final.pbix) and open it in Power BI Desktop. The data is inside. To refresh, use the project files below.

**Run the full project** (Windows, Python 3.10 or newer, Power BI Desktop):

1. Download or clone the repository.
2. In `automation\scheduler`, run `1_setup_environment.bat`, then `2_run_pipeline.bat`.
3. Run `8_connect_report.bat`. It points the report at your folder.
4. Open `powerbi\Instamart_360.pbip` and select **Refresh**. Choose **Anonymous** for the weather service.

The [setup guide](documentation/Project_Setup_Guide.md) covers problems and PostgreSQL. The [refresh guide](documentation/Refresh_and_Automation_Guide.md) covers new quarters and the hourly task.

## Folders

| Folder | Contents |
|---|---|
| `powerbi` | Report, semantic model, theme and the scripts that build them |
| `data` | Raw input, sources with page numbers, and the files the report reads |
| `sql` | Tables, views, questions and validation queries |
| `python` | Pipeline, audit, simulator and automation |
| `automation` | Windows .bat files and settings |
| `tests` | Python tests and the DAX validation query |
| `documentation` | Requirements, technical design, dictionaries, QA and guides |
| `assets`, `screenshots`, `presentation` | Pictures, 3D sources and slides |

## Author

Sanjay, 2026 graduate in Computer Science (AI and ML), Chennai Institute of Technology. GitHub: [Sanjayrajan11](https://github.com/Sanjayrajan11).
