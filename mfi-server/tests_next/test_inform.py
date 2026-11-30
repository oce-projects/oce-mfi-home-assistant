"""Tests of mfi_server_next.inform: packet decryption, the answer choice and the HTTP server.

EPIC-02, CA1 and CA2. Offline, standard library only. Packets are built here with
crypto.aes128_encrypt and struct; mfi_server/packet.py is not imported.
Run with: python3 -m unittest discover -s mfi-server/tests_next -t mfi-server -v
"""
from __future__ import annotations

import http.client
import json
import struct
import threading
import unittest
import zlib

from mfi_server_next import crypto, devices, firmware, inform, mpower_cfg, tasks, uptime

TNBU_MAGIC = 1414414933
HEADER_FORMAT = ">II6sH16sII"
MAC = "002722000001"
OTHER_MAC = "002722000002"
AUTHKEY = "0123456789abcdef0123456789abcdef"
PREV_AUTHKEY = "fedcba9876543210fedcba9876543210"
CFGVERSION = "0123456701234567"
OTHER_CFGVERSION = "fedcba9876543210"
PORTVERSION = "7654321076543210"
IV = bytes(range(16, 32))
WRONG_KEY = bytes([0x11] * 16)


def build_packet(key, payload, *, mac=MAC, iv=IV, compress=False, data_version=1):
    """Return one TNBU packet: a 40-byte header, then the payload encrypted with key (AES-128-CBC, PKCS#7)."""
    body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    flags = inform.FLAG_ENCRYPTED
    if compress:
        body = zlib.compress(body)
        flags |= inform.FLAG_COMPRESSED
    cipher = crypto.aes128_encrypt(key, iv, body)
    header = struct.pack(HEADER_FORMAT, TNBU_MAGIC, 0, bytes.fromhex(mac), flags, iv, data_version, len(cipher))
    return header + cipher


def adopted_registry(authkey=AUTHKEY):
    """Return a registry with MAC adopted under authkey."""
    registry = devices.DeviceRegistry()
    registry.adopt(MAC, x_authkey=authkey, cfgversion=CFGVERSION, portversion=PORTVERSION, model="M2M")
    return registry


class RecordRegistry:
    """A registry with one fixed record: DeviceRegistry does not store the auto_upgrade flag."""

    def __init__(self, record):
        self._record = record

    def get(self, mac):
        return dict(self._record) if mac == self._record["mac"] else None


class _CorruptRegistry:
    """A registry whose stored record has a malformed key, as a corrupt devices.json would."""

    def get(self, mac):
        return {
            "mac": mac,
            "adopted": True,
            "x_authkey": "zz",
            "x_prev_authkey": None,
            "cfgversion": CFGVERSION,
        }


class TestDecode(unittest.TestCase):
    def test_first_key_that_decrypts_wins(self):
        packet = build_packet(bytes.fromhex(AUTHKEY), {"mac": MAC, "model": "M2M"})
        keys = [WRONG_KEY, bytes.fromhex(AUTHKEY), inform.FACTORY_KEY]
        header, payload, key = inform.decode(packet, keys)
        self.assertEqual(header.mac, bytes.fromhex(MAC))
        self.assertEqual(payload, {"mac": MAC, "model": "M2M"})
        self.assertEqual(key, bytes.fromhex(AUTHKEY))

    def test_key_not_in_the_list_raises_with_status_400(self):
        packet = build_packet(WRONG_KEY, {"mac": MAC})
        with self.assertRaises(inform.InformError) as ctx:
            inform.decode(packet, [bytes.fromhex(AUTHKEY), inform.FACTORY_KEY])
        self.assertEqual(ctx.exception.status, 400)

    def test_empty_key_list_raises(self):
        packet = build_packet(bytes.fromhex(AUTHKEY), {"mac": MAC})
        with self.assertRaises(inform.InformError):
            inform.decode(packet, [])

    def test_compressed_payload_is_inflated(self):
        packet = build_packet(bytes.fromhex(AUTHKEY), {"mac": MAC, "model": "P3U"}, compress=True)
        _, payload, _ = inform.decode(packet, [bytes.fromhex(AUTHKEY)])
        self.assertEqual(payload, {"mac": MAC, "model": "P3U"})

    def test_payload_that_is_not_an_object_is_rejected(self):
        packet = build_packet(bytes.fromhex(AUTHKEY), ["not", "an", "object"])
        with self.assertRaises(inform.InformError):
            inform.decode(packet, [bytes.fromhex(AUTHKEY)])

    def test_bad_magic_is_rejected(self):
        packet = build_packet(bytes.fromhex(AUTHKEY), {"mac": MAC})
        broken = struct.pack(">I", 1) + packet[4:]
        with self.assertRaises(inform.InformError):
            inform.parse_header(broken)

    def test_short_header_is_rejected(self):
        with self.assertRaises(inform.InformError):
            inform.parse_header(b"\x00" * (inform.HEADER_LEN - 1))

    def test_unsupported_data_version_is_rejected(self):
        packet = build_packet(bytes.fromhex(AUTHKEY), {"mac": MAC}, data_version=2)
        with self.assertRaises(inform.InformError):
            inform.parse_header(packet)


