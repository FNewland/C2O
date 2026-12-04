"""portal_catalog.py: what the C2O welcome page (portal.py) lists.

The page follows a mission through its lifecycle, from concept to orbit:

    Design -> Detailed design -> Build -> Test -> Launch -> Operate -> Review

``STAGES`` gives each stage its title, a short subtitle, the stage's goal
and what it hands on to the next stage (the connection the page draws).
``ENG_TOOLS`` are the engineering tools of ``tools/`` (TOOL_MAP.md), served
by the tools host at ``https://tools.<domain>/<key>``; the screens served
by the simulator suite itself (mission control, planner, ...) stay in
``portal.SERVICES`` because each one has its own host and status probe.

Every English string is marked with ``T()``; its French entry lives in the
tools catalogue ``smo_common/ui/i18n/tools/fr.json``. Stage titles are
translated with the ``stage`` context (catalogue key ``<English>_stage``),
because the bare words ("Design", "Test") already have other entries.

GPL-3.0, like the rest of sim/.
"""
from __future__ import annotations

from dataclasses import dataclass


def T(s: str) -> str:
    """Marks an English UI string for the tools catalogue."""
    return s


#: i18n context of the stage titles (catalogue key "<title>_stage").
STAGE_CONTEXT = "stage"


@dataclass(frozen=True)
class Stage:
    key: str
    title: str        # translated with data-i18n-context="stage"
    sub: str          # what the stage covers, a few words
    goal: str         # one sentence: what the team does here
    handoff: str      # one sentence: what goes on to the next stage
    icon: str         # portal_icons symbol


STAGES: tuple[Stage, ...] = (
    Stage("design", T("Design"), T("Concept and Phase A"),
          T("Agree what the mission must do and size a first spacecraft as a team."),
          T("Passes the requirements, budgets and baseline design to detailed design."),
          "concept"),
    Stage("detailed", T("Detailed design"), T("Analysis, Phases B and C"),
          T("Check each subsystem in depth against the requirements and close the margins."),
          T("Passes checked budgets, loads and margins to the build."),
          "tools"),
    Stage("build", T("Build"), T("Boards, harness, gateware, software, parts"),
          T("Turn the design into hardware and flight software you can integrate."),
          T("Passes boards, harness, software and parts to integration and test."),
          "pcb"),
    Stage("test", T("Test"), T("Assembly, integration and test"),
          T("Show, with test evidence, that the spacecraft meets its requirements."),
          T("Passes a qualified spacecraft and its test reports to the launch campaign."),
          "ait"),
    Stage("launch", T("Launch"), T("Launch interface"),
          T("Show that the spacecraft fits its dispenser and is ready to hand over."),
          T("Passes a spacecraft in orbit to the operations team."),
          "launch"),
    Stage("operate", T("Operate"), T("Fly EOSAT-1"),
          T("Fly the spacecraft from mission control: plan passes, send commands, read telemetry."),
          T("Passes telemetry, events and anomalies to the reviews."),
          "ops"),
    Stage("review", T("Review"), T("Reviews and compliance"),
          T("Gather the evidence for each review and check the debris-mitigation rules."),
          T("Lessons from operations and reviews feed the next mission concept."),
          "review"),
)

STAGE_KEYS = tuple(s.key for s in STAGES)


@dataclass(frozen=True)
class EngTool:
    key: str          # the path on the tools host: https://tools.<domain>/<key>
    stage: str
    name: str
    purpose: str
    icon: str


