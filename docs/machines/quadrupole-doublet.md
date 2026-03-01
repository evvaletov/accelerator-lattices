---
layout: machine
machine_id: quadrupole-doublet
title: Quadrupole Doublet
---

A quadrupole doublet for point-to-point imaging: a focusing quad followed by
a defocusing quad, with a short inter-quad spacing.  The focal lengths and
drift lengths are chosen to produce a waist at the image plane.

### Parameters

- Focal lengths: *f*<sub>1</sub> = 0.5 m, *f*<sub>2</sub> = −0.8 m
- Quadrupole length: 0.1 m each
- Inter-quad spacing: 0.3 m
- Object distance: 2.0 m, image distance: 3.0 m
- Beam: proton at 200 MeV kinetic energy

### COSY INFINITY translation

The tip field for each quadrupole is computed from the focal length:
*B* = *χ*<sub>m</sub> · *a* / *f*.

```
{ Quadrupole doublet, point-to-point imaging.
  f1 = 0.5 m, f2 = -0.8 m, spacing 0.3 m.
  200 MeV proton. }

INCLUDE 'COSY' ;

PROCEDURE RUN ;
  VARIABLE A 1 ;
  VARIABLE F1 1 ; VARIABLE F2 1 ;
  VARIABLE B1 1 ; VARIABLE B2 1 ;
  VARIABLE LQ 1 ;

  OV 5 2 0 ;
  RP 200 1.00728 1 ;

  A := 0.05 ;
  F1 := 0.5 ; F2 := -0.8 ;
  LQ := 0.1 ;
  B1 := CONS(CHIM)*A/F1 ;
  B2 := CONS(CHIM)*A/F2 ;

  { 2 m + Q1 + 0.3 m + Q2 + 3 m }
  UM ;
  DL 2.0 ;
  MQ LQ B1 A ;
  DL 0.3 ;
  MQ LQ B2 A ;
  DL 3.0 ;
```

### Notes

The computation order is set to 5 (`OV 5 2 0`) to capture third-order
aberrations.  The output prints the (1,1) and (3,3) matrix elements,
which approach zero at the image plane for point-to-point imaging.