class TestCandidateKeys(unittest.TestCase):
    def test_order_is_previous_then_current_then_factory(self):
        record = {"x_prev_authkey": PREV_AUTHKEY, "x_authkey": AUTHKEY}
        self.assertEqual(
            inform.candidate_keys(record),
            [bytes.fromhex(PREV_AUTHKEY), bytes.fromhex(AUTHKEY), inform.FACTORY_KEY],
        )

    def test_missing_previous_key_is_skipped(self):
        record = {"x_prev_authkey": None, "x_authkey": AUTHKEY}
        self.assertEqual(inform.candidate_keys(record), [bytes.fromhex(AUTHKEY), inform.FACTORY_KEY])

    def test_unknown_device_gets_only_the_factory_key(self):
        self.assertEqual(inform.candidate_keys(None), [inform.FACTORY_KEY])

    def test_factory_key_is_the_public_constant(self):
        self.assertEqual(inform.FACTORY_KEY.hex(), "ba86f2bbe107c7c57eb5f2690775c712")
        self.assertEqual(len(inform.FACTORY_KEY), 16)


class TestBuildInformResponse(unittest.TestCase):
    def test_known_key_gets_an_encrypted_answer(self):
        raw = build_packet(bytes.fromhex(AUTHKEY), {"mac": MAC, "cfgversion": CFGVERSION, "model": "M2M"})
        status, body = inform.build_inform_response(raw, adopted_registry())
        self.assertEqual(status, 200)
        header, reply, _ = inform.decode(body, [bytes.fromhex(AUTHKEY)])
        self.assertEqual(header.mac, bytes.fromhex(MAC))
        self.assertEqual(reply["_type"], "noop")
        self.assertIsInstance(reply["server_time_in_utc"], str)

    def test_unknown_key_gives_400_and_no_crash(self):
        raw = build_packet(WRONG_KEY, {"mac": MAC, "cfgversion": CFGVERSION})
        self.assertEqual(inform.build_inform_response(raw, adopted_registry()), (400, b""))

    def test_unknown_device_with_factory_key_gets_setdefault(self):
        raw = build_packet(inform.FACTORY_KEY, {"mac": OTHER_MAC, "model": "M2M"}, mac=OTHER_MAC)
        status, body = inform.build_inform_response(raw, devices.DeviceRegistry())
        self.assertEqual(status, 200)
        _, reply, _ = inform.decode(body, [inform.FACTORY_KEY])
        self.assertEqual(reply["_type"], "setdefault")

    def test_payload_mac_must_match_the_header(self):
        raw = build_packet(bytes.fromhex(AUTHKEY), {"mac": OTHER_MAC, "cfgversion": CFGVERSION})
        self.assertEqual(inform.build_inform_response(raw, adopted_registry()), (400, b""))

    def test_previous_key_is_accepted_after_a_key_change(self):
        registry = devices.DeviceRegistry()
        registry.adopt(MAC, x_authkey=PREV_AUTHKEY, cfgversion=CFGVERSION, portversion=PORTVERSION)
        registry.adopt(MAC, x_authkey=AUTHKEY, cfgversion=CFGVERSION, portversion=PORTVERSION)
        raw = build_packet(bytes.fromhex(PREV_AUTHKEY), {"mac": MAC, "cfgversion": CFGVERSION})
        status, body = inform.build_inform_response(raw, registry)
        self.assertEqual(status, 200)
        _, reply, _ = inform.decode(body, [bytes.fromhex(PREV_AUTHKEY)])
        self.assertEqual(reply["_type"], "noop")

    def test_corrupt_stored_key_gives_400_and_no_crash(self):
        raw = build_packet(bytes.fromhex(AUTHKEY), {"mac": MAC, "cfgversion": CFGVERSION})
        self.assertEqual(inform.build_inform_response(raw, _CorruptRegistry()), (400, b""))

    def test_unexpected_registry_error_gives_500(self):
        class _ExplodingRegistry:
            def get(self, mac):
                raise RuntimeError("boom")

        raw = build_packet(bytes.fromhex(AUTHKEY), {"mac": MAC, "cfgversion": CFGVERSION})
        self.assertEqual(inform.build_inform_response(raw, _ExplodingRegistry()), (500, b""))

    def test_factory_key_does_not_drain_an_adopted_queue(self):
        registry = adopted_registry()
        queue = tasks.TaskQueue()
        queue.enqueue(tasks.build_output_command(MAC, 1, 1))
        forged = build_packet(inform.FACTORY_KEY, {"mac": MAC, "cfgversion": CFGVERSION})
        status, _ = inform.build_inform_response(forged, registry, queue)
        self.assertEqual(status, 200)
        reply = inform.handle_inform({"mac": MAC, "cfgversion": CFGVERSION}, registry, queue)
        self.assertEqual(reply["_type"], "cmd")


