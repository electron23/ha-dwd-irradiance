"""Constants for the DWD Irradiance integration."""

DOMAIN = "dwd_irradiance"

CONF_HOST = "host"
CONF_PORT = "port"
CONF_SCAN_INTERVAL = "scan_interval"

DEFAULT_PORT = 5050
DEFAULT_SCAN_INTERVAL = 300  # seconds; the add-on itself refreshes every 900s

TIMEOUT_SECONDS = 10
