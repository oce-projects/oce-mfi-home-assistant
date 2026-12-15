# Changelog

All notable changes to this repository. Each add-on has its own CHANGELOG.md.

## 0.62.0 - 2026-12-15

- The GitHub "About" section of the repository (description, website and topics) is now written in a file inside the repository instead of being edited by hand on the website.
- New tool `tools/github_repo_metadata.py` compares that file with the current GitHub settings and prints the differences; with `--write` it applies the new description, website and topics.
- By default the tool only reads and reports, so it never changes the repository settings unless `--write` is given and a `GITHUB_TOKEN` is available.
- The description prepared in the file mentions the mPower mini and the local mfi-server with MQTT, and 20 topics are set so the project is easier to find on GitHub.
- The README badges now show live values: the release, the mFi Server and mFi Controller versions and the supported architectures are read from the repository, so they never go stale.
- The static license badge was replaced by the one that follows the license file of the repository.
- The installation section has a new "Add app repository" button that opens your Home Assistant with this repository ready to add; the written steps stay for those who do not use My Home Assistant.
- The title and the two support buttons stay first in the README, before the badges.
- A new offline test keeps the README badges and the add-repository button in sync with the files of the repository.
- New public documentation site at https://oce-projects.github.io/oce-mfi-home-assistant/, served from the `docs/` folder of the main branch, with the README linking to it.
- The site covers installation, the original controller, mFi Server, migration, troubleshooting and the FAQ, so the setup no longer depends on the README and the technical files only.
- The installation guide explains the optional MQTT broker and warns that the two add-ons cannot run at the same time because both use port 6080.
- The migration guide gives numbered steps to move from the original controller to mFi Server, including how to go back.
- The home page repeats the supported devices table, the add repository button and the security advice to keep the devices on an isolated network.

## 0.61.4 - 2026-12-15

- The entries of the root changelog from version 0.49.0 to 0.57.0 are now in English, like the rest of the repository.
- A new offline test checks that the repository text stays in English; only the Italian language catalogues are allowed.

## 0.61.3 - 2026-12-08

- The entries of the root changelog for the latest versions are now in English, like the rest of the repository.

## 0.61.2 - 2026-12-03

- The README was rewritten in English with the device names (mPower, mPort, mFi Controller 2.1.11) and a table of the supported devices with their status.
- New FAQ section in the README and a new plan row for the mFi Wi-Fi Setup tool for Windows.
- The guide of the original controller explains how to see the Map tab without Adobe Flash Player, with the open source Ruffle extension; Flash files from third-party sites must not be downloaded.
- Added the support buttons to the README and the Sponsor button of the repository.

## 0.61.1 - 2026-12-03

- AGENTS.md now says that only DevAgentAi's release role raises the version of the repo component (VERSION and the root CHANGELOG.md), not single tickets.
- The rules for developers are clearer and no longer block documentation tickets with a false REJECT for a missing version.

## 0.61.0 - 2026-12-03

- An adopted mPower that restarts receives the outlet configuration again, so the outlets come back with their saved settings without manual work.

## 0.60.0 - 2026-11-30

- mfi-server 1.2.0: mPower outlets are configured and measured as with the 2.1.11 controller (full setparam, resend after a restart, measurements to MQTT and statistics).

## 0.59.1 - 2026-11-30

- mfi-server: added an internal reading of the mPower measurements grouped by outlet; for now nothing changes in how the server is used.

## 0.59.0 - 2026-11-30

- An adopted mPower that comes back with a different configuration now also receives the management configuration and the outlet configuration, not only the configuration number.
- With the outlet configuration, the mPower outlets report power measurements.
- The management configuration is sent only when the server knows a valid inform address.
- Devices that are not mPower still receive only the configuration number, as before.

## 0.58.0 - 2026-11-30

- `mfi-server/mfi_server_next/inform_sink.py`: new module that, for every valid inform of a device with a known model, updates the latest outlet values, the statistics and the on/off state of the outlets (`switch.mfi_<mac>_<outlet>`).
- A reading that the database or the statistics do not accept is logged as a warning, without stopping the processing of the inform.
- The module is not connected to the running server yet: for now the behaviour of the server does not change.

## 0.57.1 - 2026-11-30

- CHANGELOG: the example MAC address in the 0.49.1 entry is now the documented test fixture address, so the private data scan is green again.

## 0.57.0 - 2026-11-30

- `mfi-server/mfi_server_next/mpower_cfg.py`: added the function `build_mgmt_cfg()`, which builds the `mgmt_cfg` text of the setparam like the 2.1.11 controller, with the fields `mgmt.is_default`, `mgmt.cfgversion`, `mgmt.portversion` and `mgmt.servers.1.url`.
- `mfi-server/tests_next/test_mpower_cfg.py`: new tests for the behaviour of the function, including the rejection of invalid values and the absence of `authkey`.

## 0.56.0 - 2026-11-30

