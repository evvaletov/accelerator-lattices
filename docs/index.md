---
layout: default
title: Home
---

# Accelerator Lattices

A curated collection of particle accelerator lattice definitions in multiple
formats: [MAD-X](https://mad.web.cern.ch/mad/),
[COSY INFINITY](https://cosyinfinity.org),
[Elegant](https://www.aps.anl.gov/Accelerator-Operations-Physics/Software#elegant),
and [Bmad](https://www.classe.cornell.edu/bmad/).

Each machine directory contains the original lattice source files and, where
available, hand-verified translations into other formats.  The COSY INFINITY
translations use the standard beam-optics elements (`DL`, `MQ`, `DI`, `MH`,
etc.) from the COSY INFINITY core library and reproduce the linear optics
(tunes, Twiss parameters) of the original MAD-X models.

The repository also includes [`mad2fox.py`](tools), a Python tool that
automates the conversion from MAD-X sequence files to COSY INFINITY FOX
programs.

## Lattice catalog

<table class="catalog">
<thead>
<tr>
  <th>Machine</th>
  <th>Type</th>
  <th>Lab</th>
  <th>Energy</th>
  <th>C (m)</th>
  <th>Formats</th>
</tr>
</thead>
<tbody>
{% for m in site.data.machines %}
<tr>
  <td><a href="{{ site.baseurl }}/machines/{{ m.id }}">{{ m.name }}</a></td>
  <td>{{ m.type }}</td>
  <td>{{ m.lab | default: "—" }}</td>
  <td>{{ m.energy | default: "—" }}</td>
  <td>{{ m.circumference | default: "—" }}</td>
  <td>
    {% if m.has_cosy %}COSY{% endif %}
    {% if m.has_cosy and m.has_madx %} · {% endif %}
    {% if m.has_madx %}MAD-X{% endif %}
    {% if m.placeholder %}—{% endif %}
  </td>
</tr>
{% endfor %}
</tbody>
</table>

## Repository

Source files and lattice data:
[evvaletov/accelerator-lattices](https://github.com/evvaletov/accelerator-lattices)
on GitHub.
