---
layout: machine
machine_id: sps
title: SPS
---

The Super Proton Synchrotron (SPS) at CERN is a 6.9 km synchrotron that
serves as the final injector for the LHC and also delivers beams to
fixed-target experiments and the AWAKE plasma wakefield experiment.  It
accelerates protons from 26 GeV (PS injection energy) up to 450 GeV for
LHC filling.

The SPS lattice consists of 108 regular FODO cells.  Each cell contains
8 rectangular bend magnets (MBA/MBB type, *L* = 6.26 m) and a QF/QD
quadrupole pair (*L* = 3.085 m each).  The total of 864 dipoles closes
the orbit over the full circumference.

### COSY INFINITY translation

The MAD-X model from `xsuite/acc-models-sps` (Q20 optics at LHC injection
energy) was translated to COSY INFINITY.  The regular cell structure is
assembled in a loop over 108 cells, with each half-cell containing 4 sector
bends and a half-quadrupole.  Rectangular bends are modeled as sector bends
(`DI`) with symmetric edge angles equal to half the bend angle.

```
{ SPS — CERN Super Proton Synchrotron.
  Proton at 450 GeV/c (LHC injection energy). C = 6911.5 m.
  Regular FODO approximation: 108 identical cells, 8 RBEND per cell.
  MBA/MBB dipoles: L=6.26 m, angle = 2*pi/864.
  QF/QD quads: L=3.085 m. Q20 optics (Qx ~ 20.13, Qy ~ 20.18).
  Source: xsuite/acc-models-sps, lhc_q20 optics. }

INCLUDE 'COSY' ;
...
PROCEDURE RUN ;
  ...
  OV 3 2 0 ;
  RP 449063 1.00728 1 ;

  KQF :=  0.01157926643 ;
  KQD := -0.01158101413 ;

  THETA := 360.0/864 ;
  RHO := 6.26*864/(2*PI) ;
  ETHALF := THETA/2 ;

  UM ;
  LOOP I 1 108 ;
    { Half-cell QF->QD: half QF + 4 dipoles + half QD }
    QUAD 1.5425 KQF ;
    DL 0.360 ;
    LOOP J 1 4 ;
      DI RHO THETA 0.05 ETHALF 0 ETHALF 0 ;
      IF (J<4) ; DL 0.390 ; ENDIF ;
    ENDLOOP ;
    ...
  ENDLOOP ;
```

### Notes

- The kinetic energy 449063 MeV corresponds to *pc* = 450 GeV/*c*.
- The Q20 optics designation refers to full tunes near 20 in both planes.
- This is a regularized FODO approximation; the actual SPS has additional
  straight sections, insertions, and missing-magnet cells that are not
  represented here.
