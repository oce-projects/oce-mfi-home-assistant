"""Tests of mfi_server_next.inform_sink: latest values, statistics and outlet states of one inform.

Offline, standard library only. Run with: python3 -m unittest discover -s mfi-server/tests_next -t mfi-server -v
"""
import unittest

from mfi_server_next import inform_sink, mpower_cfg

MAC = "002722000001"
S2 = mpower_cfg.sensor_id(MAC, 2)
RECORD = {"mac": MAC, "model": "P3E"}
PAYLOAD = {
    "mac": MAC,
    "alarm": [{"sId": S2, "entries": [{"tag": "active_pwr", "val": 12.5}, {"tag": "output", "val": 1}]}],
}


class FakeRegistry:
    def __init__(self, records):
        self.records = records
        self.seen_macs = []

    def get(self, mac):
        r = self.records.get(mac)
        return None if r is None else dict(r)

    def seen(self, mac):
        if mac == "bad":
            raise ValueError("mac")
        self.seen_macs.append(mac)


class FakeAggregator:
    def __init__(self, fail=False):
        self.calls = []
        self.fail = fail

    def add(self, mac, sensor_id, tag, value, time_ms):
        if self.fail:
            raise ValueError("value")
        self.calls.append((mac, sensor_id, tag, value, time_ms))


class TestInformSink(unittest.TestCase):
    def setUp(self):
        self.registry = FakeRegistry({MAC: dict(RECORD)})
        self.aggregator = FakeAggregator()
        self.state = {}
        self.sink = inform_sink.InformSink(self.registry, self.aggregator, self.state, clock=lambda: 1000.0)

    def test_latest_values(self):
        self.sink(MAC, PAYLOAD)
        self.assertEqual(self.sink.latest(MAC), {2: {"active_pwr": 12.5, "output": 1}})
        self.assertEqual(self.registry.seen_macs, [MAC])
        self.assertEqual(self.sink.latest("002722000009"), {})

    def test_statistics(self):
        self.sink(MAC, PAYLOAD)
        self.assertIn((MAC, S2, "active_pwr", 12.5, 1000000), self.aggregator.calls)
        self.assertIn((MAC, S2, "output", 1, 1000000), self.aggregator.calls)

    def test_output_state(self):
        self.sink(MAC, PAYLOAD)
        self.assertEqual(self.state, {f"switch.mfi_{MAC}_2": "on"})
        off_payload = {"mac": MAC, "alarm": [{"sId": S2, "entries": [{"tag": "output", "val": 0}]}]}
        self.sink(MAC, off_payload)
        self.assertEqual(self.state, {f"switch.mfi_{MAC}_2": "off"})

    def test_values_merge(self):
        self.sink(MAC, PAYLOAD)
        second = {"mac": MAC, "alarm": [{"sId": S2, "entries": [{"tag": "v_rms", "val": 229.8}]}]}
        self.sink(MAC, second)
        self.assertEqual(
            set(self.sink.latest(MAC)[2]),
            {"active_pwr", "output", "v_rms"},
        )
        self.assertEqual(self.sink.latest(MAC)[2]["v_rms"], 229.8)

    def test_aggregator_error_is_logged(self):
        sink = inform_sink.InformSink(self.registry, FakeAggregator(fail=True), {}, clock=lambda: 1000.0)
        with self.assertLogs("mfi_server_next.inform_sink", "WARNING"):
            sink(MAC, PAYLOAD)
        self.assertEqual(sink.latest(MAC), {2: {"active_pwr": 12.5, "output": 1}})

    def test_bad_mac_is_ignored(self):
        self.sink("bad", PAYLOAD)
        self.assertEqual(self.sink.latest("bad"), {})

    def test_latest_is_a_copy(self):
        self.sink(MAC, PAYLOAD)
        copy = self.sink.latest(MAC)
        copy[2]["active_pwr"] = 0
        copy[2]["new"] = 1
        self.assertEqual(self.sink.latest(MAC), {2: {"active_pwr": 12.5, "output": 1}})

    def test_unknown_model_stores_nothing(self):
        registry = FakeRegistry({MAC: {"mac": MAC, "model": "M2M"}})
        sink = inform_sink.InformSink(registry, self.aggregator, self.state, clock=lambda: 1000.0)
        sink(MAC, PAYLOAD)
        self.assertEqual(sink.latest(MAC), {})
        self.assertEqual(self.aggregator.calls, [])
        self.assertEqual(self.state, {})

    def test_bool_is_not_a_statistic(self):
        payload = {"mac": MAC, "alarm": [{"sId": S2, "entries": [{"tag": "output", "val": True}]}]}
        self.sink(MAC, payload)
        self.assertEqual(self.aggregator.calls, [])
        self.assertEqual(self.state, {f"switch.mfi_{MAC}_2": "on"})


if __name__ == "__main__":
    unittest.main()
