"""Validation status of each method (TOOL_MAP principle 6).

A method is "validated" when at least one benchmark of kind ``published`` or ``closed form``
in ``benchmarks/`` passes; a method with only ``consistency`` cases (agreement with another
C2O number) is an "engineering estimate" and may not close a verification item on its own.
``tests/test_compliance_benchmarks.py`` runs every benchmark and checks this table against
the files, so the labels below cannot drift from the evidence.
"""
from __future__ import annotations

#: method -> benchmark ids that cover it (the status label is the i18n key compliance.status.<method>)
METHODS: dict[str, tuple[str, ...]] = {
    "lifetime": ("lifetime-exponential-closed-form-513-450", "lifetime-exponential-closed-form-400-300",
                 "lifetime-canx7-published-reentry", "lifetime-eosat1-natural-mean",
                 "lifetime-eosat1-natural-solmin", "lifetime-eosat1-disposal-mean",
                 "lifetime-eosat1-disposal-solmin"),
    "casualty": ("casualty-hst-hdbk-8719-14", "casualty-point-fragment-limit", "casualty-l2-we8-1",
                 "casualty-l2-ti-tank"),
    "collision": ("collision-poisson-closed-form", "collision-l2-catalogued-flux", "collision-l2-pc-ops-2yr"),
    "disposal_dv": ("disposal-dv-eosat1",),
    "report": (),
}
#: the status each method must have given the kinds of its benchmarks (checked by a test)
STATUS = {"lifetime": "validated", "casualty": "validated", "collision": "validated",
          "disposal_dv": "engineering estimate", "report": "evidence table"}


def status_text(method: str):
    from .text import Text
    return Text(f"compliance.status.{method}")
