#!/usr/bin/env python3
"""Lập lá số & xuất báo cáo Bát Tự từ dòng lệnh (không cần API key).

Ví dụ:
  python cli.py 1990-05-15 10:30 nam --noi "Hà Nội (Việt Nam)" --md baocao.md
  python cli.py 1984-02-04 16:00 nu --khong-hieu-chinh-gio
  python cli.py --ds-noi
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from battu.chart import lap_la_so  # noqa: E402
from battu.constants import THANH_PHO  # noqa: E402
from battu.report import bao_cao_markdown, bang_la_so_text, bang_van_han_text  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Lập lá số Bát Tự và xuất báo cáo")
    p.add_argument("ngay_sinh", nargs="?", help="Ngày sinh Dương lịch: YYYY-MM-DD")
    p.add_argument("gio_sinh", nargs="?", help="Giờ sinh: HH:MM (24h)")
    p.add_argument("gioi_tinh", nargs="?", default="nam", help="nam | nữ (mặc định: nam)")
    p.add_argument("--noi", default="Hà Nội (Việt Nam)", help="Nơi sinh (xem --ds-noi)")
    p.add_argument("--ten", default="", help="Tên mệnh chủ")
    p.add_argument("--kinh-do", type=float, default=None, help="Ghi đè kinh độ")
    p.add_argument("--mui-gio", type=float, default=None, help="Ghi đè múi giờ UTC")
    p.add_argument("--khong-hieu-chinh-gio", action="store_true",
                   help="Dùng nguyên giờ đồng hồ, không quy chân Thái Dương thời")
    p.add_argument("--van-ty-doi-ngay", action="store_true",
                   help="23:00-23:59 tính sang trụ ngày hôm sau")
    p.add_argument("--nam", type=int, default=None, help="Năm tham chiếu để tính vận hiện tại")
    p.add_argument("--md", default="", help="Ghi báo cáo Markdown ra file")
    p.add_argument("--ds-noi", action="store_true", help="Liệt kê nơi sinh hỗ trợ rồi thoát")
    return p


def main(argv=None) -> int:
    p = build_parser()
    a = p.parse_args(argv)

    if a.ds_noi:
        for k, (kd, vĩ, múi) in THANH_PHO.items():
            print(f"{k:45s} kinh độ={kd} vĩ độ={vĩ} UTC{múi:+g}")
        return 0

    if not a.ngay_sinh or not a.gio_sinh:
        p.error("Cần có ngày sinh (YYYY-MM-DD) và giờ sinh (HH:MM). Hoặc dùng --ds-noi.")

    try:
        d = datetime.strptime(a.ngay_sinh, "%Y-%m-%d")
        g = datetime.strptime(a.gio_sinh, "%H:%M")
    except ValueError as e:
        p.error(f"Định dạng ngày/giờ sai: {e}")
        return 2

    kd, vĩ, múi = THANH_PHO.get(a.noi, (None, None, 7.0))
    if a.kinh_do is not None:
        kd = a.kinh_do
    if a.mui_gio is not None:
        múi = a.mui_gio

    ls = lap_la_so(
        d.year, d.month, d.day, g.hour, g.minute, a.gioi_tinh,
        kinh_do=kd, mui_gio=múi, ten=a.ten,
        dung_gio_mat_troi=(not a.khong_hieu_chinh_gio) and kd is not None,
        ty_som_doi_ngay=a.van_ty_doi_ngay,
        nam_tham_chieu=a.nam,
    )

    print("=" * 78)
    print(f"LÁ SỐ BÁT TỰ — {ls.ten or '(không rõ)'} ({ls.gioi_tinh})")
    print("=" * 78)
    giờ_đh = ls.thoi_diem.gio_dong_ho_utc.astimezone(
        __import__("datetime").timezone(__import__("datetime").timedelta(hours=ls.thoi_diem.mui_gio)))
    print(f"Dương lịch (đồng hồ) : {giờ_đh:%H:%M %d/%m/%Y} (UTC{ls.thoi_diem.mui_gio:+g})")
    print(f"Chân Thái Dương thời : {ls.thoi_diem.gio_mat_troi_that_local:%H:%M %d/%m/%Y}"
          f"  (hiệu chỉnh {ls.thoi_diem.hieu_chinh_phut:+.1f} phút)")
    y, m, dd, nhuận = ls.tu_tru.am_lich
    print(f"Âm lịch              : {dd}/{m}/{y}{' (nhuận)' if nhuận else ''} — {ls.tu_tru.ngay_tuan}")
    print(f"Nguyệt lệnh          : {ls.tu_tru.tiet_khi_ten}"
          f" ({ls.tu_tru.tiet_khi_dia_phuong:%H:%M %d/%m/%Y})")
    print(f"BÁT TỰ               : {ls.bat_tu}   ({ls.bat_tu_han})")
    print(f"Nạp âm bản mệnh      : {ls.nap_am_menh} — {ls.y_nghia_menh}")
    for ghi in ls.ghi_chu:
        print(f"LƯU Ý                : {ghi}")
    print()
    print(bang_la_so_text(ls))
    print()
    print("NGŨ HÀNH  : " + ", ".join(f"{e} {ls.diem_hanh.phan_tram[e]:.1f}%"
                                       for e in ["Mộc", "Hỏa", "Thổ", "Kim", "Thủy"]))
    print(f"VƯỢNG SUY : {ls.vuong_suy.diem}/{ls.vuong_suy.diem_toi_da} = {ls.vuong_suy.ty_le * 100:.1f}%"
          f" — {ls.vuong_suy.ket_luan}")
    print(f"DỤNG THẦN : {'/'.join(ls.hy_dung.dung_than)}  |  KỴ: {'/'.join(ls.hy_dung.ky_than)}")
    print(f"CÁCH CỤC  : {ls.cach_cuc.ten} ({ls.cach_cuc.loai},"
          f" {'thành cách' if ls.cach_cuc.thanh_cach else 'phá cách'})")
    print()
    print(bang_van_han_text(ls))

    if a.md:
        with open(a.md, "w", encoding="utf-8") as f:
            f.write(bao_cao_markdown(ls))
        print(f"\nĐã ghi báo cáo Markdown: {a.md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
