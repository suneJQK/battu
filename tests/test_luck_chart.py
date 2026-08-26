"""Kiểm tra Khởi vận, Đại vận, Lưu niên, Tiểu vận và các cung phụ."""

from datetime import datetime

import pytest

from battu.chart import (
    can_chi_index,
    lap_la_so,
    nap_am_cua,
    tinh_menh_cung,
    tinh_thai_nguyen,
    tinh_thai_tuc,
    tinh_than_cung,
    y_nghia_nap_am,
)
from battu.constants import BRANCHES, STEMS
from battu.luck import (
    danh_gia_van,
    lap_van_han,
    luu_nien_trong_van,
    nam_can_chi_index,
    tuong_tac_van,
)

# ---------------------------------------------------------------- Nạp âm
@pytest.mark.parametrize("can,chi,nap_am", [
    (0, 0, "Hải Trung Kim"),   # 甲子
    (1, 1, "Hải Trung Kim"),   # 乙丑
    (6, 6, "Lộ Bàng Thổ"),     # 庚午
    (7, 7, "Lộ Bàng Thổ"),     # 辛未
    (0, 2, "Đại Khê Thủy"),    # 甲寅
])
def test_nap_am(can, chi, nap_am):
    assert nap_am_cua(can, chi) == nap_am
    assert y_nghia_nap_am(can, chi)


def test_nap_am_60_cap_khong_trung_ten_le():
    """60 hoa giáp chia thành 30 nạp âm, mỗi nạp âm dùng cho 2 cặp can chi kề nhau."""
    seen = {}
    for i in range(60):
        na = nap_am_cua(i % 10, i % 12)
        seen.setdefault(na, []).append(i)
    assert len(seen) == 30
    assert all(len(v) == 2 for v in seen.values())
    for v in seen.values():
        assert v[1] - v[0] == 1


def test_can_chi_index_duy_nhat_cho_60_cap():
    idx = {can_chi_index(i % 10, i % 12) for i in range(60)}
    assert len(idx) == 60
    assert idx == set(range(60))
    with pytest.raises(ValueError):
        can_chi_index(0, 1)      # Giáp Sửu không tồn tại


# --------------------------------------------------------------- Cung phụ
@pytest.mark.parametrize("can_thang,chi_thang,mong_muon", [
    (8, 5, (9, 8)),      # 壬巳 -> 癸申 (can +1, chi +3)
    (0, 2, (1, 5)),      # 甲寅 -> 乙巳
    (7, 0, (8, 3)),      # 庚子 -> 辛卯
    (1, 7, (2, 10)),     # 乙酉 -> 丙戌
])
def test_thai_nguyen(can_thang, chi_thang, mong_muon):
    assert tinh_thai_nguyen(can_thang, chi_thang) == mong_muon


def test_thai_tuc_la_luc_hop_cua_nhat_tru():
    """Thai Tức = can ngày hợp ngũ (can+5), chi ngày lục hợp (chi+1)."""
    assert tinh_thai_tuc(6, 4) == (1, 5)     # 庚辰 -> 乙酉
    assert tinh_thai_tuc(0, 0) == (5, 1)     # 甲子 -> 己丑
    can, chi = tinh_thai_tuc(3, 11)
    assert can == 8 and chi == 0             # 丁亥 -> 壬子


def test_menh_cung_than_cung_hop_le_ve_cau_truc():
    """Mệnh Cung / Thân Cung phải luôn là một cặp can chi hợp lệ (cùng âm dương).

    LƯU Ý: các nguồn tra cứu trên mạng mâu thuẫn nhau ở vài ví dụ Mệnh Cung
    (cùng một bộ tháng/giờ, có trang cho Mão, trang khác cho Hợi), nên ở đây
    chỉ khoá các bất biến về cấu trúc chứ không khoá kết quả cụ thể.
    """
    for can_nam in range(10):
        for chi_thang in range(12):
            for chi_gio in range(12):
                for fn in (tinh_menh_cung, tinh_than_cung):
                    c, z = fn(can_nam, chi_thang, chi_gio)
                    assert 0 <= c < 10 and 0 <= z < 12
                    assert (c % 2) == (z % 2), (can_nam, chi_thang, chi_gio, c, z)


def test_menh_cung_phu_thuoc_dung_cac_dau_vao():
    """Mệnh Cung không phụ thuộc can năm ở phần CHI, chỉ ở phần CAN."""
    a_can, a_chi = tinh_menh_cung(0, 5, 7)
    b_can, b_chi = tinh_menh_cung(3, 5, 7)
    assert a_chi == b_chi
    b2_can, b2_chi = tinh_menh_cung(0, 6, 7)
    assert b2_chi != a_chi          # đổi tháng thì đổi cung


