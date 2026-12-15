---
title: Migration
nav_order: 5
---

# Migration

Move from the original mFi Controller to mFi Server without losing your devices.

1. Back up the old controller: in the controller web page open **Admin** and press **Backup Database**; the file is a `.unf` backup.
2. Stop the `mFi Controller (original)` app in Home Assistant.
3. Copy the `.unf` file into `/share`.
4. In the options of `mFi Server (new)`, set `device_ssh_username` and `device_ssh_password` to the administrator name and password of the old controller.
5. Start the `mFi Server (new)` app.
6. Open `mFi` in the sidebar and import the keys from the backup.
7. Open the **Search** tab, press **Search**, then press **Re-point** on every device.
8. To go back: stop `mFi Server (new)` and start `mFi Controller (original)` again.

## Note

- Devices adopted while the recorder was on with versions 0.2.0 to 0.4.0 of the `mfi-controller` add-on may point at port 16080. From 0.5.0 the recorder forwards those informs to 6080. Before you stop the recorder, check in the controller that the devices use port 6080, or adopt them again: with the recorder off, port 16080 does not answer (UNVERIFIED: that the controller points such devices back to 6080 by itself). Source: [mfi-controller/DOCS.md, How it works](https://github.com/oce-projects/oce-mfi-home-assistant/blob/main/mfi-controller/DOCS.md#how-it-works).
- Re-pointing is not tested on a real device yet.
