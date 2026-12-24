"""Exercise EVO discovery with the model text supplied by the inverter."""

from unittest.mock import AsyncMock

import pytest

from custom_components.foxess_modbus.client.modbus_client import ModbusClient
from custom_components.foxess_modbus.common.exceptions import AutoconnectFailedError
from custom_components.foxess_modbus.common.exceptions import UnsupportedInverterError
from custom_components.foxess_modbus.common.types import InverterModel
from custom_components.foxess_modbus.const import MAX_READ
from custom_components.foxess_modbus.inverter_profiles import INVERTER_PROFILES
from custom_components.foxess_modbus.modbus_controller import ModbusController


async def _detect(name: str) -> tuple[str, str]:
    client = AsyncMock(spec=ModbusClient)
    client.read_registers.return_value = list(name.encode("ascii").ljust(15, b" "))
    return await ModbusController.autodetect(client, 247, {MAX_READ: 15})


@pytest.mark.parametrize(
    ("name", "watts"),
    [
        ("EVO 10-5.0-H", 5000),
        ("EVO 10-5-H", 5000),
        ("EVO 10-8-H", 8000),
        ("EVO 10E-5-H", 5000),
        ("EVO 10E-3.7-H", 3700),
    ],
)
async def test_evo_model_and_capacity(name: str, watts: int) -> None:
    model, full_name = await _detect(name)
    assert model == InverterModel.EVO
    assert full_name == name
    assert INVERTER_PROFILES[InverterModel.EVO].inverter_capacity(full_name) == watts


@pytest.mark.parametrize("name", ["EVO 10X-5-H", "EVO 10EE-5-H", "EVO 10E-5-L", "EVO 16E-5-H"])
async def test_reject_unrecognised_evo_models(name: str) -> None:
    with pytest.raises(AutoconnectFailedError) as raised:
        await _detect(name)
    assert isinstance(raised.value.__cause__, UnsupportedInverterError)