- `mfi-server/mfi_server_next/udp_discovery.py`: added the function `classify()` with the constants `IGNORE`, `KNOWN` and `PENDING`, which copy the behaviour of the 2.1.11 controller (a device with default False and an unknown MAC is ignored, one already in the registry is known, one with default True or without the field is pending).
- `mfi-server/tests_next/test_discovery_rule.py`: new tests that check that `classify()` follows the logic of the original controller, including the rejection of MAC addresses with colons or without a MAC.

## 0.55.0 - 2026-11-30

- mfi-server: the server now answers STUN requests on UDP port 3478, turned on together with the UDP discovery; if the port is already in use, a warning is logged instead of raising an exception.

## 0.54.0 - 2026-11-30

- mfi-server: adds `udp_discovery.AnnouncementListener`, which passively listens to the device announcements on port 10001 (broadcast and multicast 233.89.188.1), so devices are discovered automatically when they announce themselves.

## 0.53.0 - 2026-11-30

- mfi-server: the new module mpower_cfg builds the port_cfg of mPower devices (P1E, P3E) with a deterministic sensorId, custom labels and the relay state, as observed in the 2.1.11 controller.

## 0.52.0 - 2026-11-30

- Discovery: UniFi devices adopted by another controller no longer enter the registry.
- Discovery: devices with default True or unknown enter as pending, with model and IP.
- Discovery: devices that are already adopted stay adopted.
- Discovery: passive listening to UDP announcements in the background.

## 0.51.0 - 2026-11-30

- `mfi-server/mfi_server_next/uptime.py`: a new `UptimeTracker` class that detects device reboots by comparing reported uptime values; invalid values are silently ignored and each MAC is tracked independently.

## 0.50.0 - 2026-11-30

- mfi-server: the `stun` module has a function `serve(sock, stop)` that listens on a UDP socket and answers STUN Binding Requests with `build_binding_response`, with a configurable timeout and error logging.

## 0.49.1 - 2026-11-30

- Devices that send the MAC address with colons (e.g. `00:27:22:00:00:01`) or in upper case are no longer rejected with 400.
- Queued commands are delivered also when the MAC address in the message uses colons.
- The normalized MAC address (without colons, in lower case) is always used internally for lookups and for the command queue.

## 0.49.0 - 2026-11-30

- mfi-server: the new module `mfi-server/mfi_server_next/stun.py` provides `build_binding_response(request, addr)`, which builds a STUN Binding Response (RFC 3489) for the device; the transaction ID of the request is copied into the response, and invalid input returns `None` without exceptions.

## 0.48.0 - 2026-11-29

- mfi-server 1.1.0: STUN answer on UDP 3478, passive discovery on UDP 10001 and the controller rule for devices of another controller.
- docs/PROTOCOL.md: the STUN exchange, the spontaneous discovery announcement and the adopt call seen in the recording of 2026-11-20.

## 0.47.3 - 2026-11-29

- `docs/PROTOCOL.md`: three new paragraphs based on the recording of 2026-11-20 — how the web page adopts a device, the device's STUN behavior after adoption, and the spontaneous announcement on UDP 10001.

## 0.47.2 - 2026-11-21

- `VERSION` was left at 0.47.0 after the 0.47.1 entry was written by the automatic release; now it matches the newest changelog entry again. No add-on behaviour changes.

## 0.47.1 - 2026-11-21

- The repository version file now matches the newest changelog entry; no add-on behaviour changes.

## 0.47.0 - 2026-11-21

- mfi-wifi-setup: the program has an icon in the Windows `.exe` file and in its window.
- The icon is optional: if the icon file is missing, the program still starts without it.

## 0.46.6 - 2026-11-21

- mfi-controller 0.5.0: the controller keeps the inform port 6080 also while recording; the recorder captures 6080 passively and forwards 16080 to 6080 (ticket T-MWQ69CWH). Version 0.46.6 because 0.46.5 is already the mfi-server 1.0.1 entry.

## 0.46.5 - 2026-11-21

- mfi-server 1.0.1: Adopt and Repoint are wired in the new server, the add-on reads `/data/options.json`, the MQTT broker comes from the Supervisor, and the unused `backup_file` option is removed.

## 0.46.4 - 2026-11-21

- mfi-controller 0.4.0: passive capture of the inform port in the recorder (`--tcp-capture`, off by default); the HTTP exchanges are rebuilt from the TCP segments (ticket T-MWQ69CPR).

## 0.46.3 - 2026-11-20

- mfi-wifi-setup 0.5.2: step-by-step guide corrections.

## 0.46.2 - 2026-11-20

- mfi-controller 0.3.3: the recorder records the exchange when the client closes the connection (a log line instead of a traceback); dates of the entries 0.46.0, 0.46.1 and 0.45.2 corrected to 2026-11-20.

## 0.46.1 - 2026-11-20

- documentation only: step-by-step guide for mfi-wifi-setup (ticket T-MWPH7MOC).

## 0.46.0 - 2026-11-20

- mfi-wifi-setup 0.5.0: the program has an icon (`icon.ico` from `tools/make_icons.py`) in the `.exe` and in the window; `tools/make_icons.py` writes the ICO file. Tests in `mfi-wifi-setup/tests/test_icon.py`.