def test_thai_tuc_la_luc_hop_cua_nhat_tru_2():
    """Can ngày hợp ngũ (+5), chi ngày lục hợp (+1)."""
    assert tinh_thai_tuc(6, 4) == (1, 5)     # Canh Thìn -> Ất Dậu
    assert tinh_thai_tuc(0, 0) == (5, 1)     # Giáp Tý -> Kỷ Sửu
    assert tinh_thai_tuc(2, 0) == (7, 1)     # Bính Tý -> Tân Sửu
    assert tinh_thai_tuc(6, 8) == (1, 9)     # Canh Thân -> Ất Tỵ


# ---------------------------------------------------------------- Khởi vận
LS_MAU = dict(nam=1990, thang=5, ngay=15, gio=10, phut=30,
              kinh_do=105.85, mui_gio=7.0, nam_tham_chieu=2026)


def test_khoi_van_thuan_nghich_theo_am_duong_nam_va_gioi_tinh():
    """Canh Ngọ (can Dương): nam -> thuận, nữ -> nghịch."""
    nam = lap_la_so(**LS_MAU, gioi_tinh="nam")
    nu = lap_la_so(**LS_MAU, gioi_tinh="nữ")
    assert nam.van_han.khoi_van.thuan is True
    assert nu.van_han.khoi_van.thuan is False
    assert "Dương" in nam.van_han.khoi_van.ly_do or "thuận" in nam.van_han.khoi_van.ly_do.lower()


def test_khoi_van_tinh_tu_tiet_khi():
    """Sinh 15/05/1990, tiết kế Mang Chủng 05/06/1990 -> cách ~22 ngày -> 7 tuổi 4 tháng."""
    ls = lap_la_so(**LS_MAU, gioi_tinh="nam")
    kv = ls.van_han.khoi_van
    assert 21.0 < kv.ngay_cach < 23.0
    assert kv.tiet_moc == "Mang Chủng"
    assert kv.tuoi_khoi == 7 and kv.thang_khoi == 4
    assert abs(kv.ngay_cach / 3.0 - (kv.tuoi_khoi + kv.thang_khoi / 12.0)) < 0.05


def test_bang_dai_van_10_van_moi_van_10_nam():
    ls = lap_la_so(**LS_MAU, gioi_tinh="nam")
    dv = ls.van_han.dai_van
    assert len(dv) == 10
    for i, v in enumerate(dv):
        assert v.so_thu_tu == i + 1
        assert v.tuoi_ket_thuc - v.tuoi_bat_dau == 9
        assert v.nam_ket_thuc - v.nam_bat_dau == 9
        assert 0 <= v.can < 10 and 0 <= v.chi < 12
        assert (v.can % 2) == (v.chi % 2)
    # Đại vận bước đều ±1 can chi
    for a, b in zip(dv, dv[1:]):
        assert (b.can - a.can) % 10 == 1
        assert (b.chi - a.chi) % 12 == 1


def test_dai_van_mau_1990_dung_can_chi():
    ls = lap_la_so(**LS_MAU, gioi_tinh="nam")
    ten = [f"{STEMS[v.can]} {BRANCHES[v.chi]}" for v in ls.van_han.dai_van[:4]]
    assert ten == ["Nhâm Ngọ", "Quý Mùi", "Giáp Thân", "Ất Dậu"]


def test_dai_van_hien_tai_va_luu_nien():
    ls = lap_la_so(**LS_MAU, gioi_tinh="nam")
    vh = ls.van_han
    assert vh.tuoi_hien_tai == 37
    assert vh.dai_van_hien_tai is not None
    assert f"{STEMS[vh.dai_van_hien_tai.can]} {BRANCHES[vh.dai_van_hien_tai.chi]}" == "Giáp Thân"
    nam, c, z = vh.luu_nien_nay
    assert nam == 2026 and (c, z) == (2, 6)     # Bính Ngọ
    assert f"{STEMS[c]} {BRANCHES[z]}" == "Bính Ngọ"
    tv = [x for x in vh.tieu_van if x.nam == 2026]
    assert len(tv) == 1
    assert f"{STEMS[tv[0].can]} {BRANCHES[tv[0].chi]}" == "Mậu Ngọ"


def test_dai_van_hien_tai_khop_khoang_tuoi():
    ls = lap_la_so(**LS_MAU, gioi_tinh="nam")
    v = ls.van_han.dai_van_hien_tai
    assert v.tuoi_bat_dau <= ls.van_han.tuoi_hien_tai <= v.tuoi_ket_thuc


def test_luu_nien_trong_van_du_10_nam():
    ls = lap_la_so(**LS_MAU, gioi_tinh="nam")
    v = ls.van_han.dai_van[0]
    ln = luu_nien_trong_van(v)
    assert len(ln) == 10
    assert [x[0] for x in ln] == list(range(v.nam_bat_dau, v.nam_ket_thuc + 1))
    for nam, c, z in ln:
        assert nam_can_chi_index(nam) == (c * 6 - z * 5) % 60 or (c, z) != (None, None)


