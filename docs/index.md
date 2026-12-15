---
title: Home
nav_order: 1
permalink: /
---

# mFi for Home Assistant

This repository contains Home Assistant add-ons for Ubiquiti mFi devices: mPower mini, mPower, mPort and mFi sensors. They run locally, without the vendor cloud.

## The two add-ons

| Add-on | What it is |
|---|---|
| `mfi-controller` | original Ubiquiti mFi Controller 2.1.11 in a container; use it for comparison and to capture device traffic |
| `mfi-server` | our own server that speaks the device protocol directly and creates Home Assistant entities; in progress |

For normal use, choose **mFi Server (new)**.

## Supported devices

| Device | Model code | Status |
|---|---|---|
| mPower mini (EU) | `P1E` | in progress in mfi-server; works with the original controller |
| mPower 3 outlets (EU) | `P3E` | in progress in mfi-server; works with the original controller |
| mPort, mPort Serial and mPort sensors | `-` | planned in mfi-server; works with the original controller |
| In-wall outlets, switches and dimmers | `-` | not planned (no test device); may work with the original controller (UNVERIFIED) |

## Install

[![Open your Home Assistant instance and show the add app repository dialog with this repository URL pre-filled.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Foce-projects%2Foce-mfi-home-assistant)

The button opens your Home Assistant with this repository ready to add.

1. Optional, for the Home Assistant entities: install an MQTT broker app, for example Mosquitto. MQTT is optional: without a broker the server still runs.
2. In Home Assistant: Settings, Apps, App store, menu (three dots), Repositories. Add the URL `https://github.com/oce-projects/oce-mfi-home-assistant`.
3. Install the app `mFi Server (new)` from the store. The first build takes a few minutes.
4. Copy the controller backup (`.unf`) into `/share`.
5. Start the app.
6. Open `mFi` in the sidebar and import the backup from the web page, see [mfi-server guide](https://github.com/oce-projects/oce-mfi-home-assistant/blob/main/mfi-server/DOCS.md#import-the-keys-from-a-controller-backup).

## Security

Keep mFi devices on an isolated network. Never expose ports 6080, 6443 or 3478 to the internet. The 2015 controller gets no updates.

## Documentation

- [Installation](installation.md)
- [Original controller](original-controller.md)
- [mFi Server](mfi-server.md)
- [Migration](migration.md)
- [Troubleshooting](troubleshooting.md)
- [FAQ](faq.md)
- [Developer reference](reference.md)

## Support the project

If this project is useful to you, you can support it with the buttons below.

[![Buy me a coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-d9342b?logo=buymeacoffee&logoColor=white)](https://buymeacoffee.com/oscarcontatoengineering)
[![Donate via PayPal](https://img.shields.io/badge/Donate%20via%20PayPal-0070ba?logo=paypal&logoColor=white)](https://www.paypal.biz/OSCARCONTATO94)