## 0.45.2 - 2026-11-20

- mfi-controller 0.3.2: the recorder forwards the Host header of the client (the web UI redirect pointed to 127.0.0.1:16443), and java and the recorder start without SUPERVISOR_TOKEN and HASSIO_TOKEN in the log.

## 0.45.1 - 2026-11-20

- mfi-controller 0.3.1: the recorder opens the raw capture socket as root and then runs as user mfi (`--user`), so passive UDP capture starts; it did not start in 0.3.0 because `--chuid` dropped NET_RAW.

## 0.45.0 - 2026-11-20

- mfi-server 1.0.0: EPIC-15 switches the add-on to the new server package `mfi_server_next` (same slug, so the add-on updates in place). It starts with `python3 -m mfi_server_next`, migrates the data at start, and shuts down cleanly on SIGTERM. Risky network functions are off by default.

## 0.44.0 - 2026-11-20

- mfi-server 0.33.0: EPIC-19 import of the old controller rules from a `.unf` backup (`mfi_server_next/rules_import.py`) into Home Assistant format automations, with a converted/skipped report, idempotent by id, a backup copy of `automations.json`, script actions disabled by default, and the "Import old rules" action in the System view.

## 0.43.0 - 2026-11-20

- mfi-server 0.32.0: EPIC-18 visual automation editor (When / And if / Then do) in the new web page, YAML round trip (mfi_server_next/editor.py) with line-numbered errors, page API routes under api/v1/editor/ (save, validate, to_yaml, from_yaml, traces), script action off by default with a warning, English and Italian.

## 0.42.1 - 2026-11-20

- mfi-server 0.31.1: EPIC-17 hardening of the controller-compatible API - require `Content-Type: application/json` on commands (CSRF guard), validate the MAC format and the outlet value (0 or 1) of `cmd/devmgr` mfi-output, and wrap the output enqueue in the same ValueError guard as kick-serial; extra abuse tests.

## 0.42.0 - 2026-11-20

- mfi-server 0.31.0: EPIC-17 controller-compatible API (`mfi_server_next/compat_api.py`) under `api/v1.0/`, OBSERVED routes only (cmd/devmgr with mfi-output and kick-serial, upd/sensor), controller meta/data envelope, admin session reused from the page API, UNVERIFIED routes kept PENDING; abuse tests.

## 0.41.0 - 2026-11-20

- mfi-server 0.30.0: EPIC-16 new server web page in style A with automatic dark theme, English and Italian, served by a fixed-list static route in `mfi_server_next/page_api.py`; views for devices, outlets, measurements, rules, events and alarms, users, maps and system; live updates over the comet long poll; no external assets.

## 0.40.0 - 2026-11-20

- mfi-server 0.29.0: EPIC-14 MQTT bridge (`mfi_server_next/mqtt.py`) and Home Assistant discovery (`mfi_server_next/mqtt_discovery.py`) - own MQTT 3.1.1 client (CONNECT/PUBLISH/SUBSCRIBE/PINGREQ, retained, last will, backoff reconnect), MqttBridge off by default when no broker is configured, ON/OFF commands routed to output tasks, discovery entities per device type; standard library only, offline tests with a fake transport.

## 0.39.0 - 2026-11-20

- mfi-server 0.28.0: EPIC-13 network and Wi-Fi tools (`mfi_server_next/network_tools.py`) all off by default - web shell to an adopted mPort Serial, SSH from the browser, UPnP announcements and the guest access page, each with its own setting and refused with 403 `disabled` when off; the web shell and browser SSH use only the stored device address, never a host/port from the request; `sensors.build_wifi_config` builds the device Wi-Fi block including RADIUS (Wi-Fi Enterprise) with the secret never logged; POST routes under `/api/v1/net/`; a `Risky functions` section in mfi-server/DOCS.md; abuse tests. Owner approval required before merge.

## 0.38.0 - 2026-11-20

- mfi-server 0.27.0: EPIC-12 maps and dashboard (`mfi_server_next/maps.py`, `MapStore`) with the `/api/v1/maps` GET/POST routes: create/read/update/delete floor-plan maps, PNG and JPEG image upload stored under the data folder's maps/ subfolder with server-generated file names and a size limit, map scale in metres or feet, lockable icons, and location/geofence/liveview/widget/template hypotheses marked as needing a device test; abuse handling for non-images, oversized images, path-traversal names and read_only writes.

## 0.37.0 - 2026-11-20

- mfi-server 0.26.0: EPIC-11 page API (`mfi_server_next/page_api.py`) and comet buffer for live updates (`mfi_server_next/comet.py`): the Page route family (login/logout, port output, backup import, comet long poll, statistics, rules, events, alarms, map placeholders, firmware download allowlist, device actions and user management) with session and admin-role checks, add-on ingress trust, JSON body limits and abuse handling (401/403/404/405/413), and an in-memory comet ring buffer with a cursor.

## 0.36.0 - 2026-11-20

