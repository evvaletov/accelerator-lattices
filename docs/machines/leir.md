---
layout: machine
machine_id: leir
title: LEIR
---

LEIR (Low Energy Ion Ring) at CERN accumulates and cools lead ions
(Pb<sup>54+</sup>) for injection into the PS–SPS–LHC chain.  The ring was
converted from the former Low Energy Antiproton Ring (LEAR) and began ion
operation in 2006.

The lattice has four 90° arcs, each built from split dipoles: short BA
magnets (*ρ* = 4.634 m, 13.8°) at the arc ends and a longer BI pair
(*ρ* = 3.921 m, 2 × 31.2°) in the center.  Two types of straight sections
alternate around the ring: SS10/SS30 with a QD/QF doublet and sextupoles,
and SS20/SS40 with a QF/QD/QF triplet.

### COSY INFINITY translation

The MAD-X model from `xsuite/acc-models-leir` (injection optics) was
translated to COSY INFINITY.  The split-dipole arc is assembled as a
procedure `ARC` that chains four `DI` calls with the appropriate bending
radii and edge angles.  Quadrupoles and sextupoles use wrapper procedures
that convert normalized strengths to tip fields.

```
{ LEIR — CERN Low Energy Ion Ring.
  Pb54+ ions at 4.2 MeV/u. C = 78.54 m (= 25 pi).
  4 arcs (90 deg each), each with split dipoles:
    BA magnets (rho = 4.634 m, 13.8 deg) and
    BI magnets (rho = 3.921 m, 2 x 31.2 deg).
  Two straight section types: SS10/SS30 (QD/QF doublet + sextupoles)
  and SS20/SS40 (QF/QD/QF triplet). E-cooler solenoids omitted.
  Source: xsuite/acc-models-leir, injection optics. }

INCLUDE 'COSY' ;
...
PROCEDURE ARC ;
  { 90-deg arc: BA_entrance + drift + BI_first_half + center_drift
    + BI_second_half + drift + BA_exit. }
  DI 4.634 13.806 0.05 0.663 0 0.859 0 ;
  DL 0.01575 ;
  DI 3.921 31.194 0.05 0 0 5.475 0 ;
  DL 0.14598 ;
  DI 3.921 31.194 0.05 5.475 0 0 0 ;
  DL 0.01575 ;
  DI 4.634 13.806 0.05 0.859 0 0.663 0 ;
ENDPROCEDURE ;
```

### Notes

- The beam is Pb<sup>54+</sup> at 4.2 MeV/u, specified to COSY INFINITY as
  `RP 873.6 207.947 54` (kinetic energy in MeV, mass in AMU, charge state).
- Electron cooler solenoids are omitted from the optical model.
- The circumference 78.54 m = 25*π* m is exact by design.
