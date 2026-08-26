"""Lá Số (chart) - gom toàn bộ kết quả tính toán của một lá Bát Tự."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from .calendar import ThoiDiemSinh, TuTru, lap_tu_tru
from .constants import (
    BRANCHES,
    BRANCH_ELEMENT,
    BRANCH_HAN,
    BRANCH_POLARITY,
    CUNG_VI_TEN,
    HIDDEN_ROLE,
    HIDDEN_STEMS,
    HIDDEN_WEIGHTS,
    NAP_AM,
    NAP_AM_NGHIA,
    STEM_ELEMENT,
    STEM_HAN,
    STEMS,
    STEM_POLARITY,
)
from .luck import VanHan, lap_van_han
from .pattern import CachCuc, xac_dinh_cach_cuc
from .relations import TuongQuan, phan_tich_tuong_quan
from .shensha import ThanSat, tra_than_sat
from .strength import (
    DiemNguHanh,
    HyDung,
    VuongSuy,
    cham_vuong_suy,
    chon_hy_dung,
    dem_ngu_hanh,
    vi_tri_truong_sinh,
)
from .ten_god import thap_than

CUNG = ["năm", "tháng", "ngày", "giờ"]


def can_chi_index(can: int, chi: int) -> int:
    """Chỉ số 0-59 của cặp can chi (giải hệ đồng dư)."""
    for i in range(60):
        if i % 10 == can and i % 12 == chi:
            return i
    raise ValueError(f"Cặp can chi không hợp lệ: {can}-{chi}")


def nap_am_cua(can: int, chi: int) -> str:
    return NAP_AM[can_chi_index(can, chi) // 2]


def y_nghia_nap_am(can: int, chi: int) -> str:
    return NAP_AM_NGHIA.get(nap_am_cua(can, chi), "")


@dataclass
class TangCan:
    can: int
    vai_tro: str
    thap_than: str
    trong_so: float

    @property
    def ten(self) -> str:
        return STEMS[self.can]


@dataclass
class Tru:
    cung: str
    can: int
    chi: int
    thap_than_can: str
    thap_than_chi: str
    tang_can: List[TangCan]
    thap_nhi_truong_sinh: str
    tu_toa_truong_sinh: str
    nap_am: str
    khong_vong: bool
    ngu_hanh_can: str
    ngu_hanh_chi: str
    am_duong_can: str
    am_duong_chi: str
    than_sat: List[str] = field(default_factory=list)

    @property
    def ten(self) -> str:
        return f"{STEMS[self.can]} {BRANCHES[self.chi]}"

    @property
    def han(self) -> str:
        return f"{STEM_HAN[self.can]}{BRANCH_HAN[self.chi]}"

    @property
    def y_nghia(self) -> str:
        return CUNG_VI_TEN[self.cung]


@dataclass
class CungPhu:
    ten: str
    can: int
    chi: int
    nap_am: str
    y_nghia: str

    @property
    def ten_can_chi(self) -> str:
        return f"{STEMS[self.can]} {BRANCHES[self.chi]}"


@dataclass
class LaSo:
    tu_tru: TuTru
    thoi_diem: ThoiDiemSinh
    gioi_tinh: str
    cac_tru: List[Tru]
    thai_nguyen: CungPhu
    menh_cung: CungPhu
    than_cung: CungPhu
    thai_tuc: CungPhu
    nhat_khong: Tuple[int, int]
    nien_khong: Tuple[int, int]
    diem_hanh: DiemNguHanh
    vuong_suy: VuongSuy
    hy_dung: HyDung
    cach_cuc: CachCuc
    than_sat: List[ThanSat]
    tuong_quan: List[TuongQuan]
    van_han: VanHan
    ten: str = ""
    ghi_chu: List[str] = field(default_factory=list)

    # ---------- tiện ích ----------
    @property
    def nhat_chu(self) -> int:
        return self.tu_tru.ngay[0]

    @property
    def tu_can(self) -> List[int]:
        t = self.tu_tru
        return [t.nam[0], t.thang[0], t.ngay[0], t.gio[0]]

    @property
    def tu_chi(self) -> List[int]:
        t = self.tu_tru
        return [t.nam[1], t.thang[1], t.ngay[1], t.gio[1]]

    @property
    def bat_tu(self) -> str:
        return " ".join(t.ten for t in self.cac_tru)

    @property
    def bat_tu_han(self) -> str:
        return " ".join(t.han for t in self.cac_tru)

    @property
    def nap_am_menh(self) -> str:
        return self.cac_tru[0].nap_am

    @property
    def y_nghia_menh(self) -> str:
        return y_nghia_nap_am(self.tu_tru.nam[0], self.tu_tru.nam[1])

    def tru_theo_cung(self, cung: str) -> Tru:
        return self.cac_tru[CUNG.index(cung)]


def _cung_phu(ten: str, can: int, chi: int, y_nghia: str) -> CungPhu:
    return CungPhu(ten, can, chi, nap_am_cua(can, chi), y_nghia)


def tinh_thai_nguyen(can_thang: int, chi_thang: int) -> Tuple[int, int]:
    """Thai Nguyên: can tháng +1, chi tháng +3."""
    return (can_thang + 1) % 10, (chi_thang + 3) % 12


def tinh_thai_tuc(can_ngay: int, chi_ngay: int) -> Tuple[int, int]:
    """Thai Tức: can hợp Nhật can (can +5), chi hợp Nhật chi (Lục hợp: chi +1)."""
    return (can_ngay + 5) % 10, (chi_ngay + 1) % 12


def _cung_tu_chi(can_nam: int, chi: int) -> Tuple[int, int]:
    """Ghép can cho một cung theo phép Ngũ Hổ Độn (年上起月) từ can năm."""
    # Giáp/Kỷ -> Bính Dần, Ất/Canh -> Mậu Dần, Bính/Tân -> Canh Dần,
    # Đinh/Nhâm -> Nhâm Dần, Mậu/Quý -> Giáp Dần.
    can_dan = ((can_nam % 5) * 2 + 2) % 10
    return (can_dan + chi - 2) % 10, chi


def _so_he_dan(chi: int) -> int:
    """Số cung hệ Dần=1, Mão=2, ..., Tý=11, Sửu=12.

    DÙNG CHUNG CHO CẢ THÁNG VÀ GIỜ. Đây chính là điểm các nguồn hay viết sai:
    nhiều trang ghi "tháng đếm Dần=1" nhưng lại minh hoạ giờ bằng Tý=1.
    Đã đối chiếu battu.kabala.vn (Giáp Thìn/Đinh Mão/Bính Tý/Mậu Tý -> Bính Dần)
    và 6 ví dụ trong sách thì hệ Dần=1 cho cả hai mới khớp.
    """
    return ((chi - 2) % 12) + 1


def tinh_menh_cung(can_nam: int, chi_thang: int, chi_gio: int) -> Tuple[int, int]:
    """Mệnh Cung (命宫).

    Công thức: X = số_tháng + số_giờ (cả hai hệ Dần=1);
        X < 14 -> N = 14 - X ; X >= 14 -> N = 26 - X      [N là số cung hệ Dần=1]
    Can của cung ghép theo phép Ngũ Hổ Độn từ can năm.

    ĐÃ XÁC MINH bằng nguồn độc lập:
      ★ battu.kabala.vn 2024-03-13 00:00 -> Giáp Thìn/Đinh Mão/Bính Tý/Mậu Tý,
        trang báo Mệnh Cung **Bính Dần**; Mão 2 + Tý 11 = 13 -> 14-13 = 1 = Dần,
        Giáp năm -> Dần tháng can Bính -> Bính Dần. Khớp.
      辛亥 丁酉 丙午 癸巳 -> Mão | 乙丑年 戌月 申时 -> Hợi | 甲子年 壬申月 乙亥时 -> Tuất
      正月 子时 -> Mão | 五月 子时 -> Hợi | 辛亥年 亥月 未时 -> Hợi
    """
    X = _so_he_dan(chi_thang) + _so_he_dan(chi_gio)
    N = 14 - X if X < 14 else 26 - X
    return _cung_tu_chi(can_nam, (N + 1) % 12)


def tinh_than_cung(can_nam: int, chi_thang: int, chi_gio: int) -> Tuple[int, int]:
    """Thân Cung (身宫): X = số_tháng + số_giờ (hệ Dần=1); X > 12 thì trừ 12.

    Cùng họ công thức với Mệnh Cung nhưng đi thuận ("子起正月顺行, 生时逆行至酉"),
    nên cộng thay vì lấy 14/26 trừ đi.

    LƯU Ý: phần này CHƯA có nguồn độc lập xác nhận trực tiếp (battu.kabala.vn
    không công bố Thân Cung), chỉ suy ra từ cùng bộ口诀 với Mệnh Cung.
    """
    X = _so_he_dan(chi_thang) + _so_he_dan(chi_gio)
    N = X - 12 if X > 12 else X
    return _cung_tu_chi(can_nam, (N + 1) % 12)


def lap_la_so(
    nam: int,
    thang: int,
    ngay: int,
    gio: int,
    phut: int = 0,
    gioi_tinh: str = "nam",
    kinh_do: Optional[float] = 105.85,
    mui_gio: float = 7.0,
    ten: str = "",
    dung_gio_mat_troi: bool = True,
    ty_som_doi_ngay: bool = False,
    nam_tham_chieu: Optional[int] = None,
) -> LaSo:
    """Hàm vào chính: dựng toàn bộ lá số từ thông tin khai sinh."""
    gio_sinh = datetime(nam, thang, ngay, gio, phut)
    tu, thoi_diem = lap_tu_tru(
        gio_sinh,
        kinh_do=kinh_do,
        mui_gio=mui_gio,
        dung_gio_mat_troi=dung_gio_mat_troi,
        ty_som_doi_ngay=ty_som_doi_ngay,
    )

    nhat_can = tu.ngay[0]
    tu_can = [tu.nam[0], tu.thang[0], nhat_can, tu.gio[0]]
    tu_chi = [tu.nam[1], tu.thang[1], tu.ngay[1], tu.gio[1]]

    # Thần sát -> gắn vào từng trụ
    ss = tra_than_sat(tu_can, tu_chi, tu.nhat_khong)
    ss_theo_cung: Dict[str, List[str]] = {c: [] for c in CUNG}
    for s in ss:
        for v in s.vi_tri:
            if v in ss_theo_cung:
                ss_theo_cung[v].append(s.ten)

    cac_tru: List[Tru] = []
    for i, cung in enumerate(CUNG):
        can, chi = tu_can[i], tu_chi[i]
        hidden = HIDDEN_STEMS[chi]
        trong = HIDDEN_WEIGHTS[len(hidden)]
        tang = [
            TangCan(c, HIDDEN_ROLE[j], thap_than(nhat_can, c), trong[j])
            for j, c in enumerate(hidden)
        ]
        cac_tru.append(Tru(
            cung=cung, can=can, chi=chi,
            thap_than_can="Nhật Chủ" if i == 2 else thap_than(nhat_can, can),
            thap_than_chi=thap_than(nhat_can, hidden[0]),
            tang_can=tang,
            thap_nhi_truong_sinh=vi_tri_truong_sinh(nhat_can, chi),
            tu_toa_truong_sinh=vi_tri_truong_sinh(can, chi),
            nap_am=nap_am_cua(can, chi),
            khong_vong=(i != 2 and chi in tu.nhat_khong),
            ngu_hanh_can=STEM_ELEMENT[can],
            ngu_hanh_chi=BRANCH_ELEMENT[chi],
            am_duong_can=STEM_POLARITY[can],
            am_duong_chi=BRANCH_POLARITY[chi],
            than_sat=ss_theo_cung[cung],
        ))

    diem_hanh = dem_ngu_hanh(tu_can, tu_chi)
    vuong_suy = cham_vuong_suy(tu_can, tu_chi)
    hy_dung = chon_hy_dung(nhat_can, vuong_suy, diem_hanh)
    cach_cuc = xac_dinh_cach_cuc(tu_can, tu_chi, vuong_suy, diem_hanh)
    tuong_quan = phan_tich_tuong_quan(tu_can, tu_chi, tu.nhat_khong)
    van_han = lap_van_han(
        tu_can, tu_chi, tu.gio[0], tu.gio[1], tu.nam[0], gioi_tinh,
        thoi_diem.jd, thoi_diem.gio_mat_troi_that_local, nam_tham_chieu,
    )

    tn = tinh_thai_nguyen(tu.thang[0], tu.thang[1])
    mc = tinh_menh_cung(tu.nam[0], tu.thang[1], tu.gio[1])
    tc = tinh_than_cung(tu.nam[0], tu.thang[1], tu.gio[1])
    tt = tinh_thai_tuc(nhat_can, tu.ngay[1])

    ghi_chu = list(tu.ghi_chu)
    if not dung_gio_mat_troi:
        ghi_chu.append("Đang dùng giờ đồng hồ, chưa hiệu chỉnh chân Thái Dương thời.")

    return LaSo(
        tu_tru=tu,
        thoi_diem=thoi_diem,
        gioi_tinh=gioi_tinh,
        cac_tru=cac_tru,
        thai_nguyen=_cung_phu("Thai Nguyên", tn[0], tn[1],
                               "Tháng thụ thai - xem căn khí bẩm sinh, sức khỏe và phúc ấm từ gốc."),
        menh_cung=_cung_phu("Mệnh Cung", mc[0], mc[1],
                            "Cung an mệnh - bổ sung cho bản mệnh, xem tính cách nền."),
        than_cung=_cung_phu("Thân Cung", tc[0], tc[1],
                            "Cung Thân - chủ về hành vi và hướng đi thực tế sau 30 tuổi."),
        thai_tuc=_cung_phu("Thai Tức", tt[0], tt[1],
                            "Chi hợp Nhật chi, can hợp Nhật can - xem sự gắn kết vợ chồng."),
        nhat_khong=tu.nhat_khong,
        nien_khong=tu.nien_khong,
        diem_hanh=diem_hanh,
        vuong_suy=vuong_suy,
        hy_dung=hy_dung,
        cach_cuc=cach_cuc,
        than_sat=ss,
        tuong_quan=tuong_quan,
        van_han=van_han,
        ten=ten,
        ghi_chu=ghi_chu,
    )