class TestHandleInform(unittest.TestCase):
    def test_adopted_device_without_changes_gets_noop(self):
        reply = inform.handle_inform({"mac": MAC, "cfgversion": CFGVERSION}, adopted_registry())
        self.assertEqual(reply, {"_type": "noop", "interval": 10})

    def test_different_cfgversion_gets_setparam(self):
        reply = inform.handle_inform({"mac": MAC, "cfgversion": OTHER_CFGVERSION}, adopted_registry())
        self.assertEqual(reply, {"_type": "setparam", "cfgversion": CFGVERSION})

    def test_auto_upgrade_gets_the_upgrade_message(self):
        registry = RecordRegistry(
            {"mac": MAC, "adopted": True, "cfgversion": CFGVERSION, "auto_upgrade": True}
        )
        payload = {"mac": MAC, "model": "M2M", "version": "2.1.1.0", "cfgversion": CFGVERSION}
        reply = inform.handle_inform(payload, registry)
        self.assertEqual(reply, firmware.build_upgrade("M2M"))
        self.assertEqual(reply["_type"], "upgrade")
        self.assertEqual(reply["version"], firmware.FIRMWARE_VERSION)

    def test_upgrade_needs_auto_upgrade_on(self):
        payload = {"mac": MAC, "model": "M2M", "version": "2.1.1.0", "cfgversion": CFGVERSION}
        reply = inform.handle_inform(payload, adopted_registry())
        self.assertEqual(reply, {"_type": "noop", "interval": 10})

    def test_model_without_firmware_gets_no_upgrade(self):
        registry = RecordRegistry(
            {"mac": MAC, "adopted": True, "cfgversion": CFGVERSION, "auto_upgrade": True}
        )
        payload = {"mac": MAC, "model": "IWS1U", "version": "2.1.1.0", "cfgversion": CFGVERSION}
        reply = inform.handle_inform(payload, registry)
        self.assertEqual(reply, {"_type": "noop", "interval": 10})

    def test_queued_command_is_delivered_once(self):
        queue = tasks.TaskQueue()
        queue.enqueue(tasks.build_output_command(MAC, 1, 1))
        registry = adopted_registry()
        payload = {"mac": MAC, "cfgversion": CFGVERSION}
        reply = inform.handle_inform(payload, registry, queue)
        self.assertEqual(reply["_type"], "cmd")
        self.assertEqual(reply, tasks.build_output_command(MAC, 1, 1))
        self.assertEqual(inform.handle_inform(payload, registry, queue), {"_type": "noop", "interval": 10})

    def test_device_not_adopted_gets_setdefault(self):
        registry = devices.DeviceRegistry()
        registry.add(MAC, model="M2M")
        reply = inform.handle_inform({"mac": MAC, "cfgversion": CFGVERSION}, registry)
        self.assertEqual(reply, {"_type": "setdefault"})

    def test_unknown_device_declaring_default_gets_noop(self):
        reply = inform.handle_inform({"mac": MAC, "default": True}, devices.DeviceRegistry())
        self.assertEqual(reply, {"_type": "noop", "interval": 10})

    def test_no_payload_gives_noop_and_does_not_raise(self):
        self.assertEqual(inform.handle_inform(), {"_type": "noop", "interval": 10})
        self.assertEqual(inform.handle_inform(None, devices.DeviceRegistry(), tasks.TaskQueue()), {"_type": "noop", "interval": 10})

    def test_payload_that_is_not_an_object_gives_noop(self):
        self.assertEqual(inform.handle_inform(["x"], devices.DeviceRegistry()), {"_type": "noop", "interval": 10})

    def test_invalid_mac_gives_a_typed_answer_and_does_not_raise(self):
        reply = inform.handle_inform({"mac": "0027220000zz"}, devices.DeviceRegistry())
        self.assertIsInstance(reply["_type"], str)