ENG_TOOLS: tuple[EngTool, ...] = (
    # Detailed design and analysis
    EngTool("se_trace", "detailed", T("Requirements and traceability"),
            T("Trace requirements to design and tests, track margins and build the verification matrix."),
            "req"),
    EngTool("struct", "detailed", T("Structures"),
            T("Hand-check launch loads, margins of safety, bolted joints and vibration response."),
            "struct"),
    EngTool("fe_bridge", "detailed", T("Finite elements"),
            T("Run an open finite-element model and bring its results back to the budgets."),
            "mesh"),
    EngTool("thermnet", "detailed", T("Thermal network"),
            T("Solve the hot and cold cases, orbit heat loads and heater sizing."),
            "thermal"),
    EngTool("powerbal", "detailed", T("Power balance"),
            T("Size the solar array and battery and check the energy balance over the year."),
            "power"),
    EngTool("adcsbud", "detailed", T("Attitude budgets"),
            T("Disturbance torques, wheel and magnetorquer sizing and the pointing error budget."),
            "attitude"),
    EngTool("gnc_lab", "detailed", T("GNC lab"),
            T("Try attitude estimation and control laws in closed loop."),
            "gnc"),
    EngTool("dvbud", "detailed", T("Delta-v budget"),
            T("Delta-v and propellant budgets, deorbit and drag-sail sizing."),
            "dv"),
    EngTool("orbenv", "detailed", T("Orbit environment"),
            T("Atmospheric density, atomic oxygen erosion and drag lifetime."),
            "orbenv"),
    EngTool("radenv", "detailed", T("Radiation environment"),
            T("Dose behind shielding and single-event effect rates for the parts."),
            "radiation"),
    EngTool("mmod", "detailed", T("Meteoroids and debris"),
            T("Impact flux and the probability of a penetrating hit."),
            "mmod"),
    EngTool("sclink", "detailed", T("Spacecraft link budget"),
            T("Link budget and antenna patterns from the spacecraft side."),
            "antenna"),
    EngTool("optpay", "detailed", T("Optical payload"),
            T("Ground sample distance, swath, signal-to-noise ratio and data rate."),
            "camera"),
    EngTool("dependability", "detailed", T("Dependability"),
            T("FMECA, reliability block diagrams, parts count and derating checks."),
            "shield"),
    # Build
    EngTool("pcb", "build", T("Circuit boards"),
            T("Lay out and check the spacecraft's printed circuit boards."),
            "pcb"),
    EngTool("harness", "build", T("Harness"),
            T("Plan the wiring harness: connectors, pin-outs and cable lengths."),
            "harness"),
    EngTool("fpga_flow", "build", T("FPGA flow"),
            T("Build FPGA gateware with open tools and budget its upset mitigation."),
            "fpga"),
    EngTool("fsw_kit", "build", T("Flight software kit"),
            T("Check task timing, the telemetry and telecommand dictionary and PUS service coverage."),
            "code"),
    EngTool("mfg", "build", T("Manufacturing"),
            T("Parts lists, procurement and manufacturing records."),
            "gear"),
    # Test
    EngTool("fsw_sil", "test", T("Software in the loop"),
            T("Run the flight software against the simulated spacecraft."),
            "loop"),
    EngTool("testlevels", "test", T("Test levels"),
            T("Sine, random, shock and thermal-vacuum test levels with their margins."),
            "wave"),
    EngTool("ait_kit", "test", T("AIT kit"),
            T("Write test procedures and reports, with mission control as the test equipment."),
            "ait"),
    # Launch
    EngTool("launch_if", "launch", T("Launch interface"),
            T("Check the dispenser envelope, mass, centre of mass, rails and inhibits."),
            "launch"),
    # Review
    EngTool("review_pack", "review", T("Review data pack"),
            T("Assemble the data pack for each design review from the tool results."),
            "review"),
    EngTool("compliance", "review", T("Debris compliance"),
            T("Report lifetime, casualty risk and debris flux against the mitigation rules."),
            "scale"),
)

ENG_TOOL_KEYS = tuple(t.key for t in ENG_TOOLS)

#: Icons for the screens of portal.SERVICES (by service key).
SERVICE_ICONS: dict[str, str] = {
    "design": "concept", "tools": "tools",
    "ops": "ops", "plan": "plan", "wall": "wall", "radio": "radio",
    "tm": "chart", "orbit": "orbit", "docs": "book",
    "sim": "sliders", "scenarios": "script", "adcs": "satwarn",
}


def tools_for(stage: str) -> tuple[EngTool, ...]:
    return tuple(t for t in ENG_TOOLS if t.stage == stage)


def strings() -> set[str]:
    """Every catalogue key this module needs (stage titles with context)."""
    out: set[str] = set()
    for s in STAGES:
        out |= {f"{s.title}_{STAGE_CONTEXT}", s.sub, s.goal, s.handoff}
    for t in ENG_TOOLS:
        out |= {t.name, t.purpose}
    return out
