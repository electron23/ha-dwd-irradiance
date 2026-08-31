"""Sensor platform for the DWD Irradiance integration."""

from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import DwdIrradianceCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the DWD Irradiance sensor from a config entry."""
    coordinator: DwdIrradianceCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([DwdIrradianceSensor(coordinator, entry)])


class DwdIrradianceSensor(CoordinatorEntity[DwdIrradianceCoordinator], SensorEntity):
    """Representation of the current DWD-measured global irradiance."""

    _attr_device_class = SensorDeviceClass.IRRADIANCE
    _attr_native_unit_of_measurement = "W/m²"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:weather-sunny"
    _attr_has_entity_name = True
    _attr_name = "Irradiance"

    def __init__(self, coordinator: DwdIrradianceCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_irradiance"
        location = (coordinator.data or {}).get("location", "DWD Irradiance")
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=f"DWD Irradiance ({location})",
            manufacturer="Deutscher Wetterdienst (inoffiziell)",
            model="dwd-irradiance-service",
            configuration_url=f"http://{entry.data['host']}:{entry.data['port']}/irradiance",
        )

    @property
    def native_value(self) -> float | None:
        if not self.coordinator.data:
            return None
        return self.coordinator.data.get("sis_w_m2")

    @property
    def extra_state_attributes(self) -> dict:
        data = self.coordinator.data or {}
        return {
            "measured_at_utc": data.get("measured_at_utc"),
            "grid_distance_km": data.get("grid_distance_km"),
            "last_success_utc": data.get("last_success_utc"),
            "location": data.get("location"),
        }
