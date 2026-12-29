"""Exercise the public diagnostic export using cached runtime data."""

import asyncio
import json
from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock

from custom_components.goodwe import diagnostics


def test_cached_health_is_private_and_entry_scoped(monkeypatch):
    """Report useful failure evidence without accessing private device data."""
    monkeypatch.setattr(
        diagnostics,
        "async_get_integration",
        AsyncMock(return_value=SimpleNamespace(version="1.2.3")),
    )
    entry = SimpleNamespace(
        entry_id="selected",
        version=1,
        data={"host": "private-host"},
        state=SimpleNamespace(value="loaded"),
    )
    hass = SimpleNamespace()
    inverter = SimpleNamespace(
        model_name="ET",
        rated_power=5000,
        firmware="1.0",
        arm_firmware="2",
        dsp1_version=1,
        dsp2_version=1,
        dsp_svn_version=1,
        arm_version=1,
        arm_svn_version=1,
        serial_number="private-serial",
        read_setting=AsyncMock(),
    )
    coordinator = SimpleNamespace(
        last_update_success=False,
        last_exception=TimeoutError("private-host"),
        data={"private": 1},
        update_interval=timedelta(seconds=30),
    )
    entry.runtime_data = SimpleNamespace(inverter=inverter, coordinator=coordinator)
    report = asyncio.run(diagnostics.async_get_config_entry_diagnostics(hass, entry))
    assert report["environment"]["integration_version"] == "1.2.3"
    assert report["diagnostic_schema_version"] == 1
    assert "private" not in json.dumps(report)
    inverter.read_setting.assert_not_awaited()
    assert report["health"]["last_error_type"] == "TimeoutError"
    assert report["health"]["has_snapshot"]
    assert report["inverter"]["model_name"] == "ET"
    coordinator.data = {}
    empty = asyncio.run(diagnostics.async_get_config_entry_diagnostics(hass, entry))
    assert not empty["health"]["has_snapshot"]
    del entry.runtime_data
    unloaded = asyncio.run(diagnostics.async_get_config_entry_diagnostics(hass, entry))
    assert unloaded["health"]["coordinator_update_success"] is None
