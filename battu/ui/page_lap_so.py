"""Trang 1 - Lập lá số Bát Tự."""

from __future__ import annotations

import io
from datetime import datetime, time as dtime

import pandas as pd
import streamlit as st

from battu.chart import lap_la_so
from battu.constants import BRANCHES, STEMS, THANH_PHO
from battu.report import bao_cao_markdown, bao_cao_ngan
from battu.strength import goi_y_hanh

from .state import lấy_state


def _css():
    st.markdown(
        """
        <style>
        .battu-hero{background:linear-gradient(120deg,#2b1a12,#5a2f1c 55%,#8a4a22);
            padding:18px 22px;border-radius:14px;color:#fff7ec;margin-bottom:14px}
        .battu-hero h2{margin:0 0 4px 0;color:#ffd9a8}
        .battu-hero p{margin:0;opacity:.92}
        div[data-testid="stMetric"]{background:#fff8ef;border:1px solid #e6cfae;
            border-radius:10px;padding:10px}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render():
    _css()
    state = lấy_state()

    st.markdown(
        """<div class="battu-hero">
        <h2>🀄 Lập Lá Số Bát Tự (Tứ Trụ)</h2>
        <p>Engine thiên văn tự tính Tứ Trụ theo <b>thời khắc Tiết khí</b> (tới phút),
        quy <b>chân Thái Dương thời</b> theo nơi sinh, rồi suy ra Tàng Can, Thập Thần,
        Nạp Âm, Thập Nhị Trường Sinh, Thần Sát, Cách Cục, Hỷ Dụng và Đại Vận.</p>
        </div>""",
        unsafe_allow_html=True,
    )

    with st.form("form_lap_so"):
        c1, c2, c3 = st.columns([2, 1, 1])
        with c1:
            tên = st.text_input("Họ tên mệnh chủ", value=state.lá_số.ten if state.lá_số else "")
            nơi = st.selectbox("Nơi sinh (để hiệu chỉnh giờ Mặt Trời)", list(THANH_PHO.keys()), index=0)
        with c2:
            ngày_sinh = st.date_input("Ngày sinh (Dương lịch)", value=datetime(1990, 5, 15).date(),
                                      min_value=datetime(1901, 1, 1).date(),
                                      max_value=datetime(2099, 12, 31).date())
            giờ_sinh = st.time_input("Giờ sinh (giờ đồng hồ)", value=dtime(10, 30))
        with c3:
            gt = st.radio("Giới tính", ["nam", "nữ"], index=0, horizontal=True)
            phút_lệch = st.number_input("Kinh độ tuỳ chỉnh (để trống = theo thành phố)",
                                        value=0.0, step=0.01, format="%.2f")
            dùng_kd = st.checkbox("Dùng kinh độ tuỳ chỉnh", value=False)

        o1, o2 = st.columns(2)
        with o1:
            dùng_gtmt = st.checkbox("Quy chân Thái Dương thời", value=True,
                                    help="Khuyến nghị BẬT. Tắt đi nếu bạn muốn dùng nguyên giờ trên giấy khai sinh.")
        with o2:
            vãn_tý = st.checkbox("23:00-23:59 đổi sang ngày hôm sau", value=False,
                                 help="Bật = quy ước 'vãn Tý đổi nhật'. Tắt = giữ trụ Ngày, chỉ đổi can giờ.")

        nộp = st.form_submit_button("🀄 Lập lá số", type="primary", width='stretch')

    if not nộp:
        if state.lá_số is None:
            st.info("Nhập thông tin rồi bấm **Lập lá số**. Mọi phép tính đều chạy "
                    "cục bộ trong engine, không cần API key.")
        else:
            _hiển_thị(state)
        return

    kd, vĩ_độ, múi = THANH_PHO[nơi]
    if dùng_kd and kd is not None:
        kd = float(phút_lệch)
    try:
        ls = lap_la_so(
            ngày_sinh.year, ngày_sinh.month, ngày_sinh.day,
            giờ_sinh.hour, giờ_sinh.minute, gt,
            kinh_do=kd, mui_gio=múi, ten=tên,
            dung_gio_mat_troi=dùng_gtmt and kd is not None,
            ty_som_doi_ngay=vãn_tý,
        )
    except Exception as e:
        st.error(f"Không lập được lá số: {e}")
        return

    state.lá_số = ls
    state.báo_cáo = bao_cao_markdown(ls)
    state.bài_luận = ""
    _hiển_thị(state)


def _hiển_thị(state):
    ls = state.lá_số
    t = ls.tu_tru
    am = t.am_lich

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Bát tự", ls.bat_tu_han, ls.bat_tu, delta_color="off")
    k2.metric("Nhật chủ", f"{STEMS[ls.nhat_chu]} ({ls.cac_tru[2].ngu_hanh_can})",
              ls.vuong_suy.trang_thai_nguyet_lenh + " ở Nguyệt lệnh")
    k3.metric("Cách cục", ls.cach_cuc.ten,
              "thành cách" if ls.cach_cuc.thanh_cach else "phá cách")
    k4.metric("Vượng suy", f"{ls.vuong_suy.ty_le * 100:.0f}%", ls.vuong_suy.ket_luan.split(" (")[0])
    k5.metric("Dụng thần", "/".join(ls.hy_dung.dung_than), "Kỵ: " + "/".join(ls.hy_dung.ky_than))

    st.markdown("---")
    st.subheader("📋 Bảng Tứ Trụ")

    hàng = [
        ("Trụ", lambda x: {"năm": "Trụ Năm", "tháng": "Trụ Tháng", "ngày": "Trụ Ngày", "giờ": "Trụ Giờ"}[x.cung]),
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
        ("Trường Sinh (Nhật chủ)", lambda x: x.thap_nhi_truong_sinh),
        ("Trường Sinh (tự toạ)", lambda x: x.tu_toa_truong_sinh),
        ("Nạp Âm", lambda x: x.nap_am),
        ("Không Vong", lambda x: "☒ có" if x.khong_vong else "—"),
        ("Thần Sát", lambda x: ", ".join(x.than_sat) or "—"),
    ]
    df = pd.DataFrame(
        {nhãn: [fn(x) for x in ls.cac_tru] for nhãn, fn in hàng}
    ).set_index("Trụ").T
    st.dataframe(df, width='stretch', height=520)

    st.caption(
        "**Cung vị** — "
        + " · ".join(f"**{c.title()}**: {x.y_nghia}" for c, x in zip(["năm", "tháng", "ngày", "giờ"], ls.cac_tru))
    )

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
        ["Thông tin lịch", "Ngũ hành & Hỷ Dụng", "Cách Cục", "Hợp-Xung-Hình-Hại", "Thần Sát", "Đại Vận"]
    )

    with tab1:
        d1, d2 = st.columns(2)
        with d1:
            st.markdown(
                f"""| Mục | Giá trị |
|---|---|
| Dương lịch (giờ đồng hồ) | {ls.thoi_diem.gio_dong_ho_utc.strftime('%H:%M %d/%m/%Y')} UTC{ls.thoi_diem.mui_gio:+g} |
| **Chân Thái Dương thời** | **{ls.thoi_diem.gio_mat_troi_that_local.strftime('%H:%M %d/%m/%Y')}** |
| Hiệu chỉnh | {ls.thoi_diem.hieu_chinh_phut:+.1f} phút (kinh độ {ls.thoi_diem.kinh_do}) |
| Âm lịch | {am[2]}/{am[1]}/{am[0]}{' (nhuận)' if am[3] else ''} — {t.ngay_tuan} |
| Nguyệt lệnh | {BRANCHES[t.nguyet_lenh]} — Tiết **{t.tiet_khi_ten}** ({t.tiet_khi_dia_phuong.strftime('%H:%M %d/%m/%Y')}) |
| Tiết kế tiếp | {t.tiet_sau[0] if t.tiet_sau else '—'} |
| Nhật Không | {BRANCHES[ls.nhat_khong[0]]} {BRANCHES[ls.nhat_khong[1]]} |
| Niên Không | {BRANCHES[ls.nien_khong[0]]} {BRANCHES[ls.nien_khong[1]]} |
| Nạp âm bản mệnh | **{ls.nap_am_menh}** |
"""
            )
        with d2:
            st.markdown(
                f"""| Cung phụ | Can chi | Nạp âm |
|---|---|---|
| Thai Nguyên | {ls.thai_nguyen.ten_can_chi} | {ls.thai_nguyen.nap_am} |
| Mệnh Cung | {ls.menh_cung.ten_can_chi} | {ls.menh_cung.nap_am} |
| Thân Cung | {ls.than_cung.ten_can_chi} | {ls.than_cung.nap_am} |
| Thai Tức | {ls.thai_tuc.ten_can_chi} | {ls.thai_tuc.nap_am} |

**Ý nghĩa nạp âm bản mệnh**: {ls.y_nghia_menh}
"""
            )
        if ls.ghi_chu:
            st.warning("\n".join(f"- {g}" for g in ls.ghi_chu))

    with tab2:
        dfh = pd.DataFrame(
            {"Ngũ hành": ["Mộc", "Hỏa", "Thổ", "Kim", "Thủy"]}
        )
        dfh["Điểm khí"] = [ls.diem_hanh.diem[e] for e in dfh["Ngũ hành"]]
        dfh["Tỷ trọng %"] = [ls.diem_hanh.phan_tram[e] for e in dfh["Ngũ hành"]]
        dfh = dfh.set_index("Ngũ hành")
        c1, c2 = st.columns([3, 2])
        with c1:
            st.bar_chart(dfh["Tỷ trọng %"])
        with c2:
            st.dataframe(dfh.style.format({"Điểm khí": "{:.2f}", "Tỷ trọng %": "{:.1f}"}),
                         width='stretch', height=230)
            st.caption(
                f"Vượng nhất: **{ls.diem_hanh.vuong_nhat}** · Yếu nhất: **{ls.diem_hanh.nhuoc_nhat}** · "
                f"Thiếu: **{', '.join(ls.diem_hanh.thieu) or 'không'}**"
            )
        st.markdown(f"**{ls.vuong_suy.ket_luan}** — điểm {ls.vuong_suy.diem}/{ls.vuong_suy.diem_toi_da} "
                    f"= {ls.vuong_suy.ty_le * 100:.1f}%")
        for dòng in ls.vuong_suy.chi_tiet:
            st.markdown(f"- {dòng}")
        st.markdown("---")
        st.markdown(
            f"**Dụng thần**: {' / '.join(ls.hy_dung.dung_than)} · "
            f"**Hỷ thần**: {' / '.join(ls.hy_dung.hy_than)} · "
            f"**Kỵ thần**: {' / '.join(ls.hy_dung.ky_than)}"
            + (f" · **Nhàn thần**: {' / '.join(ls.hy_dung.nhan_than)}" if ls.hy_dung.nhan_than else "")
        )
        st.info(ls.hy_dung.luan)
        st.success("**Điều hầu**: " + ls.hy_dung.dieu_hau)
        for hanh in ls.hy_dung.dung_than[:2]:
            g = goi_y_hanh(hanh)
            st.markdown(
                f"- **{hanh}** → {g['màu hợp']} · phương {g['phương hợp']} · số {g['số hợp']}"
                f" · mùa {g['mùa vượng']} · {g['tạng phủ']}"
            )
        st.caption("Điểm vượng suy theo phép Tử Bình truyền thống (đắc lệnh - đắc địa - đắc thế). "
                   "Hệ Manh Phái dùng ở phần AI lấy Thể-Dụng/Công-Thần làm gốc, nên đây là góc nhìn tham chiếu.")

    with tab3:
        st.markdown(f"### {ls.cach_cuc.ten}")
        c1, c2 = st.columns([1, 4])
        c1.metric("Loại", ls.cach_cuc.loai)
        c2.metric("Chất lượng cách", f"{ls.cach_cuc.diem_chat_luong}/100",
                  "thành cách" if ls.cach_cuc.thanh_cach else "phá cách")
        st.markdown(f"**Căn cứ**: {ls.cach_cuc.can_cu}")
        st.write(ls.cach_cuc.luan)
        st.warning("**Điều kỵ**: " + ls.cach_cuc.ky)

    with tab4:
        if ls.tuong_quan:
            dft = pd.DataFrame(
                [{"Loại": x.loai, "Tính": x.tinh, "Vị trí": ", ".join(x.cac_cung), "Mô tả": x.mo_ta}
                 for x in ls.tuong_quan]
            )
            st.dataframe(dft, width='stretch', hide_index=True)
            st.markdown("---")
            for x in ls.tuong_quan:
                st.markdown(f"**{x.loai} — {x.mo_ta}**")
                st.caption(x.luan)
        else:
            st.info("Nguyên cục không có Hợp/Xung/Hình/Hại/Phá đáng kể.")

    with tab5:
        if ls.than_sat:
            dfs = pd.DataFrame(
                [{"Sao": s.ten, "Tính": s.tinh, "Vị trí": s.vi_tri_text, "Chi": ", ".join(s.chi)}
                 for s in ls.than_sat]
            )
            st.dataframe(dfs, width='stretch', hide_index=True)
            st.markdown("---")
            for s in ls.than_sat:
                icon = {"cát": "🟢", "hung": "🔴", "trung": "⚪"}[s.tinh]
                st.markdown(f"{icon} **{s.ten}** — _{s.vi_tri_text}_")
                st.write(s.luan)
                st.caption("Căn cứ: " + s.can_cu)
        else:
            st.info("Lá số không có Thần Sát đặc biệt trong bộ tra cứu.")

    with tab6:
        st.caption(ls.van_han.khoi_van.ly_do)
        st.info(ls.van_han.khoi_van.mo_ta + f" — từ {ls.van_han.khoi_van.ngay_bat_dau.strftime('%d/%m/%Y')}"
                f" · Tuổi ta hiện tại: **{ls.van_han.tuoi_hien_tai}**")
        from battu.luck import danh_gia_van

        rows = []
        for v in ls.van_han.dai_van:
            rows.append({
                "Vận": v.so_thu_tu, "Can chi": v.ten,
                "Tuổi": f"{v.tuoi_bat_dau}-{v.tuoi_ket_thuc}", "Năm": v.giai_doan,
                "Thập Thần Can": v.thap_than_can, "Thập Thần Chi": v.thap_than_chi,
                "Đánh giá": danh_gia_van(v, ls.hy_dung.dung_than, ls.hy_dung.ky_than, ls.nhat_chu).split(" (")[0],
                "Hiện tại": "👉" if ls.van_han.dai_van_hien_tai and v.so_thu_tu == ls.van_han.dai_van_hien_tai.so_thu_tu else "",
            })
        st.dataframe(pd.DataFrame(rows), width='stretch', hide_index=True)

        if ls.van_han.dai_van_hien_tai:
            from battu.luck import luu_nien_trong_van, tuong_tac_van

            v = ls.van_han.dai_van_hien_tai
            st.markdown(f"#### 👉 Đại vận hiện tại: {v.nhan} ({v.giai_doan})")
            st.write(danh_gia_van(v, ls.hy_dung.dung_than, ls.hy_dung.ky_than, ls.nhat_chu))
            tt = tuong_tac_van(v.can, v.chi, ls.tu_can, ls.tu_chi)
            st.markdown("**Tương tác với nguyên cục**: " + ("; ".join(tt) if tt else "không có Hợp/Xung/Hình/Hại trực tiếp"))

            ln = ls.van_han.luu_nien_nay
            if ln:
                st.markdown(f"**Lưu niên {ln[0]}**: {STEMS[ln[1]]} {BRANCHES[ln[2]]}")
                tt2 = tuong_tac_van(ln[1], ln[2], ls.tu_can, ls.tu_chi)
                st.markdown("Tương tác: " + ("; ".join(tt2) if tt2 else "—"))
                tv = [x for x in ls.van_han.tieu_van if x.nam == ln[0]]
                if tv:
                    st.markdown(f"Tiểu vận: **{tv[0].ten}**")

            st.markdown("**10 Lưu niên của đại vận này**")
            rows2 = []
            for nam, c, z in luu_nien_trong_van(v):
                rows2.append({
                    "Năm": nam, "Can chi": f"{STEMS[c]} {BRANCHES[z]}",
                    "Tương tác với nguyên cục": "; ".join(tuong_tac_van(c, z, ls.tu_can, ls.tu_chi)) or "—",
                })
            st.dataframe(pd.DataFrame(rows2), width='stretch', hide_index=True)

    st.markdown("---")
    st.subheader("📄 Báo cáo & xuất file")
    if not state.báo_cáo:
        state.báo_cáo = bao_cao_markdown(ls)
    with st.expander("Xem toàn bộ báo cáo Markdown", expanded=False):
        st.markdown(state.báo_cáo)
    c1, c2 = st.columns(2)
    c1.download_button(
        "⬇️ Tải báo cáo (.md)", state.báo_cáo.encode("utf-8"),
        file_name=f"batu_{ls.bat_tu_han.replace(' ', '')}.md", mime="text/markdown",
        width='stretch',
    )
    c2.download_button(
        "⬇️ Tải dữ liệu thô cho AI (.txt)",
        _prompt_text(ls).encode("utf-8"),
        file_name=f"batu_{ls.bat_tu_han.replace(' ', '')}_data.txt", mime="text/plain",
        width='stretch',
    )
    st.success("Đã lập xong lá số. Chuyển sang tab **Luận giải AI** để Đại sư luận số.")


def _prompt_text(ls) -> str:
    from battu.report import prompt_ngu_canh

    return prompt_ngu_canh(ls)
