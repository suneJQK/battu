"""batthu - Engine lập số và luận giải Bát Tự (Tứ Trụ).

Phân hệ:
- calendar  : lịch pháp, Tiết khí, Tứ trụ, chân Thái Dương thời
- ten_god   : Thập Thần
- shensha   : Thần Sát
- relations : Hợp - Xung - Hình - Hại - Phá - Mộ - Không Vong
- strength  : Vượng suy Nhật chủ, Hỷ Dụng Thần
- pattern   : Cách Cục (Chính cách / Biến cách)
- luck      : Đại vận, Tiểu vận, Lưu niên
- chart     : gom tất cả thành một Lá Số
- report    : xuất báo cáo Markdown / prompt cho AI
- knowledge : tra cứu tri thức (output_data + bảng thuật ngữ)
- ai        : cầu nối Gemini
- tts       : giọng đọc edge-tts
"""

__version__ = "2.0.0"


def __getattr__(name):
    """Nạp lười để tránh import vòng và để engine chạy được khi thiếu dependency."""
    if name in ("LaSo", "Tru", "lap_la_so", "LáSố", "Trụ", "lập_lá_số"):
        from . import chart

        alias = {"LáSố": "LaSo", "Trụ": "Tru", "lập_lá_số": "lap_la_so"}
        return getattr(chart, alias.get(name, name))
    raise AttributeError(f"module 'batthu' has no attribute {name!r}")


__all__ = ["LaSo", "Tru", "lap_la_so", "__version__"]
