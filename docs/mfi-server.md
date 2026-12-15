---
title: mFi Server
nav_order: 4
---

# mFi Server

mFi Server is our own server, written in pure Python, that speaks the mFi device protocol directly and creates Home Assistant entities without vendor code. Status: in progress, not yet tested with a real device.

## Quick start

1. Install the Mosquitto broker app (optional, needed only for the entities in Home Assistant).
2. Start the app.
3. Open `mFi` in the sidebar, open the **Search** tab, press **Search**, then press **Re-point** on your devices.

## Options

| Option | Meaning |
|---|---|
| `log_level` | Log level: `debug`, `info`, `warning` or `error`. |
| `mqtt_topic_prefix` | Prefix of the MQTT topics. Default `mfi`. |
| `device_ssh_username` | Administrator name of the old controller, used to re-point devices. |
| `device_ssh_password` | Administrator password of the old controller, used to re-point devices. Never shown in the API or in the logs. |
| `allow_webshell` | Risky function, **off by default**: web shell to an adopted mPort Serial. |

This table lists the most used options only. The full list, including the risky functions that are off by default, is in [mfi-server/DOCS.md](https://github.com/oce-projects/oce-mfi-home-assistant/blob/main/mfi-server/DOCS.md#options).

## Import the keys from a controller backup

Send the controller backup (`.unf` file) from the web page, or run the command below from the folder that contains the `mfi_server` package (source: [mfi-server/DOCS.md](https://github.com/oce-projects/oce-mfi-home-assistant/blob/main/mfi-server/DOCS.md#import-the-keys-from-a-controller-backup)):

```
python3 -m mfi_server import-backup FILE --data DIR
```

The keys end up in `devices.json` inside the data folder: protect that folder and never publish it.

## MQTT and entities

The server publishes the devices and their measurements to an MQTT broker, and Home Assistant creates the entities with MQTT discovery. Without a broker the bridge does not start. The topics are `mfi/<device>/<port>/<tag>`.

## Web page

In add-on mode the page opens from the Home Assistant sidebar. In standalone mode a password is required and the port is 8099. Never expose port 8099 to the internet.

## Adopt and Repoint

Adoption and re-pointing go over SSH with the administrator credentials of the old controller. Repoint is not yet tested on a real device.

## Full guide

See [mfi-server/DOCS.md](https://github.com/oce-projects/oce-mfi-home-assistant/blob/main/mfi-server/DOCS.md).
