"""Open-Meteo extraction. Stores the real response and its real fetch time, or fails loudly."""
from __future__ import annotations

import json
import time

import pandas as pd
import requests

from Automation import config
from Transformation.transform import now_utc


def get_json(url: str, params: dict, http: dict, session=requests, sleep=time.sleep) -> tuple[object, int]:
    """GET with a bounded number of attempts. Client errors other than 429 are not retried."""
    last = None
    for attempt in range(1, http["max_attempts"] + 1):
        try:
            r = session.get(url, params=params, timeout=http["timeout_seconds"])
            if r.status_code == 200:
                return r.json(), attempt
            last = RuntimeError(f"HTTP {r.status_code}")
            if 400 <= r.status_code < 500 and r.status_code != 429:
                break
        except requests.RequestException as exc:
            last = exc
        if attempt < http["max_attempts"]:
            sleep(http["backoff_seconds"] * 2 ** (attempt - 1))
    raise RuntimeError(f"request failed after {attempt} attempt(s): {type(last).__name__}: {str(last)[:160]}")


def parse(payload, cities: pd.DataFrame, fetched_at: str, source_id: str) -> pd.DataFrame:
    blocks = payload if isinstance(payload, list) else [payload]
    if len(blocks) != len(cities):
        raise ValueError(f"expected {len(cities)} locations, received {len(blocks)}")
    frames = []
    for city, b in zip(cities.city, blocks):
        h = b["hourly"]
        frames.append(pd.DataFrame({"city": city, "observed_at": h["time"], "temperature_c": h["temperature_2m"], "precipitation_mm": h["precipitation"],
                                    "wind_kmh": h["wind_speed_10m"], "weather_code": h["weather_code"], "fetched_at": fetched_at, "source_id": source_id}))
    return pd.concat(frames, ignore_index=True)


def fetch(cfg: dict, cities: pd.DataFrame, session=requests) -> tuple[pd.DataFrame, int]:
    w = cfg["weather"]
    c = cities[cities.weather_city == 1].reset_index(drop=True)
    params = {"latitude": ",".join(map(str, c.latitude)), "longitude": ",".join(map(str, c.longitude)),
              "hourly": "temperature_2m,precipitation,wind_speed_10m,weather_code", "past_days": w["past_days"], "forecast_days": 1, "timezone": w["timezone"]}
    payload, attempts = get_json(w["endpoint"], params, cfg["http"], session)
    at = now_utc()
    config.API_DATA.mkdir(parents=True, exist_ok=True)
    # one raw response is kept for each day. Every hour it holds is also stored in the database
    (config.API_DATA / f"open_meteo_{at[:10]}.json").write_text(json.dumps({"fetched_at": at, "response": payload}), encoding="utf-8")
    df = parse(payload, c, at, w["source_id"])
    local_now = pd.Timestamp.now(tz=w["timezone"]).strftime("%Y-%m-%dT%H:%M")
    return df[df.observed_at <= local_now], attempts  # history keeps past hours only, never forecasts
