---
title: Troubleshooting
nav_order: 6
---

# Troubleshooting

## Port 6080 is already in use

The log shows `[Errno 98] Address already in use`.

- Cause: the `mfi-controller` and `mfi-server` add-ons both use port 6080 (OBSERVED on 2026-12-08 in the log of mfi-server 1.2.0).
- Action: stop one of the two add-ons and start the other again.

## A device does not appear

- Check that the **mFi Controller** field of the device is set to `HOME-ASSISTANT-IP:6080`.
- Check that the device and the server are on the same isolated network.
- Check that UDP discovery on port 10001 and the STUN wake-up on UDP port 3478 are not blocked. Both ports come from the decompiled 2.1.11 controller and were measured on one mPower mini only (UNVERIFIED on other models); see [PROTOCOL.md](PROTOCOL.md), sections "Discovery (UDP 10001)" and "Wake-up packet (UDP 3478)".

## Wi-Fi devices after a reset

After a factory reset, a Wi-Fi device serves its setup page over TLS 1.0, which current browsers refuse. Use the Windows program mFi Wi-Fi Setup to open it. See [Wi-Fi setup](WIFI-SETUP.md).

## The Map tab is empty

The **Map** tab of the original controller is an Adobe Flash file, which browsers block. Install the Ruffle extension from `https://ruffle.rs` and reload the page.

## Where the logs are

In Home Assistant: open **Settings**, then **Apps**, open the app and press **Log**.

## More help

- [FAQ](faq.md)
- Full controller guide: [mfi-controller/DOCS.md](https://github.com/oce-projects/oce-mfi-home-assistant/blob/main/mfi-controller/DOCS.md)
