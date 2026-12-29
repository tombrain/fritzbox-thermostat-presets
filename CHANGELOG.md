# Changelog

All notable changes to this project are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.1.7] - 2026-12-29

### Fixed

- Mark entities as unavailable when the FRITZ!Box stays unreachable for more than three consecutive polls, instead of showing outdated values indefinitely.
- Stop logging a warning every minute during an outage.

## [0.1.6] - 2026-12-29

### Changed

- Declare the password as a password field in the setup and re-authentication forms.

## [0.1.5] - 2026-12-19

### Changed

- Remove the country restriction from `hacs.json` so the integration is shown in HACS for every country.

## [0.1.4] - 2026-11-28

### Fixed

- Log in again when a stale session ID makes writes fail with error code 3001.

## [0.1.3] - 2026-11-09

### Changed

- Use the Home Assistant brand assets from `brand/` so the integration icon is shown consistently in Home Assistant and HACS.

## [0.1.2] - 2026-11-09

### Fixed

- Keep the last valid thermostat values during short FRITZ!Box connectivity outages instead of immediately switching entities to unavailable.
- Align entity labels with AVM wording: "Komfort-Temperatur" and "Eco-Temperatur".

## [0.1.1] - 2026-10-25

### Changed

- Renamed "Reduced temperature" to "Eco temperature" (German: "Komfort-Temperatur" /
  "Eco-Temperatur") to match the built-in AVM FRITZ!SmartHome integration.
- **Breaking:** the eco entity has a new unique ID and entity ID
  (`number.<thermostat>_eco_temperature`). If you installed 0.1.0, remove and re-add
  the integration.
- Probe script: `--reduced` is now `--eco`.

## [0.1.0] - 2026-10-24

### Added

- Comfort and reduced (eco) temperature as `number` entities for every thermostat
- Config flow with connection check
- Re-authentication flow
- Diagnostics
- English and German translations
- Integration icon (`brand/`, shown in Home Assistant 2026.3+)
