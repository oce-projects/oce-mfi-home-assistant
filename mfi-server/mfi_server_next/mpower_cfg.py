"""port_cfg and mgmt_cfg of the mPower outlets, as the 2.1.11 controller writes them. Clean room, standard library only."""

import hashlib
import re

from mfi_server_next import sensors

MAC_RE = re.compile(r"[0-9a-f]{12}")
SENSOR_ID_LEN = 24
DEFAULT_RELAY = 1
VERSION_RE = re.compile(r"[0-9a-f]{16}")
INFORM_URL_RE = re.compile(r"http://[A-Za-z0-9.-]+:[0-9]{1,5}/inform")


def sensor_id(mac, port) -> str:
    """Deterministic sensor id: SHA1 of "mac/port", first 24 hex chars."""
    if not isinstance(mac, str) or not MAC_RE.fullmatch(mac):
        raise ValueError("mac")
    if isinstance(port, bool) or not isinstance(port, int) or port < 1:
        raise ValueError("port")
    return hashlib.sha1(f"{mac}/{port}".encode("ascii")).hexdigest()[:24]


def build_port_cfg(mac, model, labels=None, relays=None) -> str:
    """Build the port_cfg text for an mPower outlet model.

    Returns lines separated by "\\n", without trailing newline.
    """
    if model not in sensors.MPOWER_OUTLETS:
        raise ValueError("model")
    if not isinstance(mac, str) or not MAC_RE.fullmatch(mac):
        raise ValueError("mac")

    labels = labels or {}
    relays = relays or {}

    lines = []
    for K in range(1, sensors.MPOWER_OUTLETS[model] + 1):
        label = labels.get(K, f"Outlet {K}")
        if not isinstance(label, str):
            raise ValueError("label")
        sensors._reject_line_break(label, "label")

        relay = relays.get(K, DEFAULT_RELAY)
        if isinstance(relay, bool) or relay not in (0, 1):
            raise ValueError("relay")

        lines.append(f"port.{K - 1}.model=Outlet")
        lines.append(f"port.{K - 1}.label={label}")
        lines.append(f"port.{K - 1}.sensorId={sensor_id(mac, K)}")
        lines.append(f"vpower.{K}.relay={relay}")
        lines.append(f"vpower.{K}.lock=0")
        for m in sensors.OUTLET_TAGS:
            lines.append(f"vpower.{K}.rep_{m}=1")
        for m in sensors.OUTLET_TAGS:
            lines.append(f"vpower.{K}.{m}_tag={m}")

    return "\n".join(lines)


def build_mgmt_cfg(cfgversion=None, portversion=None, inform_url=None) -> str:
    """Return the mgmt_cfg text of a setparam; values that are None are left out."""
    if cfgversion is not None and VERSION_RE.fullmatch(cfgversion) is None:
        raise ValueError("cfgversion")
    if portversion is not None and VERSION_RE.fullmatch(portversion) is None:
        raise ValueError("portversion")
    if inform_url is not None and INFORM_URL_RE.fullmatch(inform_url) is None:
        raise ValueError("inform_url")

    lines = ["mgmt.is_default=false"]
    if cfgversion is not None:
        lines.append(f"mgmt.cfgversion={cfgversion}")
    if portversion is not None:
        lines.append(f"mgmt.portversion={portversion}")
    if inform_url is not None:
        lines.append(f"mgmt.servers.1.url={inform_url}")

    return "\n".join(lines)
