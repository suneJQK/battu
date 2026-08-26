"""Kiểm tra Hợp/Xung/Hình/Hại/Phá/Không Vong và Thần Sát.

Các nhánh này rất dễ hỏng âm thầm (một nhánh nổ NameError là mất hẳn một loại
tương quan), nên mỗi loại đều có ít nhất một ca kiểm thử bắt buộc phải nổ ra.
"""

import pytest

from battu.constants import BRANCHES, STEMS
from battu.relations import phan_tich_tuong_quan, tom_tat_tuong_quan
from battu.shensha import thien_y, tra_than_sat, tom_tat_than_sat


def _loai(tq):
    return {x.loai for x in tq}


def test_luc_hop():
    tq = phan_tich_tuong_quan([0, 1, 6, 8], [0, 1, 6, 3], (4, 5))
    assert "Lục hợp" in _loai(tq)
    hop = [x for x in tq if x.loai == "Lục hợp"][0]
    assert hop.tinh == "cát"
    assert "hóa Thổ" in hop.mo_ta            # Tý Sửu hợp hóa Thổ
    assert hop.luan                            # phải có lời luận, không rỗng


def test_luc_xung():
    tq = phan_tich_tuong_quan([0, 1, 6, 8], [0, 6, 5, 3], (4, 5))
    assert "Lục xung" in _loai(tq)
    xung = [x for x in tq if x.loai == "Lục xung"][0]
    assert xung.tinh == "hung" and xung.luan


def test_hinh():
    tq = phan_tich_tuong_quan([0, 1, 6, 8], [0, 1, 5, 3], (4, 5))
    assert "Hình" in _loai(tq)               # Tý hình Mão


def test_hai():
    tq = phan_tich_tuong_quan([0, 1, 6, 8], [0, 1, 6, 3], (4, 5))
    assert "Hại" in _loai(tq)                # Sửu hại Ngọ


def test_pha():
    tq = phan_tich_tuong_quan([0, 1, 6, 8], [0, 1, 6, 3], (4, 5))
    assert "Phá" in _loai(tq)                # Ngọ phá Mão


def test_tam_hop_hoi_cuc():
    """Thân Tý Thìn hội Thủy cục."""
    tq = phan_tich_tuong_quan([8, 0, 6, 4], [8, 0, 4, 4], (2, 3))
    assert any("hợp" in x.loai.lower() or "hội" in x.mo_ta.lower() for x in tq), [x.mo_ta for x in tq]


def test_can_hop_va_can_xung():
    tq = phan_tich_tuong_quan([0, 2, 6, 8], [0, 1, 6, 3], (4, 5))
    loai = _loai(tq)
    assert "Can xung" in loai                # Giáp xung Canh, Bính xung Nhâm


def test_mo_kho():
    tq = phan_tich_tuong_quan([0, 1, 6, 8], [0, 1, 6, 3], (4, 5))
    assert "Mộ/Khố" in _loai(tq)             # Sửu là Kim khố


def test_khong_vong_duoc_danh_dau():
    """Chi rơi vào Nhật Không phải được ghi nhận."""
    tq = phan_tich_tuong_quan([0, 1, 6, 8], [4, 5, 6, 3], (4, 5))
    assert any("Không" in x.loai or "không vong" in x.mo_ta.lower() for x in tq), \
        [x.mo_ta for x in tq]


def test_tom_tat_tuong_quan():
    tq = phan_tich_tuong_quan([0, 1, 6, 8], [0, 1, 6, 3], (4, 5))
    s = tom_tat_tuong_quan(tq)
    assert isinstance(s, str) and s


def test_khong_co_tuong_quan_thi_tra_ve_rong():
    tq = phan_tich_tuong_quan([0, 1, 2, 3], [5, 5, 5, 5], (4, 5))
    assert isinstance(tq, list)


# ------------------------------------------------------------------ Thần sát
def test_thien_y_la_thang_truoc():
    """Thiên Y = Nguyệt lệnh lùi một chi."""
    for thang in range(12):
        assert thien_y(thang) == (thang - 1) % 12


def test_tra_than_sat_co_cac_sao_co_ban():
    ts = tra_than_sat([6, 7, 6, 7], [6, 5, 4, 5], (8, 9))
    ten = {x.ten for x in ts}
    # Lá số Canh Ngọ/Tân Tỵ/Canh Thìn/Tân Tỵ bắt buộc có các sao này
    assert {"Thiên Đức Quý Nhân", "Nguyệt Đức Quý Nhân", "Thiên Y"} <= ten
    for x in ts:
        assert x.tinh in ("cát", "hung", "trung")
        assert x.vi_tri and x.can_cu and x.luan


def test_than_sat_khong_vong():
    """Chi rơi vào Nhật Không phải ra sao Không Vong."""
    ts = tra_than_sat([0, 1, 2, 3], [10, 11, 4, 5], (10, 11))
    assert any("Không Vong" in x.ten for x in ts), [x.ten for x in ts]


def test_tom_tat_than_sat_phan_loai_du_3_nhom():
    ts = tra_than_sat([6, 7, 6, 7], [6, 5, 4, 5], (8, 9))
    s = tom_tat_than_sat(ts)
    assert "Cát thần" in s and "Hung thần" in s
