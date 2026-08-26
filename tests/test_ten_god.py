"""Kiểm tra Thập Thần, Tàng Can, Lục Thân."""

import pytest

from battu.constants import BRANCHES, HIDDEN_ROLE, HIDDEN_STEMS, STEMS
from battu.ten_god import (
    MO_TA_THAP_THAN,
    NHOM_THAP_THAN,
    bang_thap_than,
    luc_than,
    mo_ta_thap_than,
    nhom_thap_than,
    quan_he,
    thap_than,
    thap_than_gon,
)

NHAT_GIAP = 0


@pytest.mark.parametrize("can,ky_vong", [
    (0, "Tỷ Kiên"), (1, "Kiếp Tài"), (2, "Thực Thần"), (3, "Thương Quan"),
    (4, "Thiên Tài"), (5, "Chính Tài"), (6, "Thất Sát"), (7, "Chính Quan"),
    (8, "Thiên Ấn"), (9, "Chính Ấn"),
])
def test_thap_than_voi_nhat_chu_giap(can, ky_vong):
    assert thap_than(NHAT_GIAP, can) == ky_vong


def test_thap_than_nhat_dinh():
    assert thap_than(3, 0) == "Chính Ấn"     # Đinh gặp Giáp (Dương Mộc sinh Đinh)
    assert thap_than(3, 1) == "Thiên Ấn"     # Đinh gặp Ất (Âm Mộc)
    assert thap_than(3, 8) == "Chính Quan"   # Đinh gặp Nhâm
    assert thap_than(3, 9) == "Thất Sát"     # Đinh gặp Quý
    assert thap_than(3, 3) == "Tỷ Kiên"


def test_bang_thap_than_day_du_10_can():
    """bang_thap_than trả về bảng tra theo TÊN can (Giáp..Quý)."""
    b = bang_thap_than(NHAT_GIAP)
    assert len(b) == 10
    assert list(b.keys()) == STEMS
    assert set(b.values()) == {
        "Tỷ Kiên", "Kiếp Tài", "Thực Thần", "Thương Quan", "Thiên Tài",
        "Chính Tài", "Thất Sát", "Chính Quan", "Thiên Ấn", "Chính Ấn",
    }
    assert b["Giáp"] == "Tỷ Kiên" and b["Quý"] == "Chính Ấn"


def test_dong_tinh_thien_am_tinh_chinh():
    """Cùng âm/dương với Nhật chủ -> Thiên/Thất/Kiếp/Tỷ; khác âm dương -> Chính."""
    dong_tinh = {"Tỷ Kiên", "Thiên Tài", "Thất Sát", "Thiên Ấn", "Thực Thần"}
    khac_tinh = {"Kiếp Tài", "Chính Tài", "Chính Quan", "Chính Ấn", "Thương Quan"}
    for nhat in range(10):
        for can in range(10):
            ten = thap_than(nhat, can)
            dong = (nhat % 2) == (can % 2)
            if ten in dong_tinh:
                assert dong, (nhat, can, ten)
            elif ten in khac_tinh:
                assert not dong, (nhat, can, ten)
            else:
                raise AssertionError(f"Thập thần lạ: {ten}")


def test_nhat_chu_gap_chinh_no_la_ty_kien():
    for nhat in range(10):
        assert thap_than(nhat, nhat) == "Tỷ Kiên"


def test_moi_thap_than_deu_co_mo_ta():
    for nhat in range(10):
        for can in range(10):
            ten = thap_than(nhat, can)
            assert ten in MO_TA_THAP_THAN
            assert len(mo_ta_thap_than(ten)) > 20


def test_tang_can_du_12_chi():
    """子卯酉 chỉ có Bản khí; 午 tàng 丁己; 寅申巳亥 và 辰戌丑未 tàng 3 can."""
    for chi, hs in enumerate(HIDDEN_STEMS):
        if chi in (0, 3, 9):
            assert len(hs) == 1, (BRANCHES[chi], hs)
        else:
            assert len(hs) in (2, 3), (BRANCHES[chi], hs)
    assert list(HIDDEN_STEMS[6]) == [3, 5], "午 tàng 丁 Kỷ"
    assert list(HIDDEN_STEMS[0]) == [9], "子 tàng 癸"
    assert list(HIDDEN_STEMS[2]) == [0, 2, 4], "寅 tàng 甲丙戊"
    assert list(HIDDEN_STEMS[11]) == [8, 0], "亥 tàng 壬甲"
    assert list(HIDDEN_STEMS[8]) == [6, 8, 4], "申 tàng 庚壬戊 (Bản khí Canh)"


