-- Views that Power BI reads with DirectQuery. Column names match the report model.
CREATE OR REPLACE VIEW instamart.vw_live_current AS
SELECT city                                        AS "City",
       observed_at AT TIME ZONE 'Asia/Kolkata'     AS "Observed At",
       temperature_c                               AS "Temperature C",
       feels_like_c                                AS "Feels Like C",
       humidity_pct                                AS "Humidity Pct",
       rain_mm                                     AS "Rain Now mm",
       weather_code                                AS "Weather Code",
       wind_kmh                                    AS "Wind kmh",
       date_trunc('second', ingested_at AT TIME ZONE 'Asia/Kolkata') AS "Fetched At"
FROM instamart.weather_current;

-- Seven past days and the forecast, one row for each city and hour.
-- A forecast hour stays a forecast until an ingestion has stored it as a past hour
CREATE OR REPLACE VIEW instamart.vw_live_hourly AS
WITH bounds AS (
  SELECT (date_trunc('day', now() AT TIME ZONE 'Asia/Kolkata') - interval '7 days') AT TIME ZONE 'Asia/Kolkata' AS first_hour
), joined AS (
  SELECT h.city, h.hour_at, h.temperature_c, h.rain_mm, h.humidity_pct, h.wind_kmh, 'Past' AS period
  FROM instamart.weather_history h, bounds b WHERE h.hour_at >= b.first_hour
  UNION ALL
  SELECT f.city, f.hour_at, f.temperature_c, f.rain_mm, f.humidity_pct, f.wind_kmh, 'Forecast' AS period
  FROM instamart.weather_forecast f
  WHERE NOT EXISTS (SELECT 1 FROM instamart.weather_history h WHERE h.city = f.city AND h.hour_at = f.hour_at)
)
SELECT city                                                     AS "City",
       hour_at AT TIME ZONE 'Asia/Kolkata'                      AS "Hour",
       date_trunc('day', hour_at AT TIME ZONE 'Asia/Kolkata')   AS "Date",
       temperature_c                                            AS "Temperature C",
       rain_mm                                                  AS "Rain mm",
       humidity_pct                                             AS "Humidity Pct",
       wind_kmh                                                 AS "Wind kmh",
       period                                                   AS "Period"
FROM joined;

-- One row that says how fresh the data is, worked out at the moment of the query
CREATE OR REPLACE VIEW instamart.vw_pipeline_status AS
WITH ok AS (
  SELECT max(finished_at) AS at FROM instamart.weather_ingestion_log WHERE status = 'SUCCESS'
), last_run AS (
  SELECT * FROM instamart.weather_ingestion_log ORDER BY finished_at DESC, run_id DESC LIMIT 1
), cur AS (
  SELECT max(observed_at) AS observed_at, max(ingested_at) AS ingested_at, max(updated_at) AS updated_at, count(*) AS cities FROM instamart.weather_current
)
SELECT 1                                                                              AS "Status Key",
       date_trunc('second', cur.observed_at AT TIME ZONE 'Asia/Kolkata')              AS "Observed At",
       date_trunc('second', cur.ingested_at AT TIME ZONE 'Asia/Kolkata')              AS "Ingested At",
       date_trunc('second', cur.updated_at AT TIME ZONE 'Asia/Kolkata')               AS "Database Updated At",
       date_trunc('second', clock_timestamp() AT TIME ZONE 'Asia/Kolkata')            AS "Queried At",
       date_trunc('second', last_run.finished_at AT TIME ZONE 'Asia/Kolkata')         AS "Last Attempt At",
       last_run.status                                                                AS "Last Attempt Status",
       (SELECT count(*) FROM instamart.weather_ingestion_log l WHERE l.status = 'FAILED' AND l.finished_at > coalesce(ok.at, '-infinity'::timestamptz))::integer AS "Failures Since Success",
       (SELECT count(*) FROM instamart.weather_ingestion_log l WHERE l.status = 'FAILED' AND l.finished_at > now() - interval '24 hours')::integer AS "Failures 24h",
       (SELECT count(*) FROM instamart.weather_ingestion_log l WHERE l.status = 'SUCCESS' AND l.finished_at > now() - interval '24 hours')::integer AS "Successes 24h",
       cur.cities::integer                                                            AS "Cities",
       (SELECT count(*) FROM instamart.weather_history)::integer                      AS "History Rows",
       round((extract(epoch FROM (clock_timestamp() - cur.ingested_at)) / 60)::numeric, 1)::double precision AS "Age Minutes",
       CASE WHEN cur.ingested_at IS NULL THEN 'No data'
            WHEN clock_timestamp() - cur.ingested_at > interval '40 minutes' THEN 'Stale'
            WHEN last_run.status = 'FAILED' THEN 'Last attempt failed'
            ELSE 'Fresh' END                                                          AS "Freshness"
FROM cur CROSS JOIN ok LEFT JOIN last_run ON true;
