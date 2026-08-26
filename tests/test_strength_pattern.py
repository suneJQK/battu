"""Kiểm tra đếm Ngũ hành, Vượng suy, Hỷ dụng và Cách cục."""

import pytest

from battu.strength import (
    ELEMENTS,
    cham_vuong_suy,
    chon_hy_dung,
    dem_ngu_hanh,
    goi_y_hanh,
    vi_tri_truong_sinh,
)
from battu.pattern import DUONG_NHAN, LOC_THAN, co_can, xac_dinh_cach_cuc

# Quy ước mảng: [năm, tháng, NGÀY, giờ]


# ------------------------------------------------------------ Trường Sinh
@pytest.mark.parametrize("can,chi,giai_doan", [
    (0, 11, "Trường Sinh"),   # 甲 长生 在 亥
    (0, 3, "Đế Vượng"),       # 甲 帝旺 在 卯
    (1, 6, "Trường Sinh"),    # 乙 长生 在 午 (âm can đi nghịch)
    (2, 2, "Trường Sinh"),    # 丙戊 长生 在 寅
    (4, 2, "Trường Sinh"),
    (3, 9, "Trường Sinh"),    # 丁己 长生 在 酉
    (6, 5, "Trường Sinh"),    # 庚 长生 在 巳
    (7, 0, "Trường Sinh"),    # 辛 长生 在 子
    (8, 8, "Trường Sinh"),    # 壬 长生 在 申
    (9, 3, "Trường Sinh"),    # 癸 长生 在 卯
    (6, 11, "Bệnh"),
])
def test_vi_tri_truong_sinh(can, chi, giai_doan):
    assert vi_tri_truong_sinh(can, chi) == giai_doan


def test_truong_sinh_duong_can_di_thuan_am_can_di_nghich():
    from battu.constants import BRANCHES, TWELVE_STAGES

    giap = [vi_tri_truong_sinh(0, c) for c in range(12)]
    at = [vi_tri_truong_sinh(1, c) for c in range(12)]
    # Giáp: Hợi -> Tý -> Sửu ... (thuận theo thứ tự chi)
    assert giap[11] == TWELVE_STAGES[0] and giap[0] == TWELVE_STAGES[1]
    # Ất: Ngọ là Trường Sinh, Tỵ là giai đoạn kế -> đi nghịch
    assert at[6] == TWELVE_STAGES[0] and at[5] == TWELVE_STAGES[1]
    assert set(giap) == set(TWELVE_STAGES)


# -------------------------------------------------------------- Ngũ hành
def test_dem_ngu_hanh_la_so_mau_1990():
    """Canh Ngọ | Tân Tỵ | Canh Thìn | Tân Tỵ -> Kim áp đảo, thiếu Mộc/Thủy rõ rệt."""
    d = dem_ngu_hanh([6, 7, 6, 7], [6, 5, 4, 5])
    assert d.vuong_nhat == "Kim"
    assert abs(d.phan_tram["Kim"] - 57.0) < 1.0
    assert abs(d.phan_tram["Hỏa"] - 24.3) < 1.0
    assert d.diem["Mộc"] < 0.5 and d.diem["Thủy"] < 0.5
    assert sum(d.phan_tram.values()) == pytest.approx(100.0, abs=0.5)
    assert set(d.diem.keys()) == set(ELEMENTS)


def test_dem_ngu_hanh_phan_tram_tong_100():
    d = dem_ngu_hanh([0, 2, 4, 6], [2, 5, 8, 11])
    assert sum(d.phan_tram.values()) == pytest.approx(100.0, abs=0.5)
    assert d.vuong_nhat in ELEMENTS and d.nhuoc_nhat in ELEMENTS
    assert d.thieu == [e for e in ELEMENTS if d.diem[e] == 0]


def test_dem_ngu_hanh_toan_thuy_thieu_cac_hanh_khac():
    d = dem_ngu_hanh([8, 9, 8, 9], [0, 11, 0, 11])
    assert d.vuong_nhat == "Thủy"
    assert d.phan_tram["Thủy"] > 60
    # dem_ngu_hanh chỉ đếm khí CÓ MẶT trong cục, không suy ra từ hành sinh nó
    assert "Kim" in d.thieu and "Hỏa" in d.thieu


