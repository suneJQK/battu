"""Tra cứu tri thức: đọc output_data/*.jsonl (sách Manh Phái) + bảng thuật ngữ.

Bộ dữ liệu ``output_data/finetune_chat.jsonl`` là bản số hoá của
《盲派初级命理学》(Manh phái sơ cấp mệnh lý học - Tiểu Nguyệt Hồ bình chú),
mỗi dòng là một mục hỏi-đáp theo chương/tiết.

Ở đây ta dùng **truy hồi theo từ khoá** (không cần embedding): mỗi mục được
chấm điểm bằng số từ khoá mệnh lý xuất hiện trong tiêu đề + nội dung, rồi lấy
top-k. Cách này đủ tốt vì ngữ liệu đã được chia sẵn theo chương/tiết.
"""

from __future__ import annotations

import glob
import json
import os
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

DEFAULT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output_data")

TỪ_KHOÁ_CHỦ_ĐỀ: Dict[str, List[str]] = {
    "tính cách": ["tính cách", "nội tâm", "khí chất", "tư duy", "thói quen", "con người"],
    "công danh": ["quan", "chính quan", "công danh", "chức", "quyền", "lãnh đạo", "sát"],
    "tài lộc": ["tài", "chính tài", "thiên tài", "kiếm tiền", "phát tài", "lấy tài", "kinh doanh"],
    "hôn nhân": ["hôn nhân", "vợ", "chồng", "phu thê", "tình", "đào hoa", "kết hôn", "gia đạo"],
    "con cái": ["con cái", "tử tức", "thực thần", "thời trụ", "giờ sinh", "con trai", "con gái"],
    "sức khỏe": ["bệnh", "sức khỏe", "huyết quang", "y dược", "thương tật"],
    "học vấn": ["ấn", "chính ấn", "văn xương", "học", "khoa bảng", "nghiên cứu"],
    "vận hạn": ["đại vận", "lưu niên", "vận", "ứng kỳ", "hạn", "tiểu vận"],
    "nghề nghiệp": ["nghề", "nghề nghiệp", "việc", "công việc", "ngành", "chức nghiệp"],
    "quan hệ": ["quan hệ", "lục thân", "cha mẹ", "anh em", "bạn bè", "cấp trên", "cấp dưới"],
    "phương pháp": ["manh phái", "thể dụng", "công thần", "phế thần", "khách chủ",
                     "tố công", "tượng pháp", "cung vị", "hư thực"],
}

CHỦ_ĐỀ_TỪ_THẬP_THẦN: Dict[str, str] = {
    "Chính Quan": "công danh", "Thất Sát": "công danh",
    "Chính Tài": "tài lộc", "Thiên Tài": "tài lộc",
    "Chính Ấn": "học vấn", "Thiên Ấn": "học vấn",
    "Thực Thần": "tài lộc", "Thương Quan": "nghề nghiệp",
    "Tỷ Kiên": "quan hệ", "Kiếp Tài": "quan hệ",
}


@dataclass
class MụcTriThức:
    tiêu_đề: str
    chương: str
    nội_dung: str

    @property
    def độ_dài(self) -> int:
        return len(self.nội_dung)


@dataclass
class KhoTriThức:
    các_mục: List[MụcTriThức] = field(default_factory=list)
    nguồn: str = ""
    lỗi: str = ""

    @property
    def số_mục(self) -> int:
        return len(self.các_mục)

    @property
    def tổng_ký_tự(self) -> int:
        return sum(m.độ_dài for m in self.các_mục)


def _tách_tiêu_đề(user_text: str) -> Tuple[str, str]:
    """Từ câu hỏi mẫu 'Cho tôi biết nội dung chi tiết về X thuộc Y?' tách X và Y."""
    m = re.search(r"về\s+'?\"?(.+?)'?\"?\s+thuộc\s+'?\"?(.+?)'?\"?\s*\??$", user_text.strip())
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return user_text.strip()[:120], ""


