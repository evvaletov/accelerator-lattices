#!/usr/bin/env python3
"""
MAD-X to COSY INFINITY FOX lattice converter.

Parses a subset of MAD-X lattice definitions (element types, sequences,
and lines) and emits equivalent COSY INFINITY FOX programs using the
standard beam-optics elements (DL, MQ, DI, DP, MH, MS, etc.).

Supported MAD-X element types:
    DRIFT, QUADRUPOLE, SBEND, RBEND, SEXTUPOLE, OCTUPOLE,
    SOLENOID, MARKER, MONITOR, INSTRUMENT, PLACEHOLDER,
    HKICKER, VKICKER, KICKER, RFCAVITY, MULTIPOLE

Limitations:
    - Deferred expressions (:=) are evaluated at parse time using
      the variable state at that point; re-evaluation is not supported.
    - CALL FILE includes are not followed automatically.
    - SEQUENCE format uses the 'at' positions to infer drift lengths
      between elements; nested sub-sequences are flattened.
    - Complex expressions involving table() or other MAD-X builtins
      are not evaluated.

Usage:
    python mad2fox.py input.madx [--energy 1000] [--mass 938.272] [--charge 1]
                                 [--order 3] [--aperture 0.05] [-o output.fox]

Eremey Valetov, 2026.
"""

import argparse
import math
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class Element:
    name: str
    kind: str           # DRIFT, QUADRUPOLE, SBEND, ...
    attrs: dict         # attribute name -> expression string
    instance_of: str = ""  # parent type name for cloned elements


@dataclass
class SeqEntry:
    """An element placed inside a SEQUENCE."""
    label: str          # instance label (may differ from type name)
    type_name: str      # reference to Element.name
    at: float           # longitudinal position [m]


@dataclass
class Lattice:
    """A lattice definition (LINE or SEQUENCE)."""
    name: str
    kind: str           # 'line' or 'sequence'
    length: float       # total length (SEQUENCE only)
    entries: list       # list of element names (LINE) or SeqEntry (SEQUENCE)


# ---------------------------------------------------------------------------
# Expression evaluator
# ---------------------------------------------------------------------------

_MATH_NAMES = {
    "pi": math.pi, "twopi": 2 * math.pi, "degrad": math.pi / 180,
    "raddeg": 180 / math.pi, "e": math.e, "clight": 299792458.0,
    "emass": 0.51099895, "pmass": 938.272088, "mumass": 105.6583755,
    "nmass": 939.56542052,
    "abs": abs, "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos,
    "tan": math.tan, "asin": math.asin, "acos": math.acos,
    "atan": math.atan, "atan2": math.atan2, "exp": math.exp,
    "log": math.log, "log10": math.log10, "floor": math.floor,
    "ceil": math.ceil, "max": max, "min": min,
}


def eval_expr(expr_str: str, variables: dict) -> Optional[float]:
    """Evaluate a MAD-X arithmetic expression using known variables."""
    if expr_str is None:
        return None
    s = expr_str.strip()
    if not s:
        return None

    # Strip surrounding parens that MAD-X uses for deferred refs
    while s.startswith("(") and s.endswith(")"):
        inner = s[1:-1]
        depth = 0
        balanced = True
        for ch in inner:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth < 0:
                    balanced = False
                    break
        if balanced and depth == 0:
            s = inner
        else:
            break

    # Replace ^ with ** for Python evaluation
    s = s.replace("^", "**")

    ns = dict(_MATH_NAMES)
    ns.update({k.lower(): v for k, v in variables.items()})

    try:
        return float(eval(s, {"__builtins__": {}}, ns))
    except Exception:
        return None


# ---------------------------------------------------------------------------
# MAD-X parser
# ---------------------------------------------------------------------------

