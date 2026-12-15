---
title: Original controller
nav_order: 3
---

# Original controller (mFi Controller 2.1.11)

The app runs the original Ubiquiti mFi Controller 2.1.11 in a container; Home Assistant reaches it through the core `mfi` integration.

## Connect the devices

1. Open the web portal of the device (factory user and password `ubnt` / `ubnt`).
2. In the **Configuration** tab, field **mFi Controller**, enter `HOME-ASSISTANT-IP:6080`.
3. Enter the **User** and **Password** of the controller administrator.
4. Adopt the device in the controller.

## Connect Home Assistant

The `mfi` integration is configured in `configuration.yaml`, not from the UI.
Use the host `HOME-ASSISTANT-IP`, port `6443`, `ssl: true` and `verify_ssl: false`
(the controller certificate is self-signed).

## Backup and restore

- A `.unf` backup of an old controller is loaded from the bottom panel **Admin**, box **Restore**.
- The **Admin** panel also has **Backup Database**, which downloads a controller `.unf`.

## Map tab (Adobe Flash)

The **Map** tab is an Adobe Flash file. Browsers have blocked Flash content since
12 January 2021. Install the Ruffle extension from https://ruffle.rs to show the
map. The new mFi Server has its own map page and does not need Flash.

## Recorder

The option `record_traffic` (off by default) records the exchanges with the
controller in `/share/mfi-recordings/`. It is a test bench for the compatibility
checks of the new mFi Server, not a feature for daily use.

## Full guide

See [mfi-controller/DOCS.md](https://github.com/oce-projects/oce-mfi-home-assistant/blob/main/mfi-controller/DOCS.md).
