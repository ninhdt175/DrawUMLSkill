# Visual Paradigm UML Diagram Specification & Engine Reference

## 1. Visual Standard

- **Strict 3-color palette**:
  - `#FFFFFF`: Canvas background, Use Case System Boundary, Package body, Combined Fragment (`alt`/`opt`/`loop`) body, Deployment execution environment body, `PK`/`FK` badge fill, hollow triangle & aggregation diamond fill.
  - `#7ACFF5`: Use Case ellipses, Actor head, BCE lifeline circles, Activation bars, Class boxes, ERD tables, Package tabs, Component boxes, 3D Deployment nodes, Artifacts, Activity/State rounded nodes, Decision diamonds.
  - `#000000`: All outlines (`2 px`), connectors (`2 px`), arrowheads, solid composition diamond, text.
- **Font**: Java `Dialog` logical sans-serif (`Arial` on Windows/macOS, `Liberation Sans` / `DejaVu Sans` on Linux). Override with `UML_FONT_REG` and `UML_FONT_BOLD` environment variables if needed.
- **Forbidden inside PNG**: Diagram titles, captions, footer notes, outer border frames, drop shadows, gradients, extra accent colors, or watermarks.

## 2. Vietnamese Text Conventions

1. Capitalize only the first word of a sentence/label, proper nouns, standard acronyms (`Admin`, `CSDL`, `SQL`, `DAO`, `JDBC`, `HTTP`, `HTTPS`, `J2EE`, `DB`, `PK`, `FK`), and code identifiers. Avoid English Title Case.
2. Replace `&` with `và` everywhere in Vietnamese text.
3. Omit parenthetical explanations `(...)` in labels, swimlanes, states, and activities. Keep `()` strictly for method signatures and SQL types such as `VARCHAR(100)`.

## 3. Exact Visual Paradigm Symbol Proportions

- **Actor**: Head radius `r`, blue fill, stick torso + arms + legs (`~1:2` aspect ratio).
- **Boundary (`|────O`)**: Vertical bar height `2.0*r`, horizontal stem `2.7*r`, blue circle radius `r`.
- **Control**: Blue circle radius `r` with top-left pointing open arrowhead at 12 o'clock (used for both `Controller` and `DAO`).
- **Entity / DB**: Blue circle radius `r` resting tangent on horizontal base line of width `2.5*r` (never a cylinder).
- **Composition (`◆────`)**: Solid black elongated diamond `34 × 14 px` at the whole/owner end, plain line to part end (**no** arrowhead at the part end).
- **Aggregation (`◇────`)**: White-filled black-outlined elongated diamond `34 × 14 px` at the whole/owner end, plain line to part end (**no** arrowhead at the part end).
- **Generalization (`──▷`)**: Solid line with white-filled triangle (`15 × 18 px`) pointing to parent.
- **Dependency (`- - →`)**: Dashed line (`10 px` dash, `7 px` gap) with open V arrowhead.

## 4. `uml_engine.py` Renderer Schemas

### 4.1 `render_usecase(spec, out_path)`
```python
spec = {
    "width": 1600,
    "height": 780,
    "system_name": "Hệ thống quản lý thư viện",
    "parent_actor": "Người dùng",
    "child_actors": [("nv", "Nhân viên\nthư viện"), ("bd", "Bạn đọc")],
    "usecases": {
        "dn": (650, 120, 145, 42, "Đăng nhập"),
        "muon": (650, 350, 185, 52, "Cho mượn tài liệu"),
        "in_pm": (1180, 350, 165, 44, "In phiếu mượn"),
        # Optional 6th element overrides auto extension points:
        # "tra": (650, 560, 205, 68, "Nhận trả tài liệu", ["in phiếu trả"]),
    },
    "actor_links": [
        ("parent", "dn"),
        ("nv", "muon"),
    ],
    "rel_links": [
        # (src, dst, label, label_x_offset, label_y_offset)
        ("in_pm", "muon", "<<extend>>", 0, -24),
    ],
}
```
Any `dst` targeted by `<<extend>>` automatically gets a horizontal chord divider, bold `extension points`, and the extension name(s).

