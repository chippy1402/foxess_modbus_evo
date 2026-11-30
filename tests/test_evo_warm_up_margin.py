from unittest.mock import MagicMock

import pytest
from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT
from homeassistant.core import HomeAssistant

from custom_components.foxess_modbus.entities.entity_descriptions import ENTITIES
from custom_components.foxess_modbus.entities.modbus_lambda_sensor import ModbusLambdaSensor
from custom_components.foxess_modbus.entities.modbus_lambda_sensor import ModbusLambdaSensorDescription


async def test_warm_up_margin_uses_both_temperatures_in_celsius(
    hass: HomeAssistant, monkeypatch: pytest.MonkeyPatch
) -> None:
    description = next(
        entity
        for entity in ENTITIES
        if isinstance(entity, ModbusLambdaSensorDescription) and entity.key == "evo_warm_up_start_margin"
    )
    cell = "sensor.cell_temperature"
    threshold = "sensor.start_temperature"
    sensor = ModbusLambdaSensor(MagicMock(), description, [cell, threshold], description.method)
    sensor.hass = hass
    monkeypatch.setattr(sensor, "schedule_update_ha_state", MagicMock())

    hass.states.async_set(cell, 32, {ATTR_UNIT_OF_MEASUREMENT: "°F"})
    hass.states.async_set(threshold, 2, {ATTR_UNIT_OF_MEASUREMENT: "°C"})
    await sensor.async_added_to_hass()
    assert sensor.native_value == -2

    hass.states.async_remove(threshold)
    await hass.async_block_till_done()
    assert sensor.native_value is None
