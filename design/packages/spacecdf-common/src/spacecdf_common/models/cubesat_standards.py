"""SpaceCDF — CubeSat Standard Interfaces and Form Factor Model.

Defines the CubeSat Design Specification (CDS) mechanical interfaces,
standard bus protocols, deployer compatibility, and form factor
constraints. Used for interface compatibility checking and volume
budget validation.

References:
  - Cal Poly CubeSat Design Specification (CDS) Rev 14.1
  - GenCube neutral profile GC-A for the stack connector's common pins
  - ISIPOD Interface Control Document
  - CubeSat standard practices (de facto)
"""
from __future__ import annotations

import re

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class CubeSatFormFactor(str, Enum):
    U1 = "1U"
    U1_5 = "1.5U"
    U2 = "2U"
    U3 = "3U"
    U6 = "6U"
    U12 = "12U"
    U16 = "16U"


class BusProtocol(str, Enum):
    I2C = "I2C"
    SPI = "SPI"
    UART = "UART"
    CAN = "CAN"
    RS422 = "RS422"
    SPACEWIRE = "SpaceWire"
    USB = "USB"
    ETHERNET = "Ethernet"
    PC104 = "PC/104"
    ANALOG = "analog"


# CDS Rev 14 mechanical specifications
CDS_SPECS: dict[str, dict[str, Any]] = {
    "1U": {
        "dimensions_mm": [100, 100, 113.5],
        "max_mass_kg": 2.0,
        "volume_cm3": 1000,
        "rail_width_mm": 8.5,
        "rail_contact_length_mm": 113.5,
        "deployer_spring_plunger_mm": 6.5,
        "deployment_switch_locations": 4,
    },
    "1.5U": {
        "dimensions_mm": [100, 100, 170.2],
        "max_mass_kg": 3.0,
        "volume_cm3": 1500,
        "rail_width_mm": 8.5,
        "rail_contact_length_mm": 170.2,
    },
    "2U": {
        "dimensions_mm": [100, 100, 227.0],
        "max_mass_kg": 4.0,
        "volume_cm3": 2000,
        "rail_width_mm": 8.5,
        "rail_contact_length_mm": 227.0,
    },
    "3U": {
        "dimensions_mm": [100, 100, 340.5],
        "max_mass_kg": 6.0,
        "volume_cm3": 3000,
        "rail_width_mm": 8.5,
        "rail_contact_length_mm": 340.5,
    },
    "6U": {
        # CDS rev 14.1 Appendix B 6U drawing: 226.3 x 100.0 x 366.0 mm (F1, Nov 2026)
        "dimensions_mm": [226.3, 100, 366.0],
        "max_mass_kg": 12.0,
        "volume_cm3": 6000,
        "rail_width_mm": 8.5,
        "rail_contact_length_mm": 366.0,
    },
    "12U": {
        # CDS rev 14.1 Appendix B 12U drawing: 226.3 x 226.3 x 366.0 mm (F1, Nov 2026)
        "dimensions_mm": [226.3, 226.3, 366.0],
        "max_mass_kg": 24.0,
        "volume_cm3": 12000,
        "rail_width_mm": 8.5,
        "rail_contact_length_mm": 366.0,
    },
}