# -------------------------------------------------------------- Vượng suy
def test_vuong_suy_dac_lenh_khi_nhat_chu_dung_mua():
    """Giáp mộc sinh tháng Dần (mộc vượng) -> đắc lệnh."""
    vs = cham_vuong_suy([8, 8, 0, 8], [10, 2, 0, 8])
    assert vs.dac_lenh is True
    assert vs.ty_le > 0.4


def test_vuong_suy_khong_dac_lenh_khi_trai_mua():
    """Canh kim sinh tháng Tỵ (mùa Hạ): Hoả vượng - Thổ tướng - Mộc hưu - Thuỷ tù - Kim tử."""
    vs = cham_vuong_suy([6, 7, 6, 7], [6, 5, 4, 5])
    assert vs.dac_lenh is False
    assert "Tử" in vs.trang_thai_nguyet_lenh
    # Lá số mẫu 1990 vẫn "thiên vượng" nhờ ba can Kim phù thân dù Kim Tử ở nguyệt lệnh
    assert vs.ty_le > 0.5


def test_vuong_suy_ty_le_trong_0_1():
    for can, chi in [([0, 2, 4, 6], [2, 5, 8, 11]),
                     ([6, 7, 6, 7], [6, 5, 4, 5]),
                     ([8, 9, 8, 9], [0, 11, 0, 11])]:
        vs = cham_vuong_suy(can, chi)
        assert 0.0 <= vs.ty_le <= 1.0
        assert vs.diem >= 0 and vs.diem_toi_da > 0
        assert vs.ket_luan


def test_vuong_suy_than_manh_hon_khi_them_ty_kiep():
    """Cùng nguyệt lệnh, thêm Tỷ Kiếp cùng hành phải làm Thân mạnh hơn."""
    it_can = cham_vuong_suy([8, 8, 0, 8], [10, 2, 0, 8]).ty_le   # Nhâm/Quý/Ất hỗ trợ
    manh = cham_vuong_suy([0, 0, 0, 0], [10, 2, 0, 8]).ty_le      # toàn Giáp
    assert manh > it_can


# -------------------------------------------------------------- Hỷ dụng
def test_chon_hy_dung_phan_bo_du_5_hanh():
    for can, chi in [([6, 7, 6, 7], [6, 5, 4, 5]),
                     ([0, 2, 0, 0], [2, 5, 0, 0]),
                     ([8, 9, 8, 9], [0, 11, 0, 11])]:
        vs = cham_vuong_suy(can, chi)
        dh = dem_ngu_hanh(can, chi)
        hd = chon_hy_dung(can[2], vs, dh)
        gop = set(hd.dung_than) | set(hd.hy_than) | set(hd.ky_than) | set(hd.nhan_than)
        assert gop == set(ELEMENTS), (hd, gop)
        assert not (set(hd.dung_than) & set(hd.ky_than))
        assert hd.dung_than and hd.ky_than
        assert hd.dieu_hau and hd.luan


def test_chon_hy_dung_than_vuong_thi_ky_ty_kiep_an():
    """Thân cực vượng: Tỷ Kiếp cùng hành phải nằm trong Kỵ thần."""
    can, chi = [0, 0, 0, 0], [2, 3, 0, 8]
    vs = cham_vuong_suy(can, chi)
    dh = dem_ngu_hanh(can, chi)
    hd = chon_hy_dung(0, vs, dh)
    assert vs.ty_le >= 0.58
    assert "Mộc" in hd.ky_than


def test_goi_y_hanh_du_truong():
    for e in ELEMENTS:
        g = goi_y_hanh(e)
        for khoa in ("màu hợp", "phương hợp", "số hợp", "mùa vượng", "tạng phủ"):
            assert khoa in g and g[khoa], (e, khoa)
    assert "Bắc" in goi_y_hanh("Thủy")["phương hợp"]
    assert "Nam" in goi_y_hanh("Hỏa")["phương hợp"]


