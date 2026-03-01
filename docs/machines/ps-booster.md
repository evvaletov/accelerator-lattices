---
layout: machine
machine_id: ps-booster
title: PS Booster
---

The Proton Synchrotron Booster (PSB) at CERN is the first synchrotron in
the LHC injection chain.  It consists of four superimposed rings, each with
a circumference of 157.08 m (= 50*π* m).  Protons are injected at 160 MeV
from Linac4 and accelerated to 2 GeV for transfer to the PS.

Each ring contains 16 combined-function bending magnets with focusing and
defocusing half-units, arranged in a compact lattice with two quadrupole
families (QFO, QDE).

### MAD-X lattice

The MAD-X sequence file `psb_injection.seq` describes one ring at injection
energy.  Elements are defined as thin multipoles with integrated strengths
(`KNL` arrays) and placed at their longitudinal positions within the
sequence.

```
beam, particle="proton", energy:= 1.0982720872e+00, ...
       circ:= 1.5708000000e+02;
...
br.bhz11: mbhgc4wp, lrad:= 1.6176960000e+00,
          knl:={kb1 }, ...;
br.qfo11: mqnec4wp, lrad:= 5.0360000000e-01,
          knl:={ 0, ( kkf ) * ( 0.5036 ) }, ...;
...
psb: sequence, l = 1.5708000000e+02;
```

### Notes

- The MAD-X model uses thin multipoles rather than thick element types,
  since the combined-function magnets have complex field profiles.
- The total energy 1.098 GeV corresponds to 160 MeV kinetic energy for a
  proton.
- No COSY INFINITY translation is available yet.  A future translation
  would need to decompose the thin multipoles into equivalent thick-lens
  sequences.
