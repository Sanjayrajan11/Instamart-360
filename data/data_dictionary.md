# Data files

Python writes these files. Power BI reads the ones in `processed`. Column details are in the [full data dictionary](../documentation/dictionaries/Data_Dictionary.md).

| File in `processed` | One row is |
|---|---|
| `fact_company_quarterly.csv` | One value for a company, quarter and metric, with class and source. 474 rows |
| `fact_metric_audit.csv` | The check of one company value: compared figure, difference, status, page |
| `fact_weather_hourly.csv` | One hour of modelled weather for one of seven cities |
| `fact_cost_benchmark.csv` | One store cost or space figure from research |
| `fact_holiday.csv` | One gazetted holiday in 2027 |
| `dim_company.csv`, `dim_metric.csv`, `dim_quarter.csv`, `dim_source.csv` | One company, metric, quarter or source |
| `dim_city.csv` | One of 30 cities with its public indicators |
| `etl_run.csv`, `etl_step.csv`, `dq_result.csv` | One pipeline run, one step, one quality check |

| Folder | Contents |
|---|---|
| `raw` | The first collection of quarterly values and cost benchmarks |
| `sources` | Figures read from filings with page and link, plus city indicators and holidays |
| `cleaned` | The quarterly table after the letters replaced older values |

**Classes.** "Officially reported" means printed in a filing. "Derived from reported" means calculated from printed figures. Store costs are broker estimates.

**Licences.** Weather: Open-Meteo, CC BY 4.0. Map outline: DataMeet, CC BY 4.0. Company figures are facts taken from public filings, which stay the property of their publishers.
