"""Settings, all from the environment (compose passes ground.env).

=============================  ==========================================  =========
Variable                       Meaning                                     Default
=============================  ==========================================  =========
C2O_WEB_DATA                   where workspaces and runs are kept          ./c2o-web-data
C2O_WEB_AUTH                   ``iap`` (verify IAP's signed header),       local
                               ``iap-header`` (trust the e-mail header;
                               escape hatch), ``local`` (a browser cookie)
C2O_WEB_IAP_AUDIENCES          accepted JWT audiences (space separated)    (none)
C2O_WEB_INSTRUCTORS            instructor e-mails; falls back to           (none)
                               SMO_INSTRUCTORS (ground.env)
C2O_WEB_LOCAL_INSTRUCTOR       in ``local`` mode, the browser is an        1
                               instructor (the laptop is the author's)
C2O_WEB_RETENTION_H            delete a workspace this long after its      168
                               owner's last change
C2O_WEB_RUN_RETENTION_H        delete a run's results after this long      48
C2O_WEB_MAX_AGE_H              hard cap on any case file or run            720
C2O_WEB_RUN_TIMEOUT_S          wall-clock limit of one run                 120
C2O_WEB_RUN_MEM_MB             address-space limit of one run              2048
C2O_WEB_RUN_FILE_MB            largest file a run may write                64
C2O_WEB_CONCURRENCY            runs at the same time (whole server)        2
C2O_WEB_QUEUE                  runs waiting at most (whole server)         20
C2O_WEB_USER_QUOTA_MB          case files + runs per person                50
C2O_WEB_MAX_RUNS_KEPT          runs kept per person and tool               20
C2O_WEB_TOOLS                  only these tool keys (space separated)      (all found)
C2O_EOSAT1                     EOSAT-1 configuration root (read-only)      found by c2o_core
C2O_WEB_MISSIONS               worked-example mission packages             tools/missions
=============================  ==========================================  =========
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


def _int(env, name, default):
    try:
        return int(str(env.get(name, default)).strip())
    except ValueError:
        return default


def _emails(s: str) -> frozenset[str]:
    return frozenset(e.strip().lower() for e in (s or "").replace(",", " ").split() if "@" in e)


@dataclass
class Config:
    data_dir: Path = Path("c2o-web-data")
    auth: str = "local"
    iap_audiences: tuple[str, ...] = ()
    instructors: frozenset[str] = frozenset()
    local_instructor: bool = True
    retention_h: int = 168
    run_retention_h: int = 48
    max_age_h: int = 720
    run_timeout_s: int = 120
    run_mem_mb: int = 2048
    run_file_mb: int = 64
    concurrency: int = 2
    queue: int = 20
    user_quota_mb: int = 50
    max_runs_kept: int = 20
    only_tools: frozenset[str] = frozenset()
    eosat1_root: str | None = None
    numbers_file: str | None = None
    extra_sys_path: tuple[str, ...] = ()
    extra_read_roots: tuple[str, ...] = ()
    missions_dir: Path | None = None
    iap_keys: dict | None = field(default=None, repr=False)   # tests inject a JWK set

    @classmethod
    def from_env(cls, env=None) -> "Config":
        env = os.environ if env is None else env
        auth = env.get("C2O_WEB_AUTH", "local").strip().lower()
        if auth not in ("iap", "iap-header", "local"):
            raise ValueError(f"C2O_WEB_AUTH must be iap, iap-header or local (got {auth!r})")
        return cls(
            data_dir=Path(env.get("C2O_WEB_DATA", "c2o-web-data")),
            auth=auth,
            iap_audiences=tuple(env.get("C2O_WEB_IAP_AUDIENCES", "").split()),
            instructors=_emails(env.get("C2O_WEB_INSTRUCTORS") or env.get("SMO_INSTRUCTORS", "")),
            local_instructor=env.get("C2O_WEB_LOCAL_INSTRUCTOR", "1") not in ("0", "no", "false"),
            retention_h=_int(env, "C2O_WEB_RETENTION_H", 168),
            run_retention_h=_int(env, "C2O_WEB_RUN_RETENTION_H", 48),
            max_age_h=_int(env, "C2O_WEB_MAX_AGE_H", 720),
            run_timeout_s=_int(env, "C2O_WEB_RUN_TIMEOUT_S", 120),
            run_mem_mb=_int(env, "C2O_WEB_RUN_MEM_MB", 2048),
            run_file_mb=_int(env, "C2O_WEB_RUN_FILE_MB", 64),
            concurrency=max(1, _int(env, "C2O_WEB_CONCURRENCY", 2)),
            queue=max(0, _int(env, "C2O_WEB_QUEUE", 20)),
            user_quota_mb=_int(env, "C2O_WEB_USER_QUOTA_MB", 50),
            max_runs_kept=max(1, _int(env, "C2O_WEB_MAX_RUNS_KEPT", 20)),
            only_tools=frozenset(env.get("C2O_WEB_TOOLS", "").split()),
            eosat1_root=env.get("C2O_EOSAT1") or None,
            numbers_file=env.get("C2O_O1_NUMBERS") or None,
            missions_dir=Path(env["C2O_WEB_MISSIONS"]) if env.get("C2O_WEB_MISSIONS") else None,
        )
