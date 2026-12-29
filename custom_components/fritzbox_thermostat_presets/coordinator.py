"""Polls the Fritzbox for thermostat data."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import FritzAuthError, FritzConnectionError, FritzError, FritzSmartHomeApi
from .const import DOMAIN, LOGGER, MAX_TOLERATED_FAILURES, UPDATE_INTERVAL

type ThermostatPresetsConfigEntry = ConfigEntry[ThermostatPresetsCoordinator]


class ThermostatPresetsCoordinator(DataUpdateCoordinator[dict[str, dict[str, Any]]]):
    """Holds the thermostat units keyed by UID."""

    def __init__(self, hass: HomeAssistant, entry: ThermostatPresetsConfigEntry, api: FritzSmartHomeApi) -> None:
        super().__init__(hass, LOGGER, config_entry=entry, name=DOMAIN, update_interval=UPDATE_INTERVAL)
        self.api = api
        self._failed_polls = 0

    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        try:
            data = await self.api.get_thermostats()
        except FritzAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except FritzConnectionError as err:
            self._failed_polls += 1
            # Once an update has failed, stay unavailable until a poll succeeds
            if self.data and self.last_update_success and self._failed_polls <= MAX_TOLERATED_FAILURES:
                LOGGER.debug(
                    "FRITZ!Box unreachable (%s/%s); keeping last thermostat data: %s",
                    self._failed_polls,
                    MAX_TOLERATED_FAILURES,
                    err,
                )
                return self.data
            raise UpdateFailed(str(err)) from err
        except FritzError as err:
            raise UpdateFailed(str(err)) from err
        self._failed_polls = 0
        return data
