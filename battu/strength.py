"""Chấm điểm Vượng - Suy của Nhật Chủ và suy ra Hỷ Dụng Thần.

Phương pháp "Đắc lệnh - Đắc địa - Đắc thế" của Tử Bình truyền thống:
1. Đắc lệnh : Nguyệt lệnh sinh/phù Nhật chủ hay không (trọng số lớn nhất).
2. Đắc địa  : các Địa Chi còn lại có ở vị trí sinh vượng của Nhật chủ không.
3. Đắc thế  : các Thiên Can còn lại sinh/phù hay khắc/tiết Nhật chủ.

Song song, engine tính "điểm khí ngũ hành" toàn cục (kể cả tàng can theo
bản/trung/dư khí) để biết hành nào thiếu - thừa.

Lưu ý: hệ Manh Phái (dùng ở phần luận giải AI) lấy Thể-Dụng/Công-Thần làm gốc
chứ không lấy vượng suy, nên kết quả ở đây luôn là **góc nhìn tham chiếu**.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

from .constants import (
    BIRTH_POSITION,
    BRANCHES,
    BRANCH_ELEMENT,
    CUNG_VI_TRONG_SO,
    ELEMENTS,
    HIDDEN_STEMS,
    HIDDEN_WEIGHTS,
    KE_NEXT,
    MAU_NGU_HANH,
    MUA_NGU_HANH,
    PHUONG_NGU_HANH,
    SHENG_NEXT,
    SHENG_PREV,
    SO_NGU_HANH,
    STEM_ELEMENT,
    STEMS,
    STAGE_SCORE,
    TWELVE_STAGES,
    vuong_tuong,
)

CUNG = ["năm", "tháng", "ngày", "giờ"]



def vi_tri_truong_sinh(can: int, chi: int) -> str:
    """Thập Nhị Trường Sinh của Thiên Can ``can`` tại Địa Chi ``chi``."""
    start = BIRTH_POSITION[can]
    huong = 1 if can % 2 == 0 else -1
    return TWELVE_STAGES[(huong * (chi - start)) % 12]


@dataclass
class DiemNguHanh:
    diem: Dict[str, float]
    phan_tram: Dict[str, float]
    thieu: List[str]
    vuong_nhat: str
    nhuoc_nhat: str
    chi_tiet: List[str] = field(default_factory=list)


def dem_ngu_hanh(tu_can: List[int], tu_chi: List[int]) -> DiemNguHanh:
    """Đếm khí ngũ hành: thiên can 1.0, tàng can theo bản/trung/dư khí."""
    diem: Dict[str, float] = {e: 0.0 for e in ELEMENTS}
    chi_tiet: List[str] = []

    for i, can in enumerate(tu_can):
        if i == 2:
            continue
        hanh = STEM_ELEMENT[can]
        gia = 1.0 * CUNG_VI_TRONG_SO[CUNG[i]]
        diem[hanh] += gia
        chi_tiet.append(f"{STEMS[can]} ({CUNG[i]}) +{gia:.1f} {hanh}")

    nhat_can = tu_can[2]
    diem[STEM_ELEMENT[nhat_can]] += 1.0

    for i, chi in enumerate(tu_chi):
        hs = HIDDEN_STEMS[chi]
        trong = HIDDEN_WEIGHTS[len(hs)]
        for j, can in enumerate(hs):
            hanh = STEM_ELEMENT[can]
            gia = trong[j] * CUNG_VI_TRONG_SO[CUNG[i]]
            diem[hanh] += gia
            chi_tiet.append(
                f"{BRANCHES[chi]} ({CUNG[i]}) tàng {STEMS[can]} +{gia:.2f} {hanh}"
            )

    tong = sum(diem.values()) or 1.0
    phan_tram = {e: round(diem[e] / tong * 100, 1) for e in ELEMENTS}
    return DiemNguHanh(
        diem={e: round(diem[e], 2) for e in ELEMENTS},
        phan_tram=phan_tram,
        thieu=[e for e in ELEMENTS if diem[e] == 0],
        vuong_nhat=max(ELEMENTS, key=lambda e: diem[e]),
        nhuoc_nhat=min(ELEMENTS, key=lambda e: diem[e]),
        chi_tiet=chi_tiet,
    )


@dataclass
class VuongSuy:
    diem: float
    diem_toi_da: float
    ty_le: float
    trang_thai_nguyet_lenh: str
    dac_lenh: bool
    dac_dia: List[str]
    dac_the: List[str]
    ket_luan: str
    chi_tiet: List[str] = field(default_factory=list)


def cham_vuong_suy(tu_can: List[int], tu_chi: List[int]) -> VuongSuy:
    nhat_can = tu_can[2]
    hanh_nc = STEM_ELEMENT[nhat_can]
    chi_tiet: List[str] = []
    diem = 0.0
    toi_da = 0.0

    # 1. Đắc lệnh
    chi_thang = tu_chi[1]
    trang_thai = vuong_tuong(BRANCH_ELEMENT[chi_thang], hanh_nc)
    vi_tri = vi_tri_truong_sinh(nhat_can, chi_thang)
    he_so = {"Vượng": 1.0, "Tướng": 0.8, "Hưu": 0.35, "Tù": 0.2, "Tử": 0.1}[trang_thai]
    diem += 30.0 * he_so * (0.5 + 0.5 * STAGE_SCORE.get(vi_tri, 0.3))
    toi_da += 30.0
    dac_lenh = trang_thai in ("Vượng", "Tướng")
    chi_tiet.append(
        f"Đắc lệnh: Nguyệt lệnh {BRANCHES[chi_thang]} thuộc {BRANCH_ELEMENT[chi_thang]},"
        f" Nhật chủ {STEMS[nhat_can]} ({hanh_nc}) ở trạng thái {trang_thai}"
        f" (vị trí {vi_tri}) -> {'có lệnh' if dac_lenh else 'thất lệnh'}."
    )

    # 2. Đắc địa
    dac_dia: List[str] = []
    for i, chi in enumerate(tu_chi):
        if i == 1:
            continue
        ts = vi_tri_truong_sinh(nhat_can, chi)
        trong = 18.0 if CUNG[i] in ("ngay", "gio") else 12.0
        toi_da += trong
        diem += trong * STAGE_SCORE.get(ts, 0.2)
        if STAGE_SCORE.get(ts, 0.2) >= 0.6:
            dac_dia.append(f"{BRANCHES[chi]} ({CUNG[i]} - {ts})")
        for can in HIDDEN_STEMS[chi]:
            if STEM_ELEMENT[can] == hanh_nc:
                diem += 2.0
                chi_tiet.append(f"{BRANCHES[chi]} tàng {STEMS[can]} cùng hành -> có căn (+2.0)")
    chi_tiet.append(
        "Đắc địa: " + (", ".join(dac_dia) if dac_dia else "không có chi nào ở vị trí sinh vượng mạnh")
    )

    # 3. Đắc thế
    dac_the: List[str] = []
    for i, can in enumerate(tu_can):
        if i == 2:
            continue
        hanh = STEM_ELEMENT[can]
        trong = 10.0
        toi_da += trong
        if hanh == hanh_nc:
            diem += trong
            dac_the.append(f"{STEMS[can]} ({CUNG[i]}) - Tỷ Kiếp phù thân")
        elif SHENG_NEXT[hanh] == hanh_nc:
            diem += trong * 0.9
            dac_the.append(f"{STEMS[can]} ({CUNG[i]}) - Ấn sinh thân")
        elif KE_NEXT[hanh_nc] == hanh:
            diem -= trong * 0.35
            chi_tiet.append(f"{STEMS[can]} ({CUNG[i]}) là Tài, hao lực Nhật chủ (-3.5)")
        elif KE_NEXT[hanh] == hanh_nc:
            diem -= trong * 0.55
            chi_tiet.append(f"{STEMS[can]} ({CUNG[i]}) là Quan Sát khắc thân (-5.5)")
        elif SHENG_NEXT[hanh_nc] == hanh:
            diem -= trong * 0.3
            chi_tiet.append(f"{STEMS[can]} ({CUNG[i]}) là Thực Thương tiết khí (-3.0)")
    chi_tiet.append(
        "Đắc thế: " + (", ".join(dac_the) if dac_the else "không có Can nào sinh phù Nhật chủ")
    )

    ty_le = max(0.0, min(1.0, diem / (toi_da or 1.0)))
    if ty_le >= 0.72:
        ket_luan = "Cực vượng (Thân rất mạnh - cần tiết/khắc)"
    elif ty_le >= 0.58:
        ket_luan = "Thiên vượng (Thân mạnh)"
    elif ty_le >= 0.42:
        ket_luan = "Trung hòa thiên vượng (gần cân bằng, hơi mạnh)"
    elif ty_le >= 0.30:
        ket_luan = "Trung hòa thiên nhược (gần cân bằng, hơi yếu)"
    elif ty_le >= 0.18:
        ket_luan = "Thiên nhược (Thân yếu)"
    else:
        ket_luan = "Cực nhược (Thân rất yếu - xét Tòng Cách)"

    return VuongSuy(round(diem, 1), round(toi_da, 1), ty_le, trang_thai, dac_lenh,
                    dac_dia, dac_the, ket_luan, chi_tiet)


@dataclass
class HyDung:
    dung_than: List[str]
    hy_than: List[str]
    ky_than: List[str]
    nhan_than: List[str]
    dieu_hau: str
    luan: str


def chon_hy_dung(nhat_can: int, vuong_suy: VuongSuy, diem_hanh: DiemNguHanh) -> HyDung:
    """Dụng thần / Hỷ thần / Kỵ thần theo phép phù ức + điều hầu."""
    hanh_nc = STEM_ELEMENT[nhat_can]
    sinh_ta = SHENG_PREV[hanh_nc]
    ta_sinh = SHENG_NEXT[hanh_nc]
    ta_khac = KE_NEXT[hanh_nc]
    khac_ta = KE_PREV = None  # placeholder, tính lại bên dưới
    from .constants import KE_PREV as _KE_PREV

    khac_ta = _KE_PREV[hanh_nc]

    manh = vuong_suy.ty_le >= 0.42
    if manh:
        dung = [khac_ta, ta_sinh, ta_khac]
        ky = [hanh_nc, sinh_ta]
        luan = (
            f"Nhật chủ {STEMS[nhat_can]} ({hanh_nc}) **thân vượng** (điểm"
            f" {vuong_suy.diem}/{vuong_suy.diem_toi_da} = {vuong_suy.ty_le * 100:.0f}%)."
            f" Phép dùng là 'ức': cần Quan Sát ({khac_ta}) chế, Thực Thương ({ta_sinh})"
            f" tiết tú, hoặc Tài ({ta_khac}) để thân có chỗ dụng công. Kỵ nhất là lại"
            " thêm Ấn/Tỷ phù trợ."
        )
    else:
        dung = [hanh_nc, sinh_ta]
        ky = [khac_ta, ta_sinh, ta_khac]
        luan = (
            f"Nhật chủ {STEMS[nhat_can]} ({hanh_nc}) **thân nhược** (điểm"
            f" {vuong_suy.diem}/{vuong_suy.diem_toi_da} = {vuong_suy.ty_le * 100:.0f}%)."
            f" Phép dùng là 'phù': cần Ấn ({sinh_ta}) sinh thân và Tỷ Kiếp ({hanh_nc})"
            f" giúp sức; kỵ Quan Sát ({khac_ta}) khắc thân, Thực Thương ({ta_sinh})"
            f" tiết khí và Tài ({ta_khac}) làm hao thân."
        )

    thuy = diem_hanh.diem["Thủy"]
    hoa = diem_hanh.diem["Hỏa"]
    tong = sum(diem_hanh.diem.values()) or 1.0
    if hoa / tong >= 0.45:
        dieu_hau = (
            f"Hỏa khí quá vượng ({diem_hanh.phan_tram['Hỏa']}%): mệnh 'nóng', cần Thủy để"
            " điều hầu - giảm bốc đồng, tránh quyết định vội. Ưu tiên hành Thủy, kế đến"
            " Kim để sinh Thủy."
        )
    elif thuy / tong >= 0.45:
        dieu_hau = (
            f"Thủy khí quá vượng ({diem_hanh.phan_tram['Thủy']}%): mệnh 'lạnh', cần Hỏa để"
            " điều hầu - tăng sinh khí, tránh trì trệ, bi quan. Ưu tiên hành Hỏa, kế đến"
            " Mộc để thông quan."
        )
    elif diem_hanh.thieu:
        dieu_hau = (
            "Thiếu hành " + ", ".join(diem_hanh.thieu) + ": mệnh khuyết khí này, nên bù bằng"
            " phương hướng - màu sắc - nghề nghiệp và Đại vận thuộc hành đó. Lưu ý: thiếu"
            " chưa hẳn là xấu - nếu hành thiếu lại là Kỵ thần thì càng tốt."
        )
    else:
        dieu_hau = (
            "Ngũ hành tương đối đủ đầy, không thiên lệch thái quá - mệnh có tính điều hòa,"
            " ít phải 'cấp cứu' về khí hậu."
        )

    nhan = [e for e in ELEMENTS if e not in dung and e not in ky]
    hy = dung[1:2] or dung[:1]
    return HyDung(dung, hy, ky, nhan, dieu_hau, luan)


def goi_y_hanh(hanh: str) -> Dict[str, str]:
    """Gợi ý ứng dụng của một ngũ hành (màu, phương, mùa, số, tạng phủ)."""
    from .constants import TANG_PHU

    return {
        "màu hợp": MAU_NGU_HANH[hanh],
        "phương hợp": PHUONG_NGU_HANH[hanh],
        "mùa vượng": MUA_NGU_HANH[hanh],
        "số hợp": SO_NGU_HANH[hanh],
        "tạng phủ": TANG_PHU[hanh],
    }
