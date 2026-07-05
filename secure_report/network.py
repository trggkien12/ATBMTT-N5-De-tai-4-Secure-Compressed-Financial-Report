from __future__ import annotations

import socket
import struct
from pathlib import Path

MAX_PACKET_SIZE = 200 * 1024 * 1024  # 200 MB demo limit


def send_package(host: str, port: int, package_bytes: bytes) -> None:
    """Send one package over TCP with 8-byte length prefix."""
    with socket.create_connection((host, port), timeout=10) as sock:
        sock.sendall(struct.pack("!Q", len(package_bytes)))
        sock.sendall(package_bytes)


def recv_exact(conn: socket.socket, size: int) -> bytes:
    chunks: list[bytes] = []
    remaining = size
    while remaining > 0:
        chunk = conn.recv(min(65536, remaining))
        if not chunk:
            raise ConnectionError("Connection closed before receiving enough data.")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def receive_package_bytes(conn: socket.socket) -> bytes:
    raw_len = recv_exact(conn, 8)
    size = struct.unpack("!Q", raw_len)[0]
    if size <= 0 or size > MAX_PACKET_SIZE:
        raise ValueError(f"Invalid packet size: {size}")
    return recv_exact(conn, size)


def listen_once(host: str, port: int) -> bytes:
    """Listen once and return the received package bytes."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((host, port))
        server.listen(1)
        conn, _addr = server.accept()
        with conn:
            return receive_package_bytes(conn)


def save_received_raw(package_bytes: bytes, path: str | Path = "received/received_package.scfr") -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(package_bytes)
    return path
