---
layout: default
title: Tools
---

# mad2fox.py

`mad2fox.py` converts MAD-X lattice files to COSY INFINITY FOX programs.
It parses MAD-X element definitions, sequences, and strength files, then
emits a complete FOX program with wrapper procedures for each element type.

## Usage

```bash
python tools/mad2fox.py lattice.seq strengths.str --energy 250 -o lattice.fox
```

Multiple input files can be specified; they are parsed in order, so
strength files should follow the sequence file.

### Options

| Flag | Default | Description |
|------|---------|-------------|
| `--energy` | 1000 | Kinetic energy in MeV |
| `--mass` | 1.00728 | Particle mass in AMU |
| `--charge` | 1 | Particle charge in units of *e* |
| `--order` | 3 | DA computation order |
| `--aperture` | 0.05 | Default aperture radius (m) |
| `-o` | stdout | Output file |

## Supported elements

| MAD-X type | FOX output |
|------------|------------|
| `DRIFT` | `DL L` |
| `QUADRUPOLE` | `QUAD L K1` (wrapper → `MQ`) |
| `SBEND` | `DI R ANG A E1 H1 E2 H2` |
| `RBEND` | `DP R ANG A` |
| `SEXTUPOLE` | `SEXT L K2` (wrapper → `MH`) |
| `OCTUPOLE` | `OCT L K3` (wrapper → `MS`) |
| `SOLENOID` | `SOL L KS` (wrapper → `CMS`) |
| `RFCAVITY` | Comment with voltage and harmonic number |
| `MARKER`, `MONITOR` | Comment or zero-length drift |
| `HKICKER`, `VKICKER` | Drift with comment |
| `MULTIPOLE` | Comment with KNL values |

Elements not listed above are emitted as drifts of the appropriate length
with a comment noting the original type.

## Conversion approach

The converter generates wrapper procedures (`QUAD`, `SEXT`, `OCT`, `SOL`)
that translate MAD-X normalized strengths (*K*<sub>1</sub>, *K*<sub>2</sub>, ...)
into the tip-field convention used by COSY INFINITY.  For a quadrupole:

```
B_tip = K1 * chi_m * a
```

where *chi_m* = *p*/*q* is the magnetic rigidity and *a* is the aperture
radius.  A guard clause replaces zero-strength elements with equivalent
drifts.

Sector bends (`SBEND`) are converted to `DI` with the bending radius
computed from *L*/*θ* and edge angles converted from radians to degrees.
Rectangular bends (`RBEND`) map to `DP`.

## Limitations

- Deferred expressions (`:=`) are evaluated once at parse time.
- `CALL FILE` includes are not followed; pass all files on the command line.
- Thin multipoles and combined-function magnets with higher-order components
  are recorded as comments.
- Complex expressions involving `table()` or other MAD-X builtins are not
  evaluated.

## Requirements

Python 3.10 or later.  No external dependencies.
