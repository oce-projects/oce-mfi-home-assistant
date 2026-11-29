"""STUN answer on UDP 3478, as the 2.1.11 controller sends it (classic STUN, RFC 3489). Clean room, standard library only."""
import logging
import socket
import struct

logger = logging.getLogger(__name__)

STUN_PORT = 3478
BINDING_REQUEST = 0x0001
BINDING_RESPONSE = 0x0101
HEADER_LEN = 20
ATTR_MAPPED_ADDRESS = 0x0001
ATTR_SOURCE_ADDRESS = 0x0004
ATTR_CHANGED_ADDRESS = 0x0005
FAMILY_IPV4 = 0x01
SOCKET_TIMEOUT_S = 0.5
RECV_SIZE = 2048


def _address_attr(attr_type, ip, port):
    """Return a STUN address attribute (12 bytes)."""
    return struct.pack(">HHBBH", attr_type, 8, 0, FAMILY_IPV4, port) + socket.inet_aton(ip)


def build_binding_response(request, addr):
    """Build a STUN Binding Response for the given request and client address.

    Returns None on invalid input, otherwise a 56-byte response.
    """
    if not isinstance(request, bytes) or len(request) < HEADER_LEN:
        return None
    if struct.unpack(">H", request[:2])[0] != BINDING_REQUEST:
        return None

    transaction_id = request[4:20]

    try:
        mapped = _address_attr(ATTR_MAPPED_ADDRESS, addr[0], addr[1])
        source = _address_attr(ATTR_SOURCE_ADDRESS, "0.0.0.0", STUN_PORT)
        changed = _address_attr(ATTR_CHANGED_ADDRESS, "0.0.0.0", STUN_PORT)
    except (OSError, TypeError, ValueError):
        return None

    body = mapped + source + changed
    return struct.pack(">HH", BINDING_RESPONSE, len(body)) + transaction_id + body


def serve(sock, stop) -> None:
    """Answer STUN Binding Requests on sock until stop (a threading.Event) is set. The socket is not closed here."""
    sock.settimeout(SOCKET_TIMEOUT_S)
    while not stop.is_set():
        try:
            data, addr = sock.recvfrom(RECV_SIZE)
        except socket.timeout:
            continue
        except OSError as exc:
            logger.warning("STUN receive failed: %s", exc)
            return
        reply = build_binding_response(data, addr)
        if reply is None:
            continue
        try:
            sock.sendto(reply, addr)
        except OSError as exc:
            logger.warning("STUN answer to %s failed: %s", addr[0], exc)
            continue
