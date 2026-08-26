"""Cách Cục (格局) - Chính Cách (Bát Chính Cách) và Biến Cách.

Lấy cách theo Nguyệt lệnh (月令取格) của《子平真诠》:
- Nguyệt lệnh là Lộc (Lâm Quan) của Nhật chủ -> Kiến Lộc Cách;
  là Dương Nhẫn -> Nguyệt Nhận Cách.
- Bản khí Nguyệt lệnh thấu ra Thiên Can -> lấy Thập Thần đó làm cách
  (Chính Quan / Thất Sát / Chính Tài / Thiên Tài / Chính Ấn / Thiên Ấn /
  Thực Thần / Thương Quan).
- Không thấu -> vẫn lấy bản khí Nguyệt lệnh làm cách (lực kém hơn).
- Biến Cách: Tòng Cách (Tòng Tài/Quan/Nhi) khi Nhật chủ vô căn vô khí,
  Chuyên Vượng Cách (Khúc Trực, Viêm Thượng, Giá Sắc, Tòng Cách, Nhuận Hạ).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

from .constants import (
    BRANCHES,
    DUONG_NHAN,
    HIDDEN_STEMS,
    KE_NEXT,
    KE_PREV,
    LOC_THAN,
    SHENG_NEXT,
    SHENG_PREV,
    STEM_ELEMENT,
    STEMS,
)
from .strength import DiemNguHanh, VuongSuy
from .ten_god import thap_than

CUNG = ["năm", "tháng", "ngày", "giờ"]


@dataclass
class CachCuc:
    ten: str
    loai: str
    thanh_cach: bool
    luan: str
    can_cu: str
    ky: str = ""
    diem_chat_luong: int = 50


MO_TA_CACH: Dict[str, Dict[str, str]] = {
    "Chính Quan Cách": {
        "luận": (
            "Nguyệt lệnh là Chính Quan: trọng danh phận, kỷ luật, quy tắc. Hợp quản lý,"
            " công chức, tập đoàn lớn; công danh đi theo bậc thang. Quan cần có Ấn bảo"
            " vệ (Quan Ấn tương sinh) hoặc có Tài sinh Quan thì cách mới cao."
        ),
        "kỵ": "Kỵ Thương Quan phá Quan (họa quan trường), kỵ Quan nhiều hóa Sát.",
    },
    "Thất Sát Cách": {
        "luận": (
            "Nguyệt lệnh là Thất Sát: quyết liệt, chịu được áp lực; hợp võ chức, kỹ"
            " thuật, kinh doanh cạnh tranh cao, y khoa (dao kéo). Sát phải có chế: Thực"
            " Thần chế Sát là thượng cách, Ấn hóa Sát là trung cách."
        ),
        "kỵ": "Kỵ Sát vô chế (tai ách, bệnh tật), kỵ thân nhược gặp Sát vượng.",
    },
    "Chính Tài Cách": {
        "luận": (
            "Nguyệt lệnh là Chính Tài: thực tế, cần kiệm, giỏi tích lũy, làm giàu bền."
            " Hợp kinh doanh ổn định, tài chính, bất động sản, nghề có dòng tiền đều."
        ),
        "kỵ": "Kỵ Tỷ Kiếp tranh Tài; kỵ thân nhược không gánh nổi Tài (phú ốc bần nhân).",
    },
    "Thiên Tài Cách": {
        "luận": (
            "Nguyệt lệnh là Thiên Tài: hào sảng, giỏi ngoại giao, nắm bắt cơ hội, dòng"
            " tiền lớn và bất ngờ. Hợp thương mại, đầu tư, môi giới, phân phối."
        ),
        "kỵ": "Kỵ Tỷ Kiếp đạt Tài, kỵ Tài nhiều mà thân nhược.",
    },
    "Chính Ấn Cách": {
        "luận": (
            "Nguyệt lệnh là Chính Ấn: hiếu học, có phúc ấm, trọng danh dự. Hợp giáo dục,"
            " văn hóa, nghiên cứu, hành chính; thường được quý nhân và bề trên che chở."
        ),
        "kỵ": "Kỵ Tài phá Ấn; kỵ Ấn nhiều thành 'mẫu từ diệt tử' (ỷ lại, thiếu quyết đoán).",
    },
    "Thiên Ấn Cách": {
        "luận": (
            "Nguyệt lệnh là Thiên Ấn (Kiêu thần): sắc sảo, trực giác mạnh; hợp kỹ thuật,"
            " y dược, huyền học, nghiên cứu chuyên sâu. Tính hướng nội, hay nghi ngờ."
        ),
        "kỵ": "Kỵ gặp Thực Thần (Kiêu thần đạt Thực) - mất nguồn sinh hạt.",
    },
    "Thực Thần Cách": {
        "luận": (
            "Nguyệt lệnh là Thực Thần: ôn hòa, có tài hoa và khẩu phúc. Thực Thần sinh"
            " Tài là kết cấu phát tài tự nhiên; hợp nghệ thuật, ẩm thực, giáo dục, sáng"
            " tạo, dịch vụ."
        ),
        "kỵ": "Kỵ Kiêu thần đạt Thực; kỵ Thực nhiều thành tiết thân quá độ.",
    },
    "Thương Quan Cách": {
        "luận": (
            "Nguyệt lệnh là Thương Quan: tài trí sắc bén, cá tính mạnh, không chịu khuôn"
            " khổ. Hợp chuyên môn - kỹ thuật - luật - truyền thông - nghệ thuật; cần Tài"
            " để dẫn (Thương Quan sinh Tài) hoặc Ấn để chế."
        ),
        "kỵ": "Kỵ gặp Chính Quan (Thương Quan kiến Quan, bách họa kỳ đoan).",
    },
    "Kiến Lộc Cách": {
        "luận": (
            "Nguyệt lệnh là Lộc của Nhật chủ: thân tự vượng, độc lập, tự lực cánh sinh,"
            " không nhờ tổ ấm. Lộc cách phải dùng Quan Sát hoặc Tài để 'dụng Lộc'; không"
            " có dụng thần thì thành người bình thường nhưng an ổn."
        ),
        "kỵ": "Kỵ Lộc bị xung - bị hợp - rơi Không Vong (phá Lộc), kỵ Tỷ Kiếp trùng điệp.",
    },
    "Nguyệt Nhận Cách": {
        "luận": (
            "Nguyệt lệnh là Dương Nhẫn: thân cực vượng, cương quyết, dũng cảm, cạnh tranh"
            " mạnh. Bắt buộc phải có Quan Sát chế Nhận mới thành đại quý (võ quyền, doanh"
            " nhân lớn); không chế thì hung bạo, phá tài, khắc vợ/chồng."
        ),
        "kỵ": "Kỵ không có Quan Sát chế; kỵ vận Tài (Tỷ Kiếp đạt Tài - họa phá sản).",
    },
    "Tòng Tài Cách": {
        "luận": (
            "Nhật chủ vô căn, thế Tài cực vượng nên 'bỏ mình theo Tài': cả đời lấy tiền"
            " bạc - kinh doanh làm trọng. Thuận thế Tài thì đại phú, hợp thương mại."
        ),
        "kỵ": "Kỵ vận Ấn/Tỷ phù thân (phá cách - họa lớn).",
    },
    "Tòng Quan Cách": {
        "luận": (
            "Nhật chủ vô căn, Quan Sát thành thế: lấy quyền lực - danh phận làm trọng,"
            " hợp công danh, tổ chức lớn, kỷ luật. Thuận vận Quan Ấn thì quý hiển."
        ),
        "kỵ": "Kỵ vận Thương Thực chế Quan, kỵ Tỷ Kiếp phù thân.",
    },
    "Tòng Nhi Cách": {
        "luận": (
            "Nhật chủ vô căn, Thực Thương thành thế: lấy tài hoa - kỹ năng làm trọng,"
            " hợp nghệ thuật, sáng tạo, kỹ thuật, nghề tự do."
        ),
        "kỵ": "Kỵ vận Ấn tinh khắc Thực Thương (phá cách).",
    },
    "Khúc Trực Cách": {
        "luận": (
            "Giáp Ất nhật, Mộc khí thành thế: tính nhân từ, thẳng thắn; hợp văn - giáo -"
            " y - nông lâm."
        ),
        "kỵ": "Kỵ vận Kim khắc Mộc, kỵ Canh Tân thấu can.",
    },
    "Viêm Thượng Cách": {
        "luận": (
            "Bính Đinh nhật, Hỏa khí thành thế: nóng nảy mà quang minh; hợp danh vọng,"
            " truyền thông, nghệ thuật, năng lượng."
        ),
        "kỵ": "Kỵ vận Thủy khắc Hỏa.",
    },
    "Giá Sắc Cách": {
        "luận": (
            "Mậu Kỷ nhật, Thổ khí thành thế: đôn hậu, trọng chữ tín; hợp bất động sản,"
            " xây dựng, nông nghiệp, dịch vụ."
        ),
        "kỵ": "Kỵ vận Mộc khắc Thổ.",
    },
    "Tòng Cách Cách": {
        "luận": (
            "Canh Tân nhật, Kim khí thành thế: cương nghị, trọng nghĩa; hợp quân sự, cơ"
            " khí, tài chính, luật."
        ),
        "kỵ": "Kỵ vận Hỏa khắc Kim.",
    },
    "Nhuận Hạ Cách": {
        "luận": (
            "Nhâm Quý nhật, Thủy khí thành thế: trí mưu, biến hóa; hợp thương mại, vận"
            " tải, truyền thông, nghiên cứu."
        ),
        "kỵ": "Kỵ vận Thổ khắc Thủy.",
    },
    "Bình Thường Cách": {
        "luận": (
            "Cách cục không thuần, Dụng thần không rõ: đời người theo thế 'trung bình -"
            " tùy vận'. Vận tốt thì khá, vận xấu thì vất vả. Đây là dạng mệnh phổ biến"
            " nhất - trọng tâm luận giải phải đặt ở Đại Vận và Lưu Niên."
        ),
        "kỵ": "Kỵ vận xung khắc Nguyệt lệnh (phá cách).",
    },
}


def co_can(nhat_can: int, tu_chi: List[int]) -> List[str]:
    """Nhật chủ có căn ở những chi nào (tàng can cùng ngũ hành)."""
    hanh = STEM_ELEMENT[nhat_can]
    return [
        f"{BRANCHES[chi]} ({CUNG[i]})"
        for i, chi in enumerate(tu_chi)
        if any(STEM_ELEMENT[c] == hanh for c in HIDDEN_STEMS[chi])
    ]


def _thau_can(tu_can: List[int], nguyet_lenh: int) -> Optional[int]:
    """Vị trí Thiên Can (khác Nhật chủ) thấu ra từ Nguyệt lệnh.

    Ưu tiên **bản khí** thấu trước; chỉ khi bản khí không thấu mới xét tới
    trung khí rồi dư khí (đúng phép thủ cách của《子平真诠》).
    """
    for can_tang in HIDDEN_STEMS[nguyet_lenh]:
        for i, can in enumerate(tu_can):
            if i != 2 and can == can_tang:
                return i
    return None


def xac_dinh_cach_cuc(
    tu_can: List[int], tu_chi: List[int], vuong_suy: VuongSuy, diem_hanh: DiemNguHanh
) -> CachCuc:
    nhat_can = tu_can[2]
    nguyet_lenh = tu_chi[1]
    hanh_nc = STEM_ELEMENT[nhat_can]
    sinh_nc = SHENG_PREV[hanh_nc]
    can = co_can(nhat_can, tu_chi)

    # ---- 1. Biến cách: Tòng ----
    if vuong_suy.ty_le <= 0.12 and not can:
        ung_vien = [e for e in diem_hanh.diem if e not in (hanh_nc, sinh_nc)]
        manh_nhat = max(ung_vien, key=lambda e: diem_hanh.diem[e])
        if KE_NEXT[hanh_nc] == manh_nhat:
            ten = "Tòng Tài Cách"
        elif SHENG_NEXT[hanh_nc] == manh_nhat:
            ten = "Tòng Nhi Cách"
        else:
            ten = "Tòng Quan Cách"
        mo = MO_TA_CACH[ten]
        return CachCuc(
            ten, "Biến cách", True,
            mo["luận"] + f" Ở đây Nhật chủ {STEMS[nhat_can]} hoàn toàn vô căn, khí"
            f" {manh_nhat} chiếm {diem_hanh.phan_tram[manh_nhat]}% toàn cục.",
            "Nhật chủ vô căn, một ngũ hành khác áp đảo toàn cục.", mo["kỵ"], 70,
        )

    # ---- 2. Biến cách: Chuyên vượng ----
    if vuong_suy.ty_le >= 0.72:
        ten = {"Mộc": "Khúc Trực Cách", "Hỏa": "Viêm Thượng Cách", "Thổ": "Giá Sắc Cách",
               "Kim": "Tòng Cách Cách", "Thủy": "Nhuận Hạ Cách"}[hanh_nc]
        mo = MO_TA_CACH[ten]
        return CachCuc(
            ten, "Biến cách (Chuyên vượng)", True,
            mo["luận"] + f" Ở đây Nhật chủ {STEMS[nhat_can]} chiếm"
            f" {diem_hanh.phan_tram[hanh_nc]}% khí toàn cục, đạt trạng thái"
            f" {vuong_suy.ket_luan}.",
            "Nhật chủ cực vượng, gần như không có Quan Sát chế.", mo["kỵ"], 68,
        )

    # ---- 3. Nguyệt lệnh là Lộc / Nhận ----
    if LOC_THAN[nhat_can] == nguyet_lenh:
        mo = MO_TA_CACH["Kiến Lộc Cách"]
        return CachCuc("Kiến Lộc Cách", "Chính cách", True, mo["luận"],
                       f"Nguyệt lệnh {BRANCHES[nguyet_lenh]} chính là Lộc của"
                       f" {STEMS[nhat_can]}.", mo["kỵ"], 60)
    if DUONG_NHAN[nhat_can] == nguyet_lenh:
        mo = MO_TA_CACH["Nguyệt Nhận Cách"]
        return CachCuc("Nguyệt Nhận Cách", "Chính cách", True, mo["luận"],
                       f"Nguyệt lệnh {BRANCHES[nguyet_lenh]} chính là Dương Nhẫn của"
                       f" {STEMS[nhat_can]}.", mo["kỵ"], 58)

    # ---- 4. Bát Chính Cách ----
    ban_khi = HIDDEN_STEMS[nguyet_lenh][0]
    idx = _thau_can(tu_can, nguyet_lenh)
    if idx is not None and tu_can[idx] == ban_khi:
        # bản khí thấu can -> lấy đúng Thập Thần của bản khí
        can_lay = ban_khi
        nguon = f"bản khí Nguyệt lệnh thấu can ở trụ {CUNG[idx]}"
    else:
        can_lay = ban_khi
        nguon = "bản khí Nguyệt lệnh (không thấu can)"

    ten_than = thap_than(nhat_can, can_lay)
    if ten_than == "Tỷ Kiên":
        # Nguyệt lệnh là Lộc nhưng Can Lộc không thấu -> vẫn tính Kiến Lộc
        ten_cach = "Kiến Lộc Cách"
    elif ten_than == "Kiếp Tài":
        ten_cach = "Nguyệt Nhận Cách"
    else:
        ten_cach = f"{ten_than} Cách"
    mo = MO_TA_CACH.get(ten_cach, MO_TA_CACH["Bình Thường Cách"])
    thanh = True
    diem = 62

    hanh_cach = STEM_ELEMENT[can_lay]
    pha = [STEMS[c] for c in tu_can if c != nhat_can and KE_NEXT[STEM_ELEMENT[c]] == hanh_cach]
    mo_pha = ""
    if pha and ten_cach in ("Chính Quan Cách", "Chính Ấn Cách", "Thực Thần Cách"):
        thanh = False
        diem -= 18
        mo_pha = f" Cách bị phá vì có {', '.join(pha)} khắc dụng thần."
    if idx is None:
        diem -= 6

    luan = (
        mo["luận"] + f" Ở đây cách lấy theo {nguon}: {STEMS[can_lay]}"
        f" tại Nguyệt lệnh {BRANCHES[nguyet_lenh]}." + mo_pha
    )
    return CachCuc(ten_cach, "Chính cách", thanh, luan,
                   f"Nguyệt lệnh {BRANCHES[nguyet_lenh]}, dụng {STEMS[can_lay]} ({ten_than}).",
                   mo["kỵ"], max(20, min(95, diem)))


def tom_tat_cach_cuc(cc: CachCuc) -> str:
    trang = "thành cách" if cc.thanh_cach else "phá cách"
    return f"{cc.ten} ({cc.loai}, {trang}) - {cc.can_cu}"