- mfi-server 0.25.0: EPIC-10 system - data migration with timestamped 0600 backup copies and restore-on-failure, idempotent devices.json/history/automation upgrades, `.unf` backup import of device keys (read-only), Support Info with keys/passwords/MACs removed, and the NTP server and time zone delivered to devices through the setparam `system_cfg`.

## 0.35.0 - 2026-11-20

- mfi-server 0.24.0: EPIC-09 users (`mfi_server_next/auth.py`): PBKDF2 accounts in users.json (0600), admin and read_only roles, in-memory sessions with expiry, the existing 401/429 lockout, Home Assistant ingress trust for 172.30.32.2, and migration of the legacy password hash into one admin user.

## 0.34.0 - 2026-11-20

- mfi-server 0.23.0: EPIC-08 alarms (`mfi_server_next/alarms.py`): `alarm` and `alarmdef` tables in state.sqlite3, startup definitions created idempotently, one alarm per cause with occurrence count, acknowledge/archive and state-filtered listing, the 'Create System Alert' rule action, and one event per raised alarm.

## 0.33.0 - 2026-11-20

- mfi-server 0.22.0: EPIC-07 statistics (`mfi_server_next/stats.py`): per-minute/quarter-hour/hour/day aggregates over history.sqlite3, energy counter with reset handling, energy price and ISO currency, per-outlet monthly cost and 30-day retention.

## 0.32.0 - 2026-11-20

- mfi-server 0.21.0: EPIC-06 event log, e-mail notifications (`notify.email`) with repeat-limit throttles, and the `mfi.event` rule action (`mfi_server_next/events.py`, `rules.py`), with tests in `mfi-server/tests_next`.

## 0.31.0 - 2026-11-20

- mfi-server 0.20.0: EPIC-05 rules and scenes engine (rules.py), serial script action off by default.

## 0.30.0 - 2026-11-20

- EPIC-04 (T-MWNRGN3M): sensors and mPort in the new server (`mfi_server_next/sensors.py`, `serial.py`), with their tests in `mfi-server/tests_next`.

## 0.29.0 - 2026-11-19

- EPIC-03 (T-MWNRGMOU): UDP discovery on port 10001 in the new server (`mfi_server_next/udp_discovery.py`), with its tests in `mfi-server/tests_next/test_udp_discovery.py`.

## 0.28.0 - 2026-11-19

- EPIC-02 (T-MWNRGM6J): inform protocol, device registry, adoption, command queue, firmware and wake-up in the new server (`mfi_server_next`).

## 0.27.0 - 2026-11-19

- EPIC-01b: replay bench with synthetic fixtures for the new server.

## 0.26.0 - 2026-11-19

- feat(mfi-server): EPIC-01 shared interfaces of the new server — config, store, crypto (AES-128, PBKDF2) and BSON reader in `mfi_server_next`, with tests in `mfi-server/tests_next` (ticket T-MWNRGL7N).

## 0.25.0 - 2026-11-19

- feat(mfi-server): EPIC-00 skeleton of the new server package `mfi_server_next` and the `mfi-server/tests_next` suite (ticket T-MWNRGISH).

## 0.24.0 - 2026-11-19

- feat(mfi-controller): passive UDP capture (discovery 10001 and wake-up 3478) in the recorder, host_network and NET_RAW, TLV decoding in tools/decode_recording.py (ticket T-MWNRGIIJ).

## 0.23.2 - 2026-11-19

- docs: cross-check of the REA documents against the official Ubiquiti guides (docs/OFFICIAL-SOURCES.md); web shell and script action corrected (serial line of the mPort Serial); adoption credentials and key order resolved; missing official features added to the parity table.

## 0.23.1 - 2026-11-19

- docs: rebuild plan corrected: separate next package, compatibility test bench, web page, automation editor and import, security option A, controller-compatible API (ticket T-MWN7CLH0).

## 0.23.0 - 2026-11-19

- feat(mfi-controller): optional compatibility recorder on ports 6080 and 6443, offline decoder in tools/decode_recording.py (ticket T-MWN7CKW9).

## 0.22.22 - 2026-11-19

- docs: rebuild plan for feature parity with the 2.1.11 controller (ticket T-MWMSGNAB).

## 0.22.21 - 2026-11-19

- docs: SSH, webshell, UPnP and Wi-Fi configuration of the 2.1.11 controller (clean room report) (ticket T-MWMRRHDF).

## 0.22.20 - 2026-11-19

- docs: backup, database and settings of the 2.1.11 controller (clean room report) (ticket T-MWMRRD6J).

## 0.22.19 - 2026-11-19

- docs: locations, dashboards and widgets of the 2.1.11 controller (clean room report) (ticket T-MWMRRC4H).

## 0.22.18 - 2026-11-19

- docs: users and permissions of the 2.1.11 controller (clean room report) (ticket T-MWMRRB2I).

## 0.22.17 - 2026-11-19

- docs: alarms and monitors of the 2.1.11 controller (clean room report) (ticket T-MWMRRA3X).

## 0.22.16 - 2026-11-19

