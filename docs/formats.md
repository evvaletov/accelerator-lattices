---
layout: default
title: Formats
---

# Lattice formats

This collection stores accelerator lattice definitions in four formats.
Each has different strengths; the availability of cross-format translations
enables direct comparison of optics results between codes.

## MAD-X

[MAD-X](https://mad.web.cern.ch/mad/) (Methodical Accelerator Design) is
the standard lattice description tool at CERN.  Lattice files define
elements and their properties, then assemble them into sequences with
longitudinal placement.  MAD-X computes linear optics (Twiss parameters),
chromatic functions, matching, and thin-lens tracking.

Files in this collection use `.seq` (sequence), `.str` (strength), `.beam`
(beam definition), and `.madx` (job) extensions.

## COSY INFINITY

[COSY INFINITY](https://cosyinfinity.org) is a differential algebra (DA)
framework for beam physics developed by M. Berz at Michigan State
University.  It computes transfer maps to arbitrary order, enabling the
study of nonlinear dynamics and aberrations beyond what linear matrix codes
provide.

Programs are written in the FOX language (`.fox`).  Lattice elements are
constructed from the core library procedures:

| Procedure | Element |
|-----------|---------|
| `DL L` | Drift of length *L* |
| `MQ L B A` | Quadrupole: length *L*, tip field *B*, aperture *A* |
| `DI R ANG A E1 H1 E2 H2` | Sector dipole: radius *R*, angle *ANG*, edge angles *E1*/*E2* |
| `DP R ANG A` | Rectangular dipole |
| `MH L B A` | Sextupole |
| `MS L B A` | Octupole |

The transfer map computation order and beam parameters are set by `OV` and
`RP` before the lattice is built with `UM`.

## Elegant

[Elegant](https://www.aps.anl.gov/Accelerator-Operations-Physics/Software#elegant)
(ELEctron Generation ANd Tracking) is a particle tracking code developed at
Argonne National Laboratory.  It uses SDDS (Self-Describing Data Sets) for
I/O and supports symplectic tracking, optimization, and frequency map
analysis.  Lattice files use the `.lte` extension.

No Elegant translations are included yet; the format is supported by the
repository structure for future additions.

## Bmad

[Bmad](https://www.classe.cornell.edu/bmad/) is a relativistic
charged-particle simulation library developed at Cornell University.  It
provides a unified framework for lattice design, tracking, spin dynamics,
and X-ray simulation.  Lattice files use the `.bmad` or `.lat` extension.

No Bmad translations are included yet.