class MadxParser:
    def __init__(self):
        self.variables: dict[str, float] = {}
        self.elements: dict[str, Element] = {}
        self.lattices: list[Lattice] = []

    def _strip_comments(self, text: str) -> str:
        """Remove MAD-X comments (! to EOL, // to EOL, /* ... */)."""
        # Block comments
        text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
        # Line comments
        lines = []
        for line in text.split("\n"):
            # Remove ! comments (but not inside strings)
            idx = line.find("!")
            if idx >= 0:
                line = line[:idx]
            idx = line.find("//")
            if idx >= 0:
                line = line[:idx]
            lines.append(line)
        return "\n".join(lines)

    def _tokenize_statements(self, text: str) -> list[str]:
        """Split text into statements delimited by semicolons."""
        text = self._strip_comments(text)
        # Join continuation lines and collapse whitespace
        text = re.sub(r"\s+", " ", text)
        stmts = [s.strip() for s in text.split(";") if s.strip()]
        return stmts

    def parse(self, text: str):
        stmts = self._tokenize_statements(text)
        i = 0
        while i < len(stmts):
            stmt = stmts[i]
            upper = stmt.upper().strip()

            # Extract beam parameters
            if upper.startswith("BEAM"):
                self._parse_beam(stmt)
                i += 1
                continue

            # Skip directives we don't handle
            if any(upper.startswith(kw) for kw in [
                "TITLE", "OPTION", "USE", "TWISS", "MATCH",
                "CONSTRAINT", "VARY", "LMDIF", "MIGRAD", "SIMPLEX",
                "ENDMATCH", "TRACK", "START", "DYNAP", "ENDTRACK",
                "VALUE", "STOP", "RETURN", "CALL", "SELECT", "PRINT",
                "PLOT", "SET,", "EMIT", "MAKETHIN", "SURVEY", "PTCTWISS",
                "PTC_", "GLOBAL", "COSY", "SHOW", "EXEC", "SAVE",
                "SEQEDIT", "ENDEDIT", "INSTALL", "MOVE", "REMOVE",
                "FLATTEN", "CYCLE", "REFLECT",
            ]):
                i += 1
                continue

            # SEQUENCE ... ENDSEQUENCE
            if "SEQUENCE" in upper and ":" in stmt and "ENDSEQUENCE" not in upper:
                seq_stmts = [stmt]
                i += 1
                while i < len(stmts):
                    seq_stmts.append(stmts[i])
                    if stmts[i].upper().strip().startswith("ENDSEQUENCE"):
                        i += 1
                        break
                    i += 1
                self._parse_sequence(seq_stmts)
                continue

            # Element or variable definition
            if ":" in stmt:
                self._parse_definition(stmt)
            elif "=" in stmt:
                self._parse_assignment(stmt)
            i += 1

    def _parse_beam(self, stmt: str):
        """Extract particle type and energy from BEAM command."""
        particle_masses = {
            "proton": (1.00728, 938.272088, 1),
            "antiproton": (1.00728, 938.272088, -1),
            "electron": (0.000548580, 0.51099895, -1),
            "positron": (0.000548580, 0.51099895, 1),
            "muon": (0.1134289, 105.6583755, -1),
            "ion": (1.0, 931.494, 1),
        }
        # Extract particle type
        pm = re.search(r"particle\s*=\s*(\w+)", stmt, re.IGNORECASE)
        if pm:
            pname = pm.group(1).lower()
            if pname in particle_masses:
                amu, mev, q = particle_masses[pname]
                self.beam_mass_amu = amu
                self.beam_mass_mev = mev
                self.beam_charge = q

        # Extract energy (total energy in GeV in MAD-X)
        em = re.search(r"\benergy\s*=\s*([^,;]+)", stmt, re.IGNORECASE)
        if em:
            val = eval_expr(em.group(1), self.variables)
            if val is not None:
                # MAD-X energy is total energy in GeV
                total_mev = val * 1000.0
                mass_mev = getattr(self, "beam_mass_mev", 938.272088)
                self.beam_ke_mev = total_mev - mass_mev

    def _parse_assignment(self, stmt: str):
        """Parse: name = expr  or  name := expr"""
        m = re.match(r"(\w[\w.]*)\s*:?=\s*(.+)", stmt.strip())
        if m:
            name = m.group(1).lower()
            val = eval_expr(m.group(2), self.variables)
            if val is not None:
                self.variables[name] = val

    def _parse_definition(self, stmt: str):
        """Parse: label: TYPE, attr=val, ...  or  label: LINE = (...)"""
        m = re.match(r"([\w.]+)\s*:\s*(.+)", stmt.strip())
        if not m:
            return
        label = m.group(1)
        rest = m.group(2).strip()

        # LINE definition
        if rest.upper().startswith("LINE"):
            self._parse_line(label, rest)
            return

        # Element definition
        parts = self._split_attrs(rest)
        if not parts:
            return
        kind = parts[0].upper().strip()

        # Could be a clone: "qf: mq, ..."  where mq is a known element
        parent = None
        if kind.lower() in self.elements:
            parent = self.elements[kind.lower()]
            kind = parent.kind

        # Standard element types
        known_types = {
            "DRIFT", "QUADRUPOLE", "SBEND", "RBEND", "SEXTUPOLE",
            "OCTUPOLE", "SOLENOID", "MARKER", "MONITOR", "INSTRUMENT",
            "PLACEHOLDER", "HKICKER", "VKICKER", "KICKER", "RFCAVITY",
            "MULTIPOLE", "MATRIX", "COLLIMATOR", "RCOLLIMATOR",
            "ECOLLIMATOR", "DIPEDGE", "ELSEPARATOR", "CRABCAVITY",
            "HACDIPOLE", "VACDIPOLE", "BEAMBEAM",
        }
        if kind not in known_types and parent is None:
            # Might be a clone of a user-defined type
            return

        attrs = {}
        if parent:
            attrs.update(parent.attrs)
        for attr_str in parts[1:]:
            am = re.match(r"(\w+)\s*:?=\s*(.+)", attr_str.strip())
            if am:
                attrs[am.group(1).upper()] = am.group(2).strip()

        self.elements[label.lower()] = Element(
            name=label, kind=kind, attrs=attrs,
            instance_of=parent.name if parent else ""
        )

    def _split_attrs(self, text: str) -> list[str]:
        """Split comma-separated attributes, respecting braces and parens."""
        parts = []
        depth = 0
        current = []
        for ch in text:
            if ch in "({":
                depth += 1
                current.append(ch)
            elif ch in ")}":
                depth -= 1
                current.append(ch)
            elif ch == "," and depth == 0:
                parts.append("".join(current).strip())
                current = []
            else:
                current.append(ch)
        if current:
            parts.append("".join(current).strip())
        return parts

    def _parse_line(self, name: str, text: str):
        """Parse: LINE = (el1, el2, el3, ...)"""
        m = re.search(r"\(\s*(.*)\s*\)", text, re.DOTALL)
        if not m:
            return
        items_str = m.group(1)
        items = [s.strip() for s in items_str.split(",") if s.strip()]

        entries = []
        for item in items:
            # Handle repetition: N*name
            mult_m = re.match(r"(\d+)\s*\*\s*(\w+)", item)
            if mult_m:
                count = int(mult_m.group(1))
                ename = mult_m.group(2)
                entries.extend([ename] * count)
            elif item.startswith("-"):
                entries.append(item)  # reversed element, keep as-is
            else:
                entries.append(item)

        self.lattices.append(Lattice(
            name=name, kind="line", length=0.0, entries=entries
        ))

    def _parse_sequence(self, stmts: list[str]):
        """Parse a SEQUENCE ... ENDSEQUENCE block."""
        # First statement has the sequence header
        header = stmts[0]
        m = re.match(r"([\w.]+)\s*:\s*SEQUENCE", header, re.IGNORECASE)
        if not m:
            return
        seq_name = m.group(1)

        # Extract total length
        length = 0.0
        lm = re.search(r"\bL\s*=\s*([^,;]+)", header, re.IGNORECASE)
        if lm:
            val = eval_expr(lm.group(1), self.variables)
            if val is not None:
                length = val

        # Extract refer mode
        refer = "centre"
        rm = re.search(r"\bREFER\s*=\s*(\w+)", header, re.IGNORECASE)
        if rm:
            refer = rm.group(1).lower()

        entries = []
        for stmt in stmts[1:]:
            if stmt.upper().strip().startswith("ENDSEQUENCE"):
                break
            # Parse: label: type, at=pos  or  type, at=pos
            # Format: LABEL: TYPE, at=POS [, other attrs]
            em = re.match(
                r"(?:([\w.]+)\s*:\s*)?([\w.]+)\s*,\s*(.*)",
                stmt.strip(), re.IGNORECASE
            )
            if not em:
                continue
            inst_label = em.group(1) or em.group(2)
            type_ref = em.group(2)
            attr_str = em.group(3)

            # Extract 'at' position
            at_m = re.search(r"\bat\s*=\s*([^,;]+)", attr_str, re.IGNORECASE)
            if not at_m:
                continue
            at_val = eval_expr(at_m.group(1), self.variables)
            if at_val is None:
                continue

            entries.append(SeqEntry(
                label=inst_label, type_name=type_ref.lower(), at=at_val
            ))

        entries.sort(key=lambda e: e.at)

        self.lattices.append(Lattice(
            name=seq_name, kind="sequence", length=length, entries=entries
        ))


