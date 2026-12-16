#!/usr/bin/env python3
"""Create the EOSAT-1 parameter-register example study in the SpaceCDF database.

    python scripts/seed_register_example.py

Uses the database ``DATABASE_URL`` names (default ./spacecdf.db, as the server). Run it while
the server is stopped: a running server keeps its studies in memory and would not see the new
one before its next start. On a running server the instructor uses the route instead:
``POST /api/instructor/register-example``. The study is new each time (a second run makes a
second study): delete the old one from the start page if you do not want both. The story it replays is configs/examples/eosat1_register.yaml;
see packages/spacecdf-server/src/spacecdf_server/services/register_example.py.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys

os.environ.setdefault("SPACECDF_AUTO_PROPOSE", "0")          # the story enters the tree itself
os.environ.setdefault("SPACECDF_AUTO_IRD", "0")
os.environ.setdefault("SPACECDF_REGISTER_AUTOSAMPLE", "0")   # each stage is sampled at its own date


async def main() -> int:
    from spacecdf_server.app import app
    from spacecdf_server.services import register_example
    # the application's own start-up and shut-down: database, caches, write queue
    async with app.router.lifespan_context(app):
        res = await register_example.build()
    print(json.dumps(res, indent=1))
    print(f"\nStudy {res['study_id']}: open it in SpaceCDF and choose Parameter register.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
