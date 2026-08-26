"""Kiểm tra lịch pháp: Tiết khí, Tứ trụ, chân Thái Dương thời, Không Vong."""

from datetime import datetime, timedelta, timezone

import pytest

from battu.calendar import (
    chi_tu_gio,
    hieu_chinh_gio_mat_troi,
    jieqi_datetime,
    khong_vong,
    lap_tu_tru,
    nam_can_chi_index,
    phuong_trinh_thoi_gian,
    tru_gio,
    tru_ngay,
)


# ------------------------------------------------------------------ Tiết khí
@pytest.mark.parametrize("chi_so,nam,mong_muon", [
    (3, 2024, datetime(2024, 2, 4, 16, 26, 53, tzinfo=timezone.utc)),    # Lập Xuân
    (5, 2024, datetime(2024, 3, 5, 10, 22, 31, tzinfo=timezone.utc)),    # Kinh Trập
    (9, 2024, datetime(2024, 5, 5, 8, 9, 51, tzinfo=timezone.utc)),     # Lập Hạ (16:09:51 giờ VN)
    (0, 2024, datetime(2024, 12, 21, 17, 20, 19, tzinfo=timezone.utc)),  # Đông Chí
    (3, 2026, datetime(2026, 2, 4, 4, 2, tzinfo=timezone.utc)),          # Lập Xuân 2026
])
def test_thoi_khac_tiet_khi(chi_so, nam, mong_muon):
    """Thời khắc Tiết khí phải khớp với lịch vạn niên công bố (dung sai 5 phút)."""
    thực_tế = jieqi_datetime(chi_so, nam)
    assert abs((thực_tế - mong_muon).total_seconds()) < 300, (chi_so, nam, thực_tế, mong_muon)


def test_24_tiet_khi_cung_mot_nam_theo_dung_thu_tu():
    jds = [jieqi_datetime(i, 2025) for i in range(24)]
    # Đông Chí (0) rơi vào cuối năm dương lịch nên nằm sau Tiểu Hàn (1) của cùng năm
    assert jds[1] < jds[2] < jds[3] < jds[23]


# --------------------------------------------------------------- Trụ Năm/Tháng
def test_tru_nam_doi_tai_lap_xuan():
    """2024-02-04 16:27 UTC là Lập Xuân: trước đó vẫn là Quý Mão, sau đó là Giáp Thìn."""
    truoc, _ = lap_tu_tru(datetime(2024, 2, 4, 23, 0), kinh_do=None, mui_gio=7.0,
                          dung_gio_mat_troi=False)
    sau, _ = lap_tu_tru(datetime(2024, 2, 5, 1, 0), kinh_do=None, mui_gio=7.0,
                        dung_gio_mat_troi=False)
    # 23:00 ngày 04/02 giờ VN = 16:00 UTC -> trước Lập Xuân 16:26 UTC
    assert truoc.nam == (9, 3), truoc.nam     # Quý Mão
    assert sau.nam == (0, 4), sau.nam         # Giáp Thìn
    assert truoc.thang[1] == 1 and sau.thang[1] == 2   # Sửu -> Dần


def test_nam_can_chi_index():
    assert nam_can_chi_index(1984) == 0    # Giáp Tý
    assert nam_can_chi_index(2024) == 40   # Giáp Thìn
    assert nam_can_chi_index(1990) == 6    # Canh Ngọ


# ------------------------------------------------------------------- Trụ Ngày
@pytest.mark.parametrize("ngay,mong_muon", [
    (datetime(2000, 1, 1), (4, 6)),    # Mậu Ngọ
    (datetime(2000, 1, 2), (5, 7)),    # Kỷ Mùi
    (datetime(1990, 5, 15), (6, 4)),   # Canh Thìn
    (datetime(1984, 2, 2), (2, 2)),    # Bính Dần
])
def test_tru_ngay(ngay, mong_muon):
    assert tru_ngay(ngay) == mong_muon


# ------------------------------------------------------------------ Trụ Giờ
def test_tru_gio_ngu_thu_don():
    # Ngày Mậu (4): giờ Tý = Nhâm Tý; giờ Ngọ = Mậu Ngọ
    assert tru_gio(4, 0) == (8, 0)
    assert tru_gio(4, 6) == (4, 6)
    # Ngày Giáp (0): giờ Tý = Giáp Tý
    assert tru_gio(0, 0) == (0, 0)


@pytest.mark.parametrize("gio,phut,chi,van_ty", [
    (0, 0, 0, False), (0, 59, 0, False), (1, 0, 1, False), (2, 59, 1, False),
    (11, 30, 6, False), (12, 0, 6, False), (13, 0, 7, False), (22, 59, 11, False),
    (23, 0, 0, True), (23, 59, 0, True),
])
def test_chi_tu_gio(gio, phut, chi, van_ty):
    assert chi_tu_gio(gio, phut) == (chi, van_ty)


