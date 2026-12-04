"""The TCP record framing of the EOSAT-1 TM and TC ports (written from the interface
description in ``sim/packages/smo-common/.../protocol/framing.py``'s docstring and
S7 Appendix E, not from its code).

    VC0 record:  [u16 length][packet]                         length 1..0xFFFE
    VCn record:  [u16 0xFFFF][u8 vcid][u16 length][packet]     n = 1..7

The escape word stands in for the transfer-frame VCID: real-time TM on VC0, S15
playback on VC1. TC records are always VC0.
"""
from __future__ import annotations

import asyncio
import struct

VC_ESCAPE = 0xFFFF
MAX_PACKET = 0xFFFE


def frame(packet: bytes, vcid: int = 0) -> bytes:
    n = len(packet)
    if not 1 <= n <= MAX_PACKET:
        raise ValueError(f"record length {n} outside 1..{MAX_PACKET}")
    if vcid == 0:
        return struct.pack(">H", n) + bytes(packet)
    if not 1 <= vcid <= 7:
        raise ValueError("VCID is 0..7")
    return struct.pack(">HBH", VC_ESCAPE, vcid, n) + bytes(packet)


class Deframer:
    """Incremental decoder: ``feed(bytes)`` returns the complete ``(vcid, packet)`` records."""

    def __init__(self) -> None:
        self.buf = bytearray()
        self.resyncs = 0

    def feed(self, data: bytes) -> list[tuple[int, bytes]]:
        self.buf += data
        out: list[tuple[int, bytes]] = []
        while len(self.buf) >= 2:
            n = struct.unpack(">H", self.buf[:2])[0]
            hdr, vc = 2, 0
            if n == VC_ESCAPE:
                if len(self.buf) < 5:
                    break
                vc, n = struct.unpack(">BH", self.buf[2:5])
                hdr = 5
                if vc > 7:
                    del self.buf[0]
                    self.resyncs += 1
                    continue
            if n == 0 or n > MAX_PACKET:
                del self.buf[0]
                self.resyncs += 1
                continue
            if len(self.buf) < hdr + n:
                break
            out.append((vc, bytes(self.buf[hdr:hdr + n])))
            del self.buf[:hdr + n]
        return out


async def read_record(reader: asyncio.StreamReader) -> tuple[int, bytes] | None:
    """Read one record from a stream; ``None`` at end of stream or on a bad record."""
    try:
        n = struct.unpack(">H", await reader.readexactly(2))[0]
        vc = 0
        if n == VC_ESCAPE:
            vc, n = struct.unpack(">BH", await reader.readexactly(3))
            if vc > 7:
                return None
        if n == 0 or n > MAX_PACKET:
            return None
        return vc, await reader.readexactly(n)
    except (asyncio.IncompleteReadError, ConnectionError):
        return None
