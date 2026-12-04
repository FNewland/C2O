# CHANGES — Chapter 4 (drafting pass 2026-12-01)

- Wrote `chapters/04_mbse_open_tools.md` (about 6 650 words including a 78-line SysML v2 listing): documents vs models
  and authoritative source, NASA-HDBK-1009A model planning/set-up/metamodel/pillars, SysML v2 concepts (OMG adoption
  21 July 2025), pilot implementation, EOSAT-1 textual model, Arcadia perspectives and Capella, SpaceCDF exporters
  (Capella, ReqIF 1.2, SysML v2, ECSS-E-TM-10-25), model-to-configuration direction by phase, CubeSat reference model and
  MBSE break-even. Worked examples 4A (model check), 4B (functional chain), 4C (exchange loss audit); 7 problems.
- Scripts `ch04_sysml_rollup.py` (parses the listing from the chapter file, the single source of the model) and
  `ch04_exchange_audit.py`; numbers in `NUMBERS_ch04.md`. Figures fig_d2_04_1_sysml, fig_d2_04_2_arcadia,
  fig_d2_04_3_exchange. New source OMG-REQIF in `SOURCES_ch04.md`.
- Plan deviations / unresolved:
  - The SysML v2 listing was **not run in the pilot implementation's Jupyter kernel** in this pass: GitHub release downloads
    are blocked from this environment. The listing uses a conservative subset of the textual notation; the chapter says the
    script checks its numbers without a SysML tool and makes running it Problem 4.1. Action for the next pass: parse it with
    the 2026-09.1 kernel and fix any syntax the release rejects (the chapter text and the regex script read the same block).
  - Worked example 4B describes SpaceCDF's Capella export from the exporter source; no Capella project was generated or
    opened (SpaceCDF server and Capella not run here). The plan's `models/eosat1.sysml` file is not created: the model lives
    in the chapter (files outside the named set were not written).
  - Loss audit 4C is a source-code audit with asserted patterns plus a stdlib ReqIF round trip; the SpaceCDF ReqIF adapter
    itself was not executed (its `reqif` dependency is not installed).
- Model findings shown in the text (not new DR numbers): the zero-mass `pcdu` part (no thermal node for the power
  conditioning unit; mass inside the X-01 unallocated line) and the unallocated 0.77 kg; the image-size gap D2-DR-21.
- Process note: while checking figures I ran every script in figures/scripts/, which regenerated the other chapters' PNGs
  from their own scripts (no script or source edited).