class TestMacFormat(unittest.TestCase):
    """normalize_mac strips colons and lowercases; invalid values return None."""

    def test_normalize_mac(self):
        self.assertEqual(inform.normalize_mac("00:27:22:00:00:01"), "002722000001")
        self.assertEqual(inform.normalize_mac("002722000001"), "002722000001")
        self.assertEqual(inform.normalize_mac("00:27:22:00:00:0G"), None)
        self.assertEqual(inform.normalize_mac("0027220000011"), None)
        self.assertIsNone(inform.normalize_mac(None))

    def test_colon_mac_is_accepted(self):
        registry = adopted_registry()
        packet = build_packet(
            bytes.fromhex(AUTHKEY),
            {"mac": "00:27:22:00:00:01", "cfgversion": CFGVERSION},
        )
        status, _ = inform.build_inform_response(packet, registry)
        self.assertEqual(status, 200)

    def test_uppercase_mac_is_accepted(self):
        registry = adopted_registry()
        packet = build_packet(
            bytes.fromhex(AUTHKEY),
            {"mac": "00:27:22:00:00:01".upper(), "cfgversion": CFGVERSION},
        )
        status, _ = inform.build_inform_response(packet, registry)
        self.assertEqual(status, 200)

    def test_other_mac_with_colons_is_rejected(self):
        registry = adopted_registry()
        other_mac = ':'.join(f'{i:02x}' for i in (0x00, 0x27, 0x22, 0x00, 0x00, 0x02))
        packet = build_packet(
            bytes.fromhex(AUTHKEY),
            {"mac": other_mac, "cfgversion": CFGVERSION},
        )
        status, _ = inform.build_inform_response(packet, registry)
        self.assertEqual(status, 400)

    def test_queued_command_reaches_colon_mac(self):
        queue = tasks.TaskQueue()
        queue.enqueue({"mac": MAC, "cmd": "mfi-output", "port": 1, "val": 1})
        registry = adopted_registry()
        packet = build_packet(
            bytes.fromhex(AUTHKEY),
            {"mac": "00:27:22:00:00:01", "cfgversion": CFGVERSION},
        )
        inform.build_inform_response(packet, registry, queue)
        self.assertIsNone(queue.pop_for_mac(MAC))


