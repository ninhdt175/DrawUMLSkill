# DrawUMLSkill — Agent Instructions

When asked to draw, generate, or edit UML or ERD diagrams in Visual Paradigm style:

1. Read `skills/draw-uml-visual-paradigm/SKILL.md` first and follow every rule in it.
2. Consult `skills/draw-uml-visual-paradigm/references/diagram-spec.md` for exact dictionary schemas and symbol proportions.
3. Import renderers from `skills/draw-uml-visual-paradigm/scripts/uml_engine.py` to produce high-resolution PNG diagrams.
4. Run `python skills/draw-uml-visual-paradigm/scripts/verify_uml.py <output_dir_or_file>` and visually inspect every generated PNG before finishing.
