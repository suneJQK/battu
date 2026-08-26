"""Lịch pháp: Dương lịch -> Âm lịch, Tiết khí, Can Chi tứ trụ.

Nền tảng là thư viện ``sxtwl`` (Thuỷ Hưng vạn niên lịch - tính theo thiên văn,
dải 1900-2100+). Nhưng **trụ Năm và trụ Tháng được engine tự tính theo đúng
thời khắc Tiết khí (tới phút)**, vì ``sxtwl.fromSolar()`` chỉ nhận ngày và sẽ
cho trụ tháng sai khi sinh đúng ngày Lập Xuân / Kinh Trập / Thành Minh...

Nếu thiếu ``sxtwl``, engine tự lùi về thuật toán kinh độ Mặt Trời (Meeus) để
vẫn tính được Tiết khí chính xác cỡ vài phút.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Tuple

from .constants import BRANCHES, JIEQI_NAMES, JIE_OF_MONTH, STEMS

try:
    import sxtwl  # type: ignore

    HAS_SXTWL = True
except Exception:  # pragma: no cóver
    sxtwl = None  # type: ignore
    HAS_SXTWL = False

J2000 = 2451545.0
NGAY_CUA_THANG = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]


# --------------------------------------------------------------- Julian Day
def to_jd(dt: datetime) -> float:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp() / 86400.0 + 2440587.5


def from_jd(jd: float) -> datetime:
    return datetime.fromtimestamp((jd - 2440587.5) * 86400.0, tz=timezone.utc)


# ------------------------------------------------------------------ Tiết khí
def _sxtwl_jieqi_by_year(nam: int) -> Dict[int, float]:
    return {item.jqIndex: item.jd for item in sxtwl.getJieQiByYear(nam)}


def _solar_longitude(jd: float) -> float:
    """Kinh độ Mặt Trời biểu kiến (độ) - thuật toán Meeus, sai số ~0.01 độ."""
    T = (jd - J2000) / 36525.0
    L0 = 280.46646 + 36000.76983 * T + 0.0003032 * T * T
    M = math.radians((357.52911 + 35999.05029 * T - 0.0001537 * T * T) % 360.0)
    C = (1.914602 - 0.004817 * T - 0.000014 * T * T) * math.sin(M)
    C += (0.019993 - 0.000101 * T) * math.sin(2 * M)
    C += 0.000289 * math.sin(3 * M)
    omega = math.radians(125.04 - 1934.136 * T)
    return (L0 + C - 0.00569 - 0.00478 * math.sin(omega)) % 360.0


def _fallback_jieqi_by_year(nam: int) -> Dict[int, float]:
    out: Dict[int, float] = {}
    for chi_so in range(24):
        target = (270.0 + 15.0 * chi_so) % 360.0
        jd = to_jd(datetime(nam, 1, 6, tzinfo=timezone.utc) + timedelta(days=chi_so * 15.2184))
        for _ in range(80):
            diff = (target - _solar_longitude(jd) + 180.0) % 360.0 - 180.0
            if abs(diff) < 1e-8:
                break
            jd += diff / 360.0 * 365.2422
        out[chi_so] = jd
    return out


_CACHE_JQ: Dict[int, Dict[int, float]] = {}


def jieqi_of_year(nam: int) -> Dict[int, float]:
    """{chỉ số tiết khí: Julian Day} của năm Dương lịch ``năm`` (UTC)."""
    if nam not in _CACHE_JQ:
        _CACHE_JQ[nam] = _sxtwl_jieqi_by_year(nam) if HAS_SXTWL else _fallback_jieqi_by_year(nam)
    return _CACHE_JQ[nam]


def jieqi_jd(chi_so: int, nam: int) -> float:
    """JD của tiết khí ``chi_so`` **thuộc năm Dương lịch** ``năm``.

    Tiểu Hàn/Đại Hàn/Lập Xuân (1,2,3) cơ thể bị sxtwl gán cho năm trước nên
    phải quét cả năm-1 / năm+1 rồi lọc theo năm của ngày dương lịch.
    """
    candidates = []
    for y in (nam - 1, nam, nam + 1):
        m = jieqi_of_year(y)
        if chi_so in m and from_jd(m[chi_so]).year == nam:
            candidates.append(m[chi_so])
    if candidates:
        return min(candidates)
    if chi_so in jieqi_of_year(nam):
        return jieqi_of_year(nam)[chi_so]
    raise ValueError(f"Không tìm thấy tiết khí {JIEQI_NAMES[chi_so]} năm {nam}")


def jieqi_datetime(chi_so: int, nam: int) -> datetime:
    return from_jd(jieqi_jd(chi_so, nam))


# ------------------------------------------ Chân Thái Dương thời (真太阳时)
def phuong_trinh_thoi_gian(ngay: int, thang: int, nam: int = 2000) -> float:
    """Equation of Time (phút) - công thức NOAA Solar Calculator.

    Sai số trong khoảng 1900-2100 dưới ~3 giây, tốt hơn nhiều so với xấp xỉ
    ``9.87 sin2B - 7.53 cosB - 1.5 sinB`` (vốn lệch tới ~3 phút quanh tháng 5).
    """
    n = NGAY_CUA_THANG[thang - 1] + ngay + (1 if (thang > 2 and _nam_nhuan(nam)) else 0)
    gamma = 2 * math.pi / 365.0 * (n - 1)
    eqtime = 229.18 * (
        0.000075
        + 0.001868 * math.cos(gamma)
        - 0.032077 * math.sin(gamma)
        - 0.014615 * math.cos(2 * gamma)
        - 0.040849 * math.sin(2 * gamma)
    )
    return eqtime


def _nam_nhuan(nam: int) -> bool:
    return (nam % 4 == 0 and nam % 100 != 0) or (nam % 400 == 0)


@dataclass
class HieuChinhGio:
    gio_dong_ho: datetime
    kinh_do: float
    mui_gio: float
    eot_phut: float
    lech_kinh_do_phut: float
    gio_mat_troi_that: datetime
    tong_lech_phut: float

    def mo_ta(self) -> str:
        dau = "+" if self.tong_lech_phut >= 0 else "-"
        return (
            f"Phương trình thời gian {self.eot_phút:+.1f} phút, lệch kinh độ"
            f" {self.lệch_kinh_độ_phút:+.1f} phút -> tổng hiệu chỉnh"
            f" {self.tổng_lệch_phút:+.1f} phút."
        )


def hieu_chinh_gio_mat_troi(dt_naive: datetime, kinh_do: float, mui_gio: float) -> HieuChinhGio:
    """Chân Thái Dương thời = giờ đồng hồ + 4*(kinh độ - 15*múi_giờ) + EoT."""
    eot = phuong_trinh_thoi_gian(dt_naive.day, dt_naive.month, dt_naive.year)
    lech_kd = 4.0 * (kinh_do - 15.0 * mui_gio)
    tz = timezone(timedelta(hours=mui_gio))
    utc = dt_naive.replace(tzinfo=tz)
    gio_that = utc + timedelta(minutes=eot + lech_kd)
    return HieuChinhGio(utc, kinh_do, mui_gio, eot, lech_kd, gio_that, eot + lech_kd)


# ------------------------------------------------------------ Cấu trúc dữ liệu
@dataclass
class ThoiDiemSinh:
    gio_dong_ho_utc: datetime
    gio_mat_troi_that_local: datetime
    gio_mat_troi_that_utc: datetime
    jd: float
    mui_gio: float
    kinh_do: Optional[float]
    hieu_chinh_phut: float
    dung_gio_mat_troi: bool


@dataclass
class TuTru:
    nam: Tuple[int, int]
    thang: Tuple[int, int]
    ngay: Tuple[int, int]
    gio: Tuple[int, int]
    am_lich: Tuple[int, int, int, bool]
    tiet_khi_ten: str
    tiet_khi_chi_so: int
    tiet_khi_jd: float
    tiet_khi_utc: datetime
    tiet_khi_dia_phuong: datetime
    nguyet_lenh: int
    gio_sinh_chi: int
    la_ty_muon: bool
    nhat_khong: Tuple[int, int]
    nien_khong: Tuple[int, int]
    ngay_tuan: str
    tiet_sau: Optional[Tuple[str, datetime]] = None
    ghi_chu: List[str] = field(default_factory=list)


# ------------------------------------------------------------- Can Chi nền
def nam_can_chi_index(nam_duong: int) -> int:
    """Chỉ số 0-59 của can chi năm (1984 = Giáp Tý = 0)."""
    return (nam_duong - 4) % 60


def can_chi_from_index(index: int) -> Tuple[int, int]:
    return index % 10, index % 12


def can_chi_name(index: int) -> str:
    c, z = can_chi_from_index(index)
    return f"{STEMS[c]} {BRANCHES[z]}"


def can_chi_name_pair(can: int, chi: int) -> str:
    return f"{STEMS[can]} {BRANCHES[chi]}"


def khong_vong(can: int, chi: int) -> Tuple[int, int]:
    """Không Vong của tuần Lục Giáp chứa can chi (can, chi)."""
    if (chi - can) % 2 != 0:
        raise ValueError(f"Cặp can chi không hợp lệ: {can}-{chi}")
    from .constants import TUAN_KHONG

    return TUAN_KHONG[(0, (chi - can) % 12)]


def tru_nam(jd_local: float, nam_duong_local: int) -> Tuple[Tuple[int, int], int]:
    """Trụ năm đổi tại Lập Xuân."""
    nam = nam_duong_local if jd_local >= jieqi_jd(3, nam_duong_local) else nam_duong_local - 1
    return can_chi_from_index(nam_can_chi_index(nam)), nam


def tru_thang(
    jd_local: float, nam_duong_local: int
) -> Tuple[Tuple[int, int], int, str, float, int]:
    """Trụ tháng đổi tại 12 Tiết. -> ((can,chi), nguyệt lệnh, tên tiết, jd tiết, idx tiết)."""
    moc: List[Tuple[float, int, int]] = []
    for y in (nam_duong_local - 1, nam_duong_local, nam_duong_local + 1):
        for chi, chi_so in JIE_OF_MONTH.items():
            try:
                moc.append((jieqi_jd(chi_so, y), chi_so, chi))
            except ValueError:
                continue
    moc.sort()
    chon = None
    for jd, chi_so, chi in moc:
        if jd <= jd_local:
            chon = (jd, chi_so, chi)
        else:
            break
    if chon is None:
        raise ValueError("Ngày sinh ngoài dải lịch hỗ trợ (1900-2100)")

    chi_thang = chon[2]
    can_nam, _ = tru_nam(chon[0], nam_duong_local)[0]
    can_dan = ((can_nam % 5) * 2 + 2) % 10  # Ngũ Hổ Độn
    can_thang = (can_dan + (chi_thang - 2)) % 10
    return (can_thang, chi_thang), chi_thang, JIEQI_NAMES[chon[1]], chon[0], chon[1]


def tru_ngay(ngay_local: datetime) -> Tuple[int, int]:
    if HAS_SXTWL:
        gz = sxtwl.fromSolar(ngay_local.year, ngay_local.month, ngay_local.day).getDayGZ()
        return gz.tg, gz.dz
    moc = datetime(2000, 1, 7, tzinfo=timezone.utc)  # 2000-01-07 = Giáp Tý
    ngay = datetime(ngay_local.year, ngay_local.month, ngay_local.day, tzinfo=timezone.utc)
    return can_chi_from_index((ngay - moc).days % 60)


def tru_gio(can_ngay: int, chi_gio: int) -> Tuple[int, int]:
    """Ngũ Thử Độn: can ngày + chi giờ -> can giờ."""
    return ((can_ngay % 5) * 2 + chi_gio) % 10, chi_gio


def chi_tu_gio(gio: int, phut: int = 0) -> Tuple[int, bool]:
    """(chỉ số Địa Chi của giờ, có phải vãn Tý 23:00-23:59 không)."""
    tong = gio * 60 + phut
    if tong >= 23 * 60:
        return 0, True
    return ((tong + 60) // 120) % 12, False


def am_lich(dt_utc: datetime, mui_gio: float) -> Tuple[int, int, int, bool]:
    local = dt_utc.astimezone(timezone(timedelta(hours=mui_gio)))
    if HAS_SXTWL:
        d = sxtwl.fromSolar(local.year, local.month, local.day)
        return d.getLunarYear(), d.getLunarMonth(), d.getLunarDay(), bool(d.isLunarLeap())
    goc = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)
    chu_ky = 29.530588853
    utc = local.astimezone(timezone.utc)
    k = int((utc - goc).total_seconds() / 86400.0 / chu_ky)
    thang_tong = k + 11
    nam = 1999 + (thang_tong - 1) // 12
    thang = (thang_tong - 1) % 12 + 1
    ngay = int(((utc - goc).total_seconds() / 86400.0 / chu_ky - k) * chu_ky) + 1
    return nam, thang, min(ngay, 30), False


def ten_thu(dt_utc: datetime, mui_gio: float) -> str:
    local = dt_utc.astimezone(timezone(timedelta(hours=mui_gio)))
    return ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"][
        local.weekday()
    ]


def tuoi_ta(nam_sinh: int, nam_hien_tai: Optional[int] = None) -> int:
    return (nam_hien_tai or datetime.now().year) - nam_sinh + 1


# --------------------------------------------------------------- Hàm chính
def lap_tu_tru(
    gio_dong_ho_naive: datetime,
    kinh_do: Optional[float] = 105.85,
    mui_gio: float = 7.0,
    dung_gio_mat_troi: bool = True,
    ty_som_doi_ngay: bool = False,
) -> Tuple[TuTru, ThoiDiemSinh]:
    """Dựng Tứ Trụ từ giờ khai sinh.

    ``tý_sớm_đổi_ngày`` = True  -> 23:00-23:59 chuyển trụ Ngày sang hôm sau
                                   (quy ước "vãn Tý đổi nhật" của nhiều phái).
    ``tý_sớm_đổi_ngày`` = False -> giữ trụ Ngày, chỉ đổi can giờ (tảo/vãn Tý).
    """
    tz = timezone(timedelta(hours=mui_gio))
    gio_utc = gio_dong_ho_naive.replace(tzinfo=tz).astimezone(timezone.utc)

    if dung_gio_mat_troi and kinh_do is not None:
        hc = hieu_chinh_gio_mat_troi(gio_dong_ho_naive, kinh_do, mui_gio)
        gio_that_utc = hc.gio_mat_troi_that.astimezone(timezone.utc)
        hieu_chinh_phut = hc.tong_lech_phut
    else:
        gio_that_utc = gio_utc
        hieu_chinh_phut = 0.0

    gio_local = gio_that_utc.astimezone(tz)
    jd_local = to_jd(gio_local)
    chi_gio, van_ty = chi_tu_gio(gio_local.hour, gio_local.minute)

    ghi_chu: List[str] = []
    ngay_tinh = gio_local
    if van_ty and ty_som_doi_ngay:
        ngay_tinh = gio_local + timedelta(days=1)
        ghi_chu.append(
            "Sinh giờ Tý muộn (23:00-23:59), đang áp dụng quy ước 'vãn Tý đổi nhật':"
            " trụ Ngày đã chuyển sang ngày kế tiếp."
        )
    elif van_ty:
        ghi_chu.append(
            "Sinh giờ Tý muộn (23:00-23:59): trụ Ngày giữ nguyên ngày hiện tại"
            " (quy ước tảo Tý/vãn Tý), can giờ vẫn tính theo chi Tý."
        )

    can_ngay, chi_ngay = tru_ngay(ngay_tinh.replace(hour=12, minute=0))
    can_gio, chi_gio_ = tru_gio(can_ngay, chi_gio)
    (can_thang, chi_thang), nguyet_lenh, ten_tiet, jd_tiet, idx_tiet = tru_thang(
        jd_local, gio_local.year
    )
    (can_nam, chi_nam), _ = tru_nam(jd_local, gio_local.year)

    tiet_sau = None
    try:
        idx_sau = (idx_tiet + 1) % 24
        nam_sau = gio_local.year if idx_tiet < 23 else gio_local.year + 1
        tiet_sau = (JIEQI_NAMES[idx_sau], from_jd(jieqi_jd(idx_sau, nam_sau)).astimezone(tz))
    except ValueError:
        pass

    tu = TuTru(
        nam=(can_nam, chi_nam),
        thang=(can_thang, chi_thang),
        ngay=(can_ngay, chi_ngay),
        gio=(can_gio, chi_gio_),
        am_lich=am_lich(gio_utc, mui_gio),
        tiet_khi_ten=ten_tiet,
        tiet_khi_chi_so=idx_tiet,
        tiet_khi_jd=jd_tiet,
        tiet_khi_utc=from_jd(jd_tiet),
        tiet_khi_dia_phuong=from_jd(jd_tiet).astimezone(tz),
        nguyet_lenh=nguyet_lenh,
        gio_sinh_chi=chi_gio,
        la_ty_muon=van_ty,
        nhat_khong=khong_vong(can_ngay, chi_ngay),
        nien_khong=khong_vong(can_nam, chi_nam),
        ngay_tuan=ten_thu(gio_utc, mui_gio),
        tiet_sau=tiet_sau,
        ghi_chu=ghi_chu,
    )
    thoi_diem = ThoiDiemSinh(
        gio_dong_ho_utc=gio_utc,
        gio_mat_troi_that_local=gio_local,
        gio_mat_troi_that_utc=gio_that_utc,
        jd=jd_local,
        mui_gio=mui_gio,
        kinh_do=kinh_do,
        hieu_chinh_phut=hieu_chinh_phut,
        dung_gio_mat_troi=dung_gio_mat_troi,
    )
    return tu, thoi_diem
