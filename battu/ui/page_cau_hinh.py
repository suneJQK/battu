"""Trang 5 - Cấu hình model, system prompt, API key."""

from __future__ import annotations

import os

import streamlit as st

from battu.ai import MODEL_KHUYẾN_NGHỊ, SYSTEM_PROMPT_MẶC_ĐỊNH, lấy_api_key, tải_system_prompt

from .state import lấy_state, đường_dẫn


def render():
    state = lấy_state()
    st.markdown("### ⚙️ Cấu hình")

    tab1, tab2, tab3 = st.tabs(["Model & API", "System Prompt", "Về hệ thống"])

    with tab1:
        api_key = lấy_api_key()
        if api_key:
            st.success(f"✅ Đã tìm thấy `GEMINI_API_KEY` (…{api_key[-4:]})")
            st.caption("Nguồn: biến môi trường hoặc Streamlit Secrets.")
        else:
            st.error("❌ Chưa có `GEMINI_API_KEY`.")
            st.markdown(
                """**Cách khai báo**

1. Biến môi trường (khuyên dùng khi chạy local):
```bash
export GEMINI_API_KEY="..."
streamlit run run.py
```
2. Streamlit Cloud / Community Cloud — tạo `.streamlit/secrets.toml`:
```toml
GEMINI_API_KEY = "..."
```
3. Lấy key tại https://aistudio.google.com/apikey
"""
            )
        key_nhập = st.text_input("Hoặc dán API key chỉ cho phiên này (không lưu ra đĩa)",
                                 type="password")
        if key_nhập:
            os.environ["GEMINI_API_KEY"] = key_nhập.strip()
            st.success("Đã ghi vào phiên hiện tại.")

        state.model = st.selectbox(
            "Model Gemini",
            MODEL_KHUYẾN_NGHỊ + ["(nhập tên model khác)"],
            index=MODEL_KHUYẾN_NGHỊ.index(state.model) if state.model in MODEL_KHUYẾN_NGHỊ else 0,
        )
        if state.model == "(nhập tên model khác)":
            state.model = st.text_input("Tên model", value="gemini-2.5-pro")
        state.temperature = st.slider("Temperature", 0.0, 1.0, state.temperature, step=0.05,
                                      help="Thấp = bám sát số liệu, cao = bay bổng hơn.")
        st.caption(
            "Gợi ý: `gemini-2.5-flash` cho tốc độ/chi phí tốt; `gemini-2.5-pro` khi cần "
            "luận sâu và dài. Tên model phải có trong danh sách model mà API key của bạn truy cập được."
        )

    with tab2:
        mặc_định_file = đường_dẫn("data", "system_prompt.txt")
        có_file = os.path.exists(mặc_định_file)
        st.caption(f"File system prompt: `{mặc_định_file}` — {'có' if có_file else 'không có, sẽ dùng prompt tích hợp'}")
        if có_file:
            nội_dung_file = tải_system_prompt(mặc_định_file)
            st.markdown(f"**Độ dài prompt trong file**: {len(nội_dung_file):,} ký tự")
            with st.expander("Xem system prompt hiện tại"):
                st.text_area("", value=nội_dung_file, height=420, label_visibility="collapsed")
            if not state.system_prompt:
                state.system_prompt = nội_dung_file
        mới = st.text_area("Chỉnh sửa system prompt (để trống = dùng mặc định)",
                           value=state.system_prompt, height=320)
        state.system_prompt = mới.strip()
        if st.button("↩️ Khôi phục prompt tích hợp"):
            state.system_prompt = SYSTEM_PROMPT_MẶC_ĐỊNH
            st.rerun()

    with tab3:
        from battu import __version__
        from battu.calendar import HAS_SXTWL
        from battu.knowledge import NGUỒN_THAM_KHẢO, nạp_kho

        kho = nạp_kho()
        st.markdown(f"**batthu** v{__version__} — engine Bát Tự (Tứ Trụ)")
        st.markdown(
            f"""| Thành phần | Trạng thái |
|---|---|
| Lịch pháp `sxtwl` | {'✅ đang dùng (độ chính xác thiên văn)' if HAS_SXTWL else '⚠️ chưa cài — dùng thuật toán Meeus dự phòng'} |
| Kho tri thức | {kho.số_mục} mục / {kho.tổng_ký_tự:,} ký tự ({kho.nguồn or 'chưa có'}) |
| System prompt | {len(state.system_prompt or SYSTEM_PROMPT_MẶC_ĐỊNH):,} ký tự |
| Model | `{state.model}` |
"""
        )
        st.markdown("**Nguồn tham khảo**")
        for tên, tg, mô in NGUỒN_THAM_KHẢO:
            st.markdown(f"- **{tên}** — _{tg}_. {mô}")
        st.info(
            "Bát Tự là một hệ quy chiếu biểu tượng - thống kê hình thành trong văn hoá "
            "Đông Á. Kết quả dùng để tham khảo, tự soi chiếu và điều chỉnh hành vi; "
            "không thay thế tư vấn y khoa, pháp lý hay tài chính chuyên nghiệp."
        )
