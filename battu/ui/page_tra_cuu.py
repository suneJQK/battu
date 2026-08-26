"""Trang 3 - Tra cứu tri thức & bảng thuật ngữ."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from battu.constants import BRANCHES, HIDDEN_STEMS, NAP_AM, NAP_AM_NGHIA, STEMS, TWELVE_STAGES
from battu.knowledge import BẢNG_THUẬT_NGỮ, NGUỒN_THAM_KHẢO, nạp_kho, truy_hồi
from battu.shensha import LUAN_THAN_SAT
from battu.ten_god import MO_TA_THAP_THAN

from .state import lấy_state


def render():
    state = lấy_state()
    tab_kb, tab_tn, tab_tt, tab_bang, tab_nguon = st.tabs(
        ["📚 Sách Manh Phái", "📖 Thập Thần", "✨ Thần Sát", "🀄 Bảng tra can chi", "🔗 Nguồn tham khảo"]
    )

    with tab_kb:
        kho = nạp_kho()
        if not kho.các_mục:
            st.warning(f"Chưa có dữ liệu: {kho.lỗi or 'thiếu output_data/*.jsonl'}")
        else:
            st.caption(f"Nguồn: `{kho.nguồn}` · {kho.số_mục} mục · {kho.tổng_ký_tự:,} ký tự")
            q = st.text_input("Tìm trong sách (từ khoá hoặc tên tiết)", value="",
                              placeholder="ví dụ: hôn nhân, lấy tài, thể dụng, cung vị...")
            k = st.slider("Số kết quả", 1, 10, 5)
            if q.strip():
                kết = truy_hồi(kho, q.strip().split(), top_k=k, tối_đa_ký_tự_mỗi_mục=20000)
                st.caption(f"Tìm thấy {len(kết)} mục liên quan")
                for m in kết:
                    with st.expander(f"{m.chương} — {m.tiêu_đề} ({m.độ_dài:,} ký tự)"):
                        st.markdown(m.nội_dung)
            else:
                st.markdown("**Mục lục toàn bộ kho tri thức**")
                df = pd.DataFrame(
                    [{"Chương": m.chương, "Tiết": m.tiêu_đề, "Độ dài": m.độ_dài} for m in kho.các_mục]
                )
                st.dataframe(df, width='stretch', hide_index=True, height=480)

    with tab_tn:
        st.markdown("### Mười Thập Thần")
        for tên, mô in MO_TA_THAP_THAN.items():
            st.markdown(f"**{tên}**")
            st.write(mô)

    with tab_tt:
        st.markdown("### Thần Sát - ý nghĩa và cách tra")
        for tên, (tính, luận, căn_cứ) in LUAN_THAN_SAT.items():
            icon = {"cát": "🟢", "hung": "🔴", "trung": "⚪"}[tính]
            st.markdown(f"{icon} **{tên}** — _{tính}_")
            st.write(luận)
            st.caption("Cách tra: " + căn_cứ)

    with tab_bang:
        st.markdown("### Tàng Can của 12 Địa Chi")
        rows = []
        for i, chi in enumerate(BRANCHES):
            hs = HIDDEN_STEMS[i]
            rows.append({
                "Địa Chi": chi,
                "Bản khí": STEMS[hs[0]],
                "Trung khí": STEMS[hs[1]] if len(hs) > 1 else "—",
                "Dư khí": STEMS[hs[2]] if len(hs) > 2 else "—",
            })
        st.dataframe(pd.DataFrame(rows), width='stretch', hide_index=True)

        st.markdown("### Thập Nhị Trường Sinh")
        st.write(" · ".join(TWELVE_STAGES))
        st.caption("Dương Can đi thuận, Âm Can đi nghịch. Giáp Trường Sinh tại Hợi, "
                   "Ất Trường Sinh tại Ngọ, Bính Mậu tại Dần, Đinh Kỷ tại Dậu, "
                   "Canh tại Tỵ, Tân tại Tý, Nhâm tại Thân, Quý tại Mão.")

        st.markdown("### 60 Nạp Âm")
        rows2 = []
        for i in range(60):
            can = i % 10
            chi = i % 12
            rows2.append({
                "Can chi": f"{STEMS[can]} {BRANCHES[chi]}",
                "Nạp Âm": NAP_AM[i // 2],
            })
        df = pd.DataFrame(rows2)
        df["Ý nghĩa"] = df["Nạp Âm"].map(NAP_AM_NGHIA)
        st.dataframe(df, width='stretch', hide_index=True, height=520)

    with tab_nguon:
        st.markdown("### Nguồn tham khảo của engine và bộ luận giải")
        for tên, tác_giả, mô in NGUỒN_THAM_KHẢO:
            st.markdown(f"**{tên}** — _{tác_giả}_")
            st.write(mô)
        st.markdown("---")
        st.markdown("### Bảng thuật ngữ")
        q = st.text_input("Tra thuật ngữ", value="", placeholder="ví dụ: Tố Công, Thể Dụng, Nguyệt Lệnh...")
        if q.strip():
            khớp = {k: v for k, v in BẢNG_THUẬT_NGỮ.items() if q.strip().lower() in k.lower()}
            if khớp:
                for k, v in khớp.items():
                    st.markdown(f"**{k}** — {v}")
            else:
                st.info("Không tìm thấy thuật ngữ này.")
        else:
            for k, v in BẢNG_THUẬT_NGỮ.items():
                st.markdown(f"**{k}** — {v}")
