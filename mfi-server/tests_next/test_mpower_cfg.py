"""Tests for mfi_server_next.mpower_cfg."""

import unittest

from mfi_server_next import mpower_cfg

MAC = "002722000001"


class TestMpowerCfg(unittest.TestCase):
    """Tests for mpower_cfg functions."""

    def test_sensor_id_shape(self):
        """sensor_id returns 24 lowercase hex chars, stable, different per port/mac."""
        sid1 = mpower_cfg.sensor_id(MAC, 1)
        self.assertEqual(len(sid1), 24)
        self.assertTrue(all(c in "0123456789abcdef" for c in sid1))
        self.assertEqual(mpower_cfg.sensor_id(MAC, 1), sid1)
        sid2 = mpower_cfg.sensor_id(MAC, 2)
        self.assertNotEqual(sid1, sid2)
        sid_other = mpower_cfg.sensor_id("002722000002", 1)
        self.assertNotEqual(sid1, sid_other)

    def test_sensor_id_rejects(self):
        """sensor_id raises ValueError for bad mac or port."""
        with self.assertRaises(ValueError):
            mpower_cfg.sensor_id("00:27:22:00:00:01", 1)
        with self.assertRaises(ValueError):
            mpower_cfg.sensor_id(MAC, 0)
        with self.assertRaises(ValueError):
            mpower_cfg.sensor_id(MAC, True)
        with self.assertRaises(ValueError):
            mpower_cfg.sensor_id(MAC, "1")

    def test_p1e_lines(self):
        """P1E port_cfg has 17 lines with the expected content."""
        cfg = mpower_cfg.build_port_cfg(MAC, "P1E")
        lines = cfg.split("\n")
        self.assertEqual(len(lines), 17)
        self.assertEqual(lines[0], "port.0.model=Outlet")
        self.assertEqual(lines[1], "port.0.label=Outlet 1")
        self.assertEqual(lines[2], "port.0.sensorId=" + mpower_cfg.sensor_id(MAC, 1))
        self.assertEqual(lines[3], "vpower.1.relay=1")
        self.assertEqual(lines[4], "vpower.1.lock=0")
        self.assertEqual(lines[5], "vpower.1.rep_output=1")
        self.assertEqual(lines[10], "vpower.1.rep_active_pwr=1")
        self.assertEqual(lines[11], "vpower.1.output_tag=output")
        self.assertEqual(lines[16], "vpower.1.active_pwr_tag=active_pwr")

    def test_p3e_has_three_outlets(self):
        """P3E port_cfg has 51 lines and three outlets."""
        cfg = mpower_cfg.build_port_cfg(MAC, "P3E")
        lines = cfg.split("\n")
        self.assertEqual(len(lines), 51)
        self.assertIn("port.2.model=Outlet", cfg)
        self.assertIn("vpower.3.lock=0", cfg)
        self.assertNotIn("vpower.4.", cfg)

    def test_labels_and_relays(self):
        """Custom labels and relays are applied; defaults are Outlet K and 1."""
        cfg = mpower_cfg.build_port_cfg(MAC, "P3E", labels={2: "Lamp"}, relays={2: 0})
        self.assertIn("port.1.label=Lamp", cfg)
        self.assertIn("vpower.2.relay=0", cfg)
        self.assertIn("vpower.1.relay=1", cfg)

    def test_rejects(self):
        """Invalid model and label with newline raise ValueError."""
        with self.assertRaises(ValueError):
            mpower_cfg.build_port_cfg(MAC, "M2M")
        with self.assertRaises(ValueError):
            mpower_cfg.build_port_cfg(MAC, "P1E", labels={1: "a\nb"})


if __name__ == "__main__":
    unittest.main()


class TestMgmtCfg(unittest.TestCase):
    """Tests for build_mgmt_cfg."""

    def test_all_values(self):
        """All three values produce four lines in the expected order."""
        result = mpower_cfg.build_mgmt_cfg(
            "0123456701234567",
            "7654321076543210",
            "http://192.0.2.10:6080/inform",
        )
        self.assertEqual(
            result,
            "mgmt.is_default=false\n"
            "mgmt.cfgversion=0123456701234567\n"
            "mgmt.portversion=7654321076543210\n"
            "mgmt.servers.1.url=http://192.0.2.10:6080/inform",
        )

    def test_all_none(self):
        """No optional values gives only is_default=false."""
        self.assertEqual(mpower_cfg.build_mgmt_cfg(), "mgmt.is_default=false")

    def test_only_cfgversion(self):
        """Only cfgversion gives two lines."""
        self.assertEqual(
            mpower_cfg.build_mgmt_cfg(cfgversion="0123456701234567"),
            "mgmt.is_default=false\nmgmt.cfgversion=0123456701234567",
        )

    def test_rejects_bad_cfgversion(self):
        """cfgversion that is not 16 hex chars raises ValueError."""
        with self.assertRaises(ValueError):
            mpower_cfg.build_mgmt_cfg(cfgversion="xyz")

    def test_rejects_bad_portversion(self):
        """portversion that is not 16 hex chars raises ValueError."""
        with self.assertRaises(ValueError):
            mpower_cfg.build_mgmt_cfg(portversion="0123456701234567\nx=1")

    def test_rejects_bad_inform_url(self):
        """inform_url that is not http://host:port/inform raises ValueError."""
        with self.assertRaises(ValueError):
            mpower_cfg.build_mgmt_cfg(inform_url="http://192.0.2.10:6080/inform\nmgmt.authkey=0")
        with self.assertRaises(ValueError):
            mpower_cfg.build_mgmt_cfg(inform_url="https://192.0.2.10:6080/inform")

    def test_no_authkey(self):
        """The result never contains authkey."""
        result = mpower_cfg.build_mgmt_cfg(
            "0123456701234567",
            "7654321076543210",
            "http://192.0.2.10:6080/inform",
        )
        self.assertNotIn("authkey", result)