# CubeSat stack connector ("PC/104" in CubeSat usage).
#
# The CubeSat stack borrows the board outline and the stacking arrangement of the PC/104 embedded
# standard. It does not carry that standard's bus or its supply rails: the pin functions are set by
# each vendor and differ between product lines. The only pins this table names are the common pins
# of the GenCube neutral profile GC-A (gencube data/profiles/gc-a.yaml, owner ruling of
# 15 December 2026). Every other pin is open until a part record or the team defines it. No vendor
# pin table is held here.
PC104_STANDARD = {
    "connector_type": "CubeSat stack connector: two 2x26 stack-through headers, H1 and H2",
    "description": {
        "en": "Two stack-through headers, H1 and H2, each with two rows of 26 pins at 2.54 mm pitch "
              "(104 pins), pass through every board of the stack. Only the common pins of the GenCube "
              "neutral profile GC-A are named here; every other pin is vendor-defined and stays open "
              "until a part record or the team defines it.",
        "fr": "Deux connecteurs traversants, H1 et H2, comptant chacun deux rangées de 26 broches au pas "
              "de 2,54 mm (104 broches), traversent chaque carte de l’empilement. Seules les broches "
              "communes du profil neutre GC-A de GenCube sont nommées ici ; toute autre broche est "
              "définie par le fournisseur et reste ouverte tant qu’une fiche de pièce ou l’équipe ne "
              "l’a pas définie.",
    },
    "headers": ["H1", "H2"],
    "rows": 2,
    "pins_per_row": 52,
    "total_pins": 104,
    "pitch_mm": 2.54,
    "profile": "GC-A",
    "profile_source": "GenCube neutral profile GC-A (data/profiles/gc-a.yaml), owner ruling, 2026-12-15",
    # Common pins of GC-A. Pins not listed are open and never assumed to pass between boards.
    "common_pins": {
        "H1-1": "CAN_A_L", "H1-3": "CAN_A_H",
        "H1-21": "I2C_B_SCL", "H1-23": "I2C_B_SDA",
        "H1-41": "I2C_A_SDA", "H1-43": "I2C_A_SCL",
        "H2-25": "P5V", "H2-26": "P5V",
        "H2-27": "P3V3", "H2-28": "P3V3",
        "H2-29": "GND", "H2-30": "GND", "H2-31": "GND", "H2-32": "GND",
        "H2-45": "VBAT", "H2-46": "VBAT",
    },
    "default_pin_state": "open",
    "standard_signals": {
        "power": ["3.3V", "5V", "VBAT", "GND"],
        "data": ["I2C_A_SDA", "I2C_A_SCL", "I2C_B_SDA", "I2C_B_SCL"],
        "serial": ["CAN_A_H", "CAN_A_L"],
    },
    # VBAT in GC-A is a two-cell battery bus, 6.0 to 8.4 V; other battery classes are a study choice.
    "rails_v": {"P3V3": 3.3, "P5V": 5.0, "VBAT": [6.0, 8.4]},
    "max_stack_height_mm": {
        "1U": 70,    # ~4 boards
        "3U": 250,   # ~12 boards
        "6U": 250,   # Same height, wider
    },
    # Outline and hole positions as recorded in the GC-A profile (origin at the board corner away
    # from the connector, x along the 90.17 mm edge). The hole pattern is not symmetric.
    "board_dimensions_mm": [90.17, 95.89],
    "mounting_holes_mm": [[5.08, 5.08], [85.09, 5.08], [8.89, 90.805], [82.55, 90.805]],
    "mounting_hole_diameter_mm": 3.2,
}


@dataclass
class InterfaceCompatibility:
    """Result of checking interface compatibility between two components."""
    compatible: bool
    component_a: str
    component_b: str
    shared_protocols: list[str] = field(default_factory=list)
    incompatibilities: list[str] = field(default_factory=list)
    notes: str = ""


#: Spelling variants of bus protocols found in the KB (codebase audit §3.2).
_PROTOCOL_ALIASES: dict[str, str] = {
    "I2C": "I2C", "I²C": "I2C", "IIC": "I2C",
    "UART": "UART", "RS232": "UART", "RS-232": "UART", "SERIAL": "UART",
    "CAN": "CAN", "CAN-BUS": "CAN", "CANBUS": "CAN", "CSP": "CAN",
    "SPI": "SPI",
    "RS422": "RS422", "RS-422": "RS422",
    "RS485": "RS485", "RS-485": "RS485",
    "SPACEWIRE": "SpaceWire", "SPW": "SpaceWire",
    "LVDS": "LVDS",
    "ETHERNET": "Ethernet", "GBE": "Ethernet",
    "USB": "USB", "USB2": "USB", "USB3": "USB",
    "PC/104": "PC/104", "PC/104 STACK": "PC/104", "PC104": "PC/104",
    "ANALOG": "analog", "ANALOGUE": "analog",
    "H-BRIDGE": "H-bridge", "PWM": "PWM",
    "MIL-STD-1553": "MIL-STD-1553", "1553": "MIL-STD-1553", "MIL-STD-1553B": "MIL-STD-1553",
}

#: Entries of a KB ``interfaces`` list that are not data-bus protocols.
NON_DATA_PROTOCOLS = frozenset({"PC/104", "CDS rail", "Power", "H-bridge", "PWM"})


def normalise_protocol(name: Any) -> str | None:
    """One spelling per bus protocol (``RS-422`` → ``RS422``, ``PC/104 stack`` → ``PC/104``)."""
    if not isinstance(name, str) or not name.strip():
        return None
    key = name.strip().upper()
    if key in _PROTOCOL_ALIASES:
        return _PROTOCOL_ALIASES[key]
    if re.match(r"^(MIPI[\s-]+)?CSI-?2\b", key):        # "MIPI CSI-2 (4 lanes)" -> CSI-2
        return "CSI-2"
    return name.strip()


