"""Measurements of an inform, grouped by outlet through the sensor id. Clean room, standard library only."""
from mfi_server_next import mpower_cfg, sensors


def sensor_ports(mac, model) -> dict:
    """{sensor id: outlet number} of an mPower; {} for another model or a bad MAC."""
    if not isinstance(model, str) or model not in sensors.MPOWER_OUTLETS:
        return {}
    try:
        return {
            mpower_cfg.sensor_id(mac, k): k
            for k in range(1, sensors.MPOWER_OUTLETS[model] + 1)
        }
    except ValueError:
        return {}


def readings_by_port(alarm, ports) -> dict:
    """{outlet: {tag: value}} from the inform alarm list; readings with an unknown sId are left out."""
    result = {}
    for reading in sensors.parse_measurements(alarm):
        sid = reading.get("sId")
        tag = reading.get("tag")
        if not isinstance(sid, str) or sid not in ports:
            continue
        if not isinstance(tag, str) or "val" not in reading:
            continue
        result.setdefault(ports[sid], {})[tag] = reading["val"]
    return result
