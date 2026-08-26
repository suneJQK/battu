"""Đại Vận (大运), Tiểu Vận (小运), Lưu Niên (流年).

Khởi Đại Vận:
- Dương nam / Âm nữ -> **thuận hành** (đếm tới Tiết kế tiếp).
- Âm nam / Dương nữ -> **nghịch hành** (đếm lùi về Tiết vừa qua).
- 3 ngày = 1 năm; 1 ngày = 4 tháng; 1 giờ = 5 ngày.
- Mỗi Đại vận 10 năm; trụ Đại vận đi thuận/nghịch từ trụ Tháng.

Tiểu Vận: nam khởi Bính Dần thuận hành, nữ khởi Nhâm Thân nghịch hành,
tính mốc từ trụ Giờ.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Optional, Tuple

from .calendar import JIEQI_NAMES, can_chi_from_index, from_jd, jieqi_jd, nam_can_chi_index
from .constants import (
    BRANCHES,
    BRANCH_ELEMENT,
    CAN_HOP,
    CAN_XUNG,
    JIE_OF_MONTH,
    LUC_HAI,
    LUC_HOP,
    LUC_XUNG,
    STEM_ELEMENT,
    STEMS,
    STEM_POLARITY,
    TUONG_HINH,
)
from .ten_god import thap_than

CUNG = ["năm", "tháng", "ngày", "giờ"]


@dataclass
class KhoiVan:
    thuan: bool
    ly_do: str
    ngay_cach: float
    tiet_moc: str
    tiet_moc_thoi_gian: datetime
    tuoi_khoi: int
    thang_khoi: int
    ngay_khoi: int
    ngay_bat_dau: datetime

    @property
    def mo_ta(self) -> str:
        return (
            f"Khởi vận lúc {self.tuoi_khoi} tuổi {self.thang_khoi} tháng"
            f" {self.ngay_khoi} ngày ({'thuận hành' if self.thuan else 'nghịch hành'})."
        )


@dataclass
class DaiVan:
    so_thu_tu: int
    can: int
    chi: int
    tuoi_bat_dau: int
    tuoi_ket_thuc: int
    nam_bat_dau: int
    nam_ket_thuc: int
    thap_than_can: str
    thap_than_chi: str
    ngu_hanh_can: str
    ngu_hanh_chi: str

    @property
    def ten(self) -> str:
        return f"{STEMS[self.can]} {BRANCHES[self.chi]}"

    @property
    def nhan(self) -> str:
        return f"{self.ten} ({self.tuoi_bat_dau}-{self.tuoi_ket_thuc} tuổi)"

    @property
    def giai_doan(self) -> str:
        return f"{self.nam_bat_dau}-{self.nam_ket_thuc}"


@dataclass
class TieuVan:
    nam: int
    tuoi: int
    can: int
    chi: int

    @property
    def ten(self) -> str:
        return f"{STEMS[self.can]} {BRANCHES[self.chi]}"


@dataclass
class VanHan:
    khoi_van: KhoiVan
    dai_van: List[DaiVan]
    tieu_van: List[TieuVan]
    dai_van_hien_tai: Optional[DaiVan] = None
    luu_nien_nay: Optional[Tuple[int, int, int]] = None
    tuoi_hien_tai: int = 0


def _can_cua_chi(chi: int) -> int:
    from .constants import HIDDEN_STEMS

    return HIDDEN_STEMS[chi][0]


def tinh_khoi_van(
    can_nam: int, gioi_tinh: str, jd_sinh: float, gio_sinh_local: datetime
) -> KhoiVan:
    duong_nam = STEM_POLARITY[can_nam] == "Dương"
    nam = gioi_tinh.lower() in ("nam", "male", "m", "nam giới")
    thuan = (duong_nam and nam) or ((not duong_nam) and (not nam))

    moc_list: List[Tuple[float, str]] = []
    for y in (gio_sinh_local.year - 1, gio_sinh_local.year, gio_sinh_local.year + 1):
        for _chi, chi_so in JIE_OF_MONTH.items():
            try:
                moc_list.append((jieqi_jd(chi_so, y), JIEQI_NAMES[chi_so]))
            except ValueError:
                continue
    moc_list.sort()

    if thuan:
        moc = next((m for m in moc_list if m[0] > jd_sinh), None)
    else:
        truoc = [m for m in moc_list if m[0] <= jd_sinh]
        moc = truoc[-1] if truoc else None
    if moc is None:
        raise ValueError("Không xác định được mốc Tiết khí để tính khởi vận")

    ngay_cach = abs(moc[0] - jd_sinh)
    nam_tron = int(ngay_cach // 3)
    du = ngay_cach - nam_tron * 3
    thang = int((du / 3) * 12)
    ngay = int(((du / 3) * 12 - thang) * 30)
    if ngay >= 30:
        thang += 1
        ngay = 0
    if thang >= 12:
        nam_tron += 1
        thang = 0

    tz = gio_sinh_local.tzinfo
    ngay_bat_dau = gio_sinh_local + timedelta(days=365.2422 * nam_tron + 30.44 * thang + ngay)
    ly_do = (
        f"Năm sinh can {STEMS[can_nam]} thuộc {'Dương' if duong_nam else 'Âm'}, mệnh chủ"
        f" là {'nam' if nam else 'nữ'} -> Đại vận"
        f" {'thuận hành (đếm tới Tiết kế tiếp)' if thuan else 'nghịch hành (đếm lùi về Tiết đã qua)'}."
        f" Cách mốc {moc[1]} {ngay_cach:.2f} ngày; theo lệ 3 ngày = 1 năm."
    )
    return KhoiVan(thuan, ly_do, round(ngay_cach, 2), moc[1],
                   from_jd(moc[0]).astimezone(tz) if tz else from_jd(moc[0]),
                   nam_tron, thang, ngay, ngay_bat_dau)


def lap_van_han(
    tu_can: List[int],
    tu_chi: List[int],
    can_gio: int,
    chi_gio: int,
    can_nam: int,
    gioi_tinh: str,
    jd_sinh: float,
    gio_sinh_local: datetime,
    nam_hien_tai: Optional[int] = None,
    so_van: int = 10,
) -> VanHan:
    khoi = tinh_khoi_van(can_nam, gioi_tinh, jd_sinh, gio_sinh_local)
    can_thang, chi_thang = tu_can[1], tu_chi[1]
    nhat_can = tu_can[2]
    nam_sinh = gio_sinh_local.year
    nam_khoi = nam_sinh + khoi.tuoi_khoi
    buoc = 1 if khoi.thuan else -1

    dai: List[DaiVan] = []
    for k in range(1, so_van + 1):
        can = (can_thang + buoc * k) % 10
        chi = (chi_thang + buoc * k) % 12
        tuoi_bd = khoi.tuoi_khoi + 1 + (k - 1) * 10
        nam_bd = nam_khoi + (k - 1) * 10
        dai.append(DaiVan(
            so_thu_tu=k, can=can, chi=chi,
            tuoi_bat_dau=tuoi_bd, tuoi_ket_thuc=tuoi_bd + 9,
            nam_bat_dau=nam_bd, nam_ket_thuc=nam_bd + 9,
            thap_than_can=thap_than(nhat_can, can),
            thap_than_chi=thap_than(nhat_can, _can_cua_chi(chi)),
            ngu_hanh_can=STEM_ELEMENT[can], ngu_hanh_chi=BRANCH_ELEMENT[chi],
        ))

    # Tiểu vận: mốc từ trụ Giờ, nam thuận / nữ nghịch
    nam = gioi_tinh.lower() in ("nam", "male", "m", "nam giới")
    buoc_tv = 1 if nam else -1
    can_goc = (can_gio + buoc_tv) % 10
    chi_goc = (chi_gio + buoc_tv) % 12
    nam_hien = nam_hien_tai or datetime.now().year
    tieu = [
        TieuVan(nam_sinh + i, i + 1, (can_goc + buoc_tv * i) % 10, (chi_goc + buoc_tv * i) % 12)
        for i in range(0, max(0, nam_hien - nam_sinh) + 2)
    ]

    hien_tai = next((v for v in dai if v.nam_bat_dau <= nam_hien <= v.nam_ket_thuc), None)
    idx = nam_can_chi_index(nam_hien)
    c, z = can_chi_from_index(idx)

    return VanHan(khoi, dai, tieu, hien_tai, (nam_hien, c, z), nam_hien - nam_sinh + 1)


def luu_nien_trong_van(v: DaiVan) -> List[Tuple[int, int, int]]:
    return [(y, *can_chi_from_index(nam_can_chi_index(y)))
            for y in range(v.nam_bat_dau, v.nam_ket_thuc + 1)]


def tuong_tac_van(can_v: int, chi_v: int, tu_can: List[int], tu_chi: List[int]) -> List[str]:
    """Hợp/Xung/Hình/Hại giữa một vận (Đại vận hoặc Lưu niên) và nguyên cục."""
    kq: List[str] = []
    for i, c in enumerate(tu_chi):
        if LUC_HOP.get(chi_v) == c:
            kq.append(f"{BRANCHES[chi_v]} hợp {BRANCHES[c]} ({CUNG[i]})")
        if LUC_XUNG[chi_v] == c:
            kq.append(f"{BRANCHES[chi_v]} xung {BRANCHES[c]} ({CUNG[i]})")
        if TUONG_HINH.get(chi_v) == c:
            kq.append(f"{BRANCHES[chi_v]} hình {BRANCHES[c]} ({CUNG[i]})")
        if LUC_HAI.get(chi_v) == c:
            kq.append(f"{BRANCHES[chi_v]} hại {BRANCHES[c]} ({CUNG[i]})")
    for i, c in enumerate(tu_can):
        if CAN_HOP.get(can_v) == c:
            kq.append(f"{STEMS[can_v]} hợp {STEMS[c]} ({CUNG[i]})")
        if CAN_XUNG.get(can_v) == c:
            kq.append(f"{STEMS[can_v]} xung {STEMS[c]} ({CUNG[i]})")
    return kq


def danh_gia_van(v: DaiVan, hy_than: List[str], ky_than: List[str], nhat_can: int) -> str:
    """Đánh giá nhanh một Đại vận so với Hỷ/Kỵ thần của nguyên cục."""
    diem = 0
    ghi = []
    for hanh, nhan in ((v.ngu_hanh_can, f"Can {STEMS[v.can]} ({v.ngu_hanh_can})"),
                       (v.ngu_hanh_chi, f"Chi {BRANCHES[v.chi]} ({v.ngu_hanh_chi})")):
        if hanh in hy_than:
            diem += 2
            ghi.append(f"{nhan} thuộc Hỷ thần")
        elif hanh in ky_than:
            diem -= 2
            ghi.append(f"{nhan} thuộc Kỵ thần")
    tt = thap_than(nhat_can, v.can)
    if tt in ("Chính Quan", "Chính Ấn", "Chính Tài", "Thực Thần"):
        diem += 1
        ghi.append(f"Can vận là {tt} - chính khí, dễ thành việc")
    elif tt in ("Thất Sát", "Kiếp Tài", "Thương Quan"):
        diem -= 1
        ghi.append(f"Can vận là {tt} - thiên khí, nhiều biến động")
    if diem >= 3:
        ket = "Đại vận THUẬN - giai đoạn phát, nên chủ động mở rộng"
    elif diem >= 1:
        ket = "Đại vận KHÁ - có tiến triển, nên đi từng bước vững"
    elif diem <= -3:
        ket = "Đại vận NGHỊCH - cần thủ, giữ của, tránh đầu tư lớn"
    elif diem <= -1:
        ket = "Đại vận TRUNG BÌNH THIÊN HUNG - nhiều trở ngại, nên kiên nhẫn"
    else:
        ket = "Đại vận TRUNG BÌNH - ổn định, hợp tích lũy và học hỏi"
    return ket + " (" + "; ".join(ghi) + ")."