# -------------------------------------------------------------- Cách cục
@pytest.mark.parametrize("can,chi,cach_mong_muon", [
    ([8, 8, 0, 8], [10, 2, 0, 8], "Kiến Lộc Cách"),        # Giáp nhật, Dần nguyệt
    ([8, 8, 0, 8], [10, 3, 0, 8], "Nguyệt Nhận Cách"),     # Giáp nhật, Mão nguyệt
    ([8, 8, 6, 8], [10, 9, 4, 8], "Nguyệt Nhận Cách"),     # Canh nhật, Dậu nguyệt
    ([8, 8, 6, 8], [10, 8, 4, 8], "Kiến Lộc Cách"),        # Canh nhật, Thân nguyệt
    ([8, 7, 0, 9], [10, 9, 4, 0], "Chính Quan Cách"),      # Giáp nhật, Dậu nguyệt, Tân thấu
    ([8, 8, 3, 8], [10, 11, 4, 0], "Chính Quan Cách"),     # Đinh nhật, Hợi nguyệt, Nhâm thấu
    ([8, 8, 6, 8], [10, 5, 4, 8], "Thất Sát Cách"),        # Canh nhật, Tỵ nguyệt (Bính tàng)
    ([8, 4, 1, 4], [10, 1, 4, 4], "Thiên Tài Cách"),       # Ất nhật, Sửu nguyệt (Kỷ tàng)
])
def test_xac_dinh_cach_cuc(can, chi, cach_mong_muon):
    vs = cham_vuong_suy(can, chi)
    dh = dem_ngu_hanh(can, chi)
    cc = xac_dinh_cach_cuc(can, chi, vs, dh)
    assert cc.ten == cach_mong_muon
    assert cc.loai in ("Chính cách", "Biến cách", "Biến cách (Chuyên vượng)")
    assert cc.luan and cc.can_cu and cc.ky
    assert 20 <= cc.diem_chat_luong <= 95


def test_kien_loc_va_nguyet_nhan_khong_bi_goi_la_ty_kien():
    """Nguyệt lệnh là Lộc/Nhận thì không được trả về 'Tỷ Kiên Cách'."""
    for nhat in range(10):
        for nl in (LOC_THAN[nhat], DUONG_NHAN[nhat]):
            can = [8, 8, nhat, 8]
            chi = [10, nl, 4, 8]
            vs = cham_vuong_suy(can, chi)
            dh = dem_ngu_hanh(can, chi)
            cc = xac_dinh_cach_cuc(can, chi, vs, dh)
            assert cc.ten != "Tỷ Kiên Cách", (nhat, nl, cc.ten)
            if vs.ty_le < 0.72:      # chưa chạm ngưỡng Chuyên vượng
                assert cc.ten in ("Kiến Lộc Cách", "Nguyệt Nhận Cách"), (nhat, nl, cc.ten)


def test_loc_than_va_duong_nhan_du_10_can():
    assert sorted(LOC_THAN) == list(range(10))
    assert sorted(DUONG_NHAN) == list(range(10))
    assert all(0 <= v < 12 for v in LOC_THAN.values())
    assert all(0 <= v < 12 for v in DUONG_NHAN.values())
    # Lộc của can Dương và Nhận của can Dương là hai chi khác nhau
    assert all(LOC_THAN[n] != DUONG_NHAN[n] for n in range(10))


def test_chuyen_vuong_khi_ty_le_cao():
    """Nhật chủ chiếm áp đảo toàn cục -> Biến cách Chuyên vượng."""
    can, chi = [0, 0, 0, 0], [2, 3, 0, 8]
    vs = cham_vuong_suy(can, chi)
    dh = dem_ngu_hanh(can, chi)
    if vs.ty_le >= 0.72:
        cc = xac_dinh_cach_cuc(can, chi, vs, dh)
        assert cc.loai.startswith("Biến cách")
        assert cc.ten == "Khúc Trực Cách"


def test_tong_cach_khi_nhat_chu_vo_can():
    """Tòng cách: ty_le <= 0.12 và không có căn; khí áp đảo phải không sinh/không cùng Nhật chủ."""
    can, chi = [7, 7, 0, 7], [9, 9, 6, 9]      # Giáp nhật vô căn, toàn Dậu (Kim)
    vs = cham_vuong_suy(can, chi)
    dh = dem_ngu_hanh(can, chi)
    cc = xac_dinh_cach_cuc(can, chi, vs, dh)
    if vs.ty_le <= 0.12 and not co_can(0, chi):
        assert cc.ten in ("Tòng Quan Cách", "Tòng Tài Cách", "Tòng Nhi Cách")
        assert cc.loai == "Biến cách"


def test_co_can_tra_ve_vi_tri():
    """co_can liệt kê chi có chứa can cùng hành với Nhật chủ (làm gốc rễ)."""
    assert co_can(0, [2, 3, 0, 8])          # Giáp có gốc ở Dần/Mão/Tý? -> ít nhất 1
    assert co_can(6, [5, 5, 4, 5])          # Canh có gốc ở Tỵ (tàng Canh)
    assert isinstance(co_can(0, [6, 6, 6, 6]), list)
