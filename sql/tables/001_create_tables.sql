-- Instamart 360 star schema. Runs unchanged on SQLite 3.24+ and PostgreSQL 12+.
CREATE TABLE IF NOT EXISTS dim_company (
  company_key INTEGER PRIMARY KEY, company TEXT NOT NULL UNIQUE, short_name TEXT NOT NULL,
  order_value_basis TEXT NOT NULL, basis_note TEXT NOT NULL, colour TEXT NOT NULL, sort_order INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS dim_quarter (
  quarter_key INTEGER PRIMARY KEY, fiscal_quarter TEXT NOT NULL UNIQUE, quarter_label TEXT NOT NULL,
  fiscal_year TEXT NOT NULL, quarter_no INTEGER NOT NULL CHECK (quarter_no BETWEEN 1 AND 4),
  quarter_start TEXT NOT NULL, quarter_end TEXT NOT NULL, days_in_quarter INTEGER NOT NULL, quarter_index INTEGER NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS dim_metric (
  metric_key INTEGER PRIMARY KEY, metric TEXT NOT NULL UNIQUE, display_name TEXT NOT NULL, unit TEXT NOT NULL,
  definition TEXT NOT NULL, good_direction TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS dim_source (
  source_id TEXT PRIMARY KEY, publisher TEXT NOT NULL, title TEXT NOT NULL, source_type TEXT NOT NULL,
  published TEXT NOT NULL, url TEXT NOT NULL, authority TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS dim_city (
  city TEXT PRIMARY KEY, state TEXT NOT NULL, latitude DOUBLE PRECISION NOT NULL, longitude DOUBLE PRECISION NOT NULL,
  ua_population_2011 INTEGER NOT NULL, ua_population_2001 INTEGER NOT NULL, ua_growth_pct_2001_2011 DOUBLE PRECISION NOT NULL,
  district_population_2011 INTEGER NOT NULL, district_area_sqkm DOUBLE PRECISION NOT NULL, district_density_per_sqkm DOUBLE PRECISION NOT NULL,
  area_basis TEXT NOT NULL, district_households_2011 INTEGER NOT NULL, urban_household_pct DOUBLE PRECISION NOT NULL,
  internet_household_pct DOUBLE PRECISION NOT NULL, car_household_pct DOUBLE PRECISION NOT NULL,
  state_nsdp_per_capita_2024_25 DOUBLE PRECISION NOT NULL, weather_city INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS fact_company_quarterly (
  company_key INTEGER NOT NULL REFERENCES dim_company(company_key),
  quarter_key INTEGER NOT NULL REFERENCES dim_quarter(quarter_key),
  metric_key INTEGER NOT NULL REFERENCES dim_metric(metric_key),
  value DOUBLE PRECISION NOT NULL, classification TEXT NOT NULL, source_ids TEXT NOT NULL, note TEXT, loaded_at TEXT NOT NULL,
  PRIMARY KEY (company_key, quarter_key, metric_key));
CREATE TABLE IF NOT EXISTS fact_cost_benchmark (
  benchmark_id INTEGER PRIMARY KEY, item TEXT NOT NULL, value DOUBLE PRECISION, low DOUBLE PRECISION, high DOUBLE PRECISION,
  unit TEXT NOT NULL, basis_and_date TEXT NOT NULL, use_in_model TEXT, source_ids TEXT NOT NULL, label TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS fact_metric_audit (
  company_key INTEGER NOT NULL REFERENCES dim_company(company_key),
  quarter_key INTEGER NOT NULL REFERENCES dim_quarter(quarter_key),
  metric_key INTEGER NOT NULL REFERENCES dim_metric(metric_key),
  dataset_value DOUBLE PRECISION, check_value DOUBLE PRECISION, difference DOUBLE PRECISION, check_method TEXT NOT NULL,
  status TEXT NOT NULL, source_id TEXT, page_ref TEXT, url TEXT, checked_on TEXT NOT NULL,
  PRIMARY KEY (company_key, quarter_key, metric_key));
CREATE TABLE IF NOT EXISTS fact_weather_hourly (
  city TEXT NOT NULL REFERENCES dim_city(city), observed_at TEXT NOT NULL, temperature_c DOUBLE PRECISION,
  precipitation_mm DOUBLE PRECISION, wind_kmh DOUBLE PRECISION, weather_code INTEGER, fetched_at TEXT NOT NULL, source_id TEXT NOT NULL,
  PRIMARY KEY (city, observed_at));
CREATE TABLE IF NOT EXISTS fact_holiday (
  holiday_date TEXT NOT NULL, holiday TEXT NOT NULL, day_name TEXT NOT NULL, authority TEXT NOT NULL, source_id TEXT NOT NULL,
  PRIMARY KEY (holiday_date, holiday));
CREATE TABLE IF NOT EXISTS etl_run (
  run_id TEXT PRIMARY KEY, started_at TEXT NOT NULL, finished_at TEXT, duration_seconds DOUBLE PRECISION, status TEXT NOT NULL,
  host TEXT NOT NULL, database_kind TEXT NOT NULL, rows_written INTEGER, message TEXT);
CREATE TABLE IF NOT EXISTS etl_step (
  run_id TEXT NOT NULL REFERENCES etl_run(run_id), step_no INTEGER NOT NULL, step TEXT NOT NULL, status TEXT NOT NULL,
  started_at TEXT NOT NULL, duration_seconds DOUBLE PRECISION, rows_written INTEGER, attempts INTEGER NOT NULL, message TEXT,
  PRIMARY KEY (run_id, step_no));
CREATE TABLE IF NOT EXISTS dq_result (
  run_id TEXT NOT NULL REFERENCES etl_run(run_id), check_id TEXT NOT NULL, dimension TEXT NOT NULL, description TEXT NOT NULL,
  records_checked INTEGER NOT NULL, exceptions INTEGER NOT NULL, status TEXT NOT NULL, detail TEXT,
  PRIMARY KEY (run_id, check_id));
CREATE INDEX IF NOT EXISTS ix_fact_metric_quarter ON fact_company_quarterly (metric_key, quarter_key);
CREATE INDEX IF NOT EXISTS ix_weather_time ON fact_weather_hourly (observed_at);
CREATE INDEX IF NOT EXISTS ix_step_status ON etl_step (status);
