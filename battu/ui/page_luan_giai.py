"""Trang 2 - Luận giải AI (Đại sư Manh Phái)."""

from __future__ import annotations

import streamlit as st

from battu.ai import MODEL_KHUYẾN_NGHỊ, dựng_prompt, lấy_api_key, luận_giải, CauHinhAI
from battu.constants import STEMS, BRANCHES
from battu.knowledge import nạp_kho
from battu.report import bao_cao_ngan
from battu.tts import DANH_SÁCH_GIỌNG, tạo_audio

from .state import lấy_state

CÂU_HỎI_MẪU = [
    "Luận tổng quan toàn bộ lá số.",
    "Tập trung luận công danh - sự nghiệp: nghề nào hợp, khi nào phát?",
    "Luận hôn nhân và gia đạo: nên kết hôn năm nào, rủi ro ở đâu?",
    "Luận tài lộc: cách kiếm tiền, cách giữ tiền, quy mô tài sản.",
    "Luận sức khỏe và những năm cần đặc biệt cẩn thận.",
    "Luận 3 đại vận gần nhất, chỉ rõ ứng kỳ từng năm.",
]


def render():
    state = lấy_state()
    ls = state.lá_số
    if ls is None:
        st.warning("Chưa có lá số. Hãy sang tab **Lập lá số** để lập trước.")
        return

    api_key = lấy_api_key()

    st.markdown("### 🧠 Đại sư luận giải")
    st.caption(bao_cao_ngan(ls))

    c1, c2 = st.columns([2, 1])
    with c1:
        mẫu = st.selectbox("Câu hỏi mẫu", ["(tự nhập)"] + CÂU_HỎI_MẪU, index=0)
        câu_hỏi = st.text_area(
            "Yêu cầu luận giải",
            value="" if mẫu == "(tự nhập)" else mẫu,
            height=110,
            placeholder="Ví dụ: Luận công danh, tài lộc, hôn nhân và các vận hạn lớn...",
        )
    with c2:
        if not api_key:
            st.error("❌ Chưa có `GEMINI_API_KEY`. Khai báo ở tab **Cấu hình** hoặc biến môi trường.")
        else:
            st.success(f"✅ API key sẵn sàng · model `{state.model}`")
        kho = nạp_kho()
        st.caption(
            f"📚 Kho tri thức: **{kho.số_mục}** mục / {kho.tổng_ký_tự:,} ký tự"
            f" ({kho.nguồn or 'chưa có'})"
        )
        state.dùng_knowledge = st.checkbox(
            "Tra cứu tự động trong sách Manh Phái", value=state.dùng_knowledge,
            help="Engine sẽ tự chọn các tiết sách liên quan tới Thập Thần / Thần Sát / chủ đề bạn hỏi và đưa vào ngữ cảnh.",
        )
        state.top_k_knowledge = st.slider("Số tiết sách đưa vào ngữ cảnh", 1, 8, state.top_k_knowledge)

    with st.expander("🔎 Xem trước prompt sẽ gửi cho model (số liệu engine + tài liệu)", expanded=False):
        try:
            prompt = dựng_prompt(
                ls, câu_hỏi,
                CauHinhAI(model=state.model, temperature=state.temperature,
                          dùng_knowledge=state.dùng_knowledge, top_k_knowledge=state.top_k_knowledge),
            )
            st.code(prompt[:60000], language="markdown")
            st.caption(f"Độ dài prompt: {len(prompt):,} ký tự")
        except Exception as e:
            st.error(f"Không dựng được prompt: {e}")

    b1, b2 = st.columns([1, 3])
    chạy = b1.button("🚀 Luận giải", type="primary", width='stretch', disabled=not api_key)

    if chạy:
        with st.spinner("Đại sư đang soi lá số và tra cứu tri thức..."):
            try:
                state.bài_luận = luận_giải(
                    ls, câu_hỏi,
                    CauHinhAI(api_key=api_key, model=state.model, temperature=state.temperature,
                              system_prompt=state.system_prompt, dùng_knowledge=state.dùng_knowledge,
                              top_k_knowledge=state.top_k_knowledge),
                )
                st.toast("Đã luận giải xong")
            except Exception as e:
                st.error(f"Lỗi khi gọi model: {e}")
                return

    if state.bài_luận:
        st.markdown("---")
        st.markdown("### 📜 BÀI LUẬN GIẢI")
        st.markdown(state.bài_luận)

        st.download_button(
            "⬇️ Tải bài luận (.md)", state.bài_luận.encode("utf-8"),
            file_name=f"luan_giai_{ls.bat_tu_han.replace(' ', '')}.md",
            mime="text/markdown", width='stretch',
        )

        st.markdown("---")
        st.markdown("### 🔊 Đọc bài luận")
        v1, v2, v3, v4 = st.columns([2, 1, 1, 1])
        giọng = v1.selectbox("Giọng đọc", list(DANH_SÁCH_GIỌNG.keys()), index=0)
        tốc_độ = v2.slider("Tốc độ %", -50, 50, 0, step=5)
        âm_lượng = v3.slider("Âm lượng %", -50, 50, 0, step=5)
        chỉ_bài_luận = v4.checkbox("Chỉ đọc phần luận", value=True,
                                   help="Bỏ qua phần số liệu, đọc từ mục I trở đi.")

        if st.button("🎧 Tạo audio", type="secondary", width='stretch'):
            with st.spinner("Đang tổng hợp giọng đọc..."):
                try:
                    audio = tạo_audio(
                        state.bài_luận, DANH_SÁCH_GIỌNG[giọng], tốc_độ, âm_lượng,
                        chỉ_đọc_bài_luận=chỉ_bài_luận,
                    )
                    st.audio(audio, format="audio/mp3")
                    st.download_button("⬇️ Tải file nghe (.mp3)", audio,
                                       file_name=f"luan_giai_{ls.bat_tu_han.replace(' ', '')}.mp3",
                                       mime="audio/mpeg", width='stretch')
                except Exception as e:
                    st.error(f"Không tạo được audio: {e}")
    else:
        st.info("Bấm **Luận giải** để Đại sư viết bài luận cho lá số này.")
