# mFi for Home Assistant: Ubiquiti mFi mPower, mPort and sensors without the cloud

[![Buy me a coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-d9342b?logo=buymeacoffee&logoColor=white)](https://buymeacoffee.com/oscarcontatoengineering)
[![Donate via PayPal](https://img.shields.io/badge/Donate%20via%20PayPal-0070ba?logo=paypal&logoColor=white)](https://www.paypal.biz/OSCARCONTATO94)

[![Release](https://img.shields.io/github/v/release/oce-projects/oce-mfi-home-assistant)](https://github.com/oce-projects/oce-mfi-home-assistant/releases/latest)
[![mfi-server](https://img.shields.io/badge/dynamic/yaml?url=https%3A%2F%2Fraw.githubusercontent.com%2Foce-projects%2Foce-mfi-home-assistant%2Fmain%2Fmfi-server%2Fconfig.yaml&query=%24.version&label=mfi-server)](mfi-server/CHANGELOG.md)
[![mfi-controller](https://img.shields.io/badge/dynamic/yaml?url=https%3A%2F%2Fraw.githubusercontent.com%2Foce-projects%2Foce-mfi-home-assistant%2Fmain%2Fmfi-controller%2Fconfig.yaml&query=%24.version&label=mfi-controller)](mfi-controller/CHANGELOG.md)
[![mfi-server arch](https://img.shields.io/badge/dynamic/yaml?url=https%3A%2F%2Fraw.githubusercontent.com%2Foce-projects%2Foce-mfi-home-assistant%2Fmain%2Fmfi-server%2Fconfig.yaml&query=%24.arch%5B*%5D&label=mfi-server%20arch)](mfi-server/config.yaml)
[![tests](https://github.com/oce-projects/oce-mfi-home-assistant/actions/workflows/tests.yml/badge.svg)](https://github.com/oce-projects/oce-mfi-home-assistant/actions/workflows/tests.yml)
[![License](https://img.shields.io/github/license/oce-projects/oce-mfi-home-assistant)](LICENSE)

Home Assistant add-ons for **Ubiquiti mFi** devices: mPower mini, mPower and mPower PRO
power strips, mPort and mPort Serial sensor hubs, in-wall outlets and switches, and mFi
sensors (current, door, motion, temperature).

The mFi product line and its controller software, mFi Controller 2.1.11, were discontinued
by Ubiquiti. Many devices still work fine. This repository is a controller replacement that
runs them from Home Assistant OS, locally, without the vendor cloud: a Home Assistant add-on
for each part of the setup.

Documentation: <https://oce-projects.github.io/oce-mfi-home-assistant/>

> Status: **early access, public.** The original controller app (mfi-controller) runs the mFi Controller 2.1.11 in a container (tested with Docker). The new server (mfi-server) is being completed to match the original controller; real-device support for the mPower is in progress.

## Supported devices

| Device | Model code | Status |
|---|---|---|
| mPower mini (EU) | `P1E` | in progress in mfi-server; works with the original controller |
| mPower 3 outlets (EU) | `P3E` | in progress in mfi-server; works with the original controller |
| mPort, mPort Serial and mPort sensors | `-` | planned in mfi-server; works with the original controller |
| In-wall outlets, switches and dimmers | `-` | not planned (no test device); may work with the original controller (UNVERIFIED) |

## Plan

| Phase | Add-on | What it does | Status |
|---|---|---|---|
| 1 | mFi Controller (original): `mfi-controller` | runs the original mFi Controller 2.1.11 in a container; Home Assistant talks to it with the core `mfi` integration | tested with Docker, not yet on HAOS (version in `mfi-controller/config.yaml`) |
| 2 | mFi Server (new): `mfi-server` | our own server that speaks the device protocol directly and creates Home Assistant entities, without vendor code | in progress: inform core in pure Python (encryption, keys from .unf backups, states, commands, measurements); Home Assistant entities through MQTT discovery (broker optional) (version in mfi-server/config.yaml). It also runs on its own, outside Home Assistant: see [mfi-server/README.md](mfi-server/README.md) |
| - | mFi Wi-Fi Setup (Windows): mfi-wifi-setup | opens the TLS 1.0 setup page of mFi Wi-Fi devices from a current browser; not an add-on | see [docs/WIFI-SETUP.md](docs/WIFI-SETUP.md) |

**Which one?** For normal use, choose **mFi Server (new)**. **Ubiquiti mFi Controller (original)** is the unchanged Ubiquiti controller from 2015: use it only for comparison and to capture device traffic.

Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
Phase 2 add-on notes: [mfi-server/DOCS.md](mfi-server/DOCS.md).

Project: [CHANGELOG.md](CHANGELOG.md), [security policy](SECURITY.md),
[contributing guide](CONTRIBUTING.md), [open issues](https://github.com/oce-projects/oce-mfi-home-assistant/issues).

## Install

Home Assistant now calls add-ons "apps". The `mFi Server` app is installed from
this repository (experimental).

[![Open your Home Assistant instance and show the add app repository dialog with this repository URL pre-filled.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Foce-projects%2Foce-mfi-home-assistant)

The button opens your Home Assistant with this repository ready to add: it does step 2 for you.

1. Optional, for the Home Assistant entities: install an MQTT broker app, for
   example Mosquitto. MQTT is optional: without a broker the server still runs.
2. In Home Assistant: Settings, Apps, App store, menu (three dots), Repositories.
   Add the URL `https://github.com/oce-projects/oce-mfi-home-assistant`.
3. Install the app `mFi Server (new)` from the store. The first build takes a few minutes.
4. Copy the controller backup (`.unf`) into `/share`.
5. Start the app.
6. Open `mFi` in the sidebar and import the backup from the web page, see [mfi-server/DOCS.md](mfi-server/DOCS.md#import-the-keys-from-a-controller-backup).

To test a local change, copy the add-on folder into the local apps folder of
Home Assistant OS (the `local_apps` share of the Samba app, or `/addons` in the
Advanced SSH & Web Terminal app). Step-by-step guide for the original controller:
[mfi-controller/DOCS.md](mfi-controller/DOCS.md).

## Map tab of the original controller (Adobe Flash)

The **Map** tab of the original mFi Controller is an Adobe Flash file. Adobe ended Flash Player: Flash content has been blocked since 12 January 2021 ([Adobe end-of-life page](https://www.adobe.com/products/flashplayer/end-of-life-alternative.html)). Do not download "Flash Player" from third-party sites: Adobe warns that they often contain malware. To see the map, use the open source emulator Ruffle ([ruffle.rs](https://ruffle.rs)), an extension for Chrome, Edge and Firefox. Details: [mfi-controller/DOCS.md](mfi-controller/DOCS.md#map-tab-and-adobe-flash). The new mFi Server has its own map and does not use Flash.

## Vendor software

This repository contains **no Ubiquiti software**. The phase 1 add-on downloads
the official mFi Controller package from Ubiquiti when it is built and checks
its sha256. You are responsible for complying with Ubiquiti's license.

## Security

The mFi firmware and the 2015 controller are old. Keep mFi devices on an
isolated network and never expose ports 6080, 6443 or 3478 to the internet.

## FAQ

**Is there a replacement for the discontinued Ubiquiti mFi Controller?**
Yes: mFi Server (new) is in progress and is meant to replace it. The original controller 2.1.11 is still available in a container (mfi-controller).

**Does it need the Ubiquiti cloud or internet?**
No. Everything stays on the local network. Keep the devices on an isolated network.

**Can I use the Home Assistant mfi integration?**
Yes, with the original controller app: core integration `mfi`, `verify_ssl: false`, as in [mfi-controller/DOCS.md](mfi-controller/DOCS.md).

## For contributors and agents

Read [AGENTS.md](AGENTS.md). Tests: `python3 -m unittest discover -s tests -v`.
mfi-server tests: `python3 -m unittest discover -s mfi-server/tests -t mfi-server -v`.
mfi-wifi-setup tests: `python3 -m unittest discover -s mfi-wifi-setup/tests -t mfi-wifi-setup -v`.

## Credits

Add-on icons drawn by `tools/make_icons.py` after the Material Design Icons "power-socket-eu" glyph (Pictogrammers, Apache License 2.0).

## Support the project

If this project is useful to you, you can support it with the buttons at the top of this page or with the Sponsor button of the GitHub repository.

## License

Apache License 2.0, see `LICENSE`. The mFi Controller downloaded by the `mfi-controller` add-on at build time is proprietary Ubiquiti software and is not covered by this license.
