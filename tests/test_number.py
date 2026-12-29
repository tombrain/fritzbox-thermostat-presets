"""Tests for the number entities."""

import logging
from unittest.mock import AsyncMock

from homeassistant.components.number import ATTR_VALUE, DOMAIN as NUMBER_DOMAIN, SERVICE_SET_VALUE
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import ATTR_ENTITY_ID, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.fritzbox_thermostat_presets.api import FritzAuthError, FritzConnectionError, FritzError
from custom_components.fritzbox_thermostat_presets.const import MAX_TOLERATED_FAILURES

from .conftest import UID

COMFORT = "number.living_room_comfort_temperature"
ECO = "number.living_room_eco_temperature"


async def setup_integration(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_entities(hass: HomeAssistant, mock_api: AsyncMock, config_entry: MockConfigEntry) -> None:
    await setup_integration(hass, config_entry)
    assert config_entry.state is ConfigEntryState.LOADED
    assert hass.states.get(COMFORT).state == "22.0"
    assert hass.states.get(ECO).state == "19.0"


async def test_set_value(hass: HomeAssistant, mock_api: AsyncMock, config_entry: MockConfigEntry) -> None:
    await setup_integration(hass, config_entry)
    await hass.services.async_call(
        NUMBER_DOMAIN, SERVICE_SET_VALUE, {ATTR_ENTITY_ID: COMFORT, ATTR_VALUE: 21.5}, blocking=True
    )
    mock_api.set_temperature.assert_awaited_once_with(UID, "comfortTemperature", 21.5)


async def poll(hass: HomeAssistant, entry: MockConfigEntry, times: int = 1) -> None:
    for _ in range(times):
        await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()


async def test_unavailable_after_tolerated_failures(
    hass: HomeAssistant, mock_api: AsyncMock, config_entry: MockConfigEntry, caplog: pytest.LogCaptureFixture
) -> None:
    await setup_integration(hass, config_entry)
    caplog.clear()

    mock_api.get_thermostats.side_effect = FritzConnectionError("outage")
    await poll(hass, config_entry, MAX_TOLERATED_FAILURES)
    assert hass.states.get(COMFORT).state == "22.0"
    assert not [r for r in caplog.records if r.levelno >= logging.WARNING]

    await poll(hass, config_entry, 3)
    assert hass.states.get(COMFORT).state == STATE_UNAVAILABLE
    assert len([r for r in caplog.records if r.levelno >= logging.WARNING]) == 1

    mock_api.get_thermostats.side_effect = None
    await poll(hass, config_entry)
    assert hass.states.get(COMFORT).state == "22.0"


async def test_successful_poll_resets_failure_count(
    hass: HomeAssistant, mock_api: AsyncMock, config_entry: MockConfigEntry
) -> None:
    await setup_integration(hass, config_entry)
    for _ in range(2):
        mock_api.get_thermostats.side_effect = FritzConnectionError("outage")
        await poll(hass, config_entry, MAX_TOLERATED_FAILURES)
        assert hass.states.get(COMFORT).state == "22.0"
        mock_api.get_thermostats.side_effect = None
        await poll(hass, config_entry)


async def test_stays_unavailable_when_other_error_turns_into_outage(
    hass: HomeAssistant, mock_api: AsyncMock, config_entry: MockConfigEntry
) -> None:
    await setup_integration(hass, config_entry)
    for error in (FritzError("bad response"), FritzConnectionError("outage")):
        mock_api.get_thermostats.side_effect = error
        await poll(hass, config_entry)
        assert hass.states.get(COMFORT).state == STATE_UNAVAILABLE


@pytest.mark.parametrize("side_effect", [FritzAuthError, FritzConnectionError])
async def test_set_value_error(
    hass: HomeAssistant, mock_api: AsyncMock, config_entry: MockConfigEntry, side_effect: type[Exception]
) -> None:
    await setup_integration(hass, config_entry)
    mock_api.set_temperature.side_effect = side_effect("boom")
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(
            NUMBER_DOMAIN, SERVICE_SET_VALUE, {ATTR_ENTITY_ID: ECO, ATTR_VALUE: 18}, blocking=True
        )


async def test_setup_auth_failure_starts_reauth(
    hass: HomeAssistant, mock_api: AsyncMock, config_entry: MockConfigEntry
) -> None:
    mock_api.get_thermostats.side_effect = FritzAuthError
    await setup_integration(hass, config_entry)
    assert config_entry.state is ConfigEntryState.SETUP_ERROR
    assert any(flow["context"]["source"] == "reauth" for flow in hass.config_entries.flow.async_progress())
