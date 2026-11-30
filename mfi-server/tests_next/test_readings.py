"""Tests for readings: measurements of an inform grouped by outlet (standard library only)."""
import unittest

from mfi_server_next import mpower_cfg, readings

MAC = "020000000001"
S1 = mpower_cfg.sensor_id(MAC, 1)
S2 = mpower_cfg.sensor_id(MAC, 2)
PORTS = readings.sensor_ports(MAC, "P3E")


class TestReadings(unittest.TestCase):
    def test_sensor_ports_p3e(self):
        self.assertEqual(len(PORTS), 3)
        self.assertEqual(PORTS[S1], 1)
        self.assertEqual(PORTS[S2], 2)
        self.assertEqual(readings.sensor_ports(MAC, "M2M"), {})
        self.assertEqual(readings.sensor_ports("bad", "P1E"), {})
        self.assertEqual(readings.sensor_ports(MAC, None), {})

    def test_entries_and_plain_items(self):
        alarm = [
            {"sId": S1, "entries": [{"tag": "active_pwr", "val": 12.5}, {"tag": "output", "val": 1}]},
            {"sId": S2, "tag": "v_rms", "val": 229.8},
        ]
        self.assertEqual(
            readings.readings_by_port(alarm, PORTS),
            {1: {"active_pwr": 12.5, "output": 1}, 2: {"v_rms": 229.8}},
        )

    def test_unknown_sid_and_missing_val_are_skipped(self):
        alarm = [
            {"sId": "ffffffffffffffffffffffff", "tag": "v_rms", "val": 230},
            {"sId": S1, "tag": "pf"},
            {"sId": ["x"], "tag": "pf", "val": 1},
        ]
        self.assertEqual(readings.readings_by_port(alarm, PORTS), {})

    def test_last_duplicate_tag_wins(self):
        alarm = [
            {"sId": S1, "tag": "pf", "val": 0.9},
            {"sId": S1, "tag": "pf", "val": 0.95},
        ]
        self.assertEqual(readings.readings_by_port(alarm, PORTS), {1: {"pf": 0.95}})

    def test_not_a_list(self):
        self.assertEqual(readings.readings_by_port(None, PORTS), {})
        self.assertEqual(readings.readings_by_port("x", PORTS), {})


if __name__ == "__main__":
    unittest.main()
