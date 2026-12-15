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

- Devices adopted while the recorder was on with versions 0.2.0 to 0.4.0 of the `mfi-controller` add-on may point at port 16080; re-point them, because with the recorder off port 16080 does not answer.
- Re-pointing is not tested on a real device yet.
