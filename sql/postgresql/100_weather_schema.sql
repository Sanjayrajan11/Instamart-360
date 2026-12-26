-- PostgreSQL schema for the live weather edition. Safe to run again: nothing is dropped.
-- Times are stored as timestamptz. The report views show them in India time.
CREATE SCHEMA IF NOT EXISTS instamart;

CREATE TABLE IF NOT EXISTS instamart.weather_city (
  city       text PRIMARY KEY,
  latitude   double precision NOT NULL CHECK (latitude BETWEEN -90 AND 90),
  longitude  double precision NOT NULL CHECK (longitude BETWEEN -180 AND 180)
);

-- One row for each ingestion attempt that reached the database
CREATE TABLE IF NOT EXISTS instamart.weather_ingestion_log (
  run_id         text PRIMARY KEY,
  started_at     timestamptz NOT NULL,
  finished_at    timestamptz NOT NULL,
  status         text NOT NULL CHECK (status IN ('SUCCESS', 'FAILED')),
  api_attempts   integer NOT NULL DEFAULT 0,
  api_seconds    double precision,
  rows_inserted  integer NOT NULL DEFAULT 0,
  rows_updated   integer NOT NULL DEFAULT 0,
  source_time    timestamptz,
  message        text
);
CREATE INDEX IF NOT EXISTS ix_weather_log_time ON instamart.weather_ingestion_log (finished_at DESC);

CREATE TABLE IF NOT EXISTS instamart.weather_current (
  city           text PRIMARY KEY REFERENCES instamart.weather_city (city),
  observed_at    timestamptz NOT NULL,
  temperature_c  double precision NOT NULL CHECK (temperature_c BETWEEN -60 AND 60),
  feels_like_c   double precision,
  humidity_pct   double precision CHECK (humidity_pct BETWEEN 0 AND 100),
  rain_mm        double precision CHECK (rain_mm >= 0),
  weather_code   integer,
  wind_kmh       double precision CHECK (wind_kmh >= 0),
  ingested_at    timestamptz NOT NULL,
  updated_at     timestamptz NOT NULL DEFAULT clock_timestamp()
);

-- Past hours. Rows are added or corrected, never removed
CREATE TABLE IF NOT EXISTS instamart.weather_history (
  city               text NOT NULL REFERENCES instamart.weather_city (city),
  hour_at            timestamptz NOT NULL,
  temperature_c      double precision CHECK (temperature_c BETWEEN -60 AND 60),
  rain_mm            double precision CHECK (rain_mm >= 0),
  humidity_pct       double precision CHECK (humidity_pct BETWEEN 0 AND 100),
  wind_kmh           double precision CHECK (wind_kmh >= 0),
  weather_code       integer,
  origin             text NOT NULL DEFAULT 'API',
  first_ingested_at  timestamptz NOT NULL,
  updated_at         timestamptz NOT NULL DEFAULT clock_timestamp(),
  PRIMARY KEY (city, hour_at)
);
CREATE INDEX IF NOT EXISTS ix_weather_history_hour ON instamart.weather_history (hour_at);

-- Future hours of the newest forecast only
CREATE TABLE IF NOT EXISTS instamart.weather_forecast (
  city           text NOT NULL REFERENCES instamart.weather_city (city),
  hour_at        timestamptz NOT NULL,
  temperature_c  double precision CHECK (temperature_c BETWEEN -60 AND 60),
  rain_mm        double precision CHECK (rain_mm >= 0),
  humidity_pct   double precision CHECK (humidity_pct BETWEEN 0 AND 100),
  wind_kmh       double precision CHECK (wind_kmh >= 0),
  weather_code   integer,
  ingested_at    timestamptz NOT NULL,
  PRIMARY KEY (city, hour_at)
);
CREATE INDEX IF NOT EXISTS ix_weather_forecast_hour ON instamart.weather_forecast (hour_at);