# ---------------------------------------------------------------------------
# FOX code generator
# ---------------------------------------------------------------------------

class FoxWriter:
    def __init__(self, parser: MadxParser, energy_mev: float,
                 mass_amu: float, charge: float, order: int,
                 aperture: float, source_file: str):
        self.p = parser
        self.energy = energy_mev
        self.mass = mass_amu
        self.charge = charge
        self.order = order
        self.aperture = aperture
        self.source = source_file

    def _get_attr(self, el: Element, key: str, default=0.0) -> float:
        """Evaluate an element attribute."""
        raw = el.attrs.get(key)
        if raw is None:
            return default
        val = eval_expr(raw, self.p.variables)
        return val if val is not None else default

    def _element_to_fox(self, el: Element) -> Optional[str]:
        """Convert a single element to a FOX statement."""
        kind = el.kind.upper()
        a = self.aperture

        if kind == "DRIFT":
            L = self._get_attr(el, "L")
            if L <= 0:
                return None
            return f"DL {L:.10g}"

        elif kind == "QUADRUPOLE":
            L = self._get_attr(el, "L")
            K1 = self._get_attr(el, "K1")
            K1S = self._get_attr(el, "K1S")
            if L <= 0:
                return f"{{ {el.name}: thin quad, K1={K1}, K1S={K1S} }}"
            if abs(K1S) > 1e-15:
                return (f"{{ {el.name}: skew quad not directly supported, "
                        f"L={L}, K1={K1}, K1S={K1S} }}")
            # MQ L B A  where B = K1 * CHIM * A (done at runtime via wrapper)
            return f"QUAD {L:.10g} {K1:.10g}"

        elif kind == "SBEND":
            L = self._get_attr(el, "L")
            angle_rad = self._get_attr(el, "ANGLE")
            e1_rad = self._get_attr(el, "E1")
            e2_rad = self._get_attr(el, "E2")
            h1 = self._get_attr(el, "H1")
            h2 = self._get_attr(el, "H2")
            if abs(angle_rad) < 1e-15:
                return f"DL {L:.10g}"
            angle_deg = math.degrees(angle_rad)
            R = L / abs(angle_rad)
            e1_deg = math.degrees(e1_rad)
            e2_deg = math.degrees(e2_rad)
            sign = ""
            if angle_rad < 0:
                sign = "CB ; "
            result = f"{sign}DI {R:.10g} {abs(angle_deg):.10g} {a} {e1_deg:.10g} {h1:.10g} {e2_deg:.10g} {h2:.10g}"
            if sign:
                result += " ; CB"
            return result

        elif kind == "RBEND":
            L = self._get_attr(el, "L")
            angle_rad = self._get_attr(el, "ANGLE")
            if abs(angle_rad) < 1e-15:
                return f"DL {L:.10g}"
            angle_deg = math.degrees(angle_rad)
            R = L / abs(angle_rad)
            sign = ""
            if angle_rad < 0:
                sign = "CB ; "
            result = f"{sign}DP {R:.10g} {abs(angle_deg):.10g} {a}"
            if sign:
                result += " ; CB"
            return result

        elif kind == "SEXTUPOLE":
            L = self._get_attr(el, "L")
            K2 = self._get_attr(el, "K2")
            if L <= 0:
                return f"{{ {el.name}: thin sextupole, K2={K2} }}"
            # MH L B A  where B = K2 * CHIM * A^2 / 2 (via wrapper)
            return f"SEXT {L:.10g} {K2:.10g}"

        elif kind == "OCTUPOLE":
            L = self._get_attr(el, "L")
            K3 = self._get_attr(el, "K3")
            if L <= 0:
                return f"{{ {el.name}: thin octupole, K3={K3} }}"
            return f"OCT {L:.10g} {K3:.10g}"

        elif kind == "SOLENOID":
            L = self._get_attr(el, "L")
            KS = self._get_attr(el, "KS")
            if L <= 0:
                return None
            return f"SOL {L:.10g} {KS:.10g}"

        elif kind in ("MARKER", "MONITOR", "INSTRUMENT", "PLACEHOLDER"):
            L = self._get_attr(el, "L")
            if L > 0:
                return f"DL {L:.10g}  {{ {el.name} }}"
            return f"{{ {el.name} }}"

        elif kind in ("HKICKER", "VKICKER", "KICKER"):
            L = self._get_attr(el, "L")
            if L > 0:
                return f"DL {L:.10g}  {{ {el.name}: corrector }}"
            return f"{{ {el.name}: corrector (zero length) }}"

        elif kind == "RFCAVITY":
            L = self._get_attr(el, "L")
            volt = self._get_attr(el, "VOLT")
            harmon = self._get_attr(el, "HARMON")
            if L > 0:
                return (f"DL {L:.10g}  "
                        f"{{ {el.name}: RF, V={volt} kV, h={harmon:.0f} }}")
            return f"{{ {el.name}: RF cavity, V={volt} kV, h={harmon:.0f} }}"

        elif kind == "MULTIPOLE":
            # Thin multipole — emit as comment with knl values
            knl = el.attrs.get("KNL", "")
            lrad = self._get_attr(el, "LRAD")
            return f"{{ {el.name}: MULTIPOLE, KNL={knl}, LRAD={lrad} }}"

        elif kind == "DIPEDGE":
            return f"{{ {el.name}: dipole edge (handled by DI edge angles) }}"

        else:
            L = self._get_attr(el, "L")
            if L > 0:
                return f"DL {L:.10g}  {{ {el.name}: {kind} (unsupported) }}"
            return f"{{ {el.name}: {kind} (unsupported, zero length) }}"

    def _resolve_line(self, lattice: Lattice) -> list[tuple[str, Element]]:
        """Resolve a LINE into an ordered list of (label, element) pairs."""
        result = []
        for name in lattice.entries:
            reverse = name.startswith("-")
            ename = name.lstrip("-").lower()
            # Could be a sub-line
            sub = next((lat for lat in self.p.lattices
                        if lat.name.lower() == ename), None)
            if sub:
                resolved = self._resolve_line(sub)
                if reverse:
                    resolved = list(reversed(resolved))
                result.extend(resolved)
            elif ename in self.p.elements:
                result.append((name, self.p.elements[ename]))
            # else: unknown element, skip
        return result

    def _sequence_to_elements(self, lattice: Lattice) -> list[tuple[str, str]]:
        """Convert a SEQUENCE to ordered (label, fox_code) pairs with drifts."""
        result = []
        pos = 0.0
        for entry in lattice.entries:
            el = self.p.elements.get(entry.type_name)
            if el is None:
                # Check if it's a sub-sequence
                sub = next((lat for lat in self.p.lattices
                            if lat.name.lower() == entry.type_name), None)
                if sub:
                    # Flatten sub-sequence: add its elements offset by entry.at
                    sub_elements = self._sequence_to_elements(sub)
                    for lbl, code in sub_elements:
                        result.append((lbl, code))
                    el_length = sub.length
                    pos = entry.at + el_length
                    continue
                continue

            el_length = self._get_attr(el, "L", 0.0)

            # Determine element start position
            el_start = entry.at - el_length / 2  # REFER=CENTRE (default)

            # Insert drift if needed
            gap = el_start - pos
            if gap > 1e-9:
                result.append(("drift", f"DL {gap:.10g}"))
            elif gap < -1e-6:
                result.append(("overlap",
                               f"{{ WARNING: overlap of {-gap:.6g} m "
                               f"before {entry.label} }}"))

            # Insert element
            fox = self._element_to_fox(el)
            if fox:
                result.append((entry.label, fox))

            pos = el_start + el_length

        # Trailing drift
        if lattice.length > 0:
            gap = lattice.length - pos
            if gap > 1e-9:
                result.append(("drift", f"DL {gap:.10g}"))

        return result

    def generate(self) -> str:
        """Generate the complete FOX program."""
        lines = []

        # Header
        lines.append("INCLUDE 'COSY' ;")
        lines.append("")

        # Determine which wrapper procedures we need
        needs_quad = any(e.kind == "QUADRUPOLE" for e in self.p.elements.values())
        needs_sext = any(e.kind == "SEXTUPOLE" for e in self.p.elements.values())
        needs_oct = any(e.kind == "OCTUPOLE" for e in self.p.elements.values())
        needs_sol = any(e.kind == "SOLENOID" for e in self.p.elements.values())

        # Wrapper procedures
        if needs_quad:
            lines.append("PROCEDURE QUAD L K1 ;")
            lines.append(f"  VARIABLE A 1 ; A := {self.aperture} ;")
            lines.append("  VARIABLE BPT 1 ; BPT := K1*CONS(CHIM)*A ;")
            lines.append("  IF (ABS(CONS(BPT))<1E-15) ; DL L ;")
            lines.append("  ELSEIF LO(1) ; MQ L BPT A ; ENDIF ;")
            lines.append("ENDPROCEDURE ;")
            lines.append("")

        if needs_sext:
            lines.append("PROCEDURE SEXT L K2 ;")
            lines.append(f"  VARIABLE A 1 ; A := {self.aperture} ;")
            lines.append("  VARIABLE BPT 1 ; BPT := K2*CONS(CHIM)*A*A/2 ;")
            lines.append("  IF (ABS(CONS(BPT))<1E-15) ; DL L ;")
            lines.append("  ELSEIF LO(1) ; MH L BPT A ; ENDIF ;")
            lines.append("ENDPROCEDURE ;")
            lines.append("")

        if needs_oct:
            lines.append("PROCEDURE OCT L K3 ;")
            lines.append(f"  VARIABLE A 1 ; A := {self.aperture} ;")
            lines.append("  VARIABLE BPT 1 ; BPT := K3*CONS(CHIM)*A*A*A/6 ;")
            lines.append("  IF (ABS(CONS(BPT))<1E-15) ; DL L ;")
            lines.append("  ELSEIF LO(1) ; MS L BPT A ; ENDIF ;")
            lines.append("ENDPROCEDURE ;")
            lines.append("")

        if needs_sol:
            lines.append("PROCEDURE SOL L KS ;")
            lines.append(f"  VARIABLE A 1 ; A := {self.aperture} ;")
            lines.append("  VARIABLE B0 1 ; B0 := KS*CONS(CHIM) ;")
            lines.append("  IF (ABS(CONS(B0))<1E-15) ; DL L ;")
            lines.append("  ELSEIF LO(1) ; CMS B0 A L ; ENDIF ;")
            lines.append("ENDPROCEDURE ;")
            lines.append("")

        # Main procedure
        if not self.p.lattices:
            lines.append("{ No lattice found in input }")
            return "\n".join(lines)

        lattice = self.p.lattices[-1]  # use last defined lattice
        proc_name = re.sub(r"[^A-Za-z0-9_]", "_", lattice.name.upper())

        lines.append(f"PROCEDURE RUN ;")
        lines.append(f"  VARIABLE I 1 ;")
        lines.append("")

        # Initialize
        lines.append(f"  OV {self.order} 2 0 ;  "
                     f"{{order {self.order}, 4D (x,a,y,b)}}")
        lines.append(f"  RP {self.energy} {self.mass} {self.charge} ;  "
                     f"{{kinetic energy [MeV], mass [AMU], charge [e]}}")
        lines.append("")

        # Build lattice
        lines.append("  {--- Lattice ---}")
        lines.append("  UM ;")

        if lattice.kind == "line":
            elements = self._resolve_line(lattice)
            for label, el in elements:
                fox = self._element_to_fox(el)
                if fox:
                    comment = f"  {{{el.name}}}" if el.name.lower() != label.lower() else ""
                    lines.append(f"  {fox} ;{comment}")
        else:
            elements = self._sequence_to_elements(lattice)
            for label, fox in elements:
                if label == "drift" or label == "overlap":
                    lines.append(f"  {fox} ;")
                else:
                    lines.append(f"  {fox} ;  {{{label}}}")

        lines.append("")

        # Twiss output
        lines.append("  {--- Output ---}")
        lines.append("  WRITE 6 '==============================' ;")
        lines.append(f"  WRITE 6 'Lattice: {lattice.name}' ;")
        lines.append("  WRITE 6 '==============================' ;")
        lines.append("  PT 5 ;  {print first-order transfer map}")
        lines.append("  WRITE 6 ' ' ;")
        lines.append("")
        lines.append("  {Twiss parameters from transfer matrix}")
        lines.append("  VARIABLE MUX 1 ; VARIABLE MUY 1 ;")
        lines.append("  VARIABLE QX 1 ; VARIABLE QY 1 ;")
        lines.append("  MUX := ACOS((ME(1,1)+ME(2,2))/2) ;")
        lines.append("  MUY := ACOS((ME(3,3)+ME(4,4))/2) ;")
        lines.append("  QX := MUX/(2*PI) ; QY := MUY/(2*PI) ;")
        lines.append("  WRITE 6 'Qx = '&ST(QX) ;")
        lines.append("  WRITE 6 'Qy = '&ST(QY) ;")
        lines.append("")
        lines.append("  VARIABLE BETAX 1 ; VARIABLE BETAY 1 ;")
        lines.append("  BETAX := ME(1,2)/SIN(MUX) ;")
        lines.append("  BETAY := ME(3,4)/SIN(MUY) ;")
        lines.append("  WRITE 6 'Beta_x = '&ST(BETAX)&' m' ;")
        lines.append("  WRITE 6 'Beta_y = '&ST(BETAY)&' m' ;")

        lines.append("ENDPROCEDURE ;")
        lines.append("")
        lines.append("RUN ; END ;")
        lines.append("")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(
        description="Convert MAD-X lattice files to COSY INFINITY FOX format."
    )
    ap.add_argument("input", nargs="+",
                    help="MAD-X input file(s) (.madx, .seq, .str, .mad)")
    ap.add_argument("-o", "--output", help="Output FOX file (default: stdout)")
    ap.add_argument("--energy", type=float, default=1000.0,
                    help="Kinetic energy in MeV (default: 1000)")
    ap.add_argument("--mass", type=float, default=1.00728,
                    help="Particle mass in AMU (default: proton = 1.00728)")
    ap.add_argument("--charge", type=float, default=1.0,
                    help="Particle charge in units of e (default: 1)")
    ap.add_argument("--order", type=int, default=3,
                    help="DA computation order (default: 3)")
    ap.add_argument("--aperture", type=float, default=0.05,
                    help="Default aperture radius in m (default: 0.05)")
    args = ap.parse_args()

    parser = MadxParser()
    for infile in args.input:
        text = Path(infile).read_text(errors="replace")
        parser.parse(text)

    writer = FoxWriter(
        parser, args.energy, args.mass, args.charge,
        args.order, args.aperture, args.input[0]
    )
    fox = writer.generate()

    if args.output:
        Path(args.output).write_text(fox)
        print(f"Wrote {args.output}", file=sys.stderr)
    else:
        print(fox)


if __name__ == "__main__":
    main()
