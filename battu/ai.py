"""Cầu nối Gemini để luận giải lá số.

Nguyên tắc thiết kế: engine đã tính xong toàn bộ số liệu, model chỉ làm phần
LUẬN (diễn giải thành con người cụ thể). Vì vậy prompt luôn kèm khối
"số liệu đã tính sẵn" từ ``report.prompt_ngu_canh`` và yêu cầu model không tự
tính lại can chi/thập thần.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import List, Optional

from .chart import LaSo
from .knowledge import tạo_chunks, nạp_kho
from .report import prompt_ngu_canh

MODEL_MẶC_ĐỊNH = "gemini-2.5-flash"
MODEL_KHUYẾN_NGHỊ = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.5-pro",
    "gemini-flash-latest",
]

SYSTEM_PROMPT_MẶC_ĐỊNH = (
    "Bạn là Đại Sư Bát Tự Manh Phái, có nhiều thập kỷ nghiên cứu và thực hành mệnh lý.\n\n"
    "NGUYÊN TẮC BẮT BUỘC:\n"
    "1. TOÀN BỘ số liệu (can chi, tàng can, thập thần, thần sát, cách cục, đại vận,\n"
    "   lưu niên, hỷ kỵ) ĐÃ ĐƯỢC ENGINE THIÊN VĂN TÍNH SẴN trong khối ngữ cảnh.\n"
    "   Bạn KHÔNG được tính lại, KHÔNG được sửa, KHÔNG được bịa thêm can chi nào.\n"
    "2. Nhiệm vụ của bạn là LUẬN: từ kết cấu Bát Tự, tái dựng một con người cụ thể -\n"
    "   người này nghĩ gì, cảm xúc ra sao, hành động thế nào, kiếm tiền cách nào,\n"
    "   quan hệ với cha mẹ/vợ chồng/con cái/cấp trên/cấp dưới vận hành ra sao.\n"
    "3. TUYỆT ĐỐI KHÔNG luận bằng một Thập Thần đơn lẻ. Không viết kiểu\n"
    "   'Tỷ Kiếp mạnh nên cạnh tranh', 'Thương Quan mạnh nên thông minh'.\n"
    "   Phải đi đủ chuỗi: Thập Thần -> Hư/Thực -> Cung vị -> Tố công -> Tượng -> Kết luận.\n"
    "4. Ưu tiên hệ Manh Phái: Khách-Chủ, Thể-Dụng, Tố Công, Công Thần-Phế Thần,\n"
    "   Thành Đảng-Thành Thế, Năng lượng-Hiệu suất, Tượng Pháp, Cung Vị, Ứng Kỳ.\n"
    "   Không lấy vượng suy Nhật chủ làm trung tâm nếu tài liệu không yêu cầu.\n"
    "5. Mỗi kết luận phải CHỈ RA căn cứ trong lá số (chữ nào, ở trụ nào, quan hệ gì).\n"
    "6. Viết tiếng Việt, giọng một người thầy đang trực tiếp xem số cho học trò có\n"
    "   trình độ cao: thẳng, cụ thể, không nước đôi, không an ủi sáo rỗng.\n"
    "7. Nêu rõ cả điểm mạnh và điểm yếu, cả cơ hội và rủi ro của từng Đại vận.\n"
    "8. Kết thúc bằng phần 'Ứng kỳ & việc nên làm' - mốc thời gian cụ thể theo\n"
    "   Đại vận/Lưu niên và hành động khả thi.\n"
    "9. Bát Tự là hệ quy chiếu biểu tượng: không khẳng định định mệnh tuyệt đối,\n"
    "   không thay thế tư vấn y khoa - pháp lý - tài chính chuyên nghiệp.\n"
)

CẤU_TRÚC_BÀI_LUẬN = """Hãy viết bài luận giải theo đúng khung sau (giữ nguyên tiêu đề):

## I. TỔNG QUAN MỆNH CỤC
(Thể - Dụng của lá số này là gì? Lá số này "tố công" bằng cách nào? Công thần và
phế thần là chữ nào? Năng lượng và hiệu suất ra sao?)

## II. CON NGƯỜI CỤ THỂ
### 1. Tính cách - tư duy - nội tâm - khí chất
### 2. Điểm mạnh và điểm yếu cốt lõi
### 3. Cách hành động, cách giao tiếp, cách xử lý xung đột
### 4. Phản ứng khi thất bại và khi có quyền lực

## III. CÁC MỐI QUAN HỆ
### 1. Cha mẹ - tổ tiên (Niên trụ, Ấn tinh)
### 2. Anh em - bạn bè - đồng nghiệp (Tỷ Kiếp, Nguyệt trụ)
### 3. Hôn nhân - bạn đời (Nhật chi, Tài/Quan tinh)
### 4. Con cái - hậu vận (Thời trụ, Thực Thương / Quan Sát)
### 5. Cấp trên - cấp dưới - đối tác - xã hội (Quan Sát, Thực Thương)