class TestHttpServer(unittest.TestCase):
    """make_server answers real POST /inform requests on 127.0.0.1."""

    def setUp(self):
        self.server = inform.make_server(adopted_registry(), tasks.TaskQueue(), host="127.0.0.1", port=0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)

    def post(self, packet):
        conn = http.client.HTTPConnection("127.0.0.1", self.server.server_address[1], timeout=10)
        try:
            conn.request("POST", "/inform", body=packet, headers={"Content-Type": "application/x-binary"})
            response = conn.getresponse()
            return response.status, response.getheader("Content-Type"), response.read()
        finally:
            conn.close()

    def test_valid_packet_gets_a_decryptable_answer(self):
        packet = build_packet(bytes.fromhex(AUTHKEY), {"mac": MAC, "cfgversion": CFGVERSION})
        status, content_type, body = self.post(packet)
        self.assertEqual(status, 200)
        self.assertEqual(content_type, "application/x-binary")
        _, reply, _ = inform.decode(body, [bytes.fromhex(AUTHKEY)])
        self.assertEqual(reply["_type"], "noop")
        self.assertIn("server_time_in_utc", reply)

    def test_packet_with_unknown_key_gets_400_over_http(self):
        packet = build_packet(WRONG_KEY, {"mac": MAC, "cfgversion": CFGVERSION})
        status, _, body = self.post(packet)
        self.assertEqual(status, 400)
        self.assertEqual(body, b"")


class TestOnInform(unittest.TestCase):
    def test_called_with_mac_and_payload(self):
        calls = []
        packet = build_packet(bytes.fromhex(AUTHKEY), {"mac": MAC, "cfgversion": CFGVERSION, "uptime": 5})
        status = inform.build_inform_response(packet, adopted_registry(), on_inform=lambda m, p: calls.append((m, p)))[0]
        self.assertEqual(status, 200)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][0], MAC)
        self.assertEqual(calls[0][1]["uptime"], 5)

    def test_colon_mac_is_normalized(self):
        calls = []
        packet = build_packet(bytes.fromhex(AUTHKEY), {"mac": "00:27:22:00:00:01", "cfgversion": CFGVERSION})
        inform.build_inform_response(packet, adopted_registry(), on_inform=lambda m, p: calls.append((m, p)))
        self.assertEqual(calls[0][0], MAC)
        self.assertEqual(calls[0][1]["mac"], MAC)

    def test_factory_key_is_not_passed(self):
        calls = []
        packet = build_packet(inform.FACTORY_KEY, {"mac": MAC, "default": True})
        inform.build_inform_response(packet, devices.DeviceRegistry(), on_inform=lambda m, p: calls.append((m, p)))
        self.assertEqual(calls, [])

    def test_rejected_packet_is_not_passed(self):
        calls = []
        packet = build_packet(bytes.fromhex(AUTHKEY), {"mac": "002722000002"})
        status = inform.build_inform_response(packet, adopted_registry(), on_inform=lambda m, p: calls.append((m, p)))[0]
        self.assertEqual(status, 400)
        self.assertEqual(calls, [])

    def test_handler_error_keeps_the_answer(self):
        def boom(mac, payload):
            raise RuntimeError("boom")

        packet = build_packet(bytes.fromhex(AUTHKEY), {"mac": MAC, "cfgversion": CFGVERSION})
        with self.assertLogs("mfi_server_next.inform", "WARNING"):
            status = inform.build_inform_response(packet, adopted_registry(), on_inform=boom)[0]
        self.assertEqual(status, 200)


