"""Config flow for the DWD Irradiance integration."""

from __future__ import annotations

import logging
from typing import Any

import async_timeout
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    CONF_HOST,
    CONF_PORT,
    CONF_SCAN_INTERVAL,
    DEFAULT_PORT,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    TIMEOUT_SECONDS,
)

_LOGGER = logging.getLogger(__name__)

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOST): str,
        vol.Required(CONF_PORT, default=DEFAULT_PORT): int,
        vol.Optional(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL): int,
    }
)


async def _validate_connection(hass, host: str, port: int) -> None:
    """Raise CannotConnect if the service isn't reachable at all.

    A 503 (service up, no DWD data yet) is treated as a valid connection -
    the coordinator will just retry until the add-on's first fetch succeeds.
    """
    session = async_get_clientsession(hass)
    async with async_timeout.timeout(TIMEOUT_SECONDS):
        response = await session.get(f"http://{host}:{port}/health")
        if response.status not in (200, 503):
            raise CannotConnect(f"Unexpected status code {response.status}")


class DwdIrradianceConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for DWD Irradiance."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST]
            port = user_input[CONF_PORT]

            await self.async_set_unique_id(f"{host}:{port}")
            self._abort_if_unique_id_configured()

            try:
                await _validate_connection(self.hass, host, port)
            except CannotConnect:
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Unexpected error validating DWD Irradiance connection")
                errors["base"] = "unknown"
            else:
                return self.async_create_entry(
                    title=f"DWD Irradiance ({host})",
                    data=user_input,
                )

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_SCHEMA,
            errors=errors,
            description_placeholders={"default_port": str(DEFAULT_PORT)},
        )


class CannotConnect(Exception):
    """Error to indicate we cannot connect to the DWD Irradiance service."""
