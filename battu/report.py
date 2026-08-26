"""Xuất báo cáo: bảng lá số dạng text/Markdown và prompt ngữ cảnh cho AI."""

from __future__ import annotations

from typing import List, Optional

from .chart import LaSo
from .constants import BRANCHES, STEMS
from .luck import danh_gia_van, luu_nien_trong_van, tuong_tac_van
from .shensha import tom_tat_than_sat
from .strength import goi_y_hanh

CUNG = ["năm", "tháng", "ngày", "giờ"]
CUNG_VIET = {"năm": "Năm", "tháng": "Tháng", "ngày": "Ngày", "giờ": "Giờ"}


# --------------------------------------------------------------------- bảng số
def bang_la_so_text(ls: LaSo) -> str:
    """Bảng lá số dạng văn bản thuần (đưa vào prompt AI / xuất text)."""
    d: List[str] = []
    d.append("BẢNG TỨ TRỤ")
    header = f"{'':14s} | {'Năm':^14s} | {'Tháng':^14s} | {'Ngày':^14s} | {'Giờ':^14s}"
    d.append(header)
    d.append("-" * len(header))

    def row(nhan, fn):
        return f"{nhan:14s} | " + " | ".join(f"{fn(t):^14s}" for t in ls.cac_tru)

    d.append(row("Thiên Can", lambda t: t.ten.split()[0]))
    d.append(row("Địa Chi", lambda t: t.ten.split()[1]))
    d.append(row("Hán tự", lambda t: t.han))
    d.append(row("Thập Thần (Can)", lambda t: t.thap_than_can))
    d.append(row("Thập Thần (Chi)", lambda t: t.thap_than_chi))
    d.append(row("Ngũ hành Can", lambda t: f"{t.ngu_hanh_can} ({t.am_duong_can})"))
    d.append(row("Ngũ hành Chi", lambda t: f"{t.ngu_hanh_chi} ({t.am_duong_chi})"))
    d.append(row("Thập nhị Trường Sinh (Nhật chủ)", lambda t: t.thap_nhi_truong_sinh))
    d.append(row("Thập nhị Trường Sinh (tự toạ)", lambda t: t.tu_toa_truong_sinh))
    d.append(row("Nạp Âm", lambda t: t.nap_am))
    d.append(row("Tàng Can", lambda t: " ".join(x.ten for x in t.tang_can)))
    d.append(row("Phó tinh tàng can", lambda t: " ".join(x.thap_than for x in t.tang_can)))
    d.append(row("Không Vong", lambda t: "x" if t.khong_vong else "-"))
    d.append(row("Thần Sát", lambda t: ", ".join(t.than_sat) if t.than_sat else "-"))
    d.append("")
    d.append(
        "CUNG VỊ: "
        + " | ".join(f"{CUNG_VIET[c]}: {t.y_nghia}" for c, t in zip(CUNG, ls.cac_tru))
    )
    d.append(
        f"Nhật Không (theo Nhật trụ): {BRANCHES[ls.nhat_khong[0]]} {BRANCHES[ls.nhat_khong[1]]}"
        f" | Niên Không (theo Niên trụ): {BRANCHES[ls.nien_khong[0]]} {BRANCHES[ls.nien_khong[1]]}"
    )
    d.append(
        f"Thai Nguyên: {ls.thai_nguyen.ten_can_chi} ({ls.thai_nguyen.nap_am})"
        f" | Mệnh Cung: {ls.menh_cung.ten_can_chi} ({ls.menh_cung.nap_am})"
        f" | Thân Cung: {ls.than_cung.ten_can_chi} ({ls.than_cung.nap_am})"
        f" | Thai Tức: {ls.thai_tuc.ten_can_chi} ({ls.thai_tuc.nap_am})"
    )
    return "\n".join(d)


