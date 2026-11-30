"""Tests for mfi_server_next.uptime — reboot detection from reported uptime."""
import unittest

from mfi_server_next import uptime


class TestUptimeTracker(unittest.TestCase):
    """Reboot detection tests for UptimeTracker."""

    def setUp(self) -> None:
        self.tracker = uptime.UptimeTracker()
        self.mac = "002722000001"

    def test_first_inform_is_not_reboot(self) -> None:
        """CA1: the first uptime of a MAC is not a reboot."""
        self.assertFalse(self.tracker.rebooted(self.mac, 100))

    def test_higher_uptime_is_not_reboot(self) -> None:
        """CA2: an uptime higher than the previous one is not a reboot."""
        self.tracker.rebooted(self.mac, 100)
        self.assertFalse(self.tracker.rebooted(self.mac, 115))

    def test_lower_uptime_is_reboot(self) -> None:
        """CA2: an uptime lower than the previous one is a reboot."""
        self.tracker.rebooted(self.mac, 100)
        self.tracker.rebooted(self.mac, 115)
        self.assertTrue(self.tracker.rebooted(self.mac, 74))

    def test_after_reboot_higher_is_not_reboot(self) -> None:
        """CA2: after a reboot, a higher uptime is not a reboot."""
        self.tracker.rebooted(self.mac, 100)
        self.tracker.rebooted(self.mac, 115)
        self.tracker.rebooted(self.mac, 74)
        self.assertFalse(self.tracker.rebooted(self.mac, 89))

    def test_different_mac_is_independent(self) -> None:
        """CA3: different MACs are independent."""
        self.tracker.rebooted(self.mac, 100)
        self.tracker.rebooted(self.mac, 115)
        self.tracker.rebooted(self.mac, 74)
        self.assertFalse(self.tracker.rebooted("002722000002", 5))

    def test_invalid_values_are_not_stored(self) -> None:
        """CA4: non-numeric, bool, negative, and None values return False and are not stored."""
        self.tracker.rebooted(self.mac, 100)
        self.tracker.rebooted(self.mac, 115)
        self.tracker.rebooted(self.mac, 74)
        self.tracker.rebooted(self.mac, 89)
        self.assertFalse(self.tracker.rebooted(self.mac, "74"))
        self.assertFalse(self.tracker.rebooted(self.mac, True))
        self.assertFalse(self.tracker.rebooted(self.mac, -1))
        self.assertFalse(self.tracker.rebooted(self.mac, None))
        self.assertTrue(self.tracker.rebooted(self.mac, 50))


if __name__ == "__main__":
    unittest.main()
