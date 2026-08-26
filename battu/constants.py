"""Hằng số nền tảng của khóa Bát Tự (Tứ Trụ).

Đây là "source of truth" của engine: 10 Thiên Can, 12 Địa Chi, Tàng Can,
Thập Thần, Nạp Âm, Thập Nhị Trường Sinh, Không Vong, Thần Sát,
Hợp - Xung - Hình - Hại - Phá, 24 Tiết Khí.

Nguồn đối chiếu: 《渊海子平》《三命通会》《子平真诠》《滴天髓》 và các bảng
tra công khai (liệt kê trong README.md, mục "Nguồn tham khảo").
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

# ---------------------------------------------------------------- Thiên Can
STEMS: List[str] = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES: List[str] = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
STEM_HAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
BRANCH_HAN = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

YANG, YIN = "Dương", "Âm"
STEM_POLARITY: List[str] = [YANG if i % 2 == 0 else YIN for i in range(10)]
BRANCH_POLARITY: List[str] = [YANG if i % 2 == 0 else YIN for i in range(12)]

# ------------------------------------------------------------------ Ngũ hành
ELEMENTS: List[str] = ["Mộc", "Hỏa", "Thổ", "Kim", "Thủy"]
ELEMENT_HAN = {"Mộc": "木", "Hỏa": "火", "Thổ": "土", "Kim": "金", "Thủy": "水"}
STEM_ELEMENT: List[str] = ["Mộc", "Mộc", "Hỏa", "Hỏa", "Thổ", "Thổ", "Kim", "Kim", "Thủy", "Thủy"]
BRANCH_ELEMENT: List[str] = ["Thủy", "Thổ", "Mộc", "Mộc", "Thổ", "Hỏa",
                             "Hỏa", "Thổ", "Kim", "Kim", "Thổ", "Thủy"]

SHENG_NEXT: Dict[str, str] = {"Mộc": "Hỏa", "Hỏa": "Thổ", "Thổ": "Kim", "Kim": "Thủy", "Thủy": "Mộc"}
KE_NEXT: Dict[str, str] = {"Mộc": "Thổ", "Thổ": "Thủy", "Thủy": "Hỏa", "Hỏa": "Kim", "Kim": "Mộc"}
SHENG_PREV: Dict[str, str] = {v: k for k, v in SHENG_NEXT.items()}
KE_PREV: Dict[str, str] = {v: k for k, v in KE_NEXT.items()}

MAU_NGU_HANH = {"Mộc": "xanh lục, xanh lá", "Hỏa": "đỏ, hồng, tím, cam",
                "Thổ": "vàng, nâu đất", "Kim": "trắng, xám, ánh kim", "Thủy": "đen, xanh dương"}
PHUONG_NGU_HANH = {"Mộc": "Đông", "Hỏa": "Nam", "Thổ": "Trung tâm (và Đông Bắc/Tây Nam)",
                   "Kim": "Tây", "Thủy": "Bắc"}
MUA_NGU_HANH = {"Mộc": "Xuân", "Hỏa": "Hạ", "Thổ": "Tứ quý (tháng cuối mỗi mùa)",
                "Kim": "Thu", "Thủy": "Đông"}
SO_NGU_HANH = {"Mộc": "3, 8", "Hỏa": "2, 7", "Thổ": "5, 0", "Kim": "4, 9", "Thủy": "1, 6"}
TANG_PHU = {"Mộc": "Can - Đởm (gan, mật), gân, mắt", "Hỏa": "Tâm - Tiểu trường (tim, ruột non), mạch, lưỡi",
            "Thổ": "Tỳ - Vị (lá lách, dạ dày), cơ, miệng", "Kim": "Phế - Đại trường (phổi, ruột già), da lông, mũi",
            "Thủy": "Thận - Bàng quang (thận, bàng quang), xương, tai"}

# ------------------------------------------------------- Tàng Can (藏干)
HIDDEN_STEMS: List[List[int]] = [
    [9],            # Tý  -> Quý
    [5, 9, 7],      # Sửu -> Kỷ Quý Tân
    [0, 2, 4],      # Dần -> Giáp Bính Mậu
    [1],            # Mão -> Ất
    [4, 1, 9],      # Thìn -> Mậu Ất Quý
    [2, 6, 4],      # Tỵ  -> Bính Canh Mậu
    [3, 5],         # Ngọ -> Đinh Kỷ
    [5, 3, 1],      # Mùi -> Kỷ Đinh Ất
    [6, 8, 4],      # Thân -> Canh Nhâm Mậu
    [7],            # Dậu -> Tân
    [4, 7, 3],      # Tuất -> Mậu Tân Đinh
    [8, 0],         # Hợi -> Nhâm Giáp
]
HIDDEN_WEIGHTS: Dict[int, List[float]] = {1: [1.0], 2: [0.7, 0.3], 3: [0.6, 0.3, 0.1]}
HIDDEN_ROLE = ["Bản khí", "Trung khí", "Dư khí"]
CHI_NHOM = {0: "Tứ chính", 3: "Tứ chính", 6: "Tứ chính", 9: "Tứ chính",
            2: "Tứ sinh", 5: "Tứ sinh", 8: "Tứ sinh", 11: "Tứ sinh",
            4: "Tứ mộ", 7: "Tứ mộ", 10: "Tứ mộ", 1: "Tứ mộ"}
MO_KHO = {4: "Thủy khố (kho nước)", 10: "Hỏa khố (kho lửa)",
          1: "Kim khố (kho vàng)", 7: "Mộc khố (kho gỗ)"}

# ---------------------------------------------------------------- Thập Thần
TEN_GODS: Dict[Tuple[str, bool], str] = {
    ("same", True): "Tỷ Kiên", ("same", False): "Kiếp Tài",
    ("i_generate", True): "Thực Thần", ("i_generate", False): "Thương Quan",
    ("i_control", True): "Thiên Tài", ("i_control", False): "Chính Tài",
    ("controls_i", True): "Thất Sát", ("controls_i", False): "Chính Quan",
    ("generates_i", True): "Thiên Ấn", ("generates_i", False): "Chính Ấn",
}
THAP_THAN_GON: Dict[str, str] = {
    "Tỷ Kiên": "Tỷ", "Kiếp Tài": "Kiếp", "Thực Thần": "Thực", "Thương Quan": "Thương",
    "Thiên Tài": "Tài", "Chính Tài": "Tài", "Thất Sát": "Sát", "Chính Quan": "Quan",
    "Thiên Ấn": "Kiêu", "Chính Ấn": "Ấn",
}
NHOM_THAP_THAN: Dict[str, str] = {
    "Tỷ Kiên": "Đồng loại (Tỷ Kiếp)", "Kiếp Tài": "Đồng loại (Tỷ Kiếp)",
    "Thực Thần": "Ngã sinh (Thực Thương)", "Thương Quan": "Ngã sinh (Thực Thương)",
    "Thiên Tài": "Ngã khắc (Tài tính)", "Chính Tài": "Ngã khắc (Tài tính)",
    "Thất Sát": "Khắc ngã (Quan Sát)", "Chính Quan": "Khắc ngã (Quan Sát)",
    "Thiên Ấn": "Sinh ngã (Ấn tính)", "Chính Ấn": "Sinh ngã (Ấn tính)",
}
LUC_THAN: Dict[str, Dict[str, str]] = {
    # Thập Thần -> lục thân theo NAM mệnh / NỮ mệnh
    "Chính Ấn": {"nam": "Mẹ", "nữ": "Mẹ"},
    "Thiên Ấn": {"nam": "Mẹ kế, cô dì, người đỡ đầu", "nữ": "Mẹ kế, cô dì"},
    "Tỷ Kiên": {"nam": "Anh em trai, bạn đồng trang lứa", "nữ": "Chị em gái, bạn đồng trang lứa"},
    "Kiếp Tài": {"nam": "Chị em gái, đối thủ cạnh tranh", "nữ": "Anh em trai, đối thủ cạnh tranh"},
    "Thực Thần": {"nam": "Học trò, cấp dưới, con gái", "nữ": "Con gái"},
    "Thương Quan": {"nam": "Học trò, cấp dưới, bà nội", "nữ": "Con trai"},
    "Chính Tài": {"nam": "Vợ", "nữ": "Cha"},
    "Thiên Tài": {"nam": "Cha, người tình", "nữ": "Cha, cha chồng"},
    "Chính Quan": {"nam": "Con gái, cấp trên", "nữ": "Chồng"},
    "Thất Sát": {"nam": "Con trai, tiểu nhân, cấp trên khắc nghiệt", "nữ": "Người tình, tình nhân"},
}

# ------------------------------------------------ Thập Nhị Trường Sinh
TWELVE_STAGES: List[str] = ["Trường Sinh", "Mộc Dục", "Quan Đới", "Lâm Quan", "Đế Vượng",
                            "Suy", "Bệnh", "Tử", "Mộ", "Tuyệt", "Thai", "Dưỡng"]
BIRTH_POSITION: List[int] = [11, 6, 2, 9, 2, 9, 5, 0, 8, 3]
STAGE_SCORE: Dict[str, float] = {
    "Trường Sinh": 0.65, "Mộc Dục": 0.35, "Quan Đới": 0.75, "Lâm Quan": 0.95,
    "Đế Vượng": 1.0, "Suy": 0.4, "Bệnh": 0.25, "Tử": 0.1, "Mộ": 0.3,
    "Tuyệt": 0.05, "Thai": 0.2, "Dưỡng": 0.3,
}

# ----------------------------------------------------------- Nạp Âm 六十甲子
NAP_AM: List[str] = [
    "Hải Trung Kim", "Lư Trung Hỏa", "Đại Lâm Mộc", "Lộ Bàng Thổ", "Kiếm Phong Kim",
    "Sơn Đầu Hỏa", "Giản Hạ Thủy", "Thành Đầu Thổ", "Bạch Lạp Kim", "Dương Liễu Mộc",
    "Tuyền Trung Thủy", "Ốc Thượng Thổ", "Tích Lịch Hỏa", "Tùng Bách Mộc", "Trường Lưu Thủy",
    "Sa Trung Kim", "Sơn Hạ Hỏa", "Bình Địa Mộc", "Bích Thượng Thổ", "Kim Bạch Kim",
    "Phúc Đăng Hỏa", "Thiên Hà Thủy", "Đại Dịch Thổ", "Thóa Xuyến Kim", "Tang Đố Mộc",
    "Đại Khê Thủy", "Sa Trung Thổ", "Thiên Thượng Hỏa", "Thạch Lựu Mộc", "Đại Hải Thủy",
]
NAP_AM_NGHIA: Dict[str, str] = {
    "Hải Trung Kim": "Vàng trong biển - tài năng ẩn sâu, cần thời cuộc đánh thức mới phát.",
    "Lư Trung Hỏa": "Lửa trong lò - nội lực mạnh, cần vật dẫn (quý nhân, cơ hội) mới bùng.",
    "Đại Lâm Mộc": "Cây rừng lớn - có tầm vóc, che chở được người, hợp việc lớn.",
    "Lộ Bàng Thổ": "Đất ven đường - bền bỉ, thực tế, giao tế rộng.",
    "Kiếm Phong Kim": "Mũi kiếm - sắc bén, quyết đoán, hợp kỷ luật/kỹ thuật/quân sự.",
    "Sơn Đầu Hỏa": "Lửa đầu non - rực rỡ, dễ nổi tiếng nhưng bùng tắt thất thường.",
    "Giản Hạ Thủy": "Nước dưới khe - trầm tĩnh, thâm sâu, đi lên từ việc nhỏ.",
    "Thành Đầu Thổ": "Đất đầu thành - vững chắc, đáng tin, giữ được trọng trách.",
    "Bạch Lạp Kim": "Vàng chân nến - phải trui rèn mới thành vật quý, hậu vận tốt.",
    "Dương Liễu Mộc": "Cây dương liễu - mềm dẻo, linh hạt, đa cảm, khéo ứng xử.",
    "Tuyền Trung Thủy": "Nước trong suối - trong sạch, có nguồn, trí tuệ thành khiết.",
    "Ốc Thượng Thổ": "Đất trên mái - che chở người khác, trọng chữ tín.",
    "Tích Lịch Hỏa": "Lửa sấm sét - bộc phát mạnh, tài năng xuất chúng khi gặp thế.",
    "Tùng Bách Mộc": "Cây tùng bách - kiên cường, khí tiết, càng lớn tuổi càng vững.",
    "Trường Lưu Thủy": "Nước chảy dài - bền bỉ, đi xa, hợp di chuyển/thương mại.",
    "Sa Trung Kim": "Vàng trong cát - phải đãi lọc mới thấy giá trị, thành công muộn.",
    "Sơn Hạ Hỏa": "Lửa chân núi - ấm áp, hợp nghề phục vụ cộng đồng.",
    "Bình Địa Mộc": "Cây đồng bằng - dễ lớn nhưng cần chỗ dựa, hợp làm trong tập thể.",
    "Bích Thượng Thổ": "Đất trên vách - vững chãi, có vị trí, trọng thể diện.",
    "Kim Bạch Kim": "Vàng đã tính luyện - sắc sảo, thành phẩm, dễ nổi danh sớm.",
    "Phúc Đăng Hỏa": "Đèn thờ - soi sáng người khác, hợp giáo dục/y khóa/tâm linh.",
    "Thiên Hà Thủy": "Nước sông trời (mưa) - ban phát, ảnh hưởng rộng, khó nắm bắt.",
    "Đại Dịch Thổ": "Đất trạm dịch - rộng rãi, bao dung, hay di chuyển, trọng nghĩa.",
    "Thóa Xuyến Kim": "Vàng trang sức - tính xảo, thẩm mỹ, hợp nghệ thuật/kim hoàn.",
    "Tang Đố Mộc": "Cây dâu - nuôi dưỡng, hy sinh, gắn với dân sinh.",
    "Đại Khê Thủy": "Nước khe lớn - trí tuệ dồi dào, biến hóa, hợp học thuật.",
    "Sa Trung Thổ": "Đất trong cát - pha trộn, linh hạt, khó đoán định.",
    "Thiên Thượng Hỏa": "Lửa trên trời (mặt trời) - quang minh, danh vọng, lãnh đạo.",
    "Thạch Lựu Mộc": "Cây thạch lựu - cứng cỏi, chịu khắc nghiệt, hậu vận nhiều quả.",
    "Đại Hải Thủy": "Nước biển lớn - bao la, tham vọng lớn, hợp đại nghiệp.",
}

# ------------------------------------------------------- Không Vong (旬空)
TUAN_KHONG: Dict[Tuple[int, int], Tuple[int, int]] = {
    (0, 0): (10, 11), (0, 10): (8, 9), (0, 8): (6, 7),
    (0, 6): (4, 5), (0, 4): (2, 3), (0, 2): (0, 1),
}

# -------------------------------------------------------------- 24 Tiết Khí
JIEQI_NAMES: List[str] = [
    "Đông Chí", "Tiểu Hàn", "Đại Hàn", "Lập Xuân", "Vũ Thủy", "Kinh Trập",
    "Xuân Phân", "Thành Minh", "Cốc Vũ", "Lập Hạ", "Tiểu Mãn", "Mang Chủng",
    "Hạ Chí", "Tiểu Thử", "Đại Thử", "Lập Thu", "Xử Thử", "Bạch Lộ",
    "Thu Phân", "Hàn Lộ", "Sương Giáng", "Lập Đông", "Tiểu Tuyết", "Đại Tuyết",
]
#: 12 Tiết (节) phân định Nguyệt lệnh: tháng Dần bắt đầu từ Lập Xuân
JIE_OF_MONTH: Dict[int, int] = {2: 3, 3: 5, 4: 7, 5: 9, 6: 11, 7: 13,
                                8: 15, 9: 17, 10: 19, 11: 21, 0: 1, 1: 2}
ZHONGQI_OF_MONTH: Dict[int, int] = {2: 4, 3: 6, 4: 8, 5: 10, 6: 12, 7: 14,
                                    8: 16, 9: 18, 10: 20, 11: 22, 0: 0, 1: 2}
TEN_THANG_TIET: Dict[int, str] = {
    2: "Chính nguyệt (tháng Dần)", 3: "Tháng Hai (tháng Mão)", 4: "Tháng Ba (tháng Thìn)",
    5: "Tháng Tư (tháng Tỵ)", 6: "Tháng Năm (tháng Ngọ)", 7: "Tháng Sáu (tháng Mùi)",
    8: "Tháng Bảy (tháng Thân)", 9: "Tháng Tám (tháng Dậu)", 10: "Tháng Chín (tháng Tuất)",
    11: "Tháng Mười (tháng Hợi)", 0: "Tháng Một (tháng Tý)", 1: "Tháng Chạp (tháng Sửu)",
}
TEN_THANG_AM: List[str] = ["Tháng Giêng", "Tháng Hai", "Tháng Ba", "Tháng Tư", "Tháng Năm",
                           "Tháng Sáu", "Tháng Bảy", "Tháng Tám", "Tháng Chín", "Tháng Mười",
                           "Tháng Một", "Tháng Chạp"]

# ------------------------------------------ Hợp - Xung - Hình - Hại - Phá
LUC_HOP: Dict[int, int] = {0: 1, 1: 0, 2: 11, 11: 2, 3: 10, 10: 3,
                           4: 9, 9: 4, 5: 8, 8: 5, 6: 7, 7: 6}
LUC_HOP_HOA: Dict[Tuple[int, int], str] = {(0, 1): "Thổ", (2, 11): "Mộc", (3, 10): "Hỏa",
                                           (4, 9): "Kim", (5, 8): "Thủy", (6, 7): "Thổ"}
LUC_XUNG: Dict[int, int] = {i: (i + 6) % 12 for i in range(12)}
TAM_HOP: Dict[str, List[int]] = {"Hỏa": [2, 6, 10], "Kim": [5, 9, 1],
                                 "Thủy": [8, 0, 4], "Mộc": [11, 3, 7]}
TAM_HOI: Dict[str, List[int]] = {"Mộc": [2, 3, 4], "Hỏa": [5, 6, 7],
                                 "Kim": [8, 9, 10], "Thủy": [11, 0, 1]}
TUONG_HINH: Dict[int, int] = {0: 3, 3: 0, 2: 5, 5: 8, 8: 2, 1: 10, 10: 7, 7: 1,
                              4: 4, 6: 6, 9: 9, 11: 11}
NHOM_HINH: Dict[int, str] = {0: "Vô lễ chi hình", 3: "Vô lễ chi hình",
                             2: "Vô ân chi hình", 5: "Vô ân chi hình", 8: "Vô ân chi hình",
                             1: "Thị thế chi hình", 10: "Thị thế chi hình", 7: "Thị thế chi hình",
                             4: "Tự hình", 6: "Tự hình", 9: "Tự hình", 11: "Tự hình"}
LUC_HAI: Dict[int, int] = {0: 7, 7: 0, 1: 6, 6: 1, 2: 5, 5: 2, 3: 4, 4: 3,
                           8: 11, 11: 8, 9: 10, 10: 9}
TUONG_PHA: Dict[int, int] = {0: 9, 9: 0, 1: 4, 4: 1, 2: 11, 11: 2, 3: 6, 6: 3,
                             5: 10, 10: 5, 7: 8, 8: 7}
CAN_HOP: Dict[int, int] = {0: 5, 5: 0, 1: 6, 6: 1, 2: 7, 7: 2, 3: 8, 8: 3, 4: 9, 9: 4}
CAN_HOP_HOA: Dict[Tuple[int, int], str] = {(0, 5): "Thổ", (1, 6): "Kim", (2, 7): "Thủy",
                                           (3, 8): "Mộc", (4, 9): "Hỏa"}
CAN_XUNG: Dict[int, int] = {0: 6, 6: 0, 1: 7, 7: 1, 2: 8, 8: 2, 3: 9, 9: 3}

# ----------------------------------------------------------------- Thần Sát
THIEN_AT_QUY_NHAN: Dict[int, Tuple[int, int]] = {
    0: (1, 7), 4: (1, 7), 6: (1, 7), 1: (0, 8), 5: (0, 8),
    2: (11, 9), 3: (11, 9), 8: (3, 5), 9: (3, 5), 7: (2, 6),
}
VAN_XUONG: Dict[int, int] = {0: 5, 1: 6, 2: 8, 3: 9, 4: 8, 5: 9, 6: 11, 7: 0, 8: 2, 9: 3}
THAI_CUC: Dict[int, Tuple[int, ...]] = {
    0: (0, 6), 1: (0, 6), 2: (9, 3), 3: (9, 3), 4: (4, 10, 1, 7), 5: (4, 10, 1, 7),
    6: (2, 11), 7: (2, 11), 8: (5, 8), 9: (5, 8),
}
KIM_DU: Dict[int, int] = {0: 4, 1: 5, 2: 7, 3: 8, 4: 7, 5: 8, 6: 10, 7: 11, 8: 1, 9: 2}
LOC_THAN: Dict[int, int] = {0: 2, 1: 3, 2: 5, 3: 6, 4: 5, 5: 6, 6: 8, 7: 9, 8: 11, 9: 0}
DUONG_NHAN: Dict[int, int] = {0: 3, 1: 4, 2: 6, 3: 7, 4: 6, 5: 7, 6: 9, 7: 10, 8: 0, 9: 1}
HONG_DIEM: Dict[int, int] = {0: 6, 1: 8, 2: 2, 3: 2, 4: 4, 5: 4, 6: 10, 7: 6, 8: 7, 9: 6}
QUOC_AN: Dict[int, int] = {0: 10, 1: 11, 2: 1, 3: 2, 4: 1, 5: 2, 6: 4, 7: 5, 8: 7, 9: 8}
HOC_DUONG: Dict[int, int] = {i: BIRTH_POSITION[i] for i in range(10)}
TU_QUAN: Dict[int, int] = {0: 6, 1: 5, 2: 8, 3: 11, 4: 8, 5: 11, 6: 11, 7: 8, 8: 2, 9: 1}
NGUYEN_THAN: Dict[int, int] = {0: 7, 2: 1, 4: 10, 6: 4, 8: 1, 1: 8, 3: 11, 5: 5, 7: 2, 9: 8}
DICH_MA: Dict[int, int] = {8: 2, 0: 2, 4: 2, 2: 8, 6: 8, 10: 8, 5: 11, 9: 11, 1: 11,
                           11: 5, 3: 5, 7: 5}
DAO_HOA: Dict[int, int] = {8: 9, 0: 9, 4: 9, 2: 3, 6: 3, 10: 3, 5: 6, 9: 6, 1: 6,
                           11: 0, 3: 0, 7: 0}
TUONG_TINH: Dict[int, int] = {8: 0, 0: 0, 4: 0, 2: 6, 6: 6, 10: 6, 5: 9, 9: 9, 1: 9,
                              11: 3, 3: 3, 7: 3}
HOA_CAI: Dict[int, int] = {8: 4, 0: 4, 4: 4, 2: 10, 6: 10, 10: 10, 5: 1, 9: 1, 1: 1,
                           11: 7, 3: 7, 7: 7}
KIEP_SAT: Dict[int, int] = {8: 5, 0: 5, 4: 5, 2: 11, 6: 11, 10: 11, 5: 2, 9: 2, 1: 2,
                            11: 8, 3: 8, 7: 8}
VONG_THAN: Dict[int, int] = {8: 11, 0: 11, 4: 11, 2: 2, 6: 2, 10: 2, 5: 8, 9: 8, 1: 8,
                             11: 5, 3: 5, 7: 5}
TAI_SAT: Dict[int, int] = {8: 6, 0: 6, 4: 6, 2: 0, 6: 0, 10: 0, 5: 3, 9: 3, 1: 3,
                           11: 9, 3: 9, 7: 9}
CO_THAN: Dict[int, int] = {11: 2, 0: 2, 1: 2, 2: 5, 3: 5, 4: 5, 5: 8, 6: 8, 7: 8,
                           8: 11, 9: 11, 10: 11}
QUA_TU: Dict[int, int] = {11: 10, 0: 10, 1: 10, 2: 1, 3: 1, 4: 1, 5: 4, 6: 4, 7: 4,
                          8: 7, 9: 7, 10: 7}
THIEN_DUC: Dict[int, str] = {2: "Đinh", 3: "Thân", 4: "Nhâm", 5: "Tân", 6: "Hợi", 7: "Giáp",
                             8: "Quý", 9: "Dần", 10: "Bính", 11: "Ất", 0: "Tỵ", 1: "Canh"}
NGUYET_DUC: Dict[int, str] = {2: "Bính", 6: "Bính", 10: "Bính", 8: "Nhâm", 0: "Nhâm", 4: "Nhâm",
                              11: "Giáp", 3: "Giáp", 7: "Giáp", 5: "Canh", 9: "Canh", 1: "Canh"}
KIM_THAN: Tuple[Tuple[int, int], ...] = ((1, 1), (5, 5), (9, 9))
THAP_LINH: Tuple[Tuple[int, int], ...] = ((0, 4), (1, 8), (2, 4), (3, 11), (4, 10),
                                          (6, 1), (6, 8), (7, 0), (8, 10), (9, 7))
KHOI_CUONG: Tuple[Tuple[int, int], ...] = ((6, 4), (6, 10), (8, 4), (4, 10))
AM_DUONG_SAI_THAC: Tuple[Tuple[int, int], ...] = ((2, 0), (3, 5), (5, 1), (6, 7), (7, 8),
                                                   (8, 9), (8, 10), (8, 11), (9, 0), (9, 4),
                                                   (8, 4), (1, 6))
THAP_AC_DAI_BAI: Tuple[Tuple[int, int], ...] = ((0, 4), (1, 5), (8, 8), (9, 9), (2, 1),
                                                 (3, 0), (4, 10), (5, 11), (6, 7), (7, 6))
CO_LOAN: Tuple[Tuple[int, int], ...] = ((0, 2), (1, 5), (2, 6), (3, 5), (4, 8), (5, 9),
                                        (6, 0), (7, 11), (8, 0), (9, 1), (4, 6), (5, 6))
TAM_KY: Dict[str, List[int]] = {"Thiên thượng tam kỳ": [0, 4, 6], "Địa hạ tam kỳ": [1, 2, 3],
                                "Nhân trung tam kỳ": [8, 9, 7]}


def vuong_tuong(month_element: str, day_element: str) -> str:
    """Vượng / Tướng / Hưu / Tù / Tử của Nhật chủ theo Nguyệt lệnh."""
    if month_element == day_element:
        return "Vượng"
    if SHENG_NEXT[month_element] == day_element:
        return "Tướng"
    if SHENG_PREV[month_element] == day_element:
        return "Hưu"
    if KE_PREV[month_element] == day_element:
        return "Tù"
    return "Tử"


CUNG_VI_TRONG_SO: Dict[str, float] = {"năm": 1.0, "tháng": 2.0, "ngày": 1.4, "giờ": 1.2}
CUNG_VI_TEN: Dict[str, str] = {
    "năm": "Niên trụ - cung Tổ tiên, Ông bà/Cha mẹ (vận 1-16 tuổi)",
    "tháng": "Nguyệt trụ - cung Phụ mẫu, Anh em (vận 17-32 tuổi)",
    "ngày": "Nhật trụ - cung Phu thê, bản thân và bạn đời (vận 33-48 tuổi)",
    "giờ": "Thời trụ - cung Tử tức, con cái và hậu vận (vận 49 tuổi trở đi)",
}
CUNG_VI_VIET_TAT = {"năm": "Năm", "tháng": "Tháng", "ngày": "Ngày", "giờ": "Giờ"}

THANH_PHO: Dict[str, Tuple[Optional[float], Optional[float], float]] = {
    "Hà Nội (Việt Nam)": (105.85, 21.03, 7.0),
    "TP. Hồ Chí Minh (Việt Nam)": (106.66, 10.82, 7.0),
    "Đà Nẵng (Việt Nam)": (108.22, 16.07, 7.0),
    "Huế (Việt Nam)": (107.58, 16.46, 7.0),
    "Cần Thơ (Việt Nam)": (105.78, 10.03, 7.0),
    "Nha Trang (Việt Nam)": (109.19, 12.24, 7.0),
    "Đà Lạt (Việt Nam)": (108.44, 11.94, 7.0),
    "Vinh (Việt Nam)": (105.68, 18.68, 7.0),
    "Hải Phòng (Việt Nam)": (106.68, 20.86, 7.0),
    "Bangkok (Thái Lan)": (100.5, 13.75, 7.0),
    "Phnom Penh (Campuchia)": (104.92, 11.56, 7.0),
    "Vientiane (Lào)": (102.63, 17.97, 7.0),
    "Bắc Kinh (Trung Quốc)": (116.4, 39.9, 8.0),
    "Thượng Hải (Trung Quốc)": (121.47, 31.23, 8.0),
    "Quảng Châu (Trung Quốc)": (113.26, 23.13, 8.0),
    "Đài Bắc (Đài Loan)": (121.56, 25.03, 8.0),
    "Tokyo (Nhật Bản)": (139.69, 35.68, 9.0),
    "Seoul (Hàn Quốc)": (126.98, 37.57, 9.0),
    "Singapore": (103.82, 1.35, 8.0),
    "Paris (Pháp)": (2.35, 48.86, 1.0),
    "London (Anh)": (-0.13, 51.51, 0.0),
    "Berlin (Đức)": (13.4, 52.52, 1.0),
    "Moskva (Nga)": (37.62, 55.75, 3.0),
    "New York (Mỹ)": (-74.01, 40.71, -5.0),
    "Los Angeles (Mỹ)": (-118.24, 34.05, -8.0),
    "Sydney (Úc)": (151.21, -33.87, 10.0),
    "Không hiệu chỉnh (dùng nguyên giờ đồng hồ)": (None, None, 0.0),
}


# ---------------------------------------------------- ASCII alias (chống lỗi encóding)
# Các bí danh thuần ASCII trỏ tới hằng số có tên chứa dấu tiếng Việt, giúp module
# khác import an toàn trên mọi hệ thống file.
CAN_XUNG = CAN_XUNG


# ----------------------------------------------- Bí danh ASCII (chống lệch encóding)
# Tên gốc có dấu được giữ nguyên; các bí danh thuần ASCII dưới đây là cách
# import khuyến nghị cho các module nội bộ và cho người dùng thư viện.
