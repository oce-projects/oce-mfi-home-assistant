"""Reboot detection from the uptime an inform reports. Clean room, standard library only."""
import threading


class UptimeTracker:
    """Remembers the last uptime of each MAC and tells when a device restarted."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._last: dict[str, int | float] = {}

    def rebooted(self, mac, uptime) -> bool:
        """Return True when a known device reports a lower uptime than before.

        * ``uptime`` must be int or float (not bool) and >= 0.
        * ``mac`` must be a string.
        * Invalid values are silently ignored (not stored).
        """
        if not isinstance(mac, str):
            return False
        if isinstance(uptime, bool) or not isinstance(uptime, (int, float)) or uptime < 0:
            return False
        with self._lock:
            previous = self._last.get(mac)
            self._last[mac] = uptime
            return previous is not None and uptime < previous