def test_vai_tro_tang_can():
    """Can đầu của mỗi chi luôn là Bản khí, sau đó là Trung khí / Dư khí."""
    assert HIDDEN_ROLE == ["Bản khí", "Trung khí", "Dư khí"]
    for chi, hs in enumerate(HIDDEN_STEMS):
        assert HIDDEN_ROLE[0] == "Bản khí", BRANCHES[chi]
        assert len(HIDDEN_ROLE) >= len(hs), BRANCHES[chi]


@pytest.mark.parametrize("nhat,chi,mong_muon", [
    (0, 0, "Chính Ấn"),    # Giáp nhật, Tý tàng Quý (Bản khí)
    (0, 2, "Tỷ Kiên"),     # Giáp nhật, Dần tàng Giáp
    (6, 3, "Chính Tài"),   # Canh nhật, Mão tàng Ất
    (6, 5, "Thất Sát"),    # Canh nhật, Tỵ tàng Bính (Bản khí)
    (6, 8, "Tỷ Kiên"),     # Canh nhật, Thân tàng Mậu (Bản khí)
])
def test_thap_than_cua_chi_lay_ban_khi(nhat, chi, mong_muon):
    assert thap_than(nhat, HIDDEN_STEMS[chi][0]) == mong_muon


@pytest.mark.parametrize("gioi,ten_thap_than,luc_than_muon", [
    ("nam", "Chính Tài", "Vợ"),
    ("nam", "Chính Quan", "Con gái"),
    ("nam", "Thất Sát", "Con trai"),
    ("nam", "Chính Ấn", "Mẹ"),
    ("nam", "Thiên Tài", "Cha"),
    ("nam", "Tỷ Kiên", "Anh em trai"),
    ("nam", "Thực Thần", "con gái"),
    ("nữ", "Chính Quan", "Chồng"),
    ("nữ", "Chính Ấn", "Mẹ"),
    ("nữ", "Chính Tài", "Cha"),
    ("nữ", "Thực Thần", "Con gái"),
    ("nữ", "Thương Quan", "Con trai"),
])
def test_luc_than(gioi, ten_thap_than, luc_than_muon):
    assert luc_than_muon in luc_than(ten_thap_than, gioi)


def test_luc_than_khac_gioi_tinh():
    assert luc_than("Chính Quan", "nữ") != luc_than("Chính Quan", "nam")
    assert luc_than("Chính Tài", "nam") != luc_than("Chính Tài", "nữ")


def test_nhom_thap_than():
    """Mười Thập Thần quy về đúng 5 nhóm: Tỷ Kiếp / Quan Sát / Thực Thương / Ấn / Tài."""
    assert nhom_thap_than("Tỷ Kiên") == nhom_thap_than("Kiếp Tài")
    assert nhom_thap_than("Chính Quan") == nhom_thap_than("Thất Sát")
    assert nhom_thap_than("Thực Thần") == nhom_thap_than("Thương Quan")
    assert nhom_thap_than("Chính Ấn") == nhom_thap_than("Thiên Ấn")
    assert nhom_thap_than("Chính Tài") == nhom_thap_than("Thiên Tài")
    assert len(set(NHOM_THAP_THAN.values())) == 5
    for ten in MO_TA_THAP_THAN:
        assert ten in NHOM_THAP_THAN


def test_thap_than_gon():
    """Tên viết tắt dùng cho bảng biểu phải ngắn và có ý nghĩa."""
    gon = thap_than_gon(NHAT_GIAP, 7)   # Tân với Nhật Giáp = Chính Quan
    assert len(gon) <= 5
    assert gon != thap_than_gon(NHAT_GIAP, 6)   # Quan khác Sát


@pytest.mark.parametrize("a,b,qh", [
    ("Mộc", "Hỏa", "i_generate"), ("Hỏa", "Mộc", "generates_i"),
    ("Mộc", "Thổ", "i_control"), ("Thổ", "Mộc", "controls_i"),
    ("Mộc", "Mộc", "same"),
    ("Thủy", "Kim", "generates_i"), ("Kim", "Thủy", "i_generate"),
    ("Hỏa", "Thủy", "controls_i"), ("Thủy", "Hỏa", "i_control"),
])
def test_quan_he_ngu_hanh(a, b, qh):
    assert quan_he(a, b) == qh


def test_ten_can_dung_han_tu():
    assert STEMS[0] == "Giáp" and STEMS[9] == "Quý"
    assert len(set(STEMS)) == 10
    assert BRANCHES[0] == "Tý" and BRANCHES[11] == "Hợi"
