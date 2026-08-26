"""Thần Sát (神煞) - tra cứu và luận giải các sao trong lá số.

Quy ước tra cứu:
- Theo **Nhật Can**: Thiên Ất, Văn Xương, Thái Cực, Kim Dư, Lộc Thần, Dương Nhẫn,
  Hồng Diễm, Quốc Ấn, Học Đường, Từ Quán, Nguyên Thần.
- Theo **Chi** (niên chi, fallback nhật chi): Dịch Mã, Đào Hoa, Tướng Tinh, Hoa Cái,
  Kiếp Sát, Vong Thần, Tai Sát, Cô Thần, Quả Tú.
- Theo **Nguyệt Chi**: Thiên Đức, Nguyệt Đức, Thiên Y.
- Theo **trụ Ngày**: Khôi Cương, Kim Thần, Thập Linh, Cô Loan, Thập Ác Đại Bại,
  Âm Dương Sai Thác.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .constants import (
    BRANCHES,
    CAN_HOP,
    CO_LOAN,
    CO_THAN,
    DUONG_NHAN,
    DICH_MA,
    HOA_CAI,
    HOC_DUONG,
    HONG_DIEM,
    KHOI_CUONG,
    KIEP_SAT,
    KIM_DU,
    KIM_THAN,
    LOC_THAN,
    NGUYEN_THAN,
    NGUYET_DUC,
    QUA_TU,
    QUOC_AN,
    STEMS,
    TAI_SAT,
    TAM_KY,
    THAI_CUC,
    THIEN_AT_QUY_NHAN,
    THIEN_DUC,
    THAP_LINH,
    THAP_AC_DAI_BAI,
    TUONG_TINH,
    TU_QUAN,
    VONG_THAN,
    VAN_XUONG,
    DAO_HOA,
    AM_DUONG_SAI_THAC,
)

CUNG = ["năm", "tháng", "ngày", "giờ"]
CUNG_LABEL = {"năm": "Trụ Năm", "tháng": "Trụ Tháng", "ngày": "Trụ Ngày", "giờ": "Trụ Giờ",
              "thai_nguyên": "Thai Nguyên", "mệnh_cung": "Mệnh Cung", "thân_cung": "Thân Cung"}
ICON = {"cát": "🟢", "hung": "🔴", "trung": "⚪"}


@dataclass
class ThanSat:
    ten: str
    tinh: str  # cát | hung | trung
    vi_tri: List[str] = field(default_factory=list)
    chi: List[str] = field(default_factory=list)
    luan: str = ""
    can_cu: str = ""

    @property
    def nhan(self) -> str:
        return f"{ICON[self.tính]} {self.tên}"

    @property
    def vi_tri_text(self) -> str:
        return ", ".join(CUNG_LABEL.get(v, v) for v in self.vi_tri)


LUAN_THAN_SAT: Dict[str, Tuple[str, str, str]] = {
    "Thiên Ất Quý Nhân": (
        "cát",
        "Quý nhân lớn nhất trong mệnh: gặp hung hóa cát, hoạn nạn có người cứu, làm việc"
        " lớn thường có người nâng đỡ. Ở trụ Năm là quý nhân từ tổ tiên/cấp trên, trụ"
        " Tháng là cha mẹ - anh em, trụ Ngày là bạn đời, trụ Giờ là con cái - hậu vận.",
        "Nhật Can: Giáp Mậu Canh thấy Sửu Mùi; Ất Kỷ thấy Tý Thân; Bính Đinh thấy Hợi"
        " Dậu; Nhâm Quý thấy Mão Tỵ; Canh Tân thấy Dần Ngọ. (《渊海子平》)",
    ),
    "Văn Xương Quý Nhân": (
        "cát",
        "Sao học hành, thi cử, văn chương, trí tuệ thành tú. Mệnh có Văn Xương thường"
        " thông minh, chữ nghĩa tốt, hợp khóa bảng - nghiên cứu - truyền thông.",
        "Nhật Can: Giáp Tỵ, Ất Ngọ, Bính Mậu Thân, Đinh Kỷ Dậu, Canh Hợi, Tân Tý,"
        " Nhâm Dần, Quý Mão.",
    ),
    "Thái Cực Quý Nhân": (
        "cát",
        "Ham học, ưa huyền học - triết học - tôn giáo, có phúc về tính thần. Gặp thêm"
        " Hoa Cái thì dễ thành người nghiên cứu mệnh lý, y đạo.",
        "Nhật Can: Giáp Ất thấy Tý Ngọ; Bính Đinh thấy Dậu Mão; Mậu Kỷ thấy Thìn Tuất"
        " Sửu Mùi; Canh Tân thấy Dần Hợi; Nhâm Quý thấy Tỵ Thân.",
    ),
    "Kim Dư": (
        "cát",
        "Sao 'xe vàng': giàu sang, được bạn đời trợ lực, đi lại thuận lợi. Nam mệnh được"
        " vợ hiền hoặc nhà vợ giúp; nữ mệnh được chồng thương.",
        "Nhật Can: Giáp Thìn, Ất Tỵ, Bính Mậu Mùi, Đinh Kỷ Thân, Canh Tuất, Tân Hợi,"
        " Nhâm Sửu, Quý Dần.",
    ),
    "Lộc Thần": (
        "cát",
        "Thực lộc trời cho: áo cơm không thiếu, dễ có thu nhập ổn định. Lộc ở trụ Năm là"
        " lộc tổ, trụ Tháng là lộc tự gây dựng, trụ Ngày là lộc bản thân, trụ Giờ là lộc"
        " về già. Lộc bị xung hoặc rơi Không Vong thì lực giảm mạnh.",
        "Nhật Can: Giáp lộc tại Dần, Ất Mão, Bính Mậu Tỵ, Đinh Kỷ Ngọ, Canh Thân,"
        " Tân Dậu, Nhâm Hợi, Quý Tý.",
    ),
    "Dương Nhẫn": (
        "hung",
        "Cương liệt, quyết liệt, cạnh tranh; cũng chủ thương tích - mổ xẻ - phá tài. Thân"
        " vượng gặp Nhẫn càng hung (đạt Tài, khắc vợ/chồng); thân nhược gặp Nhẫn lại"
        " thành chỗ dựa. Nhẫn có Quan Sát chế thì hóa thành võ quyền.",
        "Lộc tiền nhất vị: Giáp Mão, Ất Thìn, Bính Mậu Ngọ, Đinh Kỷ Mùi, Canh Dậu,"
        " Tân Tuất, Nhâm Tý, Quý Sửu.",
    ),
    "Hồng Diễm Sát": (
        "hung",
        "Đào hóa thầm: duyên dáng, đa tình, dễ vướng tình cảm ngoài luồng. Nam dễ vì sắc"
        " mà hao, nữ dễ gặp thị phi tình ái. Gặp Không Vong hoặc bị khắc chế thì giảm.",
        "Nhật Can tra bảng Hồng Diễm (Giáp Ngọ, Ất Thân, Bính Dần, Đinh Dần, Mậu Kỷ Thìn,"
        " Canh Tuất, Tân Ngọ, Nhâm Quý Mùi/Ngọ).",
    ),
    "Quốc Ấn": (
        "cát",
        "Chức quyền, ấn tín: hợp làm trong cơ quan nhà nước - tổ chức lớn, có danh phận,"
        " đáng tin cậy.",
        "Nhật Can: Giáp Tuất, Ất Hợi, Bính Sửu, Đinh Dần, Mậu Sửu, Kỷ Dần, Canh Thìn,"
        " Tân Tỵ, Nhâm Mùi, Quý Thân.",
    ),
    "Học Đường": (
        "cát",
        "Học vấn căn bản vững, đường khoa cử thuận, tính hiếu học.",
        "Nhật Can: chính là vị trí Trường Sinh của Nhật Can.",
    ),
    "Từ Quán": (
        "cát",
        "Văn tài, ăn nói - viết lách tốt; hợp truyền thông, sư phạm, ngoại giao.",
        "Nhật Can tra bảng Từ Quán.",
    ),
    "Nguyên Thần": (
        "hung",
        "Còn gọi Đại Hao: hao tán, tai họa bất ngờ, thị phi, tình ái lôi thôi. Vận xung"
        " Nguyên Thần thì năm đó dễ có biến động lớn.",
        "Nhật Can: dương can tiến một vị, âm can lùi một vị so với Lộc.",
    ),
    "Dịch Mã": (
        "trung",
        "Sao di chuyển: đi xa, đổi chỗ, xuất ngoại, kinh doanh lưu động; hợp vận tải -"
        " du lịch - ngoại thương. Mã gặp sinh vượng thì đi xa phát đạt; Mã bị xung"
        " (Bí Mã) hoặc Không Vong thì bôn ba mà ít thành.",
        "Chi tam hợp: Thân Tý Thìn mã tại Dần; Dần Ngọ Tuất mã tại Thân; Tỵ Dậu Sửu mã"
        " tại Hợi; Hợi Mão Mùi mã tại Tỵ.",
    ),
    "Đào Hoa": (
        "trung",
        "Còn gọi Hàm Trì: nhãn sắc, sức hút khác giới, nghệ thuật, giao tế. Đào Hoa ở"
        " trụ Năm - Tháng là đào hóa sớm; ở trụ Ngày - Giờ dễ thành đào hóa muộn/ngoại"
        " tình. Đào Hoa đi với Tài/Ấn thì thành duyên bán hàng, nghệ sĩ.",
        "Chi tam hợp: Thân Tý Thìn đào hóa tại Dậu; Dần Ngọ Tuất tại Mão; Tỵ Dậu Sửu"
        " tại Ngọ; Hợi Mão Mùi tại Tý.",
    ),
    "Tướng Tinh": (
        "cát",
        "Năng lực tổ chức, cầm quân, có uy với tập thể; hợp lãnh đạo - quản lý.",
        "Chi tam hợp: Thân Tý Thìn thấy Tý; Dần Ngọ Tuất thấy Ngọ; Tỵ Dậu Sửu thấy Dậu;"
        " Hợi Mão Mùi thấy Mão.",
    ),
    "Hoa Cái": (
        "trung",
        "Cô cao: thông tuệ, ưa thành tịnh, có duyên với nghệ thuật - tôn giáo - huyền"
        " học. Hoa Cái nhiều thì cô độc, khó hòa đồng; gặp Quý Nhân thì thành danh trong"
        " học thuật.",
        "Chi tam hợp: Thân Tý Thìn thấy Thìn; Dần Ngọ Tuất thấy Tuất; Tỵ Dậu Sửu thấy"
        " Sửu; Hợi Mão Mùi thấy Mùi.",
    ),
    "Kiếp Sát": (
        "hung",
        "Tai nạn, mất mát, bị cướp đạt, kiện tụng. Ở trụ Ngày - Giờ nặng hơn. Có Quý"
        " Nhân hoặc Thiên Nguyệt Đức cùng trụ thì hóa giải được nhiều.",
        "Chi tam hợp: Thân Tý Thìn thấy Tỵ; Dần Ngọ Tuất thấy Hợi; Tỵ Dậu Sửu thấy Dần;"
        " Hợi Mão Mùi thấy Thân.",
    ),
    "Vong Thần": (
        "hung",
        "Hao tán tính thần, tâm tính bất định, dễ bị lừa, việc đầu voi đuôi chuột. Ở trụ"
        " Giờ chủ về con cái khó nhờ.",
        "Chi tam hợp: Thân Tý Thìn thấy Hợi; Dần Ngọ Tuất thấy Dần; Tỵ Dậu Sửu thấy"
        " Thân; Hợi Mão Mùi thấy Tỵ.",
    ),
    "Tai Sát": (
        "hung",
        "Tai ách bất ngờ, huyết quang, kiện cáo. Là chi xung với Tướng Tinh trong tam"
        " hợp cục.",
        "Chi tam hợp: Thân Tý Thìn thấy Ngọ; Dần Ngọ Tuất thấy Tý; Tỵ Dậu Sửu thấy Mão;"
        " Hợi Mão Mùi thấy Dậu.",
    ),
    "Thiên Y": (
        "cát",
        "Sức khỏe, có quý nhân cứu khi bệnh; hợp nghề y - dược - chăm sóc.",
        "Nguyệt Chi lùi một vị.",
    ),
    "Thiên Đức Quý Nhân": (
        "cát",
        "Đức trời che chở: gặp hung hóa cát, tai qua nạn khỏi, tính tình hiền hậu. Rất"
        " tốt khi nằm cùng trụ với một sao hung.",
        "Nguyệt Chi: tháng Dần thấy Đinh, tháng Mão thấy Thân, tháng Thìn thấy Nhâm...",
    ),
    "Nguyệt Đức Quý Nhân": (
        "cát",
        "Đức của Nguyệt lệnh: phúc lành, giảm tai ách, được người thương; hợp với Thiên"
        " Đức thành 'Thiên Nguyệt Nhị Đức'.",
        "Nguyệt Chi tam hợp: Dần Ngọ Tuất thấy Bính; Thân Tý Thìn thấy Nhâm; Hợi Mão Mùi"
        " thấy Giáp; Tỵ Dậu Sửu thấy Canh.",
    ),
    "Cô Thần": (
        "hung",
        "Cô độc, ít bạn tri kỷ, sống nội tâm, hôn nhân dễ xa cách.",
        "Chi tam hợp: Hợi Tý Sửu thấy Dần; Dần Mão Thìn thấy Tỵ; Tỵ Ngọ Mùi thấy Thân;"
        " Thân Dậu Tuất thấy Hợi.",
    ),
    "Quả Tú": (
        "hung",
        "Cô quả, muộn hôn, vợ chồng ít gần gũi; nữ mệnh gặp nhiều nên kết hôn muộn.",
        "Chi tam hợp: Hợi Tý Sửu thấy Tuất; Dần Mão Thìn thấy Sửu; Tỵ Ngọ Mùi thấy Thìn;"
        " Thân Dậu Tuất thấy Mùi.",
    ),
}


def thien_y(month_branch: int) -> int:
    return (month_branch - 1) % 12


def _tra_theo_chi(ten, bang, chi_nguon, tu_chi, tinh, luan, can_cu) -> Optional[ThanSat]:
    dich = bang[chi_nguon]
    vi_tri = [CUNG[i] for i, c in enumerate(tu_chi) if c == dich]
    if not vi_tri:
        return None
    return ThanSat(ten, tinh, vi_tri, [BRANCHES[dich]], luan, can_cu)


def _tra_theo_can(ten, bang, can_nguon, tu_chi, tinh, luan, can_cu) -> Optional[ThanSat]:
    dich = bang[can_nguon]
    vi_tri = [CUNG[i] for i, c in enumerate(tu_chi) if c == dich]
    if not vi_tri:
        return None
    return ThanSat(ten, tinh, vi_tri, [BRANCHES[dich]], luan, can_cu)


def tra_than_sat(
    tu_can: List[int],
    tu_chi: List[int],
    nhat_khong: Tuple[int, int],
) -> List[ThanSat]:
    """Tra toàn bộ Thần Sát. ``tứ_can``/``tứ_chi`` theo thứ tự Năm-Tháng-Ngày-Giờ."""
    can_ngay, can_nam = tu_can[2], tu_can[0]
    chi_nam, chi_ngay, chi_thang = tu_chi[0], tu_chi[2], tu_chi[1]
    kq: List[ThanSat] = []

    for ten, bang in {
        "Văn Xương Quý Nhân": VAN_XUONG, "Kim Dư": KIM_DU, "Lộc Thần": LOC_THAN,
        "Dương Nhẫn": DUONG_NHAN, "Hồng Diễm Sát": HONG_DIEM, "Quốc Ấn": QUOC_AN,
        "Học Đường": HOC_DUONG, "Từ Quán": TU_QUAN, "Nguyên Thần": NGUYEN_THAN,
    }.items():
        tinh, luan, can_cu = LUAN_THAN_SAT[ten]
        ss = _tra_theo_can(ten, bang, can_ngay, tu_chi, tinh, luan, can_cu)
        if ss:
            kq.append(ss)

    # Thiên Ất (2 chi)
    tinh, luan, can_cu = LUAN_THAN_SAT["Thiên Ất Quý Nhân"]
    dich = THIEN_AT_QUY_NHAN[can_ngay]
    vi_tri = [CUNG[i] for i, c in enumerate(tu_chi) if c in dich]
    if vi_tri:
        kq.append(ThanSat("Thiên Ất Quý Nhân", tinh, vi_tri,
                          [BRANCHES[c] for c in dich if c in tu_chi], luan, can_cu))

    # Thái Cực (nhiều chi)
    tinh, luan, can_cu = LUAN_THAN_SAT["Thái Cực Quý Nhân"]
    dich_list = THAI_CUC[can_ngay]
    vi_tri = [CUNG[i] for i, c in enumerate(tu_chi) if c in dich_list]
    if vi_tri:
        kq.append(ThanSat("Thái Cực Quý Nhân", tinh, vi_tri,
                          [BRANCHES[c] for c in dich_list if c in tu_chi], luan, can_cu))

    # Theo Chi (niên chi trước, fallback nhật chi)
    for ten, bang in {
        "Dịch Mã": DICH_MA, "Đào Hoa": DAO_HOA, "Tướng Tinh": TUONG_TINH,
        "Hoa Cái": HOA_CAI, "Kiếp Sát": KIEP_SAT, "Vong Thần": VONG_THAN,
        "Tai Sát": TAI_SAT, "Cô Thần": CO_THAN, "Quả Tú": QUA_TU,
    }.items():
        tinh, luan, can_cu = LUAN_THAN_SAT[ten]
        ss = _tra_theo_chi(ten, bang, chi_nam, tu_chi, tinh, luan, can_cu)
        if ss:
            ss.can_cu = "Tra theo Niên Chi. " + can_cu
        else:
            ss = _tra_theo_chi(ten, bang, chi_ngay, tu_chi, tinh, luan, can_cu)
            if ss:
                ss.can_cu = "Tra theo Nhật Chi. " + can_cu
        if ss:
            kq.append(ss)

    # Thiên Y theo Nguyệt chi
    tinh, luan, can_cu = LUAN_THAN_SAT["Thiên Y"]
    dich = thien_y(chi_thang)
    vi_tri = [CUNG[i] for i, c in enumerate(tu_chi) if c == dich]
    if vi_tri:
        kq.append(ThanSat("Thiên Y", tinh, vi_tri, [BRANCHES[dich]], luan, can_cu))

    # Thiên Đức (can hoặc chi)
    duc = THIEN_DUC[chi_thang]
    if duc in STEMS:
        vi_tri = [CUNG[i] for i, c in enumerate(tu_can) if STEMS[c] == duc]
    else:
        vi_tri = [CUNG[i] for i, c in enumerate(tu_chi) if BRANCHES[c] == duc]
    if vi_tri:
        tinh, luan, can_cu = LUAN_THAN_SAT["Thiên Đức Quý Nhân"]
        kq.append(ThanSat("Thiên Đức Quý Nhân", tinh, vi_tri, [duc], luan, can_cu))

    # Nguyệt Đức
    duc_nguyet = NGUYET_DUC[chi_thang]
    vi_tri = [CUNG[i] for i, c in enumerate(tu_can) if STEMS[c] == duc_nguyet]
    if vi_tri:
        tinh, luan, can_cu = LUAN_THAN_SAT["Nguyệt Đức Quý Nhân"]
        kq.append(ThanSat("Nguyệt Đức Quý Nhân", tinh, vi_tri, [duc_nguyet], luan, can_cu))

    # Theo trụ Ngày
    tru_ngay = (tu_can[2], tu_chi[2])
    nhan = f"{STEMS[tru_ngay[0]]} {BRANCHES[tru_ngay[1]]}"
    if tru_ngay in KHOI_CUONG:
        kq.append(ThanSat(
            "Khôi Cương", "trung", ["ngày"], [nhan],
            "Ngày Khôi Cương (Canh Thìn, Canh Tuất, Nhâm Thìn, Mậu Tuất): tính cương"
            " nghị, thông minh, quyết đoán, có uy quyền; nhưng hình khắc lục thân, kỵ"
            " Tài Quan lộ rõ và kỵ bị xung. Vận Tài Quan tới dễ sa cơ.",
            "Nhật trụ thuộc bốn ngày Khôi Cương.",
        ))
    if tru_ngay in KIM_THAN:
        kq.append(ThanSat(
            "Kim Thần", "trung", ["ngày"], [nhan],
            "Ngày Kim Thần (Ất Sửu, Kỷ Tỵ, Quý Dậu): cương minh, tài trí; ưa vận Hỏa thì"
            " phát, kỵ vận Thủy.",
            "Nhật trụ thuộc ba ngày Kim Thần.",
        ))
    if tru_ngay in THAP_LINH:
        kq.append(ThanSat(
            "Thập Linh Nhật", "cát", ["ngày"], [nhan],
            "Ngày Thập Linh: thông minh linh hạt, trực giác tốt, ứng biến nhành; hợp"
            " nghề cần sự nhạy bén.",
            "Nhật trụ thuộc mười ngày Thập Linh.",
        ))
    if tru_ngay in CO_LOAN:
        kq.append(ThanSat(
            "Cô Loan Sát", "hung", ["ngày"], [nhan],
            "Cô Loan ở Nhật trụ: hôn nhân dễ muộn hoặc nhiều trắc trở, vợ chồng ít hòa"
            " hợp. Nên kết hôn muộn và chọn tuổi hợp để hóa giải.",
            "Nhật trụ thuộc nhóm Cô Loan (Giáp Dần, Ất Tỵ, Bính Ngọ, Đinh Tỵ, Mậu Thân,"
            " Mậu Ngọ, Kỷ Dậu, Canh Tý, Tân Hợi, Nhâm Tý, Quý Sửu...).",
        ))
    if tru_ngay in AM_DUONG_SAI_THAC:
        kq.append(ThanSat(
            "Âm Dương Sai Thác", "hung", ["ngày"], [nhan],
            "Âm Dương Sai Thác: việc lớn dễ lỡ nhịp, hôn nhân và hợp tác hay trắc trở"
            " 'sai một ly'; cần kỹ giấy tờ, cam kết rõ ràng.",
            "Nhật trụ thuộc mười hai ngày Âm Dương Sai Thác.",
        ))
    if tru_ngay in THAP_AC_DAI_BAI:
        kq.append(ThanSat(
            "Thập Ác Đại Bại", "hung", ["ngày"], [nhan],
            "Lộc rơi vào Không Vong: khó giữ của, tổ nghiệp dễ tan; nên tự thân lập"
            " nghiệp, tránh bảo lãnh - vay mượn.",
            "Nhật trụ thuộc mười ngày Thập Ác Đại Bại.",
        ))

    # Tam Kỳ (thiên can liên châu)
    for tên_kỳ, bộ in TAM_KY.items():
        if _co_lien_chau(tu_can, bộ):
            kq.append(ThanSat(
                "Tam Kỳ Quý Nhân", "cát", ["năm", "tháng", "ngày", "giờ"],
                [STEMS[c] for c in tu_can],
                f"{tên_kỳ} ({', '.join(STEMS[c] for c in bộ)}) liền nhau trong tứ trụ:"
                " tài năng khác thường, hoài bão lớn, học rộng, gặp việc lớn dễ thành."
                " Nếu rơi Không Vong thì thiên về ẩn dật.",
                "Ba Thiên Can của bộ tam kỳ liền nhau không cách quãng.",
            ))
            break

    # Thiên La Địa Võng
    lv = _thien_la_dia_vong(tu_chi)
    if lv:
        kq.append(lv)

    # Không Vong theo trụ
    for i, c in enumerate(tu_chi):
        if i == 2 or c not in nhat_khong:
            continue
        kq.append(ThanSat(
            "Không Vong (Nhật Không)", "hung", [CUNG[i]], [BRANCHES[c]],
            f"{CUNG_LABEL[CUNG[i]]} phạm Nhật Không ({BRANCHES[nhat_khong[0]]}"
            f" {BRANCHES[nhat_khong[1]]}): cung đó 'hư' - việc thuộc cung ấy dễ hư ảo,"
            " khó nhờ, thành rồi lại tan. Tài/Quan/Ấn rơi vào Không Vong thì lực giảm"
            " mạnh; gặp Xung hoặc Hợp giải thì đỡ.",
            "Theo tuần Lục Giáp của Nhật trụ.",
        ))

    thu_tu = {"cát": 0, "trung": 1, "hung": 2}
    kq.sort(key=lambda s: (thu_tu[s.tinh], s.ten))
    return kq


def _co_lien_chau(tu_can: List[int], bo: List[int]) -> bool:
    for i in range(len(tu_can) - 2):
        if sorted(tu_can[i : i + 3]) == sorted(bo):
            return True
    return False


def _thien_la_dia_vong(tu_chi: List[int]) -> Optional[ThanSat]:
    nhom_hoa = {2, 6, 10}
    nhom_thuy = {8, 0, 4}
    co_hoa = nhom_hoa.issubset(set(tu_chi))
    co_thuy = nhom_thuy.issubset(set(tu_chi))
    la = [CUNG[i] for i, c in enumerate(tu_chi) if c in (10, 11)]
    vong = [CUNG[i] for i, c in enumerate(tu_chi) if c in (4, 5)]
    ghi = []
    vi_tri: List[str] = []
    if co_hoa and la:
        ghi.append("Hỏa cục (Dần Ngọ Tuất) gặp Tuất Hợi là Thiên La")
        vi_tri += la
    if co_thuy and vong:
        ghi.append("Thủy cục (Thân Tý Thìn) gặp Thìn Tỵ là Địa Võng")
        vi_tri += vong
    if not ghi:
        return None
    return ThanSat(
        "Thiên La Địa Võng", "hung", sorted(set(vi_tri)),
        [BRANCHES[c] for c in (10, 11, 4, 5) if c in tu_chi],
        "; ".join(ghi) + ". Chủ về vướng víu, kiện tụng, tù tội hoặc bệnh kéo dài; gặp"
        " Thiên Nguyệt Nhị Đức thì hóa giải.",
        "Dần Ngọ Tuất kỵ Tuất Hợi (Thiên La); Thân Tý Thìn kỵ Thìn Tỵ (Địa Võng).",
    )


def tom_tat_than_sat(danh_sach: List[ThanSat]) -> str:
    if not danh_sach:
        return "Lá số không có Thần Sát đặc biệt trong bộ tra cứu."
    phan = []
    for nhom, nhan in (("cát", "Cát thần"), ("trung", "Trung tính"), ("hung", "Hung thần")):
        ten = [s.ten for s in danh_sach if s.tinh == nhom]
        if ten:
            phan.append(f"{nhan}: " + ", ".join(ten))
    return " | ".join(phan)