def test_van_ty_khong_doi_ngay_theo_mac_dinh():
    """Mặc định: sinh 23:30 vẫn giữ trụ Ngày của ngày hôm đó."""
    a, _ = lap_tu_tru(datetime(1990, 5, 15, 23, 30), mui_gio=7.0, dung_gio_mat_troi=False)
    b, _ = lap_tu_tru(datetime(1990, 5, 15, 22, 30), mui_gio=7.0, dung_gio_mat_troi=False)
    c, _ = lap_tu_tru(datetime(1990, 5, 15, 23, 30), mui_gio=7.0, dung_gio_mat_troi=False,
                      ty_som_doi_ngay=True)
    assert a.ngay == b.ngay            # giữ ngày
    assert a.gio[1] == 0 and b.gio[1] == 11   # Tý vs Hợi
    assert c.ngay != a.ngay            # đổi ngày
    assert a.ghi_chu and "Tý muộn" in a.ghi_chu[0]


# --------------------------------------------------- Chân Thái Dương thời
def test_hieu_chinh_gio_mat_troi_ha_noi():
    """Hà Nội 15/05/1990 10:30 (UTC+7, 105.85°E) -> chân Thái Dương thời 10:37.

    Hà Nội nằm PHÍA ĐÔNG kinh tuyến chuẩn 105°E của múi UTC+7 nên hiệu chỉnh
    kinh độ là +3.4 phút (Mặt Trời qua thiên đỉnh sớm hơn); EoT giữa tháng 5 ~ +3.9'.
    """
    hc = hieu_chinh_gio_mat_troi(datetime(1990, 5, 15, 10, 30), 105.85, 7.0)
    assert abs(hc.lech_kinh_do_phut - 3.4) < 0.05
    assert 3.5 < hc.eot_phut < 4.3
    assert abs(hc.tong_lech_phut - 7.33) < 0.1
    assert hc.gio_mat_troi_that.strftime("%H:%M") == "10:37"


def test_hieu_chinh_dau_kinh_tuyen_chi_con_eot():
    """Tại đúng kinh tuyến 105°E, UTC+7: chỉ còn Equation of Time."""
    hc = hieu_chinh_gio_mat_troi(datetime(2000, 3, 20, 12, 0), 105.0, 7.0)
    assert abs(hc.lech_kinh_do_phut) < 1e-9
    assert abs(hc.tong_lech_phut - hc.eot_phut) < 1e-9


def test_hieu_chinh_tay_kinh_tuyen_cho_gia_tri_am():
    """TP.HCM 106.66°E vẫn dương; một điểm 97°E phải âm rõ rệt."""
    hcm = hieu_chinh_gio_mat_troi(datetime(2000, 3, 20, 12, 0), 106.66, 7.0)
    tay = hieu_chinh_gio_mat_troi(datetime(2000, 3, 20, 12, 0), 97.0, 7.0)
    assert hcm.lech_kinh_do_phut > 6.0
    assert tay.lech_kinh_do_phut < -31.0


def test_hieu_chinh_bang_0_tai_kinh_tuyen_chuan():
    hc = hieu_chinh_gio_mat_troi(datetime(2000, 3, 20, 12, 0), 105.0, 7.0)
    assert abs(hc.lech_kinh_do_phut) < 1e-9


@pytest.mark.parametrize("ngay,thang,gia_tri", [
    (11, 2, -14.2),    # cực tiểu năm: -14'15"
    (14, 5, +3.7),     # cực đại tháng 5: +3'41"
    (3, 11, +16.4),    # cực đại năm: +16'25"
    (15, 4, 0.0),      # điểm không
    (13, 6, 0.0),      # điểm không
    (25, 12, 0.0),     # điểm không
])
def test_phuong_trinh_thoi_gian_khop_bang_analemma(ngay, thang, gia_tri):
    """Đối chiếu với các mốc cực trị/điểm không công bố của analemma (dung sai 1 phút)."""
    assert abs(phuong_trinh_thoi_gian(ngay, thang) - gia_tri) < 1.0


# ------------------------------------------------------------- Không Vong
@pytest.mark.parametrize("can,chi,khong", [
    (0, 0, (10, 11)),   # Giáp Tý -> Tuất Hợi
    (6, 4, (8, 9)),     # Canh Thìn (Giáp Tuất tuần) -> Thân Dậu
    (4, 10, (4, 5)),    # Mậu Tuất (Giáp Ngọ tuần) -> Thìn Tỵ
])
def test_khong_vong(can, chi, khong):
    assert khong_vong(can, chi) == khong


def test_khong_vong_tu_choi_cap_le():
    with pytest.raises(ValueError):
        khong_vong(0, 1)
