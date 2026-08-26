"""Thập Thần (十神) - quan hệ giữa Nhật Can và một Thiên Can khác."""

from __future__ import annotations

from typing import Dict, List

from .constants import (
    KE_NEXT,
    KE_PREV,
    LUC_THAN,
    NHOM_THAP_THAN,
    SHENG_NEXT,
    SHENG_PREV,
    STEM_ELEMENT,
    STEM_POLARITY,
    STEMS,
    TEN_GODS,
    THAP_THAN_GON,
)


def quan_he(hanh_a: str, hanh_b: str) -> str:
    """Quan hệ của A đối với B."""
    if hanh_a == hanh_b:
        return "same"
    if SHENG_NEXT[hanh_a] == hanh_b:
        return "i_generate"
    if KE_NEXT[hanh_a] == hanh_b:
        return "i_control"
    if KE_PREV[hanh_a] == hanh_b:
        return "controls_i"
    if SHENG_PREV[hanh_a] == hanh_b:
        return "generates_i"
    raise ValueError(f"Không xác định được quan hệ {hanh_a} - {hanh_b}")


def thap_than(nhat_can: int, can_khac: int) -> str:
    qh = quan_he(STEM_ELEMENT[nhat_can], STEM_ELEMENT[can_khac])
    dong = STEM_POLARITY[nhat_can] == STEM_POLARITY[can_khac]
    return TEN_GODS[(qh, dong)]


def thap_than_gon(nhat_can: int, can_khac: int) -> str:
    return THAP_THAN_GON[thap_than(nhat_can, can_khac)]


def nhom_thap_than(ten: str) -> str:
    return NHOM_THAP_THAN[ten]


def luc_than(ten_thap_than: str, gioi_tinh: str) -> str:
    """Quy Thập Thần về Lục thân (người thân trong đời thực)."""
    gt = "nam" if str(gioi_tinh).lower() in ("nam", "male", "m", "nam giới", "trai") else "nữ"
    return LUC_THAN.get(ten_thap_than, {}).get(gt, "")


def bang_thap_than(nhat_can: int) -> Dict[str, str]:
    return {STEMS[i]: thap_than(nhat_can, i) for i in range(10)}


MO_TA_THAP_THAN: Dict[str, str] = {
    "Tỷ Kiên": (
        "Đồng loại cùng âm dương với Nhật chủ: tự lập, tự chủ, ngang hàng. Đại diện"
        " cho anh em, bạn bè, đồng nghiệp, đối thủ cạnh tranh. Tỷ Kiên vượng thì ý chí"
        " mạnh, ít chịu phục tùng, tự tay làm lấy; nhưng tiền vào tay rồi dễ chia cho"
        " người khác, khó tích lũy một mình."
    ),
    "Kiếp Tài": (
        "Đồng loại khác âm dương với Nhật chủ: tranh đạt và hợp tác song hành. Đại"
        " diện cho bạn bè, đối tác, người cùng giới. Kiếp Tài vượng thì mạnh bạo, dám"
        " liều, quảng giao; nhưng cũng dễ bị cướp công - cướp tài, hôn nhân dễ có"
        " người thứ ba xen vào."
    ),
    "Thực Thần": (
        "Ngã sinh cùng âm dương: tài hóa, khẩu phúc, sự ôn hòa và hưởng thụ. Thực Thần"
        " là 'Tài nguyên thần' - nguồn sinh ra tiền bạc một cách tự nhiên; hợp nghệ"
        " thuật, ẩm thực, giáo dục, sáng tạo, làm việc có chiều sâu và bền."
    ),
    "Thương Quan": (
        "Ngã sinh khác âm dương: tài trí sắc sảo, cá tính mạnh, không chịu khuôn phép."
        " Thương Quan khắc Quan nên giỏi chuyên môn mà kỵ quan trường, dễ va chạm cấp"
        " trên; hợp nghề tự do, kỹ thuật, nghệ thuật, luật, truyền thông. Nữ mệnh"
        " Thương Quan vượng thường kén chọn và hôn nhân nhiều sóng gió."
    ),
    "Thiên Tài": (
        "Ngã khắc cùng âm dương (Lệch Tài): tiền lớn, tiền bất ngờ, dòng tiền lưu"
        " động, kinh doanh, đầu tư, quan hệ rộng. Thiên Tài vượng thì hào phóng, giỏi"
        " ngoại giao, dám bỏ vốn; cũng dễ hao vì tình cảm và vì người khác."
    ),
    "Chính Tài": (
        "Ngã khắc khác âm dương: tiền lương, tài sản ổn định, sự cần kiệm và trách"
        " nhiệm. Với năm mệnh, Chính Tài còn là sao Vợ. Chính Tài vượng thì thực tế,"
        " biết giữ của, làm giàu chậm mà chắc, cố trọng cam kết."
    ),
    "Thất Sát": (
        "Khắc ngã cùng âm dương (Thiên Quan): uy quyền, áp lực, cạnh tranh, kỷ luật,"
        " hành động quyết liệt. Thất Sát có chế (Thực Thần chế Sát hoặc Ấn hóa Sát)"
        " thì thành võ quyền, lãnh đạo, doanh nhân lớn; vô chế thì nóng nảy, thị phi,"
        " tai ách, bệnh tật."
    ),
    "Chính Quan": (
        "Khắc ngã khác âm dương: danh phận, chức vị, quy tắc, trách nhiệm, học hành"
        " thi cử; với nữ mệnh là sao Chồng. Chính Quan thành tú thì có địa vị, trọng"
        " chữ tín, hợp nhà nước và tập đoàn lớn. Quan nhiều mà thân nhược thì biến"
        " thành áp lực đè nặng."
    ),
    "Thiên Ấn": (
        "Sinh ngã cùng âm dương (Lệch Ấn/Kiêu thần): học thuật chuyên sâu, trực giác,"
        " nghề kỹ thuật - y dược - huyền học, tính cách hướng nội. Thiên Ấn vượng thì"
        " thông minh sắc bén nhưng dễ đa nghi, cô độc; Kiêu gặp Thực Thần thì thành"
        " 'Kiêu đạt Thực' - mất nguồn sinh sống."
    ),
    "Chính Ấn": (
        "Sinh ngã khác âm dương: học vấn, bằng cấp, danh dự, sự che chở của mẹ và quý"
        " nhân. Chính Ấn vượng thì nhân hậu, hiếu học, có phúc ấm, hợp giáo dục - văn"
        " hóa - hành chính. Ấn quá vượng thì ỷ lại, thiếu quyết đoán, nghĩ nhiều làm ít."
    ),
}


def mo_ta_thap_than(ten: str) -> str:
    return MO_TA_THAP_THAN.get(ten, "")


def vong_sinh_khac() -> List[str]:
    return [
        "Tương sinh: Mộc sinh Hỏa - Hỏa sinh Thổ - Thổ sinh Kim - Kim sinh Thủy - Thủy sinh Mộc.",
        "Tương khắc: Mộc khắc Thổ - Thổ khắc Thủy - Thủy khắc Hỏa - Hỏa khắc Kim - Kim khắc Mộc.",
        "Sinh nhiều quá thì thành 'mẫu từ diệt tử'; khắc nhiều quá thì thành 'quan sát công thân'.",
    ]
