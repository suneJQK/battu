"""Tương quan trong nguyên cục: Hợp - Xung - Hình - Hại - Phá - Hội - Mộ - Không Vong."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from .constants import (
    BRANCHES,
    CAN_HOP,
    CAN_HOP_HOA,
    CAN_XUNG,
    CHI_NHOM,
    LUC_HAI,
    LUC_HOP,
    LUC_HOP_HOA,
    LUC_XUNG,
    MO_KHO,
    NHOM_HINH,
    STEMS,
    TAM_HOP,
    TAM_HOI,
    TUONG_HINH,
    TUONG_PHA,
)

CUNG = ["năm", "tháng", "ngày", "giờ"]

THU_TU_TINH = {"hung": 0, "trung": 1, "cát": 2}


@dataclass
class TuongQuan:
    loai: str
    tinh: str
    cac_cung: List[str]
    mo_ta: str
    luan: str = ""


def _key(a: int, b: int) -> Tuple[int, int]:
    return (min(a, b), max(a, b))


def phan_tich_tuong_quan(
    tu_can: List[int], tu_chi: List[int], nhat_khong: Tuple[int, int]
) -> List[TuongQuan]:
    kq: List[TuongQuan] = []

    # ---------------- Thiên Can ----------------
    for i in range(4):
        for j in range(i + 1, 4):
            a, b = tu_can[i], tu_can[j]
            if CAN_HOP.get(a) == b:
                hóa = CAN_HOP_HOA[_key(a, b)]
                kq.append(TuongQuan(
                    "Can hợp", "trung", [CUNG[i], CUNG[j]],
                    f"{STEMS[a]} ({CUNG[i]}) hợp {STEMS[b]} ({CUNG[j]}) hóa {hóa}",
                    f"Can hợp hóa {hóa}: hai bên ràng buộc, tình nghĩa nhưng cũng trói"
                    f" buộc. Hóa thành {hóa} thì khí {hóa} trong mệnh tăng; nếu nhiều can"
                    " cùng hợp một (tranh hợp) thì hợp mà không hóa, lực giảm.",
                ))
            if CAN_XUNG.get(a) == b:
                kq.append(TuongQuan(
                    "Can xung", "hung", [CUNG[i], CUNG[j]],
                    f"{STEMS[a]} ({CUNG[i]}) xung {STEMS[b]} ({CUNG[j]})",
                    "Thiên Can tương xung: hai khuynh hướng đối nghịch cùng hiện diện,"
                    " nội tâm hay mâu thuẫn, công việc dễ đổi hướng.",
                ))

    # ---------------- Lục hợp ----------------
    for i in range(4):
        for j in range(i + 1, 4):
            a, b = tu_chi[i], tu_chi[j]
            if LUC_HOP.get(a) == b:
                hóa = LUC_HOP_HOA[_key(a, b)]
                kq.append(TuongQuan(
                    "Lục hợp", "cát", [CUNG[i], CUNG[j]],
                    f"{BRANCHES[a]} ({CUNG[i]}) hợp {BRANCHES[b]} ({CUNG[j]}) hóa {hóa}",
                    f"Lục hợp hóa {hóa}: hòa hợp, gắn bó, được trợ lực. Hợp ở trụ"
                    " Năm-Tháng là hợp với gia đình gốc; Ngày-Giờ là hợp với bạn đời và"
                    " con cái. Hóa thành Hỷ thần thì rất tốt, hóa thành Kỵ thần thì"
                    " 'tham hợp vong xung' - mất lực.",
                ))

    # ---------------- Lục xung ----------------
    for i in range(4):
        for j in range(i + 1, 4):
            a, b = tu_chi[i], tu_chi[j]
            if LUC_XUNG[a] == b:
                kq.append(TuongQuan(
                    "Lục xung", "hung", [CUNG[i], CUNG[j]],
                    f"{BRANCHES[a]} ({CUNG[i]}) xung {BRANCHES[b]} ({CUNG[j]})",
                    "Lục xung: động, thay đổi, xa cách, va chạm. Xung Niên-Nguyệt là sớm"
                    " rời gia đình gốc; xung Nhật-Thời là vợ chồng/con cái dễ bất hòa"
                    " hoặc ở xa nhau. Xung cũng là 'động' - chuyển nhà, đổi việc, đi xa."
                    " Kỵ thần bị xung thì thành tai ách, Hỷ thần bị xung thì mất chỗ dựa.",
                ))

    # ---------------- Tam hợp / Bán hợp ----------------
    for hành, bộ in TAM_HOP.items():
        có = sorted({tu_chi[i] for i in range(4) if tu_chi[i] in bộ})
        if len(có) == 3:
            vi_tri = [CUNG[i] for i in range(4) if tu_chi[i] in bộ]
            kq.append(TuongQuan(
                "Tam hợp", "trung", vi_tri,
                f"{' '.join(BRANCHES[c] for c in bộ)} hợp thành {hành} cục",
                f"Tam hợp {hành} cục: khí {hành} vượng lên rõ rệt, thành 'đảng' - một thế"
                f" lực lớn. Nếu {hành} là Hỷ thần thì đại cát (sự nghiệp thành khối); là"
                " Kỵ thần thì họa cũng lớn.",
            ))
        elif len(có) == 2 and LUC_XUNG[có[0]] != có[1]:
            vi_tri = [CUNG[i] for i in range(4) if tu_chi[i] in có]
            kq.append(TuongQuan(
                "Bán hợp", "trung", vi_tri,
                f"{BRANCHES[có[0]]} - {BRANCHES[có[1]]} bán hợp {hành}",
                f"Bán hợp {hành}: khí {hành} được tăng cường một phần, chưa thành cục."
                " Cần Đại vận/Lưu niên bồi thêm chi còn thiếu mới thực sự phát.",
            ))

    # ---------------- Tam hội ----------------
    for hành, bộ in TAM_HOI.items():
        if all(c in tu_chi for c in bộ):
            kq.append(TuongQuan(
                "Tam hội", "trung", [CUNG[i] for i in range(4) if tu_chi[i] in bộ],
                f"{' '.join(BRANCHES[c] for c in bộ)} hội {hành} phương",
                f"Tam hội phương: khí {hành} cực vượng (mạnh hơn cả tam hợp), mệnh"
                f" nghiêng hẳn về {hành}. Đây là dấu hiệu của Tòng Cách hoặc một đời"
                " người bị chi phối mạnh bởi một loại năng lượng.",
            ))

    # ---------------- Tương hình ----------------
    for i in range(4):
        for j in range(i + 1, 4):
            a, b = tu_chi[i], tu_chi[j]
            if TUONG_HINH[a] == b:
                kq.append(TuongQuan(
                    "Hình", "hung", [CUNG[i], CUNG[j]],
                    f"{BRANCHES[a]} ({CUNG[i]}) hình {BRANCHES[b]} ({CUNG[j]})"
                    f" - {NHOM_HINH[a]}",
                    "Tương hình: thị phi, kiện tụng, hình thương, mổ xẻ, tâm lý tự dày"
                    " vò. Hình ở trụ Ngày-Giờ thường ứng vào bản thân và con cái; có"
                    " Thiên Nguyệt Đức hoặc Quý Nhân thì giảm nhẹ.",
                ))
    vi_tri_chi: Dict[int, List[int]] = {}
    for i, c in enumerate(tu_chi):
        vi_tri_chi.setdefault(c, []).append(i)
    for c, idxs in vi_tri_chi.items():
        if len(idxs) >= 2 and TUONG_HINH[c] == c:
            kq.append(TuongQuan(
                "Hình", "hung", [CUNG[i] for i in idxs],
                f"{BRANCHES[c]} tự hình ({', '.join(CUNG[i] for i in idxs)})",
                f"{BRANCHES[c]} tự hình: tự làm khó mình, lặp lại sai lầm, dễ lo âu - cố"
                " chấp; cần tiết chế cảm xúc, tránh quyết định lúc nóng.",
            ))

    # ---------------- Lục hại ----------------
    for i in range(4):
        for j in range(i + 1, 4):
            a, b = tu_chi[i], tu_chi[j]
            if LUC_HAI[a] == b:
                kq.append(TuongQuan(
                    "Hại", "hung", [CUNG[i], CUNG[j]],
                    f"{BRANCHES[a]} ({CUNG[i]}) hại {BRANCHES[b]} ({CUNG[j]})",
                    "Lục hại (xuyên): ngầm phá, hiểu lầm, người thân hóa người dưng, tiểu"
                    " nhân ám toán. Lực nhẹ hơn xung - hình nhưng dai dẳng, khó thấy.",
                ))

    # ---------------- Tương phá ----------------
    for i in range(4):
        for j in range(i + 1, 4):
            a, b = tu_chi[i], tu_chi[j]
            if TUONG_PHA[a] == b:
                kq.append(TuongQuan(
                    "Phá", "hung", [CUNG[i], CUNG[j]],
                    f"{BRANCHES[a]} ({CUNG[i]}) phá {BRANCHES[b]} ({CUNG[j]})",
                    "Tương phá: hư hao, đổ vỡ giữa chừng, việc gần thành thì hỏng. Lực"
                    " yếu nhất trong các loại.",
                ))

    # ---------------- Mộ / Khố ----------------
    for i, c in enumerate(tu_chi):
        if CHI_NHOM[c] == "Tứ mộ":
            kq.append(TuongQuan(
                "Mộ/Khố", "trung", [CUNG[i]],
                f"{BRANCHES[c]} ({CUNG[i]}) là {MO_KHO.get(c, 'Mộ')}",
                f"{BRANCHES[c]} thuộc Tứ Mộ (kho). Gặp Xung thì 'mở kho' - phát tài phát"
                " quý bất ngờ; gặp Hợp thì 'đóng kho' - bị chôn, khó lấy ra.",
            ))

    # ---------------- Không Vong ----------------
    for i, c in enumerate(tu_chi):
        if i != 2 and c in nhat_khong:
            kq.append(TuongQuan(
                "Không Vong", "hung", [CUNG[i]],
                f"{BRANCHES[c]} ({CUNG[i]}) phạm Không Vong",
                "Không Vong: cung đó hư ảo, được rồi mất. Nếu chi Không Vong lại bị Xung"
                " hoặc được Hợp giải thì hết Không.",
            ))

    kq.sort(key=lambda x: (THU_TU_TINH[x.tinh], x.loai, x.mo_ta))
    return kq


def tom_tat_tuong_quan(danh_sach: List[TuongQuan]) -> str:
    if not danh_sach:
        return "Nguyên cục không có Hợp/Xung/Hình/Hại/Phá đáng kể."
    return "; ".join(f"{x.loai}: {x.mo_ta}" for x in danh_sach)
