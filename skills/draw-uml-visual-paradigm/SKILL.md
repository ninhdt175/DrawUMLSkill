---
name: draw-uml-visual-paradigm
description: Use when drawing, generating, or editing Visual Paradigm style UML or ERD diagrams as PNG images using Python and Pillow (Use Case, Analysis or Design Class, Sequence, ERD, Package, Component, Deployment, Activity, or State diagrams), especially for software analysis and design (PTTKHTTT) specifications and Vietnamese or English reports.
---

# Draw UML Visual Paradigm

Generate publication-grade, pixel-accurate **Visual Paradigm** UML and ERD diagrams as PNG images using Python 3 and Pillow (`scripts/uml_engine.py`), then verify every output with `scripts/verify_uml.py` and visual inspection.

## Core Visual Standard (Non-Negotiable)

| Property | Required Value |
|---|---|
| Palette (strict 3-color) | `#FFFFFF` (canvas, System Boundary, package/fragment body), `#7ACFF5` (all UML shapes, icons, activation bars, tabs, 3D nodes), `#000000` (lines, borders, text) |
| Font | Visual Paradigm Java `Dialog` sans-serif (`Arial` on Windows/macOS, `Liberation Sans`/`DejaVu Sans` on Linux; auto-resolved by `uml_engine.py`) |
| Framing | High-res PNG (width 1500-1750 px), ~20 px clean white margin, **no** outer canvas border, **no** diagram title, **no** footer notes, **no** third-party watermark |
| Vietnamese text | Sentence capitalization (never English Title Case), replace `&` with `và`, no explanatory `(...)` in labels (keep `()` only in method signatures and SQL types) |

## Workflow

1. **Ensure Pillow is installed**: `python -c "import PIL"` (install with `pip install pillow` if missing).
2. **Import the bundled engine** from `scripts/uml_engine.py` relative to this skill directory and pick the matching renderer:
   - `render_usecase(spec, out_path)` — Use Case with Actor Generalization (`──▷`), `<<include>>`, and `<<extend>>` (automatically splits the base ellipse with horizontal divider + bold **`extension points`**).
   - `render_class_diagram(spec, out_path, design_mode=..., show_methods=...)` — Analysis Class (2 or 3 compartments) and Design Class (3 compartments) with `gen` (`──▷`), `assoc` (`──→`), `comp` (`◆────`, 34x14 px black diamond, **no** opposite arrowhead), `agg` (`◇────`, 34x14 px white diamond, **no** opposite arrowhead), and independent `dep` (`- - →`).
   - `render_sequence(spec, out_path)` — 100% regular non-bold font, flat `1:`, `2:`, `3:` numbering, VP BCE icons (`actor`, elongated `2.7*r` `boundary`, `control` for Controller/DAO, `entity` for `DB`), `#7ACFF5` activation bars, and `alt`/`opt`/`loop` frames.
   - `render_erd(spec, out_path)` — Tables with `PK`/`FK` white badges and bold cardinalities.
   - `render_package(spec, out_path)` / `render_package_custom(spec, out_path)` — Standard 4-layer MVC+DAO or custom N-package / `<<component>>` diagrams.
   - `render_deployment(prefix, out_path, clients=...)` — 3D hardware nodes with folded-corner `<<artifact>>` boxes (supports single-client or multi-branch clients).
3. **Consult `references/diagram-spec.md`** for exact spec dictionary schemas, relationship semantics, and per-diagram rules before writing complex specs.
4. **Verify every generated PNG**:
   ```bash
   python scripts/verify_uml.py path/to/output_dir
   ```
5. **Visually inspect the PNG** (open/view the image directly) to confirm zero overlapping lines, zero clipped labels, and clean Vietnamese diacritics before delivering.

## Critical UML Rules (Prevent Common Mistakes)

- **Use Case Login & Generalization**: Put shared `Đăng nhập` / `Đăng xuất` on a parent `Người dùng` actor; inherit child actors via `──▷`. Never draw `<<include>>` from business use cases to `Đăng nhập`.
- **Use Case `<<extend>>` Direction**: Dashed open arrow points **from Extension to Base** (`Extension - - → Base`), and Base must display the `extension points` compartment (handled automatically by `render_usecase`).
- **Class Diagram Minimalism**: No outer package frames and no `<<View>>`/`<<Controller>>`/`<<DAO>>`/`<<Entity>>` stereotypes inside class headers. Put bold multiplicities on **both** ends of every `assoc`, `comp`, and `agg` line. Separate every `dep` arrow so lines never merge into an ambiguous trunk.
- **Sequence Diagram Typography**: Never bold lifelines, message labels, or guards. Use `DB` (not `MySQL_DB`) for the database entity lifeline.
- **Deployment Scope**: Draw only the hardware nodes required by the problem (do not invent extra backup servers or load balancers).
