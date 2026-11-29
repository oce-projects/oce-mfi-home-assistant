"""Tests of udp_discovery.classify (EPIC-14 A5): the controller's classification rule."""
import unittest

from mfi_server_next import udp_discovery


class TestClassify(unittest.TestCase):
    """Verify classify() follows the 2.1.11 controller logic."""

    FAKE_MAC = "002722000001"

    def test_unknown_mac_with_default_false_is_ignore(self):
        result = udp_discovery.classify({"mac": self.FAKE_MAC, "default": False}, set())
        self.assertEqual(result, udp_discovery.IGNORE)

    def test_known_mac_is_known_even_with_default_false(self):
        known = {self.FAKE_MAC}
        result = udp_discovery.classify({"mac": self.FAKE_MAC, "default": False}, known)
        self.assertEqual(result, udp_discovery.KNOWN)

    def test_default_true_is_pending(self):
        result = udp_discovery.classify({"mac": self.FAKE_MAC, "default": True}, set())
        self.assertEqual(result, udp_discovery.PENDING)

    def test_default_none_is_pending(self):
        result = udp_discovery.classify({"mac": self.FAKE_MAC, "default": None}, set())
        self.assertEqual(result, udp_discovery.PENDING)

    def test_mac_none_is_ignore(self):
        result = udp_discovery.classify({"mac": None}, set())
        self.assertEqual(result, udp_discovery.IGNORE)

    def test_mac_with_colons_is_ignore(self):
        result = udp_discovery.classify({"mac": "00" + ":" + "27" + ":" + "22" + ":" + "00" + ":" + "00" + ":" + "01"}, set())
        self.assertEqual(result, udp_discovery.IGNORE)

    def test_non_dict_input_is_ignore(self):
        result = udp_discovery.classify("x", set())
        self.assertEqual(result, udp_discovery.IGNORE)


if __name__ == "__main__":
    unittest.main()