- docs: web API and Comet of the 2.1.11 controller (clean room report) (ticket T-MWMRR8ZW).

## 0.22.15 - 2026-11-19

- docs: in-wall device functions of the 2.1.11 controller (clean room report) (ticket T-MWMRR7DD).

## 0.22.14 - 2026-11-19

- docs: mPort Serial functions of the 2.1.11 controller (clean room report) (ticket T-MWMRR5WC).

## 0.22.13 - 2026-11-19

- docs: mPort and sensor functions of the 2.1.11 controller (clean room report) (ticket T-MWMRR4K2).

## 0.22.12 - 2026-11-19

- docs: mPower functions of the 2.1.11 controller (clean room report) (ticket T-MWMRR3JI).

## 0.22.11 - 2026-11-19

- docs: firmware handling of the 2.1.11 controller (clean room report) (ticket T-MWMRR1ZI).

## 0.22.10 - 2026-11-19

- docs: device lifecycle of the 2.1.11 controller (clean room report) (ticket T-MWMRR0PZ).

## 0.22.9 - 2026-11-18

- docs: inventory of the 2.1.11 controller, 141 classes in 12 areas (clean room report) (ticket T-MWMRQZYG).

## 0.22.8 - 2026-11-18

- docs: remaining UNVERIFIED items in setparam, events, rules/scenes and statistics resolved from the full ace.jar 2.1.11 REA report (clean room) (ticket T-MWMQLEZ1).

## 0.22.7 - 2026-11-18

- docs: mPort and sensor UNVERIFIED items resolved from the full ace.jar 2.1.11 REA report (clean room) (ticket T-MWMQLEW5).

## 0.22.6 - 2026-11-18

- docs: statistics and message flow from the full REA reports (2.1.11) (ticket T-MWMH42RG).

## 0.22.5 - 2026-11-18

- docs: configuration, events, rules and statistics from the 2.1.11 controller (clean room report) (ticket T-MWMG5EW9).

## 0.22.4 - 2026-11-18

- docs: mPort and sensor protocol from the 2.1.11 controller (clean room report), from the ace.jar 2.1.11 REA report (ticket T-MWMG5ETI).

## 0.22.3 - 2026-11-17

- docs: the mPort and sensor sections of docs/PROTOCOL.md stay UNVERIFIED; the `ace.jar` 2.1.11 REA report produced no finding for them (ticket T-MWLC9LVA).

## 0.22.2 - 2026-11-17

- mfi-server 0.13.1: adoption and re-pointing work with OpenSSH 10. The default SSH options drop `ssh-dss`, and the add-on removes names the local ssh does not know from `+` lists before it runs ssh (ticket T-MWL4AK4W).

## 0.22.1 - 2026-11-17

- docs: placeholder sections "Device configuration (setparam)", "Events", "Rules and scenes" and "Statistics" in docs/PROTOCOL.md; every item is UNVERIFIED (the ace.jar REA report produced no finding).

## 0.22.0 - 2026-11-17

- mfi-server 0.13.0: web page restyled in the Home Assistant style (tabs, Overview with summary tiles, device cards with SVG icons and pill switches, automatic dark theme) (ticket G1).

## 0.21.1 - 2026-11-17

- docs: placeholder section "mPort and sensors (from ace.jar 2.1.11)" in docs/PROTOCOL.md; every item is UNVERIFIED because the ace.jar REA report verified no fact (ticket T-MWKWKNJW).

## 0.21.0 - 2026-11-17

- The Windows program of `mfi-wifi-setup` is built by GitHub Actions on `windows-latest` and attached to each published release, with its sha256 file (ticket T-MWKUB27O): `.github/workflows/windows-exe.yml`, offline checks in `tests/test_windows_workflow.py`. The `.exe` is never committed.
- `mfi-wifi-setup/README.md` has a "Download" section with the hash check.
- Versions: repository 0.21.0 in `VERSION` and `CHANGELOG.md`; `mfi-wifi-setup` 0.4.2.

## 0.20.0 - 2026-11-17

- New `tools/bump_version.py`: one command raises the version in every file of a component (`repo`, `mfi-server`, `mfi-controller`, `mfi-wifi-setup`) and adds the dated CHANGELOG entry; `--check` verifies all components are consistent, `--dry-run` previews. Standard library only (ticket T-MWKUB25T).
- `tests/test_bump_version.py`: offline tests on temporary copies.
- `AGENTS.md` rule 3 lists every version file of each component and points to `tools/bump_version.py`.
- `mfi-server/tests/test_version.py` and `mfi-wifi-setup/tests/test_version.py` no longer hard-code the version.
- Versions: repository 0.20.0; `mfi-server` 0.12.1; `mfi-wifi-setup` 0.4.1.

## 0.19.0 - 2026-11-17

