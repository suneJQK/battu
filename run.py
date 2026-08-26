#!/usr/bin/env python3
"""Hệ Thống Luận Giải Bát Tự (Tứ Trụ) - giao diện Streamlit.

Chạy:  streamlit run run.py
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st  # noqa: E402

from battu import __version__  # noqa: E402
from battu.ui import (  # noqa: E402
    page_cau_hinh,
    page_lap_so,
    page_luan_giai,
    page_nhap_anh,
    page_tra_cuu,
)
from battu.ui.state import lấy_state  # noqa: E402

st.set_page_config(
    page_title="Bát Tự Tứ Trụ — Hệ thống luận giải chuyên nghiệp",
    page_icon="🀄",
    layout="wide",
    initial_sidebar_state="expanded",
)

TRANG = {
    "🀄 Lập lá số": page_lap_so,
    "🧠 Luận giải AI": page_luan_giai,
    "📸 Nhập lá số từ ảnh": page_nhap_anh,
    "📚 Tra cứu & thuật ngữ": page_tra_cuu,
    "⚙️ Cấu hình": page_cau_hinh,
}

with st.sidebar:
    st.markdown("## 🀄 Bát Tự Tứ Trụ")
    st.caption(f"Engine v{__version__} — lập số thiên văn + luận giải Manh Phái")
    chọn = st.radio("Chức năng", list(TRANG.keys()), label_visibility="collapsed")
    st.markdown("---")
    state = lấy_state()
    if state.lá_số is not None:
        st.markdown("**Lá số hiện tại**")
        st.markdown(f"`{state.lá_số.bat_tu_han}`")
        st.caption(state.lá_số.bat_tu)
        st.caption(f"Nhật chủ {state.lá_số.bat_tu.split()[4]} · {state.lá_số.cach_cuc.ten}")
    else:
        st.caption("Chưa có lá số nào.")
    st.markdown("---")
    st.caption(
        "Bát Tự là hệ quy chiếu biểu tượng của văn hoá Đông Á — dùng để tham khảo "
        "và tự soi chiếu, không thay thế tư vấn chuyên môn."
    )

st.title("🀄 Hệ Thống Luận Giải Bát Tự Tứ Trụ")
TRANG[chọn].render()
