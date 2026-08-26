# 🀄 battu — Hệ Thống Luận Giải Bát Tự (Tứ Trụ)

Chương trình lập lá số và luận giải **Bát Tự / Tứ Trụ** (八字 / 四柱) bằng tiếng Việt,
kết hợp **engine lịch pháp tự tính** (không phụ thuộc API) với **Đại sư luận giải AI**
theo phương pháp **Manh Phái** (盲派) và kho tri thức từ sách *Tiểu Nguyệt Hồ*.

---

## Điểm khác biệt so với một app "dán ảnh hỏi AI"

| | Cách thường gặp | battu |
|---|---|---|
| Tứ trụ | Đọc từ ảnh (OCR) → có thể sai | **Tự tính** từ ngày/giờ/nơi sinh, tới phút |
| Nguyệt lệnh | Lấy theo tháng âm lịch | Lấy theo **thời khắc Tiết khí** thật (节) |
| Giờ sinh | Giờ trên giấy khai sinh | Quy **chân Thái Dương thời** theo kinh độ |
| Luận giải | AI tự suy diễn | AI nhận **số liệu engine + ngữ cảnh sách** |
| Kiểm chứng | Không có | **163 kiểm thử** pytest cho engine |

---

## Cài đặt

```bash
pip install -r requirements.txt
```

`sxtwl` là thư viện lịch vạn niên độ chính xác thiên văn. **Nên cài** — nếu thiếu,
engine tự fallback sang thuật toán Meeus nhưng độ chính xác tiết khí giảm.

Khai báo khoá API Gemini (chỉ cần cho phần AI, không cần cho phần lập lá số):

```bash
export GEMINI_API_KEY="..."
```

## Chạy

```bash
# Giao diện web
streamlit run run.py

# Dòng lệnh (không cần API key)
python cli.py 1990-05-15 10:30 nam --ten "Nguyễn Văn A" --md baocao.md
python cli.py 1984-02-04 16:00 nu --khong-hieu-chinh-gio
python cli.py --ds-noi          # liệt kê nơi sinh hỗ trợ
```

`app.py` là bản gốc (chỉ OCR ảnh) được giữ lại để tham chiếu; entry point mới là `run.py`.

---

## Kiến trúc

```
run.py                Giao diện Streamlit (5 trang)
cli.py                Lập lá số & xuất báo cáo từ dòng lệnh
battu/
├── constants.py      Bảng tra: can chi, tàng can, nạp âm, thần sát, quan hệ ngũ hành…
├── calendar.py       Tiết khí, Tứ trụ, chân Thái Dương thời, Không Vong
├── ten_god.py        Thập Thần, Lục Thân
├── shensha.py        Thần Sát (~40 sao)
├── relations.py      Hợp / Xung / Hình / Hại / Phá / Mộ Khố / Không Vong
├── strength.py       Đếm ngũ hành, Vượng suy, Thập nhị Trường Sinh, Hỷ Dụng
├── pattern.py        Cách Cục (Bát Chính Cách + Biến Cách)
├── luck.py           Khởi vận, Đại vận, Lưu niên, Tiểu vận
├── chart.py          Lắp ráp thành một LaSo hoàn chỉnh
├── report.py         Báo cáo Markdown / văn bản thuần / prompt ngữ cảnh
├── knowledge.py      Nạp & truy hồi kho tri thức Manh Phái (jsonl)
├── ai.py             Dựng prompt + gọi Gemini
├── tts.py            edge-tts, cắt đoạn, bỏ tiền tố đề mục
└── ui/               5 trang Streamlit
data/system_prompt.txt          Nhân cách "Đại sư Manh Phái"
output_data/finetune_chat.jsonl Kho tri thức (51 mục, ~548k ký tự)
```

### 1. Lịch pháp (`calendar.py`)

- **Tiết khí** tính bằng `sxtwl` (24 tiết khí, độ chính xác thiên văn). Trụ Năm đổi
  tại **Lập Xuân**, trụ Tháng đổi tại **12 Tiết** (节) — không phải mùng 1 âm lịch.