- `mfi-wifi-setup` 0.4.0 (ticket W2 bis): Windows build script
  `mfi-wifi-setup/build_windows.cmd` that turns the program into one `.exe`
  (PyInstaller one-file, pinned to `pyinstaller==6.22.3`, source
  https://pypi.org/project/pyinstaller/) with its sha256 file. A person builds it
  on Windows; the `.exe` is never committed.
- `.gitignore`: build output of `mfi-wifi-setup` (`dist/`, `build/`, `*.spec`) is ignored.
- Versions: repository 0.19.0 in `VERSION` and `CHANGELOG.md`; `mfi-wifi-setup` 0.4.0.

## 0.18.0 - 2026-11-17

- `mfi-server` 0.12.0: the web page shows a "New Wi-Fi device?" box after the discovery panel, with a link to the latest GitHub release where the Windows program mFi Wi-Fi Setup can be downloaded. Wi-Fi devices after a reset must be joined to the home network with it before they appear in discovery.

## 0.17.1 - 2026-11-17

- `mfi-server` 0.11.1: adoption works with the real mFi 2.1.11 firmware, whose discovery reply omits fields 21/22/23. The server now reads the model from the platform field (12) and the firmware from the version string (13/14 and 3 are parsed), so the Adopt button appears for a factory-reset mFi even when the "default" flag is absent.
- SSH adoption tells a refused factory password (`auth_failed`) apart from an unreachable device (`connection_failed`); the device page shows a specific message for each.

## 0.17.0 - 2026-11-17

- `mfi-server` 0.11.0: firmware archive and device upgrade. The `mfi-server` image downloads the mFi firmware 2.1.11.1309 at build time from `dl.ubnt.com`, checks its sha256 and serves it read-only to the devices; no firmware file enters the repository.
- Update button for devices with older firmware: confirmation first, one device at a time, result confirmed within 180 seconds. The button stays hidden when the device firmware is current.
- Versions aligned: repository 0.17.0 in `VERSION` and `CHANGELOG.md`; `mfi-server` 0.11.0 in `config.yaml`, `CHANGELOG.md` and `Dockerfile`.

## 0.16.0 - 2026-11-17

- W4 of the Wi-Fi setup epic: `mfi-wifi-setup` 0.3.0, guided setup window
  (version 2). The Wi-Fi network and its password are chosen in the program,
  not on the device page. New core modules `wifi_survey.py` and
  `wifi_configure.py` (no `tkinter`). Version 1 stays as the alternative. The
  controller fields of the device are not sent.
- `mfi-wifi-setup/tests/test_no_tkinter.py` checks the two new core modules too.
- `docs/WIFI-SETUP.md` describes version 2; the encryption and auth suite
  mapping and the device behaviour after `leaveap.cgi` stay UNVERIFIED until the
  device test.
- `mfi-wifi-setup` 0.3.0 (package and changelog).

## 0.15.0 - 2026-11-17

- New program `mfi-wifi-setup/mfi_wifi_setup` (version 1 of the Windows helper for the first Wi-Fi setup of mFi devices): core bridge to the device setup page, device check, messages in Italian and English, controller address memory, and a `tkinter` window started with `python -m mfi_wifi_setup`. The core does not import `tkinter`.
- Offline tests in `mfi-wifi-setup/tests/` (standard library), run by the CI workflow in a new step.
- `mfi-wifi-setup` 0.2.0 (package, changelog, README).

## 0.14.1 - 2026-11-17

- `docs/WIFI-SETUP.md` 0.2.0: the Wi-Fi setup program is a graphical window (`tkinter`, no console) with numbered steps, a device check every 2 s and the controller address to copy; tests stay on a core module that does not import `tkinter`. Tickets W1 and W4 updated.
- `docs/PROTOCOL.md`: the device access point is an open network named `mFi` plus the last 6 hex digits of the MAC, channel 1 (measured).
- `mfi-wifi-setup` 0.1.1 (README and changelog only).

## 0.14.0 - 2026-11-17

- New folder `mfi-wifi-setup/` (0.1.0, not an add-on): Windows helper for the first setup of Wi-Fi devices. Wi-Fi devices without a Wi-Fi configuration serve their setup page only at `https://192.168.2.20` over TLS 1.0, which current browsers refuse. The prototype `prototype/legacy_tls_proxy.py` bridges the browser to that page; verified on an mPower mini (firmware v2.1.11).
- Specification of the program, tests and proposed tickets W1 to W5 in `docs/WIFI-SETUP.md`.
- `docs/PROTOCOL.md`: new section "Wi-Fi setup mode" with measured TLS facts, endpoints, form fields and states; factory state of Wi-Fi models and of the mPort from the Quick Start Guides; new label MEASURED; open questions 15 to 17.
- `docs/ARCHITECTURE.md` and `AGENTS.md`: the new component, and the decision for a Windows program instead of a browser extension.

## 0.13.2 - 2026-11-17

- Test fix (`tests/test_repository.py` 1.5.0): the private data scan now allows `192.168.2.20`, the fixed address where every mFi Wi-Fi device in setup mode serves its setup page. It is a vendor default, the same on every device in the world, not a site address. The exception is exact: other addresses of the same network are still reported (new check in the planted-sample test).

## 0.13.1 - 2026-11-16

- Password of `mfi-server set-password` (standalone mode) follows a new rule: any character is allowed (accents, spaces and symbols included), and the password must have at least 12 characters, one upper-case letter, one lower-case letter, one digit and one special character. The rule is checked in `auth.password_problems`; the error message names the missing parts and never shows the password. Behaviour change, patch release.

## 0.13.0 - 2026-11-16

- Store presentation (epic R2): the two add-ons have distinct names in the store, "mFi Server (new)" and "Ubiquiti mFi Controller (original)", with short descriptions.
- Icons and logos of both add-ons are generated by `tools/make_icons.py` (standard library only, deterministic PNG files).
- User README with a quick start; the technical sections moved to the DOCS.md files.
- English and Italian translations of the Controller option `java_max_memory_mb`.
- Versions aligned: repository 0.13.0 in `VERSION` and `CHANGELOG.md`; `mfi-server` 0.10.1; `mfi-controller` 0.1.4.

## 0.12.0 - 2026-11-16

- mfi-server web page fixed: styled discovery table and panels, discovery lists
  only mFi devices with the right Adopt/Re-point buttons, backup resolved in
  /share and the import error shown on the page.

## 0.11.2 - 2026-11-16

- Repository ready for public release: `SECURITY.md`, `CONTRIBUTING.md` and the CI workflow `.github/workflows/tests.yml`.
- Personal name stored base64-encoded in `tests/test_repository.py` (version 1.4.0), so the public test file does not contain it; new publication checks in the same file.
- English and Italian translations of the `mfi-server` options in `mfi-server/translations/`, checked by `mfi-server/tests/test_translations.py`.
- `README.md` with the CI badge and the installation steps from the add-on store; decision line in `docs/ARCHITECTURE.md`.
- Versions aligned: `mfi-server` 0.9.2 in `config.yaml`, `CHANGELOG.md`, `Dockerfile` and `__version__`; repository 0.11.2 in `VERSION` and `CHANGELOG.md`.

## 0.11.1 - 2026-11-16

- Apache License 2.0 for the repository: full text in `LICENSE`, a `License` section in `README.md` and `mfi-server/README.md`, and a badge in `README.md`. The mFi Controller stays proprietary Ubiquiti software and is not covered by the license.
- `mfi-server` image label `org.opencontainers.image.licenses` set to `Apache-2.0` (it was `NOASSERTION`); new test `mfi-server/tests/test_license.py`.
- Versions aligned: `mfi-server` 0.9.1 in `config.yaml`, `CHANGELOG.md`, `Dockerfile` and `__version__`; repository 0.11.1 in `VERSION` and `CHANGELOG.md`.

## 0.11.0 - 2026-11-16

- Epic D2 of `mfi-server` 0.9.0 (phase 2): adoption of factory-default devices and re-pointing of adopted ones, through the system `ssh` program (`openssh-client` in the add-on image). The device password reaches ssh only through an askpass helper, never on the command line and never in the logs.
- New routes `api/v1/discovery/<mac>/adopt` and `api/v1/devices/<mac>/repoint`, and «Adopt» and «Re-point» buttons in the web page.
- Versions aligned: `mfi-server` 0.9.0 in `config.yaml`, `CHANGELOG.md`, `Dockerfile` and `__version__`; repository 0.11.0 in `VERSION` and `CHANGELOG.md`.

## 0.10.0 - 2026-11-16

- Epic D1 of `mfi-server` 0.8.0 (phase 2): UDP discovery on port 10001 (`ubnt_discovery.py`), with the routes `api/v1/discovery` and `api/v1/discovery/scan`, a scan at startup, and a table of the discovered devices in the web page. The add-on runs with the host network (`host_network: true`, no `ports` block), and the new `ingress_peer` option sets the address allowed in add-on mode.
- Versions aligned: `mfi-server` 0.8.0 in `config.yaml`, `CHANGELOG.md`, `Dockerfile` and `__version__`; repository 0.10.0 in `VERSION` and `CHANGELOG.md`.

## 0.9.0 - 2026-11-16

- Epic T-MWIEDB3M: `mfi-server` runs as a standalone program, outside Home Assistant. Added systemd and Docker Compose examples, a settings example (`settings.example.json`), an environment example (`mfi-server.env.example`), a «Run without Home Assistant» guide in the `mfi-server` README, and the test `tests/test_examples.py` that keeps the examples aligned with the real settings.
- Versions aligned: `mfi-server` 0.7.0 in `config.yaml`, `CHANGELOG.md`, `Dockerfile` and `__version__`; repository 0.9.0 in `VERSION` and `CHANGELOG.md`.

## 0.8.0 - 2026-11-16

- Epic F-UI of `mfi-server` 0.6.0 (phase 2): automations web page (list, enable/disable, run, delete, YAML editor with errors, run history) and the shared `web/common.js` loaded by both pages.
- Versions aligned: `mfi-server` 0.6.0 in `config.yaml`, `CHANGELOG.md`, `Dockerfile` and `__version__`; repository 0.8.0 in `VERSION` and `CHANGELOG.md`.

## 0.7.0 - 2026-11-15

- Epic F of `mfi-server` 0.5.0 (phase 2): automation engine in the Home Assistant format (level 1), with a reduced YAML reader (`yaml_lite`), the automation model with validation, the engine (triggers, conditions, actions, modes and traces), the `automations.json` store, the `api/v1/automations*` routes, and the wiring in `__main__`. Automations are optional.
- Versions aligned: `mfi-server` 0.5.0 in `config.yaml`, `CHANGELOG.md`, `Dockerfile` and `__version__`; repository 0.7.0 in `VERSION` and `CHANGELOG.md`.

## 0.6.0 - 2026-11-15

- Epic E2 of `mfi-server` 0.4.0 (phase 2): web page with devices, outlets, measurements and history, in English and Italian, inside the Home Assistant ingress and in standalone mode.
- Versions aligned: `mfi-server` 0.4.0 in `config.yaml`, `CHANGELOG.md`, `Dockerfile` and `__version__`; repository 0.6.0 in `VERSION` and `CHANGELOG.md`.

## 0.5.0 - 2026-11-15

- `mfi-server` 0.3.0 (phase 2): HTTP JSON API (health, login and logout with a session cookie, devices, output commands, history) with a route prefix that accepts the Home Assistant ingress path; measurement history in sqlite3, kept 30 days; login for the standalone mode with a password set by `set-password` (off until it is set); add-on mode reached through ingress from 172.30.32.2 only; output commands send the wake-up packet when the device address is known, so the output changes at once; `web_port` and `history_days` settings; `config.yaml` with ingress.
- The exception for 172.30.32.2 (Home Assistant ingress address) is documented in `tests/test_repository.py`.

## 0.4.0 - 2026-11-15

- `mfi-server` 0.2.0 (phase 2): MQTT client in pure Python, Home Assistant MQTT discovery for the outlets and their measurements, and an MQTT bridge for states and output commands. The broker comes from the Supervisor in add-on mode or from the `MFI_MQTT_*` settings.
- Versions aligned: `mfi-server` 0.2.0 in `config.yaml`, `CHANGELOG.md`, `Dockerfile` and `__version__`.

## 0.3.0 - 2026-11-15

- New add-on `mfi-server` 0.1.0 (phase 2): pure Python inform core (AES-128, inform packets, `.unf` key import, device store, states, `mfi-output` commands, measurements, HTTP server, command line), standard library only, tested offline in `mfi-server/tests/`; never sends a factory reset.
- `README.md`, `AGENTS.md` and `docs/ARCHITECTURE.md` updated.

## 0.2.5 - 2026-11-15

- `docs/PROTOCOL.md` rewritten with the inform protocol specification taken from the decompiled
  controller 2.1.11 (packet format, keys, adoption, responses, commands, measurements, discovery,
  states, open questions); one line updated in `docs/ARCHITECTURE.md` and `AGENTS.md`.

## 0.2.4 - 2026-11-15

- `docs/DEVAGENTAI.md` now lists the settings actually used in DevAgentAi; `mfi-controller` 0.1.3 (security notes in `DOCS.md`).

## 0.2.3 - 2026-11-15

- private data scan covers every private IPv4 range (10/8, 172.16/12, 192.168/16) instead of three home addresses; documented exceptions in ALLOWED_MATCHES.

## 0.2.2 - 2026-11-15

- Add-on `mfi-controller` 0.1.2: versions aligned (`ARG BUILD_VERSION` in
  `Dockerfile` equals `config.yaml`; version headers removed from add-on files).
- New test: `ARG BUILD_VERSION` must equal the add-on version, and stale
  version headers left in add-on files are reported.

## 0.2.1 - 2026-11-15

- Repository renamed from `mfi-home-assistant` to `oce-mfi-home-assistant`
  (`oce-projects/oce-mfi-home-assistant` on GitHub): README title, `repository.yaml`
  URL and the test module docstring updated.

## 0.2.0 - 2026-11-15

- New add-on `mfi-controller` 0.1.0 (phase 1): original mFi Controller 2.1.11 on
  Debian 8 jessie with OpenJDK 7u261 and MongoDB 2.4.10, built and tested with
  Docker on an amd64 host (not yet on Home Assistant OS). Measurements in
  `mfi-controller/README.md`.
- New `tools/bench_mfi_controller.sh`: Docker test bench for the add-on (build,
  start, wizard, mficlient login, restart, restore of a `.unf` backup in a
  throwaway container without network). Run by a human, not by the test suite.
- AGENTS.md facts corrected: `mFi/bin/mongod` is a symlink to `/usr/bin/mongod`,
  not a placeholder; the internal MongoDB port 37017 is now measured.
- README: local add-ons folder is now `local_apps` (`/addons` in the
  Advanced SSH & Web Terminal app); install steps use the current "Apps" names.

## 0.1.0 - 2026-11-15

- Repository skeleton: README, AGENTS.md (rules for DevAgentAi), repository.yaml,
  docs (architecture, protocol notes, DevAgentAi settings), offline structure tests.