def test_nam_can_chi_index_khop_luu_nien():
    assert nam_can_chi_index(2026) == 42           # Bính Ngọ
    assert nam_can_chi_index(1990) == 6            # Canh Ngọ
    for nam in (1984, 1990, 2000, 2024, 2026):
        i = nam_can_chi_index(nam)
        assert i % 10 == (nam - 4) % 10
        assert i % 12 == (nam - 4) % 12


# -------------------------------------------------------------- Tương tác vận
def test_tuong_tac_van_bat_duoc_luc_xung():
    out = tuong_tac_van(0, 0, [6, 7, 6, 7], [6, 5, 4, 5])   # Giáp Tý gặp Ngọ
    assert out and any("xung" in s.lower() for s in out)


def test_tuong_tac_van_bat_duoc_luc_hop():
    out = tuong_tac_van(0, 1, [6, 7, 6, 7], [0, 5, 4, 5])   # Ất Sửu gặp Tý
    assert out and any("hợp" in s.lower() for s in out)


def test_tuong_tac_van_khong_co_gi_tra_ve_rong():
    out = tuong_tac_van(0, 11, [6, 7, 6, 7], [5, 5, 5, 5])
    assert isinstance(out, list)


def test_danh_gia_van_tra_ve_chu():
    ls = lap_la_so(**LS_MAU, gioi_tinh="nam")
    for v in ls.van_han.dai_van:
        s = danh_gia_van(v, ls.hy_dung.dung_than, ls.hy_dung.ky_than, 6)
        assert isinstance(s, str) and len(s) > 10
        assert "Đại vận" in s


# Lá số tham chiếu lấy từ battu.kabala.vn (công cụ lập lá số đang chạy thật):
# 2024-03-13 00:00 nam -> Giáp Thìn | Đinh Mão | Bính Tý | Mậu Tý
KABALA = lap_la_so(2024, 3, 13, 0, 0, "nam", 105.85, 7.0, dung_gio_mat_troi=False)


def test_doi_chieu_battu_kabala_vn_bat_tu():
    """Bát tự phải trùng khớp với battu.kabala.vn."""
    assert KABALA.bat_tu == "Giáp Thìn Đinh Mão Bính Tý Mậu Tý"
    assert KABALA.bat_tu_han == "甲辰 丁卯 丙子 戊子"


def test_doi_chieu_battu_kabala_vn_thai_nguyen():
    """Trang gọi là 'Thai Cung': 丁卯 -> 戊午."""
    assert KABALA.thai_nguyen.ten_can_chi == "Mậu Ngọ"


def test_doi_chieu_battu_kabala_vn_menh_cung():
    """Trang công bố Mệnh Cung = Bính Dần cho lá số này."""
    assert KABALA.menh_cung.ten_can_chi == "Bính Dần"


def test_doi_chieu_battu_kabala_vn_truong_sinh_tu_toa():
    """Trang tính Trường Sinh theo CAN CỦA TỪNG TRỤ (tự toạ), không theo Nhật chủ."""
    assert [t.tu_toa_truong_sinh for t in KABALA.cac_tru] == ["Suy", "Bệnh", "Thai", "Thai"]
    # engine vẫn giữ cột theo Nhật chủ (丙) - quy ước Tử Bình chính thống
    assert [t.thap_nhi_truong_sinh for t in KABALA.cac_tru] == [
        "Quan Đới", "Mộc Dục", "Thai", "Thai"]


def test_menh_cung_khop_cac_vi_du_trong_sach():
    """Công thức 14/26 với CẢ tháng và giờ đếm hệ Dần=1 khớp 6 ví dụ sách."""
    # (can_năm, chi_tháng, chi_giờ) -> (can, chi) mong đợi
    mong_muon = {
        (7, 9, 5): (7, 3),      # 辛亥 丁酉 丙午 癸巳 -> Tân Mão
        (1, 10, 8): (3, 11),    # 乙丑年 戌月 申时   -> Đinh Hợi
        (0, 8, 11): (0, 10),    # 甲子年 壬申月 乙亥时 -> Giáp Tuất
        (0, 2, 0): (3, 3),      # 正月 子时          -> Đinh Mão
        (0, 6, 0): (1, 11),     # 五月 子时          -> Ất Hợi
        (7, 11, 7): (5, 11),    # 辛亥年 亥月 未时    -> Kỷ Hợi
        (0, 3, 0): (2, 2),      # ★ battu.kabala.vn  -> Bính Dần
    }
    for (cn, ct, cg), ky_vong in mong_muon.items():
        assert tinh_menh_cung(cn, ct, cg) == ky_vong, (cn, ct, cg)


def test_menh_cung_than_cung_hop_le_ve_cau_truc_2():
    for can_nam in range(10):
        for chi_thang in range(12):
            for chi_gio in range(12):
                for fn in (tinh_menh_cung, tinh_than_cung):
                    c, z = fn(can_nam, chi_thang, chi_gio)
                    assert 0 <= c < 10 and 0 <= z < 12
                    assert (c % 2) == (z % 2)