- **Chân Thái Dương thời** = giờ đồng hồ + `4 × (kinh độ − 15 × múi_giờ)` + Equation
  of Time (công thức NOAA Solar Calculator, sai số < 3 giây). Ví dụ Hà Nội
  15/05/1990 10:30 → **10:37**.
- **Giờ Tý muộn (23:00–23:59)**: mặc định *giữ* trụ Ngày, chỉ đổi can giờ; bật
  `ty_som_doi_ngay=True` nếu theo quy ước "vãn Tý đổi nhật".

### 2. Vượng suy & Hỷ Dụng (`strength.py`)

Chấm điểm theo phép Tử Bình truyền thống: **đắc lệnh** (nguyệt lệnh, 30 điểm) —
**đắc địa** (nhật/giờ chi 18 điểm, niên chi 12 điểm, nhân với điểm Thập nhị Trường Sinh)
— **đắc thế** (các can khác, 10 điểm, có trọng số theo Thập Thần) + điểm căn tàng can.

> ⚠️ System prompt Manh Phái **không** lấy Nhật chủ vượng suy làm trung tâm. Phần này
> là **góc nhìn tham chiếu** được trình bày tách bạch; phần luận AI dùng Thể–Dụng,
> Công Thần–Phế Thần, Tố Công làm gốc.

### 3. Cách Cục (`pattern.py`)

Thứ tự xét: **Tòng Cách** (tỷ lệ ≤ 0.12 và vô căn) → **Chuyên Vượng** (≥ 0.72) →
**Kiến Lộc / Nguyệt Nhận** (nguyệt lệnh chính là Lộc/Nhận) → **Bát Chính Cách**
(lấy Bản khí nguyệt lệnh trước, sau đó mới xét Trung/Dư khí thấu can). Cách bị
**phá** (−18 điểm) khi có can khác khắc dụng thần trong Chính Quan / Chính Ấn / Thực Thần.

### 4. Vận hạn (`luck.py`)

Dương nam / Âm nữ → **thuận** (tính tới Tiết kế); Âm nam / Dương nữ → **nghịch**.
Số ngày ÷ 3 = năm khởi vận, dư × 4 = tháng. Đại vận = trụ Tháng ±1 mỗi 10 năm.
Tiểu vận mốc tại **trụ Giờ** (Bính Dần cho nam/thuận, Nhâm Thân cho nữ/nghịch).

### 5. Luận giải AI (`ai.py` + `knowledge.py`)

`dựng_prompt()` ghép: system prompt Manh Phái (~21k ký tự) + **ngữ cảnh số liệu engine**
+ **4 tiết sách** chọn theo từ khoá chủ đề và theo Thập Thần/Thần Sát có trong lá số.
Prompt mẫu cho lá số 1990 dài ~25.700 ký tự.

---

## Ví dụ output

```
$ python cli.py 1990-05-15 10:30 nam --ten "Nguyễn Văn A"

BÁT TỰ               : Canh Ngọ Tân Tỵ Canh Thìn Tân Tỵ   (庚午 辛巳 庚辰 辛巳)
Chân Thái Dương thời : 10:37 15/05/1990  (hiệu chỉnh +7.3 phút)
Nguyệt lệnh          : Lập Hạ (09:35 06/05/1990)
Nạp âm bản mệnh      : Lộ Bàng Thổ
NGŨ HÀNH  : Mộc 3.9%, Hỏa 24.3%, Thổ 13.5%, Kim 57.0%, Thủy 1.3%
VƯỢNG SUY : 50.1/96.0 = 52.2% — Trung hòa thiên vượng
DỤNG THẦN : Hỏa/Thủy/Mộc  |  KỴ: Kim/Thổ
CÁCH CỤC  : Thất Sát Cách (Chính cách, thành cách)
ĐẠI VẬN   : khởi 7 tuổi 4 tháng · hiện tại Giáp Thân (2017-2026) · lưu niên 2026 Bính Ngọ
```

