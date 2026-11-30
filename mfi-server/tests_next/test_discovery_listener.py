"""Tests of udp_discovery.AnnouncementListener (EPIC-14 A6): passive listening on port 10001."""
import socket
import struct
import threading
import unittest

from mfi_server_next import udp_discovery


class FakeSocket:
    """Socket stand-in: records setsockopt/bind/settimeout/close, returns queued recvfrom results."""

    def __init__(self, recv_items=()):
        self.recv_items = list(recv_items)
        self.setsockopt_calls = []
        self.bind_calls = []
        self.timeout = None
        self.closed = False

    def setsockopt(self, level, option, value):
        self.setsockopt_calls.append((level, option, value))

    def bind(self, address):
        self.bind_calls.append(address)

    def settimeout(self, value):
        self.timeout = value

    def recvfrom(self, size):
        if self.recv_items:
            return self.recv_items.pop(0)
        raise socket.timeout("no data")

    def close(self):
        self.closed = True


BODY = (b"\x02\x00\x0a" + bytes.fromhex("002722000001") + bytes([192, 0, 2, 75])
        + b"\x15\x00\x03P1E" + b"\x17\x00\x01\x01")
ANNOUNCE = bytes([2, 6]) + struct.pack(">H", len(BODY)) + BODY
ADDR = ("192.0.2.75", 10001)


class TestAnnouncementListener(unittest.TestCase):
    def test_passes_the_announced_device(self):
        received = []
        stop = threading.Event()
        fake_sock = FakeSocket([(ANNOUNCE, ADDR)])

        def on_device(info):
            received.append(info)
            stop.set()

        udp_discovery.AnnouncementListener(on_device, sock_factory=lambda: fake_sock).run(stop)

        self.assertEqual(len(received), 1)
        self.assertEqual(received[0]["mac"], "002722000001")
        self.assertEqual(received[0]["ip"], "192.0.2.75")
        self.assertEqual(received[0]["model"], "P1E")
        self.assertIs(received[0]["default"], True)
        self.assertTrue(fake_sock.closed)
        self.assertEqual(fake_sock.bind_calls, [("", 10001)])

    def test_joins_the_multicast_group(self):
        stop = threading.Event()
        fake_sock = FakeSocket([(ANNOUNCE, ADDR)])

        def on_device(_):
            stop.set()

        udp_discovery.AnnouncementListener(on_device, sock_factory=lambda: fake_sock).run(stop)
        self.assertIn(
            (socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP,
             socket.inet_aton("233.89.188.1") + socket.inet_aton("0.0.0.0")),
            fake_sock.setsockopt_calls,
        )

    def test_bad_packet_is_skipped(self):
        received = []
        stop = threading.Event()
        fake_sock = FakeSocket([(b"\x02", ADDR), (ANNOUNCE, ADDR)])

        def on_device(info):
            received.append(info)
            if len(received) == 1:
                stop.set()

        udp_discovery.AnnouncementListener(on_device, sock_factory=lambda: fake_sock).run(stop)
        self.assertEqual(len(received), 1)
        self.assertEqual(received[0]["mac"], "002722000001")

    def test_bind_error_warns_and_returns(self):
        stop = threading.Event()
        received = []

        def on_device(_):
            received.append(1)
            stop.set()

        def factory():
            sock = FakeSocket()
            sock.bind = lambda addr: (_ for _ in ()).throw(OSError("in use"))
            return sock

        with self.assertLogs("mfi_server_next.udp_discovery", "WARNING") as cm:
            udp_discovery.AnnouncementListener(on_device, sock_factory=factory).run(stop)

        self.assertEqual(received, [])
        self.assertIn("port 10001", "\n".join(cm.output))

    def test_handler_error_does_not_stop(self):
        stop = threading.Event()
        fake_sock = FakeSocket([(ANNOUNCE, ADDR), (ANNOUNCE, ADDR)])
        call_count = [0]

        def on_device(_):
            call_count[0] += 1
            if call_count[0] == 1:
                raise RuntimeError("boom")
            stop.set()

        udp_discovery.AnnouncementListener(on_device, sock_factory=lambda: fake_sock).run(stop)
        self.assertEqual(call_count[0], 2)
        self.assertTrue(fake_sock.closed)


if __name__ == "__main__":
    unittest.main()
