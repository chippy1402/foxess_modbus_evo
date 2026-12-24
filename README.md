# FoxESS - Modbus

[![GitHub Release][releases-shield]][releases]
[![BuyMeCoffee][buymecoffeebadge]][buymecoffee]
[![Community Forum][forum-shield]][forum]

\*\* **This project is not endorsed by, directly affiliated with, maintained, authorized, or sponsored by FoxESS** \*\*

## Introduction

A Home Assistant custom component which communicates with FoxESS inverters locally via Modbus (no cloud).

**This maintained fork** ([chippy1402/foxess_modbus_evo](https://github.com/chippy1402/foxess_modbus_evo)) is based on [james194zt/foxess_modbus_evo](https://github.com/james194zt/foxess_modbus_evo). It adds **FoxESS EVO 10-H** support on the markybry register map: Mode Scheduler (switch at **48000**, managed slots at **48010–48089**), BMS pack sensors (**37609–37632**), corrected SOC/SoH, EPS/load power, and computed remaining kWh.

HA domain: **`foxess_modbus`** — integration name **FoxESS - Modbus** (not `foxess_modbus_evo`).

Supported models include:

- FoxESS **EVO 10-H** and **EVO 10E-H** (for example, `EVO 10-5.0-H` and `EVO 10E-5-H`)
- FoxESS H1 (including AC1, AIO-H1 and G2)
- FoxESS H3 (including AC3 and AOI-H3)
- FoxESS H3 PRO / SMART
- FoxESS P1
- FoxESS P3-Pro / P3-Smart (upstream)
- FoxESS KH
- Kuara H3, Sonnenkraft SK-HWR, STAR, Solavita SP, a-TroniX AX, Enpal, 1KOMMA5°

You will need a direct connection to your inverter.
In most cases, this means buying a modbus to ethernet/USB adapter and wiring this to a port on your inverter.
See the documentation for details.

**[See the wiki](https://github.com/nathanmarlor/foxess_modbus/wiki) for how-to articles and FAQs.**

## Installation

### Home Assistant Marketplace (2026.11 and later)

1. Open **Settings → Marketplace** and choose **Add from link**. Connect GitHub if prompted.
2. Add `https://github.com/chippy1402/foxess_modbus_evo` as an **Integration** and install **FoxESS - Modbus**.
3. For a new setup, follow the integration setup flow. For the EVO 10-H and 10E-H, select **AUX** with holding registers.

For an existing installation from this fork, install updates under **Settings → Updates**, then restart Home Assistant to load the new version. See the [Home Assistant Marketplace guide](https://www.home-assistant.io/integrations/marketplace/) for custom repository and update details.

### HACS (older Home Assistant versions)

This fork installs from **source** (no `zip_release`) so commit-based testing works without a GitHub release zip. Upstream uses tagged zip releases instead — see [docs/FORK_HACS.md](docs/FORK_HACS.md). Contributing EVO changes back upstream: [docs/UPSTREAM_PR.md](docs/UPSTREAM_PR.md).

1. HACS → **⋮** → **Custom repositories**
2. URL: `https://github.com/chippy1402/foxess_modbus_evo` — category **Integration**
3. Install **FoxESS - Modbus**, restart Home Assistant
4. **Settings → Devices & services → Add integration → FoxESS - Modbus**
5. EVO 10-H and 10E-H: connection **AUX**, holding registers

Manual copy: see [docs/INSTALL_HA.md](docs/INSTALL_HA.md).

### Upstream HACS

For non-EVO inverters, the original [nathanmarlor/foxess_modbus](https://github.com/nathanmarlor/foxess_modbus) HACS entry may suffice.

## Usage

1. Navigate to Settings -> Devices & Services to find:

![Usage](images/usage.png)

2. Select '1 device' to find all Modbus readings:

![Example](images/example.png)

### EVO battery diagnostics

[v0.1.5](https://github.com/chippy1402/foxess_modbus_evo/releases/tag/v0.1.5) adds three optional, read-only diagnostics. Enable them from the FoxESS device’s entity list in Home Assistant:

- **System SoC** reports the inverter’s system-level battery percentage.
- **Reported Battery Charge Headroom** shows the charge power limit reported to Remote Control.
- **Battery Warm-up Start Margin** compares the coldest cell temperature with the configured warm-up start threshold. A negative value means the cell is below the threshold. See the [warm-up notes](docs/evo/battery-warm-up.md) for the limits of this reading.

### EVO remote control after a connection loss

If the integration loses its Modbus connection during Force Charge or Force Discharge, it clears the requested mode. The inverter watchdog handles the outage. After reconnecting, the integration selects Self Use if the Mode Scheduler is off. An enabled scheduler keeps control of the inverter. Predbat or another controller can issue a fresh command once the connection is back.

## Charge Periods

If your inverter supports legacy charge periods, you can install the [Charge Periods Lovelace card](https://github.com/nathanmarlor/foxess_modbus_charge_period_card):

![Charge Periods](images/charge-periods.png)

### EVO Mode Scheduler

EVO uses the separate Mode Scheduler services `foxess_modbus.get_evo_schedule`, `foxess_modbus.set_evo_schedule`, and `foxess_modbus.set_evo_schedule_enabled`. See the [EVO Mode Scheduler documentation](docs/evo/mode-scheduler.md) for the register layout and firmware behaviour.

Starting with [v0.1.4](https://github.com/chippy1402/foxess_modbus_evo/releases/tag/v0.1.4), the integration carries forward the raw register values of untouched slots when it sends a full schedule block. The writer accepts the EVO firmware clearing the Force Charge flag on read-back.

## Services

### Write Service

A service to write any modbus address is available, similar to the native Home Assistant service. To use a service, navigate to Developer Tools -> Services and select it from the drop-down.

![Service](images/svc-write.png)

### Update Charge Periods

Updates one of the two charge periods (if supported by your inverter).

![Service](images/svc-charge-1.png)

### Update All Charge Periods

Sets all charge periods in one service call. The service "Update Charge Period" is easier for end-users to use.

![Service](images/svc-charge-2.png)

---

[buymecoffee]: https://www.buymeacoffee.com/nathanmarlor
[buymecoffeebadge]: https://img.shields.io/badge/buy%20me%20a%20coffee-donate-yellow.svg?style=for-the-badge
[hacs]: https://hacs.xyz
[my-hacs]: https://my.home-assistant.io/redirect/hacs_repository/?owner=chippy1402&repository=foxess_modbus_evo&category=integration
[forum-shield]: https://img.shields.io/badge/community-forum-brightgreen.svg?style=for-the-badge
[forum]: https://community.home-assistant.io/
[releases-shield]: https://img.shields.io/github/release/chippy1402/foxess_modbus_evo.svg?style=for-the-badge
[releases]: https://github.com/chippy1402/foxess_modbus_evo/releases
