"""Tests of mfi_server_next.stun (offline)."""
from __future__ import annotations

import base64
import socket
import threading
import unittest

from mfi_server_next import stun


class TestBindingResponse(unittest.TestCase):
    """CA1-CA4: build_binding_response returns the expected response or None."""

    def test_matches_the_recorded_answer(self):
        request = base64.b64decode("AAEACAAAAAAAAAAAAAAAAAAAAAAAAwAEAAAAAA==")
        addr = ("192.0.2.75", 48299)
        expected = bytes.fromhex(
            "01010024"
            + "00" * 16
            + "000100080001bcabc000024b"
            + "0004000800010d9600000000"
            + "0005000800010d9600000000"
        )
        reply = stun.build_binding_response(request, addr)
        self.assertEqual(reply, expected)
        self.assertEqual(len(reply), 56)

    def test_transaction_id_is_copied(self):
        request = bytes.fromhex("00010000") + bytes(range(16))
        addr = ("192.0.2.1", 3478)
        reply = stun.build_binding_response(request, addr)
        self.assertIsNotNone(reply)
        self.assertEqual(reply[4:20], bytes(range(16)))

    def test_rejects_short_or_wrong_type(self):
        self.assertIsNone(stun.build_binding_response(b"\x00\x01", ("192.0.2.1", 3478)))
        self.assertIsNone(
            stun.build_binding_response(bytes.fromhex("0101") + bytes(18), ("192.0.2.1", 3478))
        )
        self.assertIsNone(stun.build_binding_response("text", ("192.0.2.1", 3478)))

    def test_rejects_bad_address(self):
        self.assertIsNone(stun.build_binding_response(b"\x00" * 28, ("not-an-ip", 1)))
        self.assertIsNone(stun.build_binding_response(b"\x00" * 28, ("192.0.2.1", 70000)))
        self.assertIsNone(stun.build_binding_response(b"\x00" * 28, None))




class FakeSocket:
    def __init__(self, stop, packets):
        self.stop = stop
        self.packets = list(packets)
        self.sent = []
        self.timeout = None

    def settimeout(self, value):
        self.timeout = value

    def recvfrom(self, size):
        if not self.packets:
            self.stop.set()
            raise socket.timeout()
        item = self.packets.pop(0)
        if isinstance(item, Exception):
            raise item
        return item

    def sendto(self, data, addr):
        self.sent.append((data, addr))


class TestServe(unittest.TestCase):
    """CA1-CA4: serve(sock, stop) answers STUN Binding Requests."""

    def test_answers_a_request(self):
        stop = threading.Event()
        REQUEST = base64.b64decode("AAEACAAAAAAAAAAAAAAAAAAAAAAAAwAEAAAAAA==")
        ADDR = ("192.0.2.75", 48299)
        sock = FakeSocket(stop, [(REQUEST, ADDR)])
        stun.serve(sock, stop)
        self.assertEqual(sock.sent, [(stun.build_binding_response(REQUEST, ADDR), ADDR)])
        self.assertEqual(sock.timeout, 0.5)

    def test_ignores_garbage(self):
        stop = threading.Event()
        REQUEST = base64.b64decode("AAEACAAAAAAAAAAAAAAAAAAAAAAAAwAEAAAAAA==")
        ADDR = ("192.0.2.75", 48299)
        sock = FakeSocket(stop, [(b"xx", ADDR), (REQUEST, ADDR)])
        stun.serve(sock, stop)
        self.assertEqual(len(sock.sent), 1)
        self.assertEqual(sock.sent[0][1], ADDR)

    def test_timeout_continues(self):
        stop = threading.Event()
        REQUEST = base64.b64decode("AAEACAAAAAAAAAAAAAAAAAAAAAAAAwAEAAAAAA==")
        ADDR = ("192.0.2.75", 48299)
        sock = FakeSocket(stop, [socket.timeout(), (REQUEST, ADDR)])
        stun.serve(sock, stop)
        self.assertEqual(len(sock.sent), 1)
        self.assertEqual(sock.sent[0][1], ADDR)

    def test_receive_error_stops_with_warning(self):
        stop = unittest.mock.MagicMock()
        stop.is_set.return_value = False
        sock = FakeSocket(stop, [OSError("boom")])
        with self.assertLogs("mfi_server_next.stun", "WARNING"):
            stun.serve(sock, stop)
        self.assertEqual(sock.sent, [])

    def test_stops_when_event_set(self):
        stop = unittest.mock.MagicMock()
        stop.is_set.return_value = True
        REQUEST = base64.b64decode("AAEACAAAAAAAAAAAAAAAAAAAAAAAAwAEAAAAAA==")
        ADDR = ("192.0.2.75", 48299)
        sock = FakeSocket(stop, [(REQUEST, ADDR)])
        stun.serve(sock, stop)
        self.assertEqual(sock.sent, [])


if __name__ == "__main__":
    unittest.main()
