"""Trang 4 - Nhập lá số từ ảnh (OCR) và đối chiếu với engine."""

from __future__ import annotations

import streamlit as st
from PIL import Image

from battu.ai import lấy_api_key
from battu.report import prompt_ngu_canh

from .state import lấy_state

PROMPT_OCR = """Bạn là một bộ đọc (OCR) chuyên về lá số Tử Vi / Bát Tự.
Hãy trích xuất TOÀN BỘ dữ liệu nhìn thấy trong ảnh, KHÔNG bỏ sót bảng nào, theo cấu trúc:

### 1. Thông tin cá nhân
Họ tên, giới tính, âm/dương, ngày giờ sinh (Dương lịch & Âm lịch), tiết khí,
nguyệt lệnh, nhật chủ, nạp âm, khởi vận.

### 2. Bảng Tứ Trụ (Năm - Tháng - Ngày - Giờ)
- Thiên Can / Địa Chi
- Bát tự / Nạp âm / Ngũ hành / Âm dương
- Thập thần / Ý nghĩa thập thần
- Tàng can / Phó tinh / Thập nhị thần (Trường sinh...)

### 3. Đại Vận & Lưu Niên
Liệt kê từng đại vận kèm khoảng tuổi và các năm lưu niên tương ứng.

### 4. Thần Sát & các cung phụ
Thần sát nguyên cục, Mệnh cung, Thai nguyên, Niên không, Nhật không...

YÊU CẦU:
- Chỉ đọc đúng những gì CÓ TRONG ẢNH. Chữ nào mờ/không đọc được thì ghi "[không rõ]".
- KHÔNG tự suy diễn, KHÔNG tự tính thêm can chi hay thần sát nào không có trong ảnh.
- Giữ nguyên thuật ngữ Hán-Việt như trong ảnh."""

PROMPT_SO_SÁNH = """Dưới đây là (A) dữ liệu OCR từ ảnh lá số và (B) dữ liệu do engine
thiên văn tính từ ngày giờ sinh.

Hãy đối chiếu và trả lời:
1. Những điểm **trùng khớp**.
2. Những điểm **khác biệt** — chỉ rõ chữ nào, ở trụ nào.
3. Với mỗi khác biệt, nêu **khả năng nguyên nhân** (sai giờ sinh, khác quy ước
   23h, khác múi giờ/chân Thái Dương thời, khác quy ước Thần sát giữa các phái,
   hoặc OCR đọc nhầm).
4. Kết luận: nên tin bộ nào cho từng hạng mục, và cần hỏi lại mệnh chủ điều gì.

KHÔNG luận giải cát hung ở bước này - chỉ đối chiếu kỹ thuật."""


def render():
    state = lấy_state()
    api_key = lấy_api_key()

    st.markdown("### 📸 Nhập lá số từ ảnh")
    st.caption(
        "Dùng khi bạn có sẵn ảnh lá số (từ phần mềm hoặc thầy cho). Model sẽ đọc ảnh,"
        " sau đó **đối chiếu với engine** để phát hiện sai giờ sinh hoặc khác quy ước."
    )

    if not api_key:
        st.error("❌ Chưa có `GEMINI_API_KEY` — khai báo ở tab **Cấu hình**.")

    c1, c2 = st.columns([1, 2])
    with c1:
        file = st.file_uploader("Ảnh lá số (PNG/JPG)", type=["png", "jpg", "jpeg"])
        if file is not None:
            ảnh = Image.open(file)
            st.image(ảnh, caption=file.name, width='stretch')
        else:
            ảnh = None
        so_sánh = st.checkbox(
            "Đối chiếu với lá số engine đã lập",
            value=state.lá_số is not None,
            disabled=state.lá_số is None,
        )
        chạy = st.button("🔍 Đọc ảnh", type="primary", width='stretch',
                         disabled=not api_key or ảnh is None)
    with c2:
        st.markdown("**Prompt OCR**")
        st.code(PROMPT_OCR, language="text")

    if chạy:
        from google import genai  # type: ignore
        from google.genai import types  # type: ignore

        nội_dung = [ảnh, PROMPT_OCR]
        if so_sánh and state.lá_số is not None:
            nội_dung.append("\n\n" + PROMPT_SO_SÁNH + "\n\n### B. DỮ LIỆU ENGINE\n"
                            + prompt_ngu_canh(state.lá_số, None))
        with st.spinner("Đang đọc ảnh lá số..."):
            try:
                client = genai.Client(api_key=api_key)
                resp = client.models.generate_content(
                    model=state.model,
                    contents=nội_dung,
                    config=types.GenerateContentConfig(temperature=0.0, max_output_tokens=8192),
                )
                st.session_state["ocr_text"] = resp.text or ""
            except Exception as e:
                st.error(f"Lỗi đọc ảnh: {e}")
                return

    if st.session_state.get("ocr_text"):
        st.markdown("---")
        st.markdown("### 🧾 Kết quả đọc ảnh" + (" + đối chiếu engine" if so_sánh else ""))
        st.markdown(st.session_state["ocr_text"])
        st.download_button("⬇️ Tải kết quả (.md)", st.session_state["ocr_text"].encode("utf-8"),
                           file_name="ocr_la_so.md", mime="text/markdown")
        st.info(
            "💡 Nếu muốn có bài luận đầy đủ: vào tab **Lập lá số**, nhập đúng ngày giờ"
            " sinh để engine tính lại chính xác, rồi sang tab **Luận giải AI**."
        )
