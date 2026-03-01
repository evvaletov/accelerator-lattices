---
layout: machine
machine_id: fodo-cell
title: FODO Cell
---

The FODO cell is the simplest periodic focusing structure in beam optics:
alternating focusing (QF) and defocusing (QD) quadrupoles separated by
drifts.  This example uses a symmetric half-cell layout
(QF/2 – drift – QD – drift – QF/2) with equal drift lengths.

### Parameters

- Cell length: 50 m
- Quadrupole integrated strength: *K*<sub>1</sub>*L* = 0.01 m⁻¹
- Aperture: 5 cm
- Beam: proton at 10 GeV kinetic energy

### COSY INFINITY translation

The lattice is built with `MQ` (quadrupole) and `DL` (drift) elements.
The tip field is computed from the normalized strength as
*B* = *K*<sub>1</sub>*L* · *χ*<sub>m</sub> · *a*.

```
{ FODO cell, 50 m, 10 GeV proton.
  K1*L = 0.01 /m, aperture 5 cm. }

INCLUDE 'COSY' ;

PROCEDURE RUN ;
  VARIABLE MUX 1 ; VARIABLE MUY 1 ;
  VARIABLE QX 1 ; VARIABLE QY 1 ;
  VARIABLE BETAX 1 ; VARIABLE BETAY 1 ;
  VARIABLE ALPHAX 1 ; VARIABLE ALPHAY 1 ;
  VARIABLE KQL 1 ;
  VARIABLE B 1 ;
  VARIABLE A 1 ;

  OV 3 2 0 ;
  RP 10000 1.00728 1 ;

  A := 0.05 ;
  KQL := 0.01 ;
  B := KQL*CONS(CHIM)*A ;

  { QF/2 - drift - QD - drift - QF/2 }
  UM ;
  MQ 0.5 B A ;
  DL 24 ;
  MQ 1 (-B) A ;
  DL 24 ;
  MQ 0.5 B A ;
```

### Notes

The thin-lens quadrupoles are given a nominal length of 0.5 m (half) and
1 m (full) to place the integrated strength into a finite-length element.
Tune and Twiss parameters are extracted from the one-turn transfer matrix
using the standard cosine formula.
