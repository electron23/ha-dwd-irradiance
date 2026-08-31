#!/usr/bin/with-contenv bashio

LATITUDE=$(bashio::config 'latitude')
LONGITUDE=$(bashio::config 'longitude')
LOCATION_NAME=$(bashio::config 'location_name')
FETCH_INTERVAL_SECONDS=$(bashio::config 'fetch_interval_seconds')

export LATITUDE
export LONGITUDE
export LOCATION_NAME
export FETCH_INTERVAL_SECONDS

bashio::log.info "Starting DWD Irradiance service for ${LOCATION_NAME} (${LATITUDE}, ${LONGITUDE}), fetch interval ${FETCH_INTERVAL_SECONDS}s"

exec python3 /app/app.py
