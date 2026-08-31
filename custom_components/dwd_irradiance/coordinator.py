"""DataUpdateCoordinator for the DWD Irradiance integration."""

from __future__ import annotations

import logging
from datetime import timedelta

import async_timeout
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DEFAULT_SCAN_INTERVAL, TIMEOUT_SECONDS

_LOGGER = logging.getLogger(__name__)


class DwdIrradianceCoordinator(DataUpdateCoordinator[dict]):
    """Polls the DWD Irradiance add-on's /irradiance endpoint."""

    def __init__(self, hass: HomeAssistant, host: str, port: int, scan_interval: int | None = None) -> None:
        self._url = f"http://{host}:{port}/irradiance"
        super().__init__(
            hass,
            _LOGGER,
            name="DWD Irradiance",
            update_interval=timedelta(seconds=scan_interval or DEFAULT_SCAN_INTERVAL),
        )

    async def _async_update_data(self) -> dict:
        session = async_get_clientsession(self.hass)
        try:
            async with async_timeout.timeout(TIMEOUT_SECONDS):
                response = await session.get(self._url)
                if response.status == 503:
                    # Service is up but has not completed its first DWD fetch yet.
                    raise UpdateFailed("DWD Irradiance service has no data yet (still starting up)")
                response.raise_for_status()
                return await response.json()
        except Exception as err:  # noqa: BLE001
            raise UpdateFailed(f"Error communicating with DWD Irradiance service: {err}") from err
