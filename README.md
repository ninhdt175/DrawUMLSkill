# DrawUMLSkill

Universal **Agent Skill** chuẩn mở ([agentskills.io](https://agentskills.io)) giúp mọi AI coding agent, IDE và ứng dụng AI vẽ biểu đồ **UML & ERD chuẩn phong cách Visual Paradigm** bằng Python + Pillow — xuất ảnh PNG sắc nét, đúng màu `#7ACFF5` trên nền trắng `#FFFFFF`, phông chữ Java `Dialog`, hỗ trợ 100% tiếng Việt có dấu và tự động kiểm thử đầu ra.

Tương thích sẵn với **Claude Code**, **OpenAI Codex CLI**, **ChatGPT (Projects / Custom GPTs)**, **Google Antigravity**, **Gemini CLI**, **Cursor**, **Windsurf**, **GitHub Copilot**, **Cline / Roo Code** và bất kỳ agent nào hỗ trợ chuẩn `SKILL.md` / `AGENTS.md`.

## Tính năng nổi bật

- **Bảng màu chuẩn Visual Paradigm 3 màu tuyệt đối**: nền `#FFFFFF`, hình khối `#7ACFF5`, nét & chữ `#000000` (không watermark, không tiêu đề thừa trong ảnh).
- **Phông chữ Java `Dialog` đa nền tảng**: tự động ánh xạ `Arial` (Windows/macOS) hoặc `Liberation Sans` / `DejaVu Sans` (Linux), có thể tùy chỉnh bằng biến môi trường `UML_FONT_REG` và `UML_FONT_BOLD`.
- **Đầy đủ 6 bộ dựng biểu đồ chính + primitives mở rộng**:
  1. **Use Case Diagram**: kế thừa tác nhân (`──▷`), `<<include>>`, `<<extend>>` tự động chia ngăn **`extension points`** chuẩn Visual Paradigm.
  2. **Class Diagram (Phân tích & Thiết kế)**: 2 ngăn hoặc 3 ngăn, đủ quan hệ kế thừa (`──▷`), kết hợp (`──→`), hợp thành (`◆────`, thoi đen `34×14 px`), kết tập (`◇────`, thoi trắng `34×14 px`), phụ thuộc (`- - →`), bội số in đậm ở cả 2 đầu.
  3. **Sequence Diagram**: 100% chữ thường không in đậm, đánh số phẳng `1:`, `2:`, `3:`, biểu tượng BCE chuẩn tỷ lệ (`Actor`, `Boundary` cán dài `2.7×r`, `Control`, `Entity`/`DB`), thanh kích hoạt `#7ACFF5`, khung `alt`/`opt`/`loop`.
  4. **ERD / Cơ sở dữ liệu quan hệ**: bảng có thẻ `PK`/`FK` nền trắng viền đen, kiểu dữ liệu SQL và bội số quan hệ.
  5. **Package & Component Diagram**: mẫu 4 gói MVC + DAO (`view`, `controller`, `model`, `dao`) hoặc bố cục tùy biến nhiều gói / `<<component>>` kèm mũi tên `<<import>>`.
  6. **Deployment Diagram (J2EE 3 tầng)**: nút phần cứng 3D, `<<executionEnvironment>>`, `<<artifact>>` gập góc, hỗ trợ 1 hoặc nhiều nhánh máy khách.
- **Bộ kiểm thử tự động (`verify_uml.py`)**: kiểm tra màu `#7ACFF5`, phát hiện pixel lệch bảng màu, kiểm tra lề biên và mật độ bố cục trước khi bàn giao.

## Yêu cầu môi trường

- Python 3.8+
- [Pillow](https://pypi.org/project/pillow/): `pip install pillow`

## Cài đặt nhanh cho mọi Agent / IDE / App

### 1. Cài 1 lệnh cho mọi agent hỗ trợ chuẩn `skills.sh` (Khuyên dùng)

```bash
npx skills add ninhdt175/DrawUMLSkill
```

### 2. Claude Code

**Cách A — Marketplace Plugin:**
```text
/plugin marketplace add ninhdt175/DrawUMLSkill
/plugin install draw-uml-visual-paradigm@draw-uml-skill
```

**Cách B — Installer script:**
- Windows PowerShell: `.\install.ps1 -Target claude`
- macOS / Linux: `./install.sh --target claude`

### 3. OpenAI Codex CLI & ChatGPT

**Codex CLI:**
```bash
# macOS / Linux
git clone https://github.com/ninhdt175/DrawUMLSkill.git && cd DrawUMLSkill && ./install.sh --target codex
```
```powershell
# Windows PowerShell
git clone https://github.com/ninhdt175/DrawUMLSkill.git; Set-Location DrawUMLSkill; .\install.ps1 -Target codex
```

**ChatGPT Web / Desktop (Projects hoặc Custom GPTs):**
1. Mở một **ChatGPT Project** hoặc tạo **Custom GPT** (bật **Code Interpreter / Python**).
2. Tải lên 3 tệp trong thư mục `skills/draw-uml-visual-paradigm/`:
   - `SKILL.md`
   - `references/diagram-spec.md`
   - `scripts/uml_engine.py`
3. Thêm dòng hướng dẫn: *"Luôn đọc `SKILL.md`, dựng ảnh PNG bằng `uml_engine.py` và xuất ảnh trực tiếp cho người dùng."*

### 4. Google Antigravity & Gemini CLI

```powershell
# Windows PowerShell (cài cho cả Antigravity và Gemini CLI)
.\install.ps1 -Target antigravity
.\install.ps1 -Target gemini
```
```bash
# macOS / Linux
./install.sh --target antigravity
./install.sh --target gemini
```

Hoặc cài trực tiếp dưới dạng plugin Antigravity bằng cách đặt repo này vào `~/.gemini/config/plugins/draw-uml-visual-paradigm/` (đã có sẵn `plugin.json` ở thư mục gốc).

### 5. Cursor, Windsurf, GitHub Copilot, Cline / Roo Code

- **Cài tất cả cùng lúc (Claude, Codex, Antigravity, Gemini, Cursor, Windsurf, Copilot, `~/.agents/skills`)**:
  - Windows PowerShell:
    ```powershell
    git clone https://github.com/ninhdt175/DrawUMLSkill.git; Set-Location DrawUMLSkill; .\install.ps1 -Target all
    ```
  - macOS / Linux:
    ```bash
    git clone https://github.com/ninhdt175/DrawUMLSkill.git && cd DrawUMLSkill && ./install.sh --target all
    ```
- **Dùng trực tiếp theo từng dự án (Project-level)**: copy `.cursor/rules/draw-uml-visual-paradigm.mdc`, `AGENTS.md` và thư mục `skills/draw-uml-visual-paradigm/` vào dự án của bạn.

## Cấu trúc thư mục

```text
DrawUMLSkill/
├── plugin.json                                     # Antigravity plugin manifest
├── .claude-plugin/
│   ├── plugin.json                                 # Claude Code plugin manifest
│   └── marketplace.json                            # Claude Code marketplace catalog
├── .cursor/rules/draw-uml-visual-paradigm.mdc      # Cursor IDE rule
├── AGENTS.md / CLAUDE.md / GEMINI.md               # Entry points cho mọi agent
├── install.ps1 / install.sh                        # Bộ cài đặt 1 lệnh đa nền tảng
├── skills/draw-uml-visual-paradigm/
│   ├── SKILL.md                                    # Đặc tả skill chuẩn agentskills.io
│   ├── references/diagram-spec.md                  # Tài liệu tỷ lệ & schema chi tiết
│   └── scripts/
│       ├── uml_engine.py                           # Bộ vẽ PNG chuẩn Visual Paradigm
│       └── verify_uml.py                           # Bộ kiểm thử ảnh PNG tự động
└── examples/
    ├── demo_all_diagrams.py                        # Script sinh thử đủ 6 loại biểu đồ
    └── output/                                     # Ảnh mẫu đã kiểm thử
```

## Chạy thử & Xem trước ảnh mẫu

```bash
pip install pillow
python examples/demo_all_diagrams.py
python skills/draw-uml-visual-paradigm/scripts/verify_uml.py examples/output
```

| Biểu đồ | Ảnh xem trước |
|---|---|
| **Use Case** (kế thừa Actor + `extension points`) | ![Use Case](examples/output/01_usecase.png) |
| **Class Diagram** (3 ngăn + `Composition` / `Aggregation`) | ![Class Diagram](examples/output/02_class.png) |
| **Sequence Diagram** (BCE chuẩn VP + `alt` frame) | ![Sequence Diagram](examples/output/03_sequence.png) |
| **ERD** (`PK`/`FK` + bội số) | ![ERD](examples/output/04_erd.png) |
| **Package Diagram** (MVC + DAO) | ![Package Diagram](examples/output/05_package.png) |
| **Deployment Diagram** (J2EE 3 tầng, 2 nhánh khách) | ![Deployment Diagram](examples/output/06_deployment.png) |

## Giấy phép

Phát hành theo giấy phép [MIT](LICENSE).
