"""
DWD Irradiance Service (Home Assistant Add-on build)
-----------------------------------------------------
Fetches real satellite-measured Global Horizontal Irradiance (SIS, W/m2)
from the Deutscher Wetterdienst (DWD) Open Data servers for a configured
location, and serves the latest value over a tiny HTTP API.

Configuration comes from environment variables (set by run.sh from the
add-on's options.json via bashio), with sensible fallback defaults so the
same file also works if run outside the add-on (e.g. plain `docker run`).

Uses the `dwd_global_radiation` PyPI package (MIT licensed, by aschmere),
which itself pulls netCDF grid data from
https://opendata.dwd.de/weather/satellite/radiation/sis/ (updated every
~15 minutes by DWD).
"""

import logging
import os
import threading
import time
from datetime import datetime, timezone

from flask import Flask, jsonify
import dwd_global_radiation as dgr

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("dwd-irradiance")

# --- Configuration (env vars, with Heuchelheim a.d. Lahn as fallback) --
LATITUDE = float(os.environ.get("LATITUDE", "50.5837"))
LONGITUDE = float(os.environ.get("LONGITUDE", "8.6244"))
LOCATION_NAME = os.environ.get("LOCATION_NAME", "Heuchelheim")
FETCH_INTERVAL_SECONDS = int(os.environ.get("FETCH_INTERVAL_SECONDS", "900"))
RETRY_INTERVAL_SECONDS = min(120, FETCH_INTERVAL_SECONDS)
# -------------------------------------------------------------------------

app = Flask(__name__)

_cache = {
    "sis_w_m2": None,
    "timestamp_utc": None,
    "grid_distance_km": None,
    "last_fetch_attempt_utc": None,
    "last_success_utc": None,
    "error": None,
}
_lock = threading.Lock()


def _fetch_once():
    now_iso = datetime.now(timezone.utc).isoformat()
    with _lock:
        _cache["last_fetch_attempt_utc"] = now_iso

    obj = dgr.GlobalRadiation()
    obj.add_location(name=LOCATION_NAME, latitude=LATITUDE, longitude=LONGITUDE)
    obj.fetch_measurements()

    location = obj.locations[0]
    if not location.measurements:
        raise RuntimeError("DWD returned no measurement runs")

    latest_run = location.measurements[0]
    if not latest_run.measurement_values:
        raise RuntimeError("DWD returned no measurement values in the latest run")

    latest_entry = latest_run.measurement_values[0]  # newest-first
    sis_value = max(0.0, float(latest_entry.sis))
    entry_time = datetime.fromtimestamp(latest_entry.timestamp, tz=timezone.utc)

    with _lock:
        _cache["sis_w_m2"] = round(sis_value, 1)
        _cache["timestamp_utc"] = entry_time.isoformat()
        _cache["grid_distance_km"] = round(float(latest_run.distance), 2)
        _cache["last_success_utc"] = datetime.now(timezone.utc).isoformat()
        _cache["error"] = None

    logger.info(
        "Updated SIS=%.1f W/m2 (measured %s, grid distance %.2f km)",
        sis_value, entry_time.isoformat(), latest_run.distance,
    )


def fetch_loop():
    while True:
        try:
            _fetch_once()
            sleep_for = FETCH_INTERVAL_SECONDS
        except Exception as exc:  # noqa: BLE001 - log and keep the service alive
            logger.exception("Failed to fetch DWD irradiance data")
            with _lock:
                _cache["error"] = str(exc)
            sleep_for = RETRY_INTERVAL_SECONDS
        time.sleep(sleep_for)


@app.route("/irradiance", methods=["GET"])
def irradiance():
    with _lock:
        data = dict(_cache)

    if data["sis_w_m2"] is None:
        return jsonify({"error": data["error"] or "no data fetched yet"}), 503

    return jsonify(
        {
            "location": LOCATION_NAME,
            "latitude": LATITUDE,
            "longitude": LONGITUDE,
            "sis_w_m2": data["sis_w_m2"],
            "measured_at_utc": data["timestamp_utc"],
            "grid_distance_km": data["grid_distance_km"],
            "last_fetch_attempt_utc": data["last_fetch_attempt_utc"],
            "last_success_utc": data["last_success_utc"],
        }
    )


@app.route("/health", methods=["GET"])
def health():
    with _lock:
        ok = _cache["sis_w_m2"] is not None
        error = _cache["error"]
    if ok:
        return jsonify({"status": "ok"}), 200
    return jsonify({"status": "starting", "error": error}), 503


if __name__ == "__main__":
    fetch_thread = threading.Thread(target=fetch_loop, daemon=True)
    fetch_thread.start()
    app.run(host="0.0.0.0", port=5050)
