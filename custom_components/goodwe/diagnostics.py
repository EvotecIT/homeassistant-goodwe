"""Diagnostics support for Goodwe."""

from __future__ import annotations

import platform
from typing import Any

from homeassistant.const import __version__ as HA_VERSION
from homeassistant.core import HomeAssistant
from homeassistant.loader import async_get_integration

from .coordinator import GoodweConfigEntry


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, config_entry: GoodweConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    integration = await async_get_integration(hass, "goodwe")
    report: dict[str, Any] = {
        "diagnostic_schema_version": 1,
        "environment": {
            "home_assistant_version": HA_VERSION,
            "integration_version": integration.version,
            "python_version": platform.python_version(),
        },
        "entry_state": config_entry.state.value,
    }
    if getattr(config_entry, "runtime_data", None) is None:
        return {
            **report,
            "health": {"has_snapshot": False, "coordinator_update_success": None},
        }
    inverter = config_entry.runtime_data.inverter

    coordinator = config_entry.runtime_data.coordinator
    error = coordinator.last_exception
    interval = coordinator.update_interval
    return {
        **report,
        "health": {
            "has_snapshot": bool(coordinator.data),
            "coordinator_update_success": coordinator.last_update_success,
            "last_error_type": type(error).__name__ if error is not None else None,
            "poll_interval_seconds": interval.total_seconds() if interval else None,
        },
        "config_entry": {
            "state": config_entry.state.value,
            "version": config_entry.version,
        },
        "inverter": {
            "model_name": inverter.model_name,
            "rated_power": inverter.rated_power,
            "firmware": inverter.firmware,
            "arm_firmware": inverter.arm_firmware,
            "dsp1_version": inverter.dsp1_version,
            "dsp2_version": inverter.dsp2_version,
            "dsp_svn_version": inverter.dsp_svn_version,
            "arm_version": inverter.arm_version,
            "arm_svn_version": inverter.arm_svn_version,
        },
    }