def nạp_kho(thư_mục: Optional[str] = None, tối_đa_mục: int = 0) -> KhoTriThức:
    """Đọc toàn bộ jsonl trong ``output_data`` thành KhoTriThức."""
    thư_mục = thư_mục or DEFAULT_DIR
    files = sorted(glob.glob(os.path.join(thư_mục, "**", "*.jsonl"), recursive=True))
    if not files:
        return KhoTriThức(lỗi=f"Không tìm thấy file .jsonl trong {thư_mục}")
    các_mục: List[MụcTriThức] = []
    lỗi = ""
    for fp in files:
        try:
            with open(fp, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        obj = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    msgs = obj.get("messages") or []
                    user = next((m.get("content", "") for m in msgs if m.get("role") == "user"), "")
                    asst = next((m.get("content", "") for m in msgs if m.get("role") == "assistant"), "")
                    if not asst:
                        asst = obj.get("text") or obj.get("output") or str(obj)
                    tiêu_đề, chương = _tách_tiêu_đề(user)
                    các_mục.append(MụcTriThức(tiêu_đề, chương, asst))
        except OSError as e:
            lỗi = str(e)
    if tối_đa_mục:
        các_mục = các_mục[:tối_đa_mục]
    return KhoTriThức(các_mục, nguồn=", ".join(os.path.basename(f) for f in files), lỗi=lỗi)


def chủ_đề_cần_tra(câu_hỏi: str = "", thập_thần: Optional[List[str]] = None,
                   thần_sát: Optional[List[str]] = None) -> List[str]:
    """Suy ra các chủ đề cần tra từ câu hỏi + đặc điểm lá số."""
    câu = (câu_hỏi or "").lower()
    chủ_đề: List[str] = []
    for tên, từ in TỪ_KHOÁ_CHỦ_ĐỀ.items():
        if any(t in câu for t in từ):
            chủ_đề.append(tên)
    for tt in thập_thần or []:
        if tt in CHỦ_ĐỀ_TỪ_THẬP_THẦN and CHỦ_ĐỀ_TỪ_THẬP_THẦN[tt] not in chủ_đề:
            chủ_đề.append(CHỦ_ĐỀ_TỪ_THẬP_THẦN[tt])
    if thần_sát and "vận hạn" not in chủ_đề:
        chủ_đề.append("vận hạn")
    if not chủ_đề:
        chủ_đề = ["phương pháp", "tính cách"]
    return chủ_đề


def truy_hồi(kho: KhoTriThức, từ_khoá: List[str], top_k: int = 5,
             tối_đa_ký_tự_mỗi_mục: int = 4000, ưu_tiên_chương: str = "") -> List[MụcTriThức]:
    """Chấm điểm và lấy top-k mục liên quan nhất."""
    if not kho.các_mục:
        return []
    khoá_thường = [k.lower() for k in từ_khoá if k]
    kết_quả: List[Tuple[int, MụcTriThức]] = []
    for m in kho.các_mục:
        văn_bản = (m.tiêu_đề + " " + m.chương).lower()
        nội_dung = m.nội_dung.lower()
        điểm = 0
        for k in khoá_thường:
            if k in văn_bản:
                điểm += 8
            if k in nội_dung:
                điểm += min(6, nội_dung.count(k))
        if ưu_tiên_chương and ưu_tiên_chương.lower() in m.chương.lower():
            điểm += 5
        # ưu tiên mục có nội dung thực chất (không phải mục lục)
        if m.độ_dài < 200:
            điểm -= 4
        if điểm > 0:
            kết_quả.append((điểm, m))
    kết_quả.sort(key=lambda x: -x[0])
    chọn = [m for _, m in kết_quả[:top_k]]
    if not chọn:
        # fallback: lấy những mục dài nhất (nhiều nội dung nhất)
        chọn = sorted(kho.các_mục, key=lambda m: -m.độ_dài)[:top_k]
    return [
        MụcTriThức(m.tiêu_đề, m.chương, m.nội_dung[:tối_đa_ký_tự_mỗi_mục]) for m in chọn
    ]


def tạo_chunks(kho: KhoTriThức, câu_hỏi: str = "", thập_thần: Optional[List[str]] = None,
               thần_sát: Optional[List[str]] = None, top_k: int = 5,
               tối_đa_ký_tự_mỗi_mục: int = 4000) -> List[str]:
    """Chuỗi ngữ cảnh hoàn chỉnh để ghép vào prompt AI."""
    chủ_đề = chủ_đề_cần_tra(câu_hỏi, thập_thần, thần_sát)
    từ_khoá = list(chủ_đề)
    for nhóm in TỪ_KHOÁ_CHỦ_ĐỀ.values():
        for t in nhóm:
            if t in từ_khoá:
                continue
    if thập_thần:
        từ_khoá += [t.lower() for t in thập_thần]
    if thần_sát:
        từ_khoá += [s.lower() for s in thần_sát]
    mục = truy_hồi(kho, từ_khoá, top_k=top_k, tối_đa_ký_tự_mỗi_mục=tối_đa_ký_tự_mỗi_mục)
    return [
        f"[{m.chương}] {m.tiêu_đề}\n{m.nội_dung}" if m.chương else f"{m.tiêu_đề}\n{m.nội_dung}"
        for m in mục
    ]


# ---------------------------------------------------------------- bảng thuật ngữ
BẢNG_THUẬT_NGỮ: Dict[str, str] = {
    "Nhật Chủ": "Thiên Can của trụ Ngày - đại diện cho chính bản thân mệnh chủ; toàn bộ lá số được quy chiếu từ đây.",
    "Nguyệt Lệnh": "Địa Chi của trụ Tháng, còn gọi Đề cương - chi phối旺 suy của cả cục, là căn cứ lấy Cách Cục.",
    "Thập Thần": "Mười quan hệ giữa Nhật Can và các Can khác: Tỷ Kiên, Kiếp Tài, Thực Thần, Thương Quan, Chính Tài, Thiên Tài, Chính Quan, Thất Sát, Chính Ấn, Thiên Ấn.",
    "Tàng Can": "Các Thiên Can ẩn trong Địa Chi, chia Bản khí - Trung khí - Dư khí; là nơi Thiên Can 'có căn'.",
    "Nạp Âm": "Ngũ hành nạp âm của cặp can chi (60 loại, ví dụ Lộ Bàng Thổ, Kiếm Phong Kim) - dùng nhiều trong luận mệnh dân gian và hợp hôn.",
    "Không Vong": "Hai Địa Chi 'rỗng' của tuần Lục Giáp; cung nào phạm Không Vong thì việc thuộc cung ấy dễ hư ảo.",
    "Dụng Thần": "Ngũ hành/Thập Thần có tác dụng cứu ứng, cân bằng cả cục - xương sống của việc luận cát hung vận hạn.",
    "Hỷ Thần": "Ngũ hành hỗ trợ Dụng thần, gặp thì tốt. Kỵ Thần là ngũ hành phá hoại Dụng thần.",
    "Cách Cục": "Kết cấu chủ đạo của lá số lấy từ Nguyệt lệnh (Chính Quan Cách, Thất Sát Cách, Thực Thần Cách...).",
    "Đại Vận": "Mỗi 10 năm một vận, khởi theo quy tắc Dương nam Âm nữ thuận hành, Âm nam Dương nữ nghịch hành.",
    "Lưu Niên": "Can chi của từng năm - xem cát hung cụ thể của năm đó khi tương tác với Đại vận và nguyên cục.",
    "Tiểu Vận": "Vận nhỏ từng năm bổ sung cho Lưu niên; nam khởi Bính Dần thuận, nữ khởi Nhâm Thân nghịch.",
    "Thai Nguyên": "Can tháng +1, chi tháng +3 - chỉ tháng thụ thai, xem căn khí bẩm sinh.",
    "Mệnh Cung": "Cung an mệnh tính từ tháng và giờ sinh, bổ trợ cho việc luận bản mệnh.",
    "Thân Cung": "Cung chỉ hành vi và hướng đi thực tế, thường ứng nghiệm sau 30 tuổi.",
    "Thai Tức": "Can hợp Nhật can, chi hợp Nhật chi - xem sự gắn kết vợ chồng.",
    "Thể - Dụng": "Khái niệm Manh Phái: 'Thể' là bản thân và công cụ của mình, 'Dụng' là đối tượng để tác động; mệnh tốt là Thể chế ngự được Dụng.",
    "Công Thần": "Thần có 'công' - tức là chế, hóa, hợp, xung được Kỵ thần hoặc lấy được Tài Quan; ngược lại là Phế Thần.",
    "Tố Công": "Cách một lá số 'làm việc': dùng cái gì để khắc chế - thu lấy - chuyển hóa cái gì. Xem mệnh là xem công, không chỉ xem vượng suy.",
    "Khách - Chủ": "Chủ là nhật chủ cùng cung vị của mình; Khách là các chữ còn lại. Quan hệ Khách - Chủ quyết định được - mất.",
    "Tượng Pháp": "Đọc mệnh bằng hình tượng: một chữ can chi có thể tượng cho người, cho vật, cho việc - phải đặt trong ngữ cảnh cục.",
    "Cung Vị": "Ý nghĩa cố định của 4 trụ: Năm = tổ tiên, Tháng = cha mẹ/anh em, Ngày = bản thân/vợ chồng, Giờ = con cái/hậu vận.",
    "Ứng Kỳ": "Thời điểm sự việc xảy ra - xác định bằng Đại vận + Lưu niên kích hoạt đúng chữ trong nguyên cục.",
    "Dương Nhẫn": "Vị trí Đế Vượng của Dương Can (lộc tiền nhất vị) - chủ cương liệt, cạnh tranh, cũng chủ thương tích - phá tài.",
    "Lộc Thần": "Vị trí Lâm Quan của Nhật Can - chủ thực lộc, áo cơm, thu nhập ổn định.",
    "Thiên Ất Quý Nhân": "Quý nhân lớn nhất, chủ逢凶化吉 - gặp hung hóa cát, có người cứu giúp.",
    "Dịch Mã": "Sao di chuyển - đi xa, đổi chỗ, xuất ngoại, kinh doanh lưu động.",
    "Đào Hoa": "Còn gọi Hàm Trì - nhan sắc, sức hút, nghệ thuật, giao tế; cũng chủ thị phi tình cảm.",
    "Hoa Cái": "Sao cô cao - thông tuệ, ưa thanh tịnh, có duyên nghệ thuật - tôn giáo - huyền học.",
    "Khôi Cương": "Bốn ngày Canh Thìn, Canh Tuất, Nhâm Thìn, Mậu Tuất - cương nghị, quyết đoán, có uy nhưng hình khắc lục thân.",
}

NGUỒN_THAM_KHẢO: List[Tuple[str, str, str]] = [
    ("《渊海子平》(Uyên Hải Tử Bình)", "Từ Tử Bình - đời Tống",
     "Nguồn gốc phép Tử Bình: lấy Nhật Can làm chủ, Nguyệt lệnh thủ cách, Thập Thần luận mệnh."),
    ("《三命通会》(Tam Mệnh Thông Hội)", "Vạn Dân Anh - đời Minh",
     "Bách khoa toàn thư mệnh lý: Nạp Âm, Thần Sát, Cách Cục, phú quyết."),
    ("《子平真诠》(Tử Bình Chân Thuyên)", "Thẩm Hiếu Chiêm - đời Thanh",
     "Chuẩn hoá phép thủ cách theo Nguyệt lệnh và luận thành cách / phá cách."),
    ("《滴天髓》(Trích Thiên Tuỷ)", "tương truyền Lưu Bá Ôn, Nhâm Thiết Tiều chú",
     "Luận về khí thế, thông quan, bệnh - dược, điều hầu."),
    ("《穷通宝鉴》(Cùng Thông Bảo Giám)", "Dư Xuân Đài",
     "Điều hầu dụng thần theo Nhật Can × Nguyệt lệnh - nền tảng phép điều hầu."),
    ("盲派初级命理学 (Manh phái sơ cấp mệnh lý học)", "Tiểu Nguyệt Hồ bình chú",
     "Hệ Manh Phái: Thể-Dụng, Công Thần-Phế Thần, Tố Công, Tượng Pháp, Ứng Kỳ. (đã số hoá trong output_data/)"),
    ("sxtwl - Thuỷ Hưng vạn niên lịch", "https://github.com/6tail/sxtwl",
     "Thư viện lịch pháp thiên văn dùng để tính Tiết khí và Âm lịch chính xác (1900-2100)."),
    ("NOAA Solar Calculator", "https://gml.noaa.gov/grad/solcalc/",
     "Công thức Phương trình thời gian (Equation of Time) dùng để quy chân Thái Dương thời."),
    ("Bảng Tàng Can / Thần Sát đối chiếu", "deeporacle.ai/bazi, book.taiyi.me, yiyuanyi.top",
     "Các bảng tra công khai dùng để đối chiếu Tàng Can, Thần Sát, Nạp Âm khi xây engine."),
]


def tra_thuật_ngữ(từ: str) -> Optional[str]:
    khoá = từ.strip().lower()
    for k, v in BẢNG_THUẬT_NGỮ.items():
        if k.lower() == khoá or khoá in k.lower():
            return v
    return None
