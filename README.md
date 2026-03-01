# Accelerator Lattices

A curated collection of particle accelerator lattice definitions in multiple
formats: MAD-X, COSY INFINITY (FOX), Elegant, and Bmad.

Each lattice directory contains the original source files and, where available,
equivalent representations in other formats.  The COSY INFINITY translations
use the standard beam-optics elements (`DL`, `MQ`, `DI`, `MH`, etc.) from
the COSY INFINITY core library.

## Structure

```
lattices/
  <machine-name>/
    madx/           MAD-X source files (.madx, .seq, .str)
    fox/            COSY INFINITY FOX translation
    elegant/        Elegant lattice files (.lte) if available
    bmad/           Bmad lattice files if available
```

## Machines

| Machine | Type | Source |
|---------|------|--------|
| FODO cell | Textbook | — |
| PIMMS | Medical synchrotron | xsuite/acc-models |
| ELENA | Antiproton decelerator (CERN) | xsuite/acc-models |
| LEIR | Low Energy Ion Ring (CERN) | xsuite/acc-models |
| SPS | Super Proton Synchrotron (CERN) | xsuite/acc-models |
| PS Booster | Proton Synchrotron Booster (CERN) | xsuite/acc-models |
| ALBA | Synchrotron light source (Barcelona) | MAD-X examples |
| Quadrupole doublet | Textbook | — |

## Tools

`tools/mad2fox.py` converts MAD-X lattice files to COSY INFINITY FOX format:

```bash
python tools/mad2fox.py lattice.seq strengths.str --energy 250 -o lattice.fox
```

Run `python tools/mad2fox.py --help` for all options.

## Requirements

- FOX files require [COSY INFINITY](https://cosyinfinity.org) to compile and run.
- `mad2fox.py` requires Python 3.10+.
- MAD-X files can be used with [MAD-X](https://mad.web.cern.ch/mad/) directly.

## License

MIT.  Individual lattice files may carry their own license terms noted in the
source headers.