def bang_van_han_text(ls: LaSo) -> str:
    d = ["BẢNG ĐẠI VẬN", f"{'Vận':4s} {'Can Chi':10s} {'Tuổi':10s} {'Năm':13s} "
                        f"{'Thập Thần Can':14s} {'Thập Thần Chi':14s} Đánh giá"]
    for v in ls.van_han.dai_van:
        danh = danh_gia_van(v, ls.hy_dung.dung_than, ls.hy_dung.ky_than, ls.nhat_chu)
        danh = danh.split(" (")[0]
        d.append(
            f"{v.so_thu_tu:<4d} {v.ten:10s} {str(v.tuoi_bat_dau) + '-' + str(v.tuoi_ket_thuc):10s}"
            f" {v.giai_doan:13s} {v.thap_than_can:14s} {v.thap_than_chi:14s} {danh}"
        )
    if ls.van_han.dai_van_hien_tai:
        v = ls.van_han.dai_van_hien_tai
        d.append("")
        d.append(f"ĐẠI VẬN HIỆN TẠI: {v.nhan} ({v.giai_doan})")
        d.append("  " + danh_gia_van(v, ls.hy_dung.dung_than, ls.hy_dung.ky_than, ls.nhat_chu))
        d.append("  Tương tác với nguyên cục: "
                 + ("; ".join(tuong_tac_van(v.can, v.chi, ls.tu_can, ls.tu_chi)) or "không có"))
        ln = ls.van_han.luu_nien_nay
        if ln:
            d.append(
                f"  Lưu niên {ln[0]}: {STEMS[ln[1]]} {BRANCHES[ln[2]]}"
                f" (Thập thần: {ls.cac_tru[2].thap_than_can if False else ''})"
            )
            d.append("  Tương tác Lưu niên: "
                     + ("; ".join(tuong_tac_van(ln[1], ln[2], ls.tu_can, ls.tu_chi)) or "không có"))
        tv = [t for t in ls.van_han.tieu_van if ls.van_han.luu_nien_nay and t.nam == ls.van_han.luu_nien_nay[0]]
        if tv:
            d.append(f"  Tiểu vận {tv[0].nam}: {tv[0].ten}")
    return "\n".join(d)