### 4.2 `render_class_diagram(spec, out_path, design_mode=False, show_methods=None)`
```python
spec = {
    "width": 1640,
    "height": 760,
    "classes": {
        # key: (x, y, min_w, ClassName, attrs_list[, methods_list])
        "pm": (60, 80, 280, "PhieuMuon", ["-maPM : int", "-ngayMuon : Date"], ["+tinhTongSL() : int"]),
        "ct": (480, 80, 280, "ChiTietMuon", ["-soLuong : int"], ["+kiemTraHan() : boolean"]),
    },
    "rels": [
        # ("comp"|"agg", owner, part, mult_owner, mult_part, pts_or_fn_or_None, off1, off2)
        ("comp", "pm", "ct", "1", "1..*", None, (22, -18), (-28, -18)),
        # ("assoc", k1, k2, m1, m2, arrow_to_k2, pts_or_None, off1, off2)
        # ("gen", child, parent, pts_or_None)
        # ("dep", src, dst, pts_or_None)
    ],
}
```
Set `show_methods=True` to render 3 compartments even in Analysis Class mode (large fonts), or `design_mode=True` for compact 3-compartment Design Class diagrams.

### 4.3 `render_sequence(spec, out_path)`
```python
spec = {
    "width": 1680,
    "height": 760,
    "lifelines": [
        ("actor", 110, "Nhân viên"),
        ("boundary", 390, "FrmMuon"),
        ("control", 740, "MuonController"),
        ("control", 1120, "PhieuMuonDAO"),
        ("entity", 1480, "DB"),
    ],
    "frames": [
        # (x1, y1, x2, y2, tag, guard1, divider_y_or_None, guard2_or_None, guard_x_or_None)
        (250, 410, 1580, 680, "alt", "[hợp lệ]", 555, "[không hợp lệ]", None),
    ],
    "activations": [
        ("FrmMuon", 170, 660),
        ("MuonController", 215, 635),
        ("PhieuMuonDAO", 265, 365),
        ("DB", 295, 345),
    ],
    "messages": [
        # (from_label, to_label, y, text, is_return, text_cx_or_None)
        ("Nhân viên", "FrmMuon", 180, "1: chọn lập phiếu mượn", False, None),
        ("FrmMuon", "MuonController", 225, "2: kiemTraBanDoc(maBD)", False, None),
        ("MuonController", "PhieuMuonDAO", 275, "3: findBanDoc(maBD)", False, None),
        ("PhieuMuonDAO", "DB", 305, "4: SELECT * FROM tblBanDoc", False, None),
        ("DB", "PhieuMuonDAO", 340, "5: ketQua", True, None),
    ],
}
```

### 4.4 `render_erd(spec, out_path)`
```python
spec = {
    "width": 1600,
    "height": 680,
    "tables": {
        # key: (x, y, width, table_name, [(keys_tuple, col_name, sql_type), ...])
        "bd": (60, 80, 380, "tblBanDoc", [
            (("PK",), "id", "INT"),
            ((), "hoTen", "VARCHAR(100)"),
        ]),
        "pm": (600, 80, 400, "tblPhieuMuon", [
            (("PK",), "id", "INT"),
            (("FK",), "idBanDoc", "INT"),
            ((), "ngayMuon", "DATE"),
        ]),
    },
    "rels": [
        ("bd", "pm", "1", "0..*", None, (18, -18), (-28, -18)),
    ],
}
```

### 4.5 `render_package` / `render_package_custom` & `render_deployment`
- `render_package({"view_classes": [...], "ctrl_classes": [...], "model_classes": [...], "dao_classes": [...]}, out_path)`
- `render_package_custom({"width": 1680, "height": 860, "packages": {...}, "deps": [...]}, out_path)`
- `render_deployment("LibMan", out_path)` or `render_deployment("LibMan", out_path, clients=[...])`
