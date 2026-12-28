"""Regression tests for the optional Energy Dashboard setup."""

from copy import deepcopy
from unittest.mock import AsyncMock
from unittest.mock import patch

import pytest
from homeassistant.components.energy import data

from custom_components.foxess_modbus.flow.flow_handler import FlowHandler
from custom_components.foxess_modbus.flow.inverter_data import InverterData


async def _setup(manager: AsyncMock, *prefixes: str | None) -> None:
    flow = FlowHandler()
    flow.hass = AsyncMock()
    inverters = [InverterData(entity_id_prefix=prefix) for prefix in prefixes]
    flow._all_inverters = inverters  # noqa: SLF001 - supply the discovery results without Modbus
    with patch.object(data, "async_get_manager", return_value=manager):
        await flow._setup_energy_dashboard()  # noqa: SLF001 - isolate the optional dashboard step


async def test_existing_sources_and_tariffs_survive_repeat_setup() -> None:
    manager = AsyncMock()
    manager.data = {
        "energy_sources": [
            {
                "type": "grid",
                "stat_energy_from": "sensor.import",
                "stat_energy_to": "sensor.export",
                "entity_energy_price": "sensor.tariff",
                "number_energy_price_export": 0.15,
            },
            {
                "type": "solar",
                "stat_energy_from": "sensor.evo_pv1_energy_total",
                "config_entry_solar_forecast": ["abc"],
            },
            {
                "type": "battery",
                "stat_energy_from": "sensor.evo_battery_discharge_total",
                "stat_energy_to": "sensor.alt",
            },
            {"type": "gas", "stat_energy_from": "sensor.gas"},
        ],
        "device_consumption": [{"stat_consumption": "sensor.washer"}],
    }
    before = deepcopy(manager.data)
    await _setup(manager, "evo")
    assert manager.data == before
    manager.async_update.assert_awaited_once()
    update = manager.async_update.await_args.args[0]
    assert set(update) == {"energy_sources"}
    assert update["energy_sources"] == [
        *before["energy_sources"],
        {"type": "solar", "stat_energy_from": "sensor.evo_pv2_energy_total", "config_entry_solar_forecast": None},
    ]
    manager.data.update(update)
    await _setup(manager, "evo")
    manager.async_update.assert_awaited_once()


@pytest.mark.parametrize("prefix", [None, "evo"])
async def test_combined_solar_total_covers_both_strings(prefix: str | None) -> None:
    manager = AsyncMock()
    name = "sensor.evo_" if prefix else "sensor."
    manager.data = {"energy_sources": [{"type": "solar", "stat_energy_from": f"{name}solar_energy_total"}]}
    await _setup(manager, prefix)
    sources = manager.async_update.await_args.args[0]["energy_sources"]
    assert [source["type"] for source in sources] == ["solar", "battery", "grid"]
    assert sources[0] == manager.data["energy_sources"][0]


async def test_new_dashboard_with_multiple_inverters() -> None:
    manager = AsyncMock()
    manager.data = None
    await _setup(manager, None, "garden")
    sources = manager.async_update.await_args.args[0]["energy_sources"]
    assert [s["type"] for s in sources] == ["solar", "solar", "battery", "solar", "solar", "battery", "grid"]
    assert sources[-1]["stat_energy_from"] == "sensor.grid_consumption_energy_total"
    assert sources[-1]["stat_energy_to"] == "sensor.feed_in_energy_total"
    assert sources[3]["stat_energy_from"] == "sensor.garden_pv1_energy_total"
    assert sources[5]["stat_energy_to"] == "sensor.garden_battery_charge_total"
