"""The external OBSW as a separate process: ``python -m c2o_fsw_sil.runtime`` (or
``c2o-fsw_sil obsw``).

Modes (see ``tools/specs/T23_fsw_sil.md`` §4 for the interface design):

``proxy`` (runs against the unmodified simulator)
    The OBSW sits where the simulator's TM/TC ports were, as the spacecraft's
    front door. The ground (MCS, harness) connects to the OBSW's TC and TM ports;
    the OBSW connects to the simulator's TC 8001 and TM 8002 as its equipment bus.
    Telecommands it owns (``Obsw.owns``) it executes; the others it passes on
    unchanged, so the simulator's own on-board model answers them. Simulator TM
    is passed down unchanged except: HK of the SIDs the OBSW owns (read as sensor
    data, then replaced by the OBSW's own reports), events in the OBSW's range
    (replaced by its own FDIR), and the S1 reports of its own actuator commands.
    Everything withheld is written to the log as ``shadow`` so a run can compare
    the two on-board softwares.

``replace`` (needs ``sim_patch/``)
    The OBSW connects to the simulator's bus port; the ground keeps talking to
    the simulator's ports. Telecommands reach the OBSW after the simulator's
    uplink gate; OBSW telemetry goes through the simulator's downlink gate.

``standalone``
    No simulator: ground ports only, sensor frames from ``--replay`` (JSON lines
    ``{"obt": s, "params": {"256": v}}``). For PUS tests of the OBSW alone.

Every packet in and out is logged as one JSON line (``--log``): the observability
property of S7 §15.6.2.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import signal
import sys
import time
from pathlib import Path

import yaml

from . import bus as B
from . import framing as F
from . import packets as P
from . import services as S
from .database import Database, load as load_db
from .obsw import Obsw, ObswConfig, SensorFrame


class Runtime:
    def __init__(self, obsw: Obsw, mode: str = "proxy", *, sim_host: str = "127.0.0.1",
                 sim_tc: int = 8001, sim_tm: int = 8002, bus_port: int = 8110,
                 ground_host: str = "127.0.0.1", ground_tc: int = 0, ground_tm: int = 0,
                 speed: float = 1.0, log_path: str | Path | None = None,
                 replay: str | Path | None = None, tick_s: float = 0.1):
        if mode not in ("proxy", "replace", "standalone"):
            raise ValueError("mode is proxy, replace or standalone")
        self.o, self.db, self.mode = obsw, obsw.db, mode
        self.sim_host, self.sim_tc, self.sim_tm, self.bus_port = sim_host, sim_tc, sim_tm, bus_port
        self.ground_host, self.ground_tc, self.ground_tm = ground_host, ground_tc, ground_tm
        self.speed, self.tick_s = float(speed), tick_s
        self.replay = Path(replay) if replay else None
        self.log_fh = open(log_path, "a", encoding="utf-8") if log_path else None
        self.tm_clients: list[asyncio.StreamWriter] = []
        self.sim_tc_w: asyncio.StreamWriter | None = None
        self.bus_w: asyncio.StreamWriter | None = None
        self.decoder = B.HkSensorDecoder(self.db, obsw.cfg.sensor_sids or list(obsw.cfg.hk))
        self.internal_seq = obsw.cfg.internal_seq_start
        self.internal_pending: dict[int, str] = {}
        self.obt_ref: tuple[float, float] | None = None
        self.stats = {"ground_tc": 0, "owned_tc": 0, "forwarded_tc": 0, "sim_tm_in": 0,
                      "sim_tm_forwarded": 0, "shadow_hk": 0, "shadow_events": 0,
                      "internal_s1": 0, "repack_equal": 0, "repack_differ": 0, "tm_down": 0,
                      "bad_records": 0}
        self.ports: dict[str, int] = {}
        self._stop = asyncio.Event()

    # ---------------------------------------------------------------- log
    def log(self, kind: str, **kw) -> None:
        if self.log_fh:
            self.log_fh.write(json.dumps({"t": round(time.time(), 4), "kind": kind, **kw},
                                         default=str) + "\n")
            self.log_fh.flush()

    def _desc(self, raw: bytes) -> dict:
        try:
            return S.describe(P.parse(raw, self.o.prof), self.db)
        except ValueError as e:
            return {"error": str(e), "hex": raw.hex()}

    # ---------------------------------------------------------------- time
    def obt_now(self) -> float:
        if self.obt_ref is None:
            return self.o.obt
        obt, mono = self.obt_ref
        return obt + (time.monotonic() - mono) * self.speed

    def _set_obt(self, obt: float) -> None:
        if self.obt_ref is None or obt >= self.obt_now() - 0.5 * self.speed:
            self.obt_ref = (obt, time.monotonic())

    # ---------------------------------------------------------------- ground side
    async def _down(self, pkts: list[bytes], vc: int = 0) -> None:
        for raw in pkts:
            self.stats["tm_down"] += 1
            self.log("down", pkt=self._desc(raw), src="obsw")
            await self._to_ground(raw, vc)
        await self._actuate()

    async def _to_ground(self, raw: bytes, vc: int = 0) -> None:
        if self.mode == "replace":
            await self._bus_send({"type": "tm", "hex": raw.hex()})
            return
        rec = F.frame(raw, vc)
        dead = []
        for w in self.tm_clients:
            try:
                w.write(rec)
                await asyncio.wait_for(w.drain(), 2.0)
            except Exception:  # noqa: BLE001 - a slow or gone client is dropped
                dead.append(w)
        for w in dead:
            self.tm_clients.remove(w)
            w.close()

    async def _ground_tm_client(self, reader, writer) -> None:
        self.tm_clients.append(writer)
        self.log("ground_tm_connect", peer=str(writer.get_extra_info("peername")))
        try:
            while not reader.at_eof() and not self._stop.is_set():
                if not await reader.read(1024):
                    break
        finally:
            if writer in self.tm_clients:
                self.tm_clients.remove(writer)
            writer.close()

    async def _ground_tc_client(self, reader, writer) -> None:
        self.log("ground_tc_connect", peer=str(writer.get_extra_info("peername")))
        while not self._stop.is_set():
            rec = await F.read_record(reader)
            if rec is None:
                break
            await self.on_ground_tc(rec[1])
        writer.close()

    async def on_ground_tc(self, raw: bytes) -> None:
        self.stats["ground_tc"] += 1
        try:
            pk = P.parse(raw, self.o.prof)
        except ValueError as e:
            self.stats["bad_records"] += 1
            self.log("up", error=str(e), hex=raw.hex())
            return
        self.log("up", pkt=S.describe(pk, self.db))
        obt = self.obt_now()
        if not pk.crc_ok:
            await self._down(self.o.reject(raw, S.ERR["bad_data"], "TC packet error control (CRC) mismatch", obt))
            return
        if self.o.owns(pk) or self.mode == "standalone":
            self.stats["owned_tc"] += 1
            await self._down(self.o.handle_tc(raw, obt))
            return
        self.stats["forwarded_tc"] += 1
        if self.mode == "replace":
            await self._bus_send({"type": "dispatch", "hex": raw.hex()})
        else:
            await self._to_sim_tc(raw)
        self.log("forward", seq=pk.seq, service=pk.service, subtype=pk.subtype)

    # ---------------------------------------------------------------- simulator side (proxy)
    async def _to_sim_tc(self, raw: bytes) -> None:
        if self.sim_tc_w is None or self.sim_tc_w.is_closing():
            self.log("sim_tc_unavailable", hex=raw.hex())
            return
        self.sim_tc_w.write(F.frame(raw))
        await self.sim_tc_w.drain()

    async def _connect(self, host: str, port: int, tries: int = 100):
        for _ in range(tries):
            try:
                return await asyncio.open_connection(host, port)
            except OSError:
                await asyncio.sleep(0.2)
        raise ConnectionError(f"cannot connect to {host}:{port}")

    async def _sim_tm_loop(self) -> None:
        reader, writer = await self._connect(self.sim_host, self.sim_tm)
        self.log("sim_tm_connected", host=self.sim_host, port=self.sim_tm)
        while not self._stop.is_set():
            rec = await F.read_record(reader)
            if rec is None:
                self.log("sim_tm_closed")
                break
            await self.on_sim_tm(*rec)
        writer.close()

    async def on_sim_tm(self, vc: int, raw: bytes) -> None:
        self.stats["sim_tm_in"] += 1
        try:
            pk = P.parse(raw, self.o.prof)
        except ValueError:
            await self._to_ground(raw, vc)
            return
        frame = self.decoder.decode(pk) if vc == 0 else None
        if frame is not None:
            sid = self.decoder.sid_of(pk)
            if self.db.hk[sid].pack(frame.values) == pk.data:
                self.stats["repack_equal"] += 1
            else:
                self.stats["repack_differ"] += 1
            self._set_obt(frame.obt)
            out = self.o.on_sensors(frame)
            if sid in self.o.cfg.hk:
                self.stats["shadow_hk"] += 1
                self.log("shadow", pkt={"service": 3, "subtype": 25, "sid": sid, "obt": pk.obt,
                                        "seq": pk.seq, "data_hex": pk.data.hex()})
                await self._down(out)
                return
            await self._down(out)
        if pk.service == 5 and len(pk.data) >= 2:
            eid = int.from_bytes(pk.data[:2], "big")
            if self.o.cfg.owns_event(eid):
                self.stats["shadow_events"] += 1
                self.log("shadow", pkt=S.describe(pk, self.db))
                return
        if pk.service == 1:
            info = S.parse_s1(pk.subtype, pk.data)
            seq = info.get("seq")
            if seq in self.internal_pending:
                self.stats["internal_s1"] += 1
                self.log("internal", label=self.internal_pending[seq], s1=info)
                if pk.subtype in (2, 4, 7, 8):
                    self.internal_pending.pop(seq, None)
                return
        self.stats["sim_tm_forwarded"] += 1
        await self._to_ground(raw, vc)

    async def _actuate(self) -> None:
        for cmd in self.o.take_actuator():
            if self.mode == "replace":
                ref = f"a{self.internal_seq}"
                self.internal_seq = self._next_internal()
                await self._bus_send(B.actuate_msg(cmd, ref))
                self.log("actuate", ref=ref, label=cmd.label, service=cmd.service, subtype=cmd.subtype,
                         data_hex=cmd.data.hex())
            elif self.mode == "proxy":
                seq = self.internal_seq
                self.internal_seq = self._next_internal()
                self.internal_pending[seq] = cmd.label
                raw = B.actuator_tc(cmd, self.o.cfg.apid, seq, self.o.prof)
                self.log("actuate", seq=seq, label=cmd.label, pkt=self._desc(raw))
                await self._to_sim_tc(raw)
            else:
                self.log("actuate_dropped", label=cmd.label)

    def _next_internal(self) -> int:
        n = self.internal_seq + 1
        return n if n <= 0x3FFF else self.o.cfg.internal_seq_start

    # ---------------------------------------------------------------- simulator side (replace)
    async def _bus_send(self, msg: dict) -> None:
        if self.bus_w is None:
            self.log("bus_unavailable", msg_type=msg.get("type"))
            return
        self.bus_w.write(B.encode(msg))
        await self.bus_w.drain()

    async def _bus_loop(self) -> None:
        reader, self.bus_w = await self._connect(self.sim_host, self.bus_port)
        await self._bus_send(B.hello_obsw(self.o.cfg.name, list(self.o.cfg.hk), self.o.cfg.events_owned))
        self.log("bus_connected", host=self.sim_host, port=self.bus_port)
        while not self._stop.is_set():
            line = await reader.readline()
            if not line:
                self.log("bus_closed")
                break
            try:
                msg = B.decode(line)
            except ValueError as e:
                self.log("bus_bad", error=str(e))
                continue
            t = msg["type"]
            if t == "sensors":
                frame = B.sensors_from_msg(msg)
                self._set_obt(frame.obt)
                await self._down(self.o.on_sensors(frame))
            elif t == "tc":
                await self.on_ground_tc(bytes.fromhex(msg["hex"]))
            elif t == "hello":
                self.log("bus_hello", msg=msg)
                if "speed" in msg:
                    self.speed = float(msg["speed"])
            else:
                self.log("bus_msg", msg=msg)

    # ---------------------------------------------------------------- replay (standalone)
    async def _replay_loop(self) -> None:
        for line in self.replay.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            msg = json.loads(line)
            frame = SensorFrame(float(msg["obt"]), {int(k): float(v) for k, v in msg["params"].items()},
                                "replay")
            self._set_obt(frame.obt)
            await self._down(self.o.on_sensors(frame))
            await asyncio.sleep(float(msg.get("wait_s", 0.0)))

    # ---------------------------------------------------------------- main loop
    async def _tick_loop(self) -> None:
        while not self._stop.is_set():
            await self._down(self.o.tick(self.obt_now()))
            await asyncio.sleep(self.tick_s)

    async def run(self, ready_file: str | Path | None = None) -> None:
        tasks = []
        if self.mode in ("proxy", "standalone"):
            tc_srv = await asyncio.start_server(self._ground_tc_client, self.ground_host, self.ground_tc)
            tm_srv = await asyncio.start_server(self._ground_tm_client, self.ground_host, self.ground_tm)
            self.ports = {"tc": tc_srv.sockets[0].getsockname()[1], "tm": tm_srv.sockets[0].getsockname()[1]}
        if self.mode == "proxy":
            r, self.sim_tc_w = await self._connect(self.sim_host, self.sim_tc)
            tasks.append(asyncio.create_task(self._sim_tm_loop()))
        elif self.mode == "replace":
            tasks.append(asyncio.create_task(self._bus_loop()))
        elif self.replay:
            tasks.append(asyncio.create_task(self._replay_loop()))
        tasks.append(asyncio.create_task(self._tick_loop()))
        self.log("start", mode=self.mode, ports=self.ports, obsw=self.o.cfg.name, profile=self.o.prof.name)
        if ready_file:
            Path(ready_file).write_text(json.dumps({"ports": self.ports, "mode": self.mode}), encoding="utf-8")
        loop = asyncio.get_running_loop()
        for sig in (signal.SIGTERM, signal.SIGINT):
            try:
                loop.add_signal_handler(sig, self._stop.set)
            except (NotImplementedError, RuntimeError):  # pragma: no cover - Windows
                pass
        await self._stop.wait()
        self.log("stop", status=self.o.status(), stats=self.stats, decoder_frames=self.decoder.frames)
        for t in tasks:
            t.cancel()
        if self.log_fh:
            self.log_fh.close()


def build_obsw(config: str | Path, eosat1: str | Path | None = None) -> Obsw:
    db: Database = load_db(eosat1)
    d = yaml.safe_load(Path(config).read_text(encoding="utf-8"))
    if not isinstance(d, dict) or d.get("schema") != "c2o.fsw_sil.obsw/1":
        raise ValueError(f"{config}: schema must be c2o.fsw_sil.obsw/1")
    return Obsw(ObswConfig.from_dict(d, db), db)


def add_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--config", required=True, help="OBSW configuration (schema c2o.fsw_sil.obsw/1)")
    p.add_argument("--mode", choices=("proxy", "replace", "standalone"), default="proxy")
    p.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    p.add_argument("--sim-host", default="127.0.0.1")
    p.add_argument("--sim-tc-port", type=int, default=8001)
    p.add_argument("--sim-tm-port", type=int, default=8002)
    p.add_argument("--bus-port", type=int, default=8110, help="replace mode: the patched simulator's bus port")
    p.add_argument("--ground-host", default="127.0.0.1")
    p.add_argument("--ground-tc-port", type=int, default=8201)
    p.add_argument("--ground-tm-port", type=int, default=8202)
    p.add_argument("--speed", type=float, default=1.0, help="simulator speed (OBT interpolation)")
    p.add_argument("--log", default=None, help="JSON-lines packet log")
    p.add_argument("--ready-file", default=None, help="write the bound ports here when listening")
    p.add_argument("--replay", default=None, help="standalone: sensor frames (JSON lines)")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-fsw_sil obsw", description="External EOSAT-1 OBSW (C2O T23)")
    add_args(p)
    return run_from_args(p.parse_args(argv))


def run_from_args(a) -> int:
    o = build_obsw(a.config, a.eosat1)
    rt = Runtime(o, a.mode, sim_host=a.sim_host, sim_tc=a.sim_tc_port, sim_tm=a.sim_tm_port,
                 bus_port=a.bus_port, ground_host=a.ground_host, ground_tc=a.ground_tc_port,
                 ground_tm=a.ground_tm_port, speed=a.speed, log_path=a.log, replay=a.replay)
    asyncio.run(rt.run(a.ready_file))
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
