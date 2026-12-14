# design-fdm-parts

An AI agent skill for designing, modifying, repairing, and reviewing functional FDM/FFF 3D-printed parts (CAD, enclosures, clips, mounts, hinges, threads, tolerances, STL/3MF inspection, and slicer reviews).

## Contents

- `SKILL.md` — Core design workflow and engineering rules
- `references/` — Topic-specific guides:
  - `geometrie.md` — Layer-by-layer geometry, overhangs, bridges, fillets, warping, orientation
  - `last.md` — Load paths, ribs, screw bosses, walls, infill, sanity checks
  - `passung.md` — Tolerance stacks, clearances, calibration, test coupons
  - `bauteile.md` — Enclosures, clips, hinges, screws, heat-set inserts, printed threads, surfaces
  - `profil.md` — Printer, nozzle, bed, and filament profile checks
  - `abnahme.md` — CAD, export, slicing, and handoff checklist
  - `werkzeuge.md` — Local inspection scripts and their limits
  - `quellen.md` — Technical references and curated Slant 3D chapter timestamps
- `scripts/` — Zero-dependency (Python 3.11+ stdlib) and optional Shapely 2.x inspection tools:
  - `inspect_fdm.py` — STL/3MF/G-code geometry, topology, pose comparison, and optional XY cross-section checks
  - `fit.py` — Worst-case linear fit budget calculator and XY clearance test-comb `.3mf` generator
  - `mesh.py`, `sections.py`, `section_view.py`, `slice_log.py` — Supporting modules

## Quick Usage

### Install as an Agent Skill

Copy or clone this directory into your agent's skills folder (for example `~/.gemini/config/skills/design-fdm-parts` or `~/.agents/skills/design-fdm-parts`).

### Run the Inspection Scripts Directly

```sh
python3 -B scripts/inspect_fdm.py part.stl --compare --angle 45
python3 -B scripts/inspect_fdm.py assembly.3mf --compare
python3 -B scripts/fit.py budget --slot 30.30 --tab 30 --slot-tol 0.20 --tab-tol 0.15 --target-min 0.20 --target-max 0.50
python3 -B scripts/fit.py coupon test_comb.3mf --width 10 --each-side 0.10 0.20 0.30 0.40 --wall 2 --length 12 --height 4
```

Optional cross-section analysis (`--layer`, `--line`, `--gap`, `--svg`) requires `shapely >= 2.0`.
