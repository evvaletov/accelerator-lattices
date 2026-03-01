---
layout: machine
machine_id: pimms
title: PIMMS
---

PIMMS (Proton-Ion Medical Machine Study) was a design study carried out at
CERN in the late 1990s for a synchrotron optimized for cancer therapy with
protons and carbon ions.  The design served as the basis for
[CNAO](https://fondazionecnao.it) (Pavia, Italy) and
[MedAustron](https://www.medaustron.at) (Wiener Neustadt, Austria).

The ring has 16 sector dipoles (22.5° each) arranged in a mirror-symmetric
layout with two long straight sections for injection and extraction.  Four
quadrupole families (QFA, QD, QFB) and two sextupole families (SF, SD)
control the optics and chromaticity.

### COSY INFINITY translation

The MAD-X model from `xsuite/acc-models-pimms` (betatron optics) was
translated to COSY INFINITY.  All 16 dipoles are represented as `DI` sector
bends with symmetric edge angles of 11.25° (half the bend angle).
Quadrupoles and sextupoles use the standard wrapper procedures.

```
{ PIMMS — Proton-Ion Medical Machine Study
  Synchrotron for cancer therapy (CNAO, MedAustron heritage).
  Circumference 75.24 m, 16 sector dipoles (22.5 deg each).
  Source: xsuite/acc-models-pimms, betatron optics. }

INCLUDE 'COSY' ;
...
PROCEDURE RUN ;
  ...
  OV 3 2 0 ;
  RP 250 1.00728 1 ;     {250 MeV proton}

  { quadrupole strengths from betatron optics (Qx ~ 1.666) }
  KQFA :=  3.15396E-01 ;
  KQD  := -5.24626E-01 ;
  KQFB :=  5.22717E-01 ;

  { dipole: L = 1.661 m, angle = 22.5 deg, R = L/angle_rad }
  RB := 1.661/(22.5*DEGRAD) ;

  UM ;
  DL 2.2125 ;
  QUAD 0.35 KQFA ;       {qfa.1}
  DL 0.4195 ;
  DI RB 22.5 0.05 11.25 0 11.25 0 ;
  ...
```

### Notes

- The full lattice is laid out element-by-element rather than using a loop,
  preserving the mirror symmetry of the original design for inspection.
- Extraction sextupoles (SE1, SE2) are included with zero strength.
- The fractional horizontal tune *Q*<sub>x</sub> ≈ 0.666 (full tune ≈ 1.67)
  reflects the betatron optics configuration.
