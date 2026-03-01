---
layout: machine
machine_id: alba
title: ALBA
---

ALBA is a third-generation synchrotron light source located near Barcelona,
Spain, operated by the CELLS consortium.  The storage ring operates at
3 GeV with a natural emittance designed below 4.6 nm·rad, serving a suite
of beamlines for materials science, biology, and industrial applications.

The lattice has 4 superperiods, each containing 8 combined-function
rectangular bend magnets (*L* = 1.384 m, *θ* = 11.25°, with a gradient
*K*<sub>1</sub> ≈ −0.566 m⁻²).  Each superperiod includes a long straight
section (3.99 m), a medium straight (2.10 m), and a short straight (1.30 m)
for insertion devices.  Twelve quadrupole families and nine sextupole
families control the linear optics and chromaticity.

### MAD-X lattice

The MAD-X file `ALBA-25.4th.madx` defines one superperiod as a `LINE`.
The associated job file `job.madx` sets up a 3 GeV electron beam, activates
radiation, and computes the Twiss parameters and equilibrium emittance.

```
BK := -0.565618468391;
...
B0: RBEND, L=1.383684, ANGLE=0.19634960897, K1=BK;
B1: RBEND, L=1.383684, ANGLE=0.19634960897, K1=BK;

SF1 : SEXTUPOLE, L=0.15, K2= 2.25116/0.15*2;
SD1 : SEXTUPOLE, L=0.15, K2=-3.79202/0.15*2;
...
CELDA: LINE=(BLOCK1,BE,BLOCK2,BE,BLOCK31,M1,BLOCK32,BE,...);
MACHINE: LINE=(CELDA);
```

### Notes

- The lattice file represents one superperiod (90° of bending).  The full
  ring is four copies: total circumference 268.8 m.
- The bends are combined-function magnets with a defocusing gradient
  (*K*<sub>1</sub> < 0), which contributes to the low emittance.
- No COSY INFINITY translation is available yet.
