from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import StiebelDheApi
from .const import DOMAIN, MAX_TEMP_C, MIN_TEMP_C, STEP_TEMP_C


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    data = hass.data[DOMAIN][entry.entry_id]
    api: StiebelDheApi = data["api"]
    coordinator = data["coordinator"]

    async_add_entities([StiebelDheSetpointNumber(api=api, coordinator=coordinator, entry_id=entry.entry_id)], True)


class StiebelDheSetpointNumber(CoordinatorEntity, NumberEntity):
    _attr_has_entity_name = True
    _attr_name = "Setpoint"
    _attr_native_unit_of_measurement = "\N{DEGREE CELSIUS}"
    _attr_native_min_value = MIN_TEMP_C
    _attr_native_max_value = MAX_TEMP_C
    _attr_native_step = STEP_TEMP_C
    _attr_mode = NumberMode.BOX

    def __init__(self, api: StiebelDheApi, coordinator, entry_id: str) -> None:
        super().__init__(coordinator)
        self._api = api
        self._attr_unique_id = f"{entry_id}_setpoint"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry_id)},
            "name": "Stiebel DHE",
            "manufacturer": "Stiebel Eltron",
        }

    @property
    def native_value(self) -> float | None:
        data = getattr(self.coordinator, "data", None) or {}
        v = data.get("setpoint_c")
        return float(v) if v is not None else None

    async def async_set_native_value(self, value: float) -> None:
        rb = await self._api.set_setpoint(value)
        self.coordinator.async_set_updated_data({"setpoint_c": rb.setpoint_c, "is_valid": rb.is_valid})