# ------------------------------------------------------------------- markdown
def bao_cao_markdown(ls: LaSo, chieu_sau: bool = True) -> str:
    """Báo cáo đầy đủ dạng Markdown (dùng cho xuất file và hiển thị)."""
    t = ls.tu_tru
    am = t.am_lich
    md: List[str] = []
    md.append(f"# LÁ SỐ BÁT TỰ - {ls.ten or 'Mệnh chủ'}")
    md.append("")
    md.append("## 1. Thông tin lập số")
    md.append("")
    md.append("| Mục | Giá trị |")
    md.append("|---|---|")
    md.append(f"| Mệnh chủ | {ls.ten or '(không rõ)'} |")
    md.append(f"| Giới tính | {ls.gioi_tinh} |")
    md.append(f"| Dương lịch | {ls.thoi_diem.gio_dong_ho_utc.strftime('%H:%M %d/%m/%Y')} (giờ đồng hồ, UTC{'%+g' % ls.thoi_diem.mui_gio}) |")
    md.append(f"| Chân Thái Dương thời | {ls.thoi_diem.gio_mat_troi_that_local.strftime('%H:%M %d/%m/%Y')} |")
    md.append(f"| Hiệu chỉnh giờ | {ls.thoi_diem.hieu_chinh_phut:+.1f} phút (kinh độ {ls.thoi_diem.kinh_do}) |")
    md.append(f"| Âm lịch | {am[2]}/{am[1]}/{am[0]}{' (nhuận)' if am[3] else ''} - {t.ngay_tuan} |")
    md.append(f"| Tiết khí đang hành lệnh | {t.tiet_khi_ten} ({t.tiet_khi_dia_phuong.strftime('%H:%M %d/%m/%Y')}) |")
    if t.tiet_sau:
        md.append(f"| Tiết khí kế tiếp | {t.tiet_sau[0]} ({t.tiet_sau[1].strftime('%H:%M %d/%m/%Y')}) |")
    md.append(f"| Nguyệt lệnh | {BRANCHES[t.nguyet_lenh]} - tháng {BRANCHES[t.nguyet_lenh]} |")
    md.append(f"| Bát tự | **{ls.bat_tu}** ({ls.bat_tu_han}) |")
    md.append(f"| Nạp âm bản mệnh | {ls.nap_am_menh} |")
    md.append(f"| Ý nghĩa nạp âm | {ls.y_nghia_menh} |")
    md.append(f"| Nhật Không | {BRANCHES[ls.nhat_khong[0]]} {BRANCHES[ls.nhat_khong[1]]} |")
    md.append(f"| Niên Không | {BRANCHES[ls.nien_khong[0]]} {BRANCHES[ls.nien_khong[1]]} |")
    md.append("")

    md.append("## 2. Bảng Tứ Trụ")
    md.append("")
    md.append("| Hạng mục | Trụ Năm | Trụ Tháng | Trụ Ngày | Trụ Giờ |")
    md.append("|---|---|---|---|---|")
    rows = [
        ("Thiên Can", lambda x: x.ten.split()[0]),
        ("Địa Chi", lambda x: x.ten.split()[1]),
        ("Hán tự", lambda x: x.han),
        ("Thập Thần (Can)", lambda x: x.thap_than_can),
        ("Thập Thần (Chi)", lambda x: x.thap_than_chi),
        ("Ngũ hành Can", lambda x: f"{x.ngu_hanh_can} / {x.am_duong_can}"),
        ("Ngũ hành Chi", lambda x: f"{x.ngu_hanh_chi} / {x.am_duong_chi}"),
        ("Tàng Can", lambda x: " ".join(y.ten for y in x.tang_can)),
        ("Phó tinh tàng can", lambda x: " ".join(y.thap_than for y in x.tang_can)),
        ("Trọng số khí", lambda x: " ".join(f"{y.trong_so:.0%}" for y in x.tang_can)),
        ("Thập nhị Trường Sinh (Nhật chủ)", lambda x: x.thap_nhi_truong_sinh),
        ("Thập nhị Trường Sinh (tự toạ)", lambda x: x.tu_toa_truong_sinh),
        ("Nạp Âm", lambda x: x.nap_am),
        ("Không Vong", lambda x: "☒ có" if x.khong_vong else "—"),
        ("Thần Sát", lambda x: ", ".join(x.than_sat) or "—"),
    ]
    for nhan, fn in rows:
        md.append("| " + nhan + " | " + " | ".join(fn(x) for x in ls.cac_tru) + " |")
    md.append("")
    md.append("**Cung vị**: " + " · ".join(f"{CUNG_VIET[c]} — {x.y_nghia}" for c, x in zip(CUNG, ls.cac_tru)))
    md.append("")
    md.append("**Cung phụ**: "
              f"Thai Nguyên {ls.thai_nguyen.ten_can_chi} ({ls.thai_nguyen.nap_am}) · "
              f"Mệnh Cung {ls.menh_cung.ten_can_chi} ({ls.menh_cung.nap_am}) · "
              f"Thân Cung {ls.than_cung.ten_can_chi} ({ls.than_cung.nap_am}) · "
              f"Thai Tức {ls.thai_tuc.ten_can_chi} ({ls.thai_tuc.nap_am})")
    md.append("")

    md.append("## 3. Ngũ hành - Vượng suy Nhật Chủ")
    md.append("")
    md.append("| Ngũ hành | Điểm khí | Tỷ trọng |")
    md.append("|---|---|---|")
    for e in ["Mộc", "Hỏa", "Thổ", "Kim", "Thủy"]:
        md.append(f"| {e} | {ls.diem_hanh.diem[e]:.2f} | {ls.diem_hanh.phan_tram[e]:.1f}% |")
    md.append("")
    md.append(f"- Hành vượng nhất: **{ls.diem_hanh.vuong_nhat}** · "
              f"Hành yếu nhất: **{ls.diem_hanh.nhuoc_nhat}** · "
              f"Hành thiếu: **{', '.join(ls.diem_hanh.thieu) if ls.diem_hanh.thieu else 'không thiếu hành nào'}**")
    md.append(f"- Nhật chủ **{STEMS[ls.nhat_chu]}** ({ls.cac_tru[2].ngu_hanh_can}) "
              f"ở Nguyệt lệnh {BRANCHES[ls.tu_tru.nguyet_lenh]} thuộc trạng thái "
              f"**{ls.vuong_suy.trang_thai_nguyet_lenh}**")
    md.append(f"- Điểm vượng suy: **{ls.vuong_suy.diem}/{ls.vuong_suy.diem_toi_da}** "
              f"= {ls.vuong_suy.ty_le * 100:.1f}% → **{ls.vuong_suy.ket_luan}**")
    md.append(f"- Đắc địa: {', '.join(ls.vuong_suy.dac_dia) or 'không'} · "
              f"Đắc thế: {', '.join(ls.vuong_suy.dac_the) or 'không'}")
    md.append("")
    md.append(f"**Hỷ Dụng Thần**: Dụng thần {'/'.join(ls.hy_dung.dung_than)} · "
              f"Hỷ thần {'/'.join(ls.hy_dung.hy_than)} · "
              f"Kỵ thần {'/'.join(ls.hy_dung.ky_than)}"
              + (f" · Nhàn thần {'/'.join(ls.hy_dung.nhan_than)}" if ls.hy_dung.nhan_than else ""))
    md.append("")
    md.append(f"> {ls.hy_dung.luan}")
    md.append("")
    md.append(f"**Điều hầu**: {ls.hy_dung.dieu_hau}")
    md.append("")
    for hanh in ls.hy_dung.dung_than[:2]:
        g = goi_y_hanh(hanh)
        md.append(f"- Ứng dụng hành **{hanh}**: {g['màu hợp']} · phương {g['phương hợp']} · "
                  f"số {g['số hợp']} · mùa {g['mùa vượng']} · {g['tạng phủ']}")
    md.append("")

    md.append("## 4. Cách Cục")
    md.append("")
    md.append(f"**{ls.cach_cuc.ten}** — {ls.cach_cuc.loai} — "
              f"{'thành cách' if ls.cach_cuc.thanh_cach else 'phá cách'} "
              f"(điểm chất lượng {ls.cach_cuc.diem_chat_luong}/100)")
    md.append("")
    md.append(f"- Căn cứ: {ls.cach_cuc.can_cu}")
    md.append(f"- {ls.cach_cuc.luan}")
    md.append(f"- Điều kỵ: {ls.cach_cuc.ky}")
    md.append("")

    md.append("## 5. Hợp - Xung - Hình - Hại - Phá")
    md.append("")
    if ls.tuong_quan:
        md.append("| Loại | Tính chất | Vị trí | Mô tả |")
        md.append("|---|---|---|---|")
        for x in ls.tuong_quan:
            md.append(f"| {x.loai} | {x.tinh} | {', '.join(x.cac_cung)} | {x.mo_ta} |")
        md.append("")
        for x in ls.tuong_quan:
            md.append(f"- **{x.loai} — {x.mo_ta}**: {x.luan}")
    else:
        md.append("Nguyên cục không có Hợp/Xung/Hình/Hại/Phá đáng kể.")
    md.append("")

    md.append("## 6. Thần Sát")
    md.append("")
    if ls.than_sat:
        md.append("| Sao | Tính | Vị trí | Chi |")
        md.append("|---|---|---|---|")
        for s in ls.than_sat:
            md.append(f"| {s.ten} | {s.tinh} | {s.vi_tri_text} | {', '.join(s.chi)} |")
        md.append("")
        for s in ls.than_sat:
            md.append(f"- **{s.ten}** ({s.vi_tri_text}): {s.luan}")
            md.append(f"  - _Căn cứ: {s.can_cu}_")
    else:
        md.append("Lá số không có Thần Sát đặc biệt trong bộ tra cứu.")
    md.append("")

    md.append("## 7. Đại Vận - Tiểu Vận - Lưu Niên")
    md.append("")
    md.append(f"- {ls.van_han.khoi_van.ly_do}")
    md.append(f"- {ls.van_han.khoi_van.mo_ta} (từ {ls.van_han.khoi_van.ngay_bat_dau.strftime('%d/%m/%Y')})")
    md.append(f"- Tuổi ta hiện tại: **{ls.van_han.tuoi_hien_tai}**")
    md.append("")
    md.append("| Vận | Can Chi | Tuổi | Năm | Thập Thần Can | Thập Thần Chi | Đánh giá |")
    md.append("|---|---|---|---|---|---|---|")
    for v in ls.van_han.dai_van:
        danh = danh_gia_van(v, ls.hy_dung.dung_than, ls.hy_dung.ky_than, ls.nhat_chu).split(" (")[0]
        md.append(f"| {v.so_thu_tu} | {v.ten} | {v.tuoi_bat_dau}-{v.tuoi_ket_thuc} | {v.giai_doan} | "
                  f"{v.thap_than_can} | {v.thap_than_chi} | {danh} |")
    md.append("")
    if ls.van_han.dai_van_hien_tai:
        v = ls.van_han.dai_van_hien_tai
        md.append(f"### Đại vận hiện tại: {v.nhan} ({v.giai_doan})")
        md.append("")
        md.append(danh_gia_van(v, ls.hy_dung.dung_than, ls.hy_dung.ky_than, ls.nhat_chu))
        tt = tuong_tac_van(v.can, v.chi, ls.tu_can, ls.tu_chi)
        md.append(f"- Tương tác với nguyên cục: {'; '.join(tt) if tt else 'không có Hợp/Xung/Hình/Hại trực tiếp'}")
        md.append("")
        md.append("| Lưu niên | Can Chi | Tương tác với nguyên cục |")
        md.append("|---|---|---|")
        for nam, c, z in luu_nien_trong_van(v):
            tt2 = tuong_tac_van(c, z, ls.tu_can, ls.tu_chi)
            md.append(f"| {nam} | {STEMS[c]} {BRANCHES[z]} | {'; '.join(tt2) or '—'} |")
        md.append("")

    md.append("## 8. Ghi chú kỹ thuật")
    md.append("")
    if ls.ghi_chu:
        for g in ls.ghi_chu:
            md.append(f"- {g}")
    else:
        md.append("- Không có cảnh báo đặc biệt.")
    md.append("- Trụ Năm/Tháng được xác định theo **thời khắc Tiết khí** (tính tới phút), "
              "không lấy theo mùng 1 âm lịch.")
    md.append("- Điểm vượng suy và Hỷ Dụng Thần tính theo phép Tử Bình truyền thống; "
              "phần luận giải AI dùng hệ Manh Phái (Thể-Dụng / Công-Thần) làm trọng tâm.")
    md.append("- Bát Tự chỉ là một hệ quy chiếu thống kê - biểu tượng; kết quả nên dùng "
              "để tham khảo và tự điều chỉnh, không thay thế quyết định chuyên môn.")
    return "\n".join(md)


