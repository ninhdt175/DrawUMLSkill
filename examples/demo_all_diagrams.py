# -*- coding: utf-8 -*-
"""
Generate 6 showcase Visual Paradigm UML/ERD diagrams into examples/output/
and verify every generated PNG with verify_uml.py.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(ROOT, "skills", "draw-uml-visual-paradigm", "scripts")
sys.path.insert(0, SCRIPTS_DIR)

from uml_engine import (
    render_class_diagram,
    render_deployment,
    render_erd,
    render_package,
    render_sequence,
    render_usecase,
)
import verify_uml

OUT = os.path.join(ROOT, "examples", "output")


def main() -> int:
    os.makedirs(OUT, exist_ok=True)

    # 1. Use Case Diagram (with Actor Generalization + <<include>> + <<extend>> extension points)
    render_usecase(
        {
            "width": 1600,
            "height": 760,
            "system_name": "Hệ thống quản lý thư viện LibMan",
            "parent_actor": "Người dùng",
            "child_actors": [("nv", "Nhân viên\nthư viện"), ("bd", "Bạn đọc")],
            "usecases": {
                "dn": (640, 125, 140, 40, "Đăng nhập"),
                "muon": (640, 325, 195, 52, "Cho mượn tài liệu"),
                "kt_bd": (1210, 245, 175, 44, "Kiểm tra thẻ bạn đọc"),
                "in_pm": (1210, 405, 160, 44, "In phiếu mượn"),
                "tim": (640, 585, 180, 48, "Tìm kiếm tài liệu"),
            },
            "actor_links": [
                ("parent", "dn"),
                ("nv", "muon"),
                ("bd", "tim"),
            ],
            "rel_links": [
                ("muon", "kt_bd", "<<include>>", -12, -22),
                ("in_pm", "muon", "<<extend>>", 0, 26),
            ],
        },
        os.path.join(OUT, "01_usecase.png"),
    )

    # 2. Class Diagram (3 compartments, Generalization, Composition, Aggregation, Association)
    render_class_diagram(
        {
            "width": 1640,
            "height": 760,
            "classes": {
                "nd": (45, 45, 290, "NguoiDung", ["-maND : int", "-hoTen : String", "-tenDangNhap : String"], ["+dangNhap() : boolean"]),
                "bd": (45, 415, 290, "BanDoc", ["-maThe : String", "-trangThaiThe : String"], ["+kiemTraHanThe() : boolean"]),
                "pm": (540, 230, 340, "PhieuMuon", ["-maPM : int", "-ngayMuon : Date", "-hanTra : Date"], ["+tinhTongSoLuong() : int", "+themChiTiet(ct) : void"]),
                "ct": (1150, 100, 390, "ChiTietPhieuMuon", ["-maCT : int", "-soLuong : int", "-ghiChu : String"], ["+kiemTraSoLuong() : boolean"]),
                "tl": (1150, 455, 390, "TaiLieu", ["-maTL : int", "-tenTL : String", "-soLuongTon : int"], ["+capNhatTon(sl) : void"]),
            },
            "rels": [
                ("gen", "bd", "nd", lambda b1, b2: [(b1["cx"], b1["top"]), (b2["cx"], b2["bottom"])]),
                (
                    "assoc", "bd", "pm", "1", "0..*", False,
                    lambda b1, b2: [(b1["right"], b1["cy"]), (435, b1["cy"]), (435, b2["cy"]), (b2["left"], b2["cy"])],
                    (18, -18), (-34, -18),
                ),
                (
                    "comp", "pm", "ct", "1", "1..*",
                    lambda b1, b2: [(b1["right"], b1["top"] + 55), (1015, b1["top"] + 55), (1015, b2["cy"]), (b2["left"], b2["cy"])],
                    (24, -18), (-34, -18),
                ),
                (
                    "agg", "tl", "ct", "1", "0..*",
                    lambda b1, b2: [(b1["cx"], b1["top"]), (b2["cx"], b2["bottom"])],
                    (22, -26), (26, 18),
                ),
            ],
        },
        os.path.join(OUT, "02_class.png"),
        design_mode=False,
        show_methods=True,
    )

    # 3. Sequence Diagram (100% regular font, flat 1..10, VP BCE icons + alt frame)
    render_sequence(
        {
            "width": 1680,
            "height": 780,
            "lifelines": [
                ("actor", 105, "Nhân viên\nthư viện"),
                ("boundary", 385, "FrmChoMuon"),
                ("control", 740, "ChoMuonController"),
                ("control", 1125, "PhieuMuonDAO"),
                ("entity", 1500, "DB"),
            ],
            "frames": [
                (230, 420, 1615, 725, "alt", "[thẻ bạn đọc hợp lệ]", 605, "[thẻ hết hạn hoặc bị khóa]", 408),
            ],
            "activations": [
                ("FrmChoMuon", 165, 705),
                ("ChoMuonController", 215, 685),
                ("PhieuMuonDAO", 265, 390),
                ("DB", 300, 360),
                ("PhieuMuonDAO", 470, 565),
                ("DB", 495, 540),
            ],
            "messages": [
                ("Nhân viên\nthư viện", "FrmChoMuon", 175, "1: nhập mã bạn đọc và tài liệu", False, None),
                ("FrmChoMuon", "ChoMuonController", 225, "2: xuLyChoMuon(maThe, dsTaiLieu)", False, None),
                ("ChoMuonController", "PhieuMuonDAO", 275, "3: timBanDoc(maThe)", False, None),
                ("PhieuMuonDAO", "DB", 310, "4: SELECT * FROM tblBanDoc", False, None),
                ("DB", "PhieuMuonDAO", 350, "5: duLieuBanDoc", True, None),
                ("PhieuMuonDAO", "ChoMuonController", 385, "6: banDoc", True, None),
                ("ChoMuonController", "PhieuMuonDAO", 480, "7: luuPhieuMuon(phieuMuon)", False, None),
                ("PhieuMuonDAO", "DB", 508, "8: INSERT INTO tblPhieuMuon", False, None),
                ("DB", "PhieuMuonDAO", 538, "9: maPhieuMoi", True, None),
                ("PhieuMuonDAO", "ChoMuonController", 562, "10: thanhCong", True, None),
                ("ChoMuonController", "FrmChoMuon", 588, "11: hienThiPhieuMuon(maPhieuMoi)", True, None),
                ("ChoMuonController", "FrmChoMuon", 675, "12: baoLoiTheKhongHopLe()", True, None),
            ],
        },
        os.path.join(OUT, "03_sequence.png"),
    )

    # 4. ERD Diagram
    render_erd(
        {
            "width": 1600,
            "height": 640,
            "tables": {
                "bd": (50, 80, 390, "tblBanDoc", [
                    (("PK",), "id", "INT"),
                    ((), "maThe", "VARCHAR(30)"),
                    ((), "hoTen", "VARCHAR(100)"),
                    ((), "trangThai", "VARCHAR(20)"),
                ]),
                "pm": (595, 80, 410, "tblPhieuMuon", [
                    (("PK",), "id", "INT"),
                    (("FK",), "idBanDoc", "INT"),
                    ((), "ngayMuon", "DATE"),
                    ((), "hanTra", "DATE"),
                ]),
                "ct": (595, 370, 410, "tblChiTietMuon", [
                    (("PK",), "id", "INT"),
                    (("FK",), "idPhieuMuon", "INT"),
                    (("FK",), "idTaiLieu", "INT"),
                    ((), "soLuong", "INT"),
                ]),
                "tl": (1160, 370, 390, "tblTaiLieu", [
                    (("PK",), "id", "INT"),
                    ((), "tenTaiLieu", "VARCHAR(200)"),
                    ((), "soLuongTon", "INT"),
                ]),
            },
            "rels": [
                ("bd", "pm", "1", "0..*", None, (18, -18), (-28, -18)),
                ("pm", "ct", "1", "1..*", None, (18, 16), (26, -16)),
                ("tl", "ct", "1", "0..*", None, (-18, -18), (28, -18)),
            ],
        },
        os.path.join(OUT, "04_erd.png"),
    )

    # 5. Package Diagram (4-package MVC + DAO)
    render_package(
        {
            "view_classes": ["FrmDangNhap", "FrmChinh", "FrmChoMuon", "FrmTimKiem"],
            "ctrl_classes": ["ChoMuonController", "TimKiemController"],
            "model_classes": ["NguoiDung", "BanDoc", "PhieuMuon", "ChiTietPhieuMuon", "TaiLieu"],
            "dao_classes": ["DAO", "BanDocDAO", "PhieuMuonDAO", "TaiLieuDAO"],
        },
        os.path.join(OUT, "05_package.png"),
    )

    # 6. Deployment Diagram (J2EE 3-Tier with 2 Client Branches)
    render_deployment(
        "LibMan",
        os.path.join(OUT, "06_deployment.png"),
        clients=[
            {
                "title": "Máy khách bạn đọc",
                "env": "Trình duyệt web",
                "artifact": "LibManWebUI.html",
                "proto": "<<HTTP / HTTPS>>",
            },
            {
                "title": "Máy khách nhân viên",
                "env": "Java Runtime JRE",
                "artifact": "LibManStaff.jar",
                "proto": "<<HTTPS / RMI>>",
            },
        ],
    )

    return verify_uml.main([OUT])


if __name__ == "__main__":
    sys.exit(main())