## IV. SỰ NGHIỆP VÀ TIỀN BẠC
### 1. Cách kiếm tiền và cách giữ tiền
### 2. Nghề/lĩnh vực phù hợp nhất và nghề nên tránh (có căn cứ lá số)
### 3. Khả năng lãnh đạo - hợp tác - kiểm soát người khác
### 4. Quy mô tài lộc: lá số này thuộc hạng nào và vì sao

## V. SỨC KHỎE VÀ ĐIỂM YẾU CƠ THỂ
(theo ngũ hành vượng/quá/khuyết - chỉ mang tính tham khảo, không thay bác sĩ)

## VI. VẬN TRÌNH THEO ĐẠI VẬN
(luận TỪNG đại vận: tốt/xấu ở đâu, vì chữ nào, việc gì xảy ra; nhấn mạnh đại vận
hiện tại và 2 đại vận kế tiếp)

## VII. ỨNG KỲ VÀ VIỆC NÊN LÀM
(mốc năm cụ thể theo Lưu niên, việc nên làm - nên tránh, phương hướng/màu sắc/
lĩnh vực theo Hỷ Dụng thần)

## VIII. LỜI KHUYÊN TỔNG KẾT
(3-5 điều thẳng thắn, có thể hành động ngay)"""


@dataclass
class CauHinhAI:
    api_key: str = ""
    model: str = MODEL_MẶC_ĐỊNH
    system_prompt: str = SYSTEM_PROMPT_MẶC_ĐỊNH
    temperature: float = 0.4
    max_output_tokens: int = 8192
    dùng_knowledge: bool = True
    thư_mục_knowledge: Optional[str] = None
    top_k_knowledge: int = 4


def lấy_api_key(key: str = "") -> str:
    """Ưu tiên: tham số -> biến môi trường -> Streamlit secrets."""
    if key:
        return key.strip()
    env = os.environ.get("GEMINI_API_KEY", "").strip()
    if env:
        return env
    try:
        import streamlit as st  # type: ignore

        return str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    except Exception:
        return ""


def tải_system_prompt(đường_dẫn: str = "") -> str:
    """Đọc system prompt từ file nếu có, ngược lại dùng prompt mặc định."""
    if not đường_dẫn:
        mặc_định = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "system_prompt.txt"
        )
        đường_dẫn = mặc_định
    try:
        with open(đường_dẫn, "r", encoding="utf-8") as f:
            nội_dung = f.read().strip()
        if nội_dung:
            return nội_dung
    except OSError:
        pass
    return SYSTEM_PROMPT_MẶC_ĐỊNH


def dựng_prompt(ls: LaSo, câu_hỏi: str = "", cấu_hình: Optional[CauHinhAI] = None,
                 cấu_trúc: bool = True) -> str:
    """Ghép prompt hoàn chỉnh cho một lá số."""
    cfg = cấu_hình or CauHinhAI()
    chunks: List[str] = []
    if cfg.dùng_knowledge:
        try:
            kho = nạp_kho(cfg.thư_mục_knowledge)
            if kho.các_mục:
                thập_thần = sorted({t.thap_than_can for t in ls.cac_tru if t.thap_than_can != "Nhật Chủ"})
                chunks = tạo_chunks(
                    kho, câu_hỏi, thập_thần, [s.ten for s in ls.than_sat],
                    top_k=cfg.top_k_knowledge,
                )
        except Exception:
            chunks = []
    phần = [prompt_ngu_canh(ls, chunks)]
    if cấu_trúc:
        phần.append("")
        phần.append(CẤU_TRÚC_BÀI_LUẬN)
    if câu_hỏi.strip():
        phần.append("")
        phần.append("### YÊU CẦU RIÊNG CỦA NGƯỜI XEM SỐ")
        phần.append(câu_hỏi.strip())
        phần.append(
            "\nHãy ưu tiên trả lời yêu cầu riêng này trong các mục tương ứng ở trên,"
            " nhưng vẫn giữ đủ khung bài luận."
        )
    return "\n".join(phần)


def luận_giải(ls: LaSo, câu_hỏi: str = "", cấu_hình: Optional[CauHinhAI] = None,
              ảnh: Optional[object] = None) -> str:
    """Gọi Gemini và trả về bài luận. Ném exception nếu thiếu key / lỗi mạng."""
    from google import genai  # type: ignore
    from google.genai import types  # type: ignore

    cfg = cấu_hình or CauHinhAI()
    api_key = lấy_api_key(cfg.api_key)
    if not api_key:
        raise RuntimeError(
            "Chưa có GEMINI_API_KEY. Hãy đặt biến môi trường GEMINI_API_KEY hoặc khai"
            " báo trong Streamlit Secrets / tab Cấu hình."
        )
    prompt = dựng_prompt(ls, câu_hỏi, cfg)
    nội_dung: List[object] = []
    if ảnh is not None:
        nội_dung.append(ảnh)
    nội_dung.append(prompt)

    client = genai.Client(api_key=api_key)
    resp = client.models.generate_content(
        model=cfg.model,
        contents=nội_dung,
        config=types.GenerateContentConfig(
            system_instruction=cfg.system_prompt or SYSTEM_PROMPT_MẶC_ĐỊNH,
            temperature=cfg.temperature,
            max_output_tokens=cfg.max_output_tokens,
        ),
    )
    return resp.text or ""
