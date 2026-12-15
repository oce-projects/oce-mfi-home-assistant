---
title: Installation
nav_order: 2
---

# Installation

Install the mFi add-ons from the Home Assistant app store.

## From the app store

1. Optional, for the Home Assistant entities: install an MQTT broker app, for example Mosquitto. MQTT is optional: without a broker the server still runs.
2. In Home Assistant: Settings, Apps, App store, menu (three dots), Repositories. Add the URL `https://github.com/oce-projects/oce-mfi-home-assistant`.
3. Install the app `mFi Server (new)` from the store. The first build takes a few minutes.
4. Copy the controller backup (`.unf`) into `/share`.
5. Start the app.
6. Open `mFi` in the sidebar and import the backup from the web page.

## MQTT broker (optional)

The MQTT broker is needed only for the entities in Home Assistant: the server publishes the devices and their measurements over MQTT, and Home Assistant creates the entities with MQTT discovery. Without a broker the server still runs and its web page works.

## The two add-ons cannot run together

The `mfi-controller` and `mfi-server` add-ons both use port 6080, so they cannot run at the same time. As the `mfi-controller` documentation says: "Do not start this add-on at the same time as mFi Server: both use port 6080." With both add-ons started, the second one stops with `[Errno 98] Address already in use` (OBSERVED on 2026-12-08 in the log of mfi-server 1.2.0).

## Original controller

To run the original mFi Controller 2.1.11 in a container instead, see [Original controller](original-controller.md).

## Problems

If the installation does not work, see [Troubleshooting](troubleshooting.md).