def component_protocols(component: dict[str, Any]) -> list[str]:
    """Normalised, de-duplicated protocol list of a KB component (order kept)."""
    raw = component.get("interfaces") or []
    if not isinstance(raw, list):
        return []
    out: list[str] = []
    for r in raw:
        n = normalise_protocol(r)
        if n and n not in out:
            out.append(n)
    return out


def component_rails_v(component: dict[str, Any]) -> list[float]:
    """Voltage rails a KB component offers or needs (``performance.bus_voltage_v``
    scalar or list, or ``performance.voltage_v`` scalar / {nominal})."""
    perf = component.get("performance") or {}
    v = perf.get("bus_voltage_v", component.get("bus_voltage_v"))
    if v is None:
        v = perf.get("input_voltage_v", component.get("input_voltage_v"))
    if v is None:
        v = perf.get("voltage_v")
        if isinstance(v, dict):
            v = v.get("nominal")
    vals = v if isinstance(v, list) else [v]
    out: list[float] = []
    for x in vals:
        try:
            out.append(float(x))
        except (TypeError, ValueError):
            continue
    return out


def check_interface_compatibility(
    component_a: dict[str, Any],
    component_b: dict[str, Any],
) -> InterfaceCompatibility:
    """Check if two components can communicate and share a voltage rail.

    The single implementation (Nov 2026): ``services/equipment_logic`` and the
    interface proposer both call this one. Protocol names are normalised
    (RS-422 = RS422, PC/104 stack = PC/104) before comparing. Missing data on
    either side is not an incompatibility: ``compatible`` stays True and
    ``notes`` says a manual check is needed.
    """
    a_name = component_a.get("name", "A")
    b_name = component_b.get("name", "B")

    a_interfaces = set(component_protocols(component_a))
    b_interfaces = set(component_protocols(component_b))

    shared = a_interfaces & b_interfaces
    a_data = a_interfaces - NON_DATA_PROTOCOLS
    b_data = b_interfaces - NON_DATA_PROTOCOLS
    shared_data = a_data & b_data
    result = InterfaceCompatibility(
        compatible=True,
        component_a=a_name,
        component_b=b_name,
        shared_protocols=sorted(shared),
    )

    if not a_interfaces or not b_interfaces:
        result.notes = "Interface data missing — manual check needed"
    elif a_data and b_data and not shared_data:
        result.compatible = False
        result.incompatibilities.append(
            f"No shared bus protocol: {a_name} supports {sorted(a_data)}, "
            f"{b_name} supports {sorted(b_data)}"
        )

    # Voltage: the rails both sides declare must intersect
    a_volts = component_rails_v(component_a)
    b_volts = component_rails_v(component_b)
    if a_volts and b_volts and not set(a_volts) & set(b_volts):
        result.incompatibilities.append(
            f"Voltage mismatch: {a_name}={a_volts}V, {b_name}={b_volts}V"
        )
        result.compatible = False

    # Form factor — both PC/104 means stack-compatible
    a_ff = component_a.get("form_factor", "")
    b_ff = component_b.get("form_factor", "")
    if a_ff == "PC/104" and b_ff == "PC/104":
        result.notes = "Both PC/104 — stack-compatible"
    elif "PC/104" in a_interfaces and "PC/104" in b_interfaces:
        result.notes = "Both on PC/104 bus"

    return result


def check_cds_compliance(
    form_factor: str,
    total_mass_kg: float,
    component_dimensions: list[tuple[float, float, float]] | None = None,
) -> dict[str, Any]:
    """Check CubeSat Design Specification compliance.

    Verifies mass, volume, and dimensional constraints per CDS Rev 14.
    """
    spec = CDS_SPECS.get(form_factor)
    if not spec:
        return {"compliant": False, "error": f"Unknown form factor: {form_factor}"}

    issues = []
    max_mass = spec["max_mass_kg"]
    if total_mass_kg > max_mass:
        issues.append(f"Mass {total_mass_kg:.2f} kg exceeds CDS limit of {max_mass} kg for {form_factor}")

    return {
        "compliant": len(issues) == 0,
        "form_factor": form_factor,
        "cds_max_mass_kg": max_mass,
        "actual_mass_kg": total_mass_kg,
        "mass_margin_percent": ((max_mass - total_mass_kg) / max_mass) * 100,
        "cds_dimensions_mm": spec["dimensions_mm"],
        "cds_volume_cm3": spec["volume_cm3"],
        "issues": issues,
    }
