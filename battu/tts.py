"""Giọng đọc edge-tts cho bài luận giải."""

from __future__ import annotations

import asyncio
import re
from typing import List, Optional

GIỌNG_ĐỌC = {
    "Hoài My - Nữ miền Bắc (chuẩn)": "vi-VN-HoaiMyNeural",
    "Nam Minh - Nam miền Bắc": "vi-VN-NamMinhNeural",
    "Hoài My - tốc độ chậm": "vi-VN-HoaiMyNeural",
}
MẶC_ĐỊNH = "vi-VN-HoaiMyNeural"

#: Những giọng edge-tts tiếng Việt hiện có (dùng để đổ vào selectbox)
DANH_SÁCH_GIỌNG = {
    "👩 Hoài My - Nữ, giọng Bắc": "vi-VN-HoaiMyNeural",
    "👨 Nam Minh - Nam, giọng Bắc": "vi-VN-NamMinhNeural",
}


def làm_sạch_văn_bản(text: str, bỏ_markdown: bool = True) -> str:
    """Bỏ ký hiệu Markdown/bảng để TTS đọc tự nhiên."""
    if bỏ_markdown:
        text = re.sub(r"```.*?```", " ", text, flags=re.S)
        text = re.sub(r"^\s*\|.*\|\s*$", " ", text, flags=re.M)  # bỏ dòng bảng
        text = text.replace("**", "").replace("__", "").replace("`", "")
        text = re.sub(r"^#{1,6}\s*", "", text, flags=re.M)
        text = re.sub(r"^[-*+]\s+", "", text, flags=re.M)
        text = re.sub(r"^\s*>\s?", "", text, flags=re.M)
    text = text.replace("|", " ").replace("—", ", ").replace("·", ", ")
    text = re.sub(r"\n{2,}", ". ", text)
    text = text.replace("\n", " ")
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()


def cắt_bắt_đầu_từ(text: str, từ_khoá: str = "## I.") -> str:
    """Cắt bỏ phần số liệu, chỉ giữ phần bài luận (từ mục I trở đi)."""
    if not từ_khoá:
        return text
    hoa = text.upper()
    idx = hoa.find(từ_khoá.upper())
    if idx >= 0:
        return text[idx:]
    # thử các mốc khác
    for mốc in ("TỔNG QUAN MỆNH CỤC", "I. TỔNG QUAN", "BÀI LUẬN"):
        i = hoa.find(mốc)
        if i >= 0:
            return text[max(0, i - 5):]
    return text


def chia_đoạn(text: str, tối_đa: int = 900) -> List[str]:
    """Chia văn bản thành các đoạn < ``tối_đa`` ký tự, cắt ở ranh giới câu."""
    câu = re.split(r"(?<=[.!?…])\s+", text)
    khối: List[str] = []
    hiện_tại = ""
    for c in câu:
        if len(hiện_tại) + len(c) + 1 <= tối_đa:
            hiện_tại = (hiện_tại + " " + c).strip()
        else:
            if hiện_tại:
                khối.append(hiện_tại)
            # câu quá dài thì cắt cứng
            while len(c) > tối_đa:
                khối.append(c[:tối_đa])
                c = c[tối_đa:]
            hiện_tại = c
    if hiện_tại:
        khối.append(hiện_tại)
    return [k for k in khối if k.strip()]


async def _tạo(chunks: List[str], voice: str, rate: str, volume: str) -> bytes:
    import edge_tts  # type: ignore

    out = b""
    for c in chunks:
        com = edge_tts.Communicate(c, voice, rate=rate, volume=volume)
        async for part in com.stream():
            if part["type"] == "audio":
                out += part["data"]
    return out


def tạo_audio(text: str, voice: str = MẶC_ĐỊNH, tốc_độ: int = 0, âm_lượng: int = 0,
              chỉ_đọc_bài_luận: bool = True) -> bytes:
    """Trả về bytes MP3. ``tốc_độ``/``âm_lượng`` tính theo phần trăm (-50..+50)."""
    if chỉ_đọc_bài_luận:
        text = cắt_bắt_đầu_từ(text)
    sạch = làm_sạch_văn_bản(text)
    if not sạch:
        raise ValueError("Không còn nội dung nào để đọc sau khi làm sạch văn bản.")
    chunks = chia_đoạn(sạch)
    rate = f"{'+' if tốc_độ >= 0 else ''}{tốc_độ}%"
    volume = f"{'+' if âm_lượng >= 0 else ''}{âm_lượng}%"
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            raise RuntimeError("loop đang chạy")
    except RuntimeError:
        loop = None
    if loop is None or not loop.is_running():
        return asyncio.run(_tạo(chunks, voice, rate, volume))
    import concurrent.futures

    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as ex:
        return ex.submit(asyncio.run, _tạo(chunks, voice, rate, volume)).result()