class TestFullSetparam(unittest.TestCase):
    """An adopted mPower with another cfgversion gets setparam with mgmt_cfg and port_cfg."""

    INFORM_URL = "http://192.0.2.10:6080/inform"

    def reply(self, payload, model="P1E"):
        registry = devices.DeviceRegistry()
        registry.adopt(MAC, x_authkey=AUTHKEY, cfgversion=CFGVERSION, portversion=PORTVERSION, model=model)
        return inform.handle_inform(payload, registry)

    def test_p1e_gets_cfgversion_mgmt_cfg_and_port_cfg(self):
        reply = self.reply({"mac": MAC, "cfgversion": OTHER_CFGVERSION, "inform_url": self.INFORM_URL})
        self.assertEqual(reply["_type"], "setparam")
        self.assertEqual(reply["cfgversion"], CFGVERSION)
        self.assertEqual(reply["mgmt_cfg"], mpower_cfg.build_mgmt_cfg(CFGVERSION, PORTVERSION, self.INFORM_URL))
        self.assertEqual(reply["port_cfg"], mpower_cfg.build_port_cfg(MAC, "P1E"))
        self.assertIn("vpower.1.rep_active_pwr=1", reply["port_cfg"].split("\n"))

    def test_without_inform_url_there_is_no_mgmt_cfg(self):
        reply = self.reply({"mac": MAC, "cfgversion": OTHER_CFGVERSION})
        self.assertEqual(reply["_type"], "setparam")
        self.assertNotIn("mgmt_cfg", reply)
        self.assertIn("port_cfg", reply)

    def test_inform_url_with_line_break_gives_no_mgmt_cfg(self):
        reply = self.reply({"mac": MAC, "cfgversion": OTHER_CFGVERSION, "inform_url": self.INFORM_URL + "\nx=1"})
        self.assertNotIn("mgmt_cfg", reply)
        self.assertIn("port_cfg", reply)

    def test_model_that_is_not_mpower_gets_no_port_cfg(self):
        reply = self.reply({"mac": MAC, "cfgversion": OTHER_CFGVERSION, "inform_url": self.INFORM_URL}, model="M2M")
        self.assertEqual(reply["_type"], "setparam")
        self.assertNotIn("port_cfg", reply)


class TestRebootResend(unittest.TestCase):
    """An adopted mPower whose reported uptime drops gets port_cfg again."""

    def setUp(self):
        self.registry = devices.DeviceRegistry()
        self.registry.adopt(MAC, x_authkey=AUTHKEY, cfgversion=CFGVERSION, portversion=PORTVERSION, model="P1E")
        self.tracker = uptime.UptimeTracker()

    def payload(self, uptime_value):
        return {"mac": MAC, "cfgversion": CFGVERSION, "uptime": uptime_value}

    def test_lower_uptime_resends_port_cfg(self):
        reply = inform.handle_inform(self.payload(723511), self.registry, uptime_tracker=self.tracker)
        self.assertEqual(reply["_type"], "noop")
        reply = inform.handle_inform(self.payload(74), self.registry, uptime_tracker=self.tracker)
        self.assertEqual(reply["_type"], "setparam")
        self.assertIn("vpower.1.rep_output=1", reply["port_cfg"])
        reply = inform.handle_inform(self.payload(89), self.registry, uptime_tracker=self.tracker)
        self.assertEqual(reply["_type"], "noop")

    def test_unauthenticated_inform_does_not_trigger(self):
        for uptime_value in (723511, 74, 89):
            reply = inform.handle_inform(
                self.payload(uptime_value), self.registry, uptime_tracker=self.tracker, authenticated=False
            )
            self.assertNotEqual(reply["_type"], "setparam")

    def test_without_tracker_nothing_changes(self):
        self.assertEqual(inform.handle_inform(self.payload(723511), self.registry)["_type"], "noop")
        self.assertEqual(inform.handle_inform(self.payload(74), self.registry)["_type"], "noop")

    def test_build_inform_response_passes_the_tracker(self):
        first = build_packet(bytes.fromhex(AUTHKEY), self.payload(500))
        second = build_packet(bytes.fromhex(AUTHKEY), self.payload(10))
        status, _ = inform.build_inform_response(first, self.registry, uptime_tracker=self.tracker)
        self.assertEqual(status, 200)
        status, body = inform.build_inform_response(second, self.registry, uptime_tracker=self.tracker)
        self.assertEqual(status, 200)
        _, reply, _ = inform.decode(body, [bytes.fromhex(AUTHKEY)])
        self.assertEqual(reply["_type"], "setparam")