# ---------------------------------------------------------------- prompt AI
def prompt_ngu_canh(ls: LaSo, knowledge_chunks: Optional[List[str]] = None,
                    gioi_han_ky_tu: int = 24000) -> str:
    """Khối ngữ cảnh 'số liệu đã tính sẵn' đưa cho model luận giải.

    Nguyên tắc: model KHÔNG phải tự tính can chi, thập thần, thần sát hay đại vận -
    mọi thứ đã được engine tính. Model chỉ làm phần *luận* (diễn giải con người).
    """
    phan: List[str] = []
    phan.append("### A. THÔNG TIN LẬP SỐ (đã tính sẵn bằng engine thiên văn, không cần tính lại)")
    t = ls.tu_tru
    am = t.am_lich
    phan.append(
        f"- Mệnh chủ: {ls.ten or '(không rõ)'} - Giới tính: {ls.gioi_tinh}\n"
        f"- Dương lịch (giờ đồng hồ): {ls.thoi_diem.gio_dong_ho_utc.strftime('%H:%M %d/%m/%Y')} UTC{'%+g' % ls.thoi_diem.mui_gio}\n"
        f"- Chân Thái Dương thời dùng để lập số: {ls.thoi_diem.gio_mat_troi_that_local.strftime('%H:%M %d/%m/%Y')}\n"
        f"- Âm lịch: {am[2]}/{am[1]}/{am[0]}{' (tháng nhuận)' if am[3] else ''} - {t.ngay_tuan}\n"
        f"- Nguyệt lệnh đang hành lệnh: Tiết {t.tiet_khi_ten} (bắt đầu {t.tiet_khi_dia_phuong.strftime('%H:%M %d/%m/%Y')})\n"
        f"- Nguyệt lệnh Địa Chi: {BRANCHES[t.nguyet_lenh]}\n"
        f"- BÁT TỰ: {ls.bat_tu}  ({ls.bat_tu_han})\n"
        f"- Nạp âm bản mệnh: {ls.nap_am_menh} - {ls.y_nghia_menh}\n"
        f"- Nhật Không: {BRANCHES[ls.nhat_khong[0]]} {BRANCHES[ls.nhat_khong[1]]}; "
        f"Niên Không: {BRANCHES[ls.nien_khong[0]]} {BRANCHES[ls.nien_khong[1]]}\n"
        f"- Thai Nguyên: {ls.thai_nguyen.ten_can_chi} ({ls.thai_nguyen.nap_am}); "
        f"Mệnh Cung: {ls.menh_cung.ten_can_chi} ({ls.menh_cung.nap_am}); "
        f"Thân Cung: {ls.than_cung.ten_can_chi} ({ls.than_cung.nap_am}); "
        f"Thai Tức: {ls.thai_tuc.ten_can_chi} ({ls.thai_tuc.nap_am})"
    )
    phan.append("")
    phan.append("### B. BẢNG TỨ TRỤ CHI TIẾT")
    phan.append(bang_la_so_text(ls))
    phan.append("")
    phan.append("### C. NGŨ HÀNH - VƯỢNG SUY - HỶ DỤNG")
    phan.append(
        f"- Khí ngũ hành: " + ", ".join(f"{e} {ls.diem_hanh.phan_tram[e]:.1f}%" for e in ["Mộc", "Hỏa", "Thổ", "Kim", "Thủy"])
        + f"\n- Thiếu: {', '.join(ls.diem_hanh.thieu) or 'không'}; vượng nhất {ls.diem_hanh.vuong_nhat}; yếu nhất {ls.diem_hanh.nhuoc_nhat}"
        f"\n- Nhật chủ {STEMS[ls.nhat_chu]} ở Nguyệt lệnh {BRANCHES[ls.tu_tru.nguyet_lenh]}: {ls.vuong_suy.trang_thai_nguyet_lenh}"
        f"\n- Điểm vượng suy {ls.vuong_suy.diem}/{ls.vuong_suy.diem_toi_da} = {ls.vuong_suy.ty_le * 100:.1f}% -> {ls.vuong_suy.ket_luan}"
        f"\n- Đắc địa: {', '.join(ls.vuong_suy.dac_dia) or 'không'}; Đắc thế: {', '.join(ls.vuong_suy.dac_the) or 'không'}"
        f"\n- Dụng thần {'/'.join(ls.hy_dung.dung_than)}; Hỷ thần {'/'.join(ls.hy_dung.hy_than)}; Kỵ thần {'/'.join(ls.hy_dung.ky_than)}"
        f"\n- {ls.hy_dung.luan}"
        f"\n- Điều hầu: {ls.hy_dung.dieu_hau}"
    )
    phan.append("")
    phan.append("### D. CÁCH CỤC")
    phan.append(
        f"- {ls.cach_cuc.ten} ({ls.cach_cuc.loai}, "
        f"{'thành cách' if ls.cach_cuc.thanh_cach else 'phá cách'}, "
        f"điểm {ls.cach_cuc.diem_chat_luong}/100)\n"
        f"- Căn cứ: {ls.cach_cuc.can_cu}\n- {ls.cach_cuc.luan}\n- Điều kỵ: {ls.cach_cuc.ky}"
    )
    phan.append("")
    phan.append("### E. HỢP - XUNG - HÌNH - HẠI - PHÁ TRONG NGUYÊN CỤC")
    if ls.tuong_quan:
        for x in ls.tuong_quan:
            phan.append(f"- [{x.tinh}] {x.loai}: {x.mo_ta}. {x.luan}")
    else:
        phan.append("- Không có Hợp/Xung/Hình/Hại/Phá đáng kể.")
    phan.append("")
    phan.append("### F. THẦN SÁT")
    if ls.than_sat:
        for s in ls.than_sat:
            phan.append(f"- [{s.tinh}] {s.ten} tại {s.vi_tri_text} ({', '.join(s.chi)}): {s.luan}")
    else:
        phan.append("- Không có Thần Sát đặc biệt.")
    phan.append("")
    phan.append("### G. ĐẠI VẬN - LƯU NIÊN")
    phan.append(bang_van_han_text(ls))

    if knowledge_chunks:
        phan.append("")
        phan.append("### H. TRÍCH ĐOẠN TÀI LIỆU MANH PHÁI LIÊN QUAN (tra cứu tự động)")
        for i, k in enumerate(knowledge_chunks, 1):
            phan.append(f"--- Trích đoạn {i} ---\n{k}")

    text = "\n".join(phan)
    if len(text) > gioi_han_ky_tu:
        text = text[:gioi_han_ky_tu] + "\n...(đã cắt bớt phần cuối để vừa ngữ cảnh)"
    return text


def bao_cao_ngan(ls: LaSo) -> str:
    """Tóm tắt 1 màn hình - dùng cho card kết quả nhanh."""
    v = ls.van_han.dai_van_hien_tai
    return (
        f"**{ls.bat_tu}** ({ls.bat_tu_han}) · Nhật chủ {STEMS[ls.nhat_chu]}"
        f" ({ls.cac_tru[2].ngu_hanh_can}) · Nạp âm {ls.nap_am_menh}\n\n"
        f"- Cách cục: **{ls.cach_cuc.ten}** ({'thành cách' if ls.cach_cuc.thanh_cach else 'phá cách'})\n"
        f"- Vượng suy: **{ls.vuong_suy.ket_luan}** ({ls.vuong_suy.ty_le * 100:.0f}%)\n"
        f"- Dụng thần: **{'/'.join(ls.hy_dung.dung_than)}** · Kỵ: {'/'.join(ls.hy_dung.ky_than)}\n"
        f"- Thần sát: {tom_tat_than_sat(ls.than_sat)}\n"
        f"- Đại vận hiện tại: **{v.nhan if v else 'chưa khởi vận'}**"
        + (f" · Tuổi ta {ls.van_han.tuoi_hien_tai}" if v else "")
    )