---

## Kiểm thử

```bash
python -m pytest -q          # 163 passed
```

Bao gồm: thời khắc tiết khí đối chiếu lịch công bố (dung sai 5 phút), Tứ trụ tại
ranh giới Lập Xuân, Ngũ Thử Độn, 100 tổ hợp Thập Thần, bảng tàng can, Lộc/Nhận
cho cả 10 can, tính hợp lệ của 2.880 cặp Mệnh/Thân cung, và các nhánh
Hợp/Xung/Hình/Hại/Phá/Không Vong (mỗi nhánh có ca kiểm thử bắt buộc phải nổ).

### Đối chiếu chéo với công cụ bên ngoài

Engine đã được đối chiếu với **[battu.kabala.vn](https://battu.kabala.vn/)** trên lá số
`2024-03-13 00:00` (Giáp Thìn | Đinh Mão | Bính Tý | Mậu Tý):

| Hạng mục | battu | Kabala | |
|---|---|---|---|
| Bát tự | Giáp Thìn Đinh Mão Bính Tý Mậu Tý | như nhau | ✅ |
| Thai nguyên | Mậu Ngọ | Mậu Ngọ | ✅ |
| **Mệnh Cung** | **Bính Dần** | **Bính Dần** | ✅ |
| Trường Sinh (tự toạ) | Suy / Bệnh / Thai / Thai | Suy / Bệnh / Thai / Thai | ✅ |
| Trường Sinh (Nhật chủ) | Quan Đới / Mộc Dục / Thai / Thai | *không công bố* | — |
| Nạp âm 丙子 | Giản Hạ Thủy (涧下) | "Giang Hạ Thủy" | ⚠️ Kabala phiên âm sai chữ 涧 |

Hai quy ước **khác nhau có chủ ý**, không phải lỗi:

- **Trường Sinh**: battu tính theo **Nhật chủ** (quy ước Tử Bình chính thống) và
  in thêm cột **tự toạ** (can của từng trụ) để tiện đối chiếu các trang khác.
- **Nạp âm**: giữ phiên âm Hán-Việt đúng chữ (涧下 = Giản Hạ, 覆灯 = Phúc/Phú Đăng).

### ⚠️ Hạng mục chưa xác minh được

**Thân Cung (身宫)** — suy ra từ cùng bộ khẩu quyết với Mệnh Cung (thuận hành tới Dậu
thay vì nghịch hành tới Mão), nhưng **chưa có nguồn độc lập nào công bố giá trị để
đối chiếu** (battu.kabala.vn không hiển thị Thân Cung). Kết quả nên kiểm lại bằng
bảng tra khi dùng cho việc quan trọng.

## Nguồn tham khảo

- `data/system_prompt.txt` — nhân cách Đại sư Manh Phái (Khách–Chủ, Thể–Dụng, Tố Công,
  Công Thần/Phế Thần, Thành Đảng/Thành Thế, Tượng Pháp, Cung Vị, Ứng Kỳ).
- `output_data/finetune_chat.jsonl` — 51 mục hỏi đáp Manh Phái (Tiểu Nguyệt Hồ).
- Bảng tàng can và Thần sát đối chiếu với các nguồn công khai (đã kiểm bằng kiểm thử).
- **Mệnh Cung**: đối chiếu [battu.kabala.vn](https://battu.kabala.vn/) + 6 ví dụ trong sách.
  Điểm mấu chốt mà nhiều nguồn viết sai: **cả tháng và giờ đều đếm hệ `Dần=1`**
  (Tý = 11), không phải tháng `Dần=1` còn giờ `Tý=1`.
- Equation of Time: NOAA Solar Calculator.

## Miễn trừ

Bát Tự là một hệ quy chiếu biểu tượng – thống kê hình thành trong văn hoá Đông Á.
Kết quả dùng để **tham khảo, tự soi chiếu và điều chỉnh hành vi**; không thay thế
tư vấn y khoa, pháp lý hay tài chính chuyên nghiệp.
