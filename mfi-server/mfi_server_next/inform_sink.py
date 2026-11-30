"""Applies each accepted inform to the latest values, the statistics and the outlet states. Clean room, standard library only."""
import logging
import sqlite3
import threading
import time

from mfi_server_next import readings

logger = logging.getLogger(__name__)


class InformSink:
    def __init__(self, registry, aggregator=None, output_state=None, clock=time.time):
        self._registry = registry
        self._aggregator = aggregator
        self._output_state = output_state
        self._clock = clock
        self._lock = threading.Lock()
        self._latest = {}

    def __call__(self, mac, payload) -> None:
        with self._lock:
            try:
                self._registry.seen(mac)
            except ValueError:
                return
            record = self._registry.get(mac)
            model = record.get("model") if record else None
            ports = readings.sensor_ports(mac, model)
            alarm = payload.get("alarm") if isinstance(payload, dict) else None
            values = readings.readings_by_port(alarm, ports)
            ids = {port: sid for sid, port in ports.items()}
            time_ms = int(self._clock() * 1000)
            for port, tags in values.items():
                for tag, val in tags.items():
                    self._latest.setdefault(mac, {}).setdefault(port, {})[tag] = val
                    if tag == "output" and self._output_state is not None:
                        self._output_state[f"switch.mfi_{mac}_{port}"] = "on" if val else "off"
                    if self._aggregator is not None and isinstance(val, (int, float)) and not isinstance(val, bool):
                        try:
                            self._aggregator.add(mac, ids[port], tag, val, time_ms)
                        except (ValueError, sqlite3.Error) as exc:
                            logger.warning("reading not stored for %s: %s", mac, type(exc).__name__)

    def latest(self, mac) -> dict:
        with self._lock:
            return {port: dict(tags) for port, tags in self._latest.get(mac, {}).items()}
