---
layout: machine
machine_id: elena
title: ELENA
---

ELENA (Extra Low ENergy Antiproton ring) is a small decelerator ring at
CERN that cools and decelerates antiprotons from the Antiproton Decelerator
(AD) before delivery to experiments.  It reduced the beam energy from
5.3 MeV to 100 keV, increasing the trapping efficiency of downstream
experiments by one to two orders of magnitude.

The ring has 6 identical sector bends (60° each, *ρ* = 0.927 m) with
edge angles of 16.45°.  Three quadrupole families provide the transverse
focusing, arranged in a twofold superperiod with mirror symmetry within
each arc.

### COSY INFINITY translation

The MAD-X model from `xsuite/acc-models-elena` (high-energy optics) was
translated to COSY INFINITY.  Quadrupoles use a `QUAD` wrapper procedure
that converts the normalized strength *K*<sub>1</sub> to a tip field.
Sector bends use `DI` with the physical bending radius and edge angles.
The antiproton is modeled as a proton at the same rigidity, since the
linear optics are charge-independent in a purely magnetic lattice.

```
{ ELENA — CERN Extra Low ENergy Antiproton ring.
  6 sector bends (60 deg, rho = 0.927 m, E1 = E2 = 16.45 deg),
  3 quad families, twofold superperiod. C = 30.4 m.
  Antiproton at pc = 100 MeV/c (modeled as proton; optics identical).
  Source: xsuite/acc-models-elena, highenergy optics. }

INCLUDE 'COSY' ;

PROCEDURE QUAD L K1 ;
  VARIABLE A 1 ; VARIABLE BPT 1 ;
  A := 0.038 ; BPT := K1*CONS(CHIM)*A ;
  IF (ABS(CONS(BPT))<1E-15) ; DL L ;
  ELSEIF LO(1) ; MQ L BPT A ; ENDIF ;
ENDPROCEDURE ;

PROCEDURE RUN ;
  ...
  OV 3 2 0 ;
  FR 3 ;
  RP 5.31 1.00728 1 ;

  KQ1 :=  2.7423 ;
  KQ2 := -1.9514 ;
  KQ3 :=  0.6381 ;
  RHO := 0.927 ;

  UM ;

  LOOP I 1 2 ;
    { Long straight (injection / e-cooler) }
    DL 4.4992 ;
    DI RHO 60 0.038 16.45 0 16.45 0 ;
    ...
  ENDLOOP ;
```

### Notes

- The fringe field model is set to `FR 3` (third-order fringe fields).
- The smaller aperture of 3.8 cm reflects the physical bore of the ELENA
  quadrupoles.
- The kinetic energy 5.31 MeV corresponds to *pc* ≈ 100 MeV/*c* for a proton.
