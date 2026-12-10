# Đóng gói sản phẩm cuối thành `.qtpkg`

Đặc tả đầy đủ định dạng: `D:\truyen\HUONG_DAN_TAO_QTPKG.md`. File này chỉ ghi cách làm bằng `scripts/qtpkg.py` và các quy tắc của chủ truyện.

## Gói `.qtpkg` là gì

File zip (deflate, UTF-8, đường dẫn `/`), `project.json` ở gốc:

```
project.json            tên truyện, danh sách lớp, danh sách chương (id, title, n, filled, done), settings
chapters/0001.json      {id, title, segs:[{id, raw, t:{<lớp text>: "…"}}]} — đoạn 0 là tiêu đề
characters.json  address.json  glossary.json  issues.json   (mảng, để [] được)
dict/Names.txt  dict/VietPhrase.txt                          (汉字=Bản Việt)
qtpkg.json              dấu nhận dạng (app bỏ qua khi nhập)
```

Lớp chuẩn: `raw`, `hv`, `vp`, `vpall` (app tự tính) + lớp text `tho` (Dịch thô), `edit` (Hiệu đính), có thể thêm lớp tham khảo (`mine`…). `settings.targetLayer` = `edit`. Chưa có bản dịch thì bỏ khóa lớp đó (không ghi chuỗi rỗng).

## Chọn lệnh

| Tình huống | Lệnh |
|---|---|
| Có thư mục văn bản `raw/`, `tho/`, `edit/` (mỗi chương `chuong_N.txt`) | `tao` |
| Có thư mục project `.qtp` đã đồng bộ (vd Kèm túc địch) | `dong` |
| Có gói chuẩn, cần đưa bản dịch/beta mới vào một lớp (vd Vận mệnh hoàn mỹ) | `gop` |
| Cần lấy một lớp ra văn bản để agent làm việc hoặc so diff | `xuat` |
| Kiểm một gói bất kỳ trước khi giao | `kiem` |

Chạy từ bất kỳ đâu: `python "<thư mục skill>\scripts\qtpkg.py" <lệnh> …` (trong `D:\truyen`: `D:\truyen\.claude\skills\truyen-ruleset`; bản cài cho Codex/Gemini: `%USERPROFILE%\.agents\skills\truyen-ruleset`).

### `tao`

```
python qtpkg.py tao <nguồn> "<Tên> - Chương 01-55.qtpkg" "<Tên truyện>" ^
    [--kem "<gói hoặc .qtp cũ>"] [--names Names.txt] [--ai-notes ghi_chu_ai.md] ^
    [--ngoac curly|straight] [--dau-lung ...|…] [--chuong 1-20] [--them-lop mine:"Bản cũ":<thư mục>]
```

- `<nguồn>/raw/` bắt buộc; `tho/`, `edit/` tuỳ có. Chương lệch số đoạn → dừng và liệt kê, **không** tạo gói.
- `--kem`: lấy `characters.json`, `address.json`, `glossary.json`, `dict/*`, `settings` (ngoặc, dấu lửng, aiNotes…) từ project cũ, để gói mới không mất bảng nhân vật/xưng hô. `issues.json` cũ không mang sang.
- Dòng `[Chưa dịch…]` trong `edit/` không đưa vào gói (ô để trống); `[TRỐNG]` = đoạn chưa có.

### `dong`

```
python qtpkg.py dong "<…>.qtp" "<Tên> - Chương 06-10, 21-60.qtpkg" [--ai-notes …]
```

Bỏ `history/`, `export/`, `.tmp`, file không phải `.json/.txt`; từ chối nếu thư mục có file cài đặt/khoá.

### `gop`

```
python qtpkg.py gop "<gói chuẩn>.qtpkg" "<gói mới>.qtpkg" --lop edit --tu <thư mục chuong_N.txt> --chuong 40-82,107-134 ^
    [--giu-tay | --ghi-de-tay | --chi-o-trong] [--tieu-de] [--raw <thư mục raw>] [--tao-lop "Tên lớp"]
```

- Gói nguồn **không bao giờ bị sửa**; mọi file không liên quan giữ nguyên từng byte, đúng thứ tự.
- Mặc định: điền ô trống, ghi đè đoạn đang giống lớp `tho` (bản máy), giữ đoạn 0 (tiêu đề) nếu đã có. Nếu có đoạn đích **đã khác lớp `tho`** (có thể chủ truyện sửa tay; gói không có lớp `tho` thì mọi đoạn đã có đều tính) thì **dừng, không ghi gì**, liệt kê vị trí và bắt chọn:
  - `--giu-tay`: giữ các đoạn đó — dùng cho chương chủ truyện sửa tay trong app (Vận mệnh hoàn mỹ: ch83–106, 135–157).
  - `--ghi-de-tay`: ghi đè cả các đoạn đó — **chỉ khi chủ truyện đồng ý** (vd thay lượt beta cũ bằng lượt beta mới mà chủ truyện chưa sửa tay).
- `--chi-o-trong`: chỉ điền ô trống — dùng khi “không ghi đè chương đã có bản dịch”.
- `--raw`: tạo chương gói chưa có (từ raw + bản dịch).
- Báo cáo từng chương: ghi mới / ghi đè / giữ nguyên / bỏ qua. Đọc kỹ số “ghi đè” trước khi giao.

### `xuat`

```
python qtpkg.py xuat "<gói>.qtpkg" <thư mục ra> --lop edit --chuong 135-157
```

Ghi `chuong_NNN.txt`, mỗi đoạn cách một dòng trắng, ô trống ghi `[TRỐNG]` để giữ số đoạn (`gop`/`tao` hiểu `[TRỐNG]` là “không có”). Dùng để: đưa bản trong app ra cho agent beta; so `tho` ↔ `edit` để học sở thích chủ truyện.

### `kiem`

```
python qtpkg.py kiem "<gói>.qtpkg" [...] [--it]
```

- **LỖI** (gói không đạt): thiếu/hỏng `project.json`, thiếu file chương, `n` ≠ số đoạn, id đoạn không liên tục, lớp lạ trong `t`, `targetLayer` sai, file side không phải mảng; **file cài đặt/khoá/chương trình trong gói; chuỗi giống khoá/token; cài đặt AI trong `settings`**.
- **CẢNH BÁO** (xem và quyết): chữ Hán, dấu câu CJK/`——`, ngoặc lệch kiểu so với `quoteStyle`, dòng `[Chưa dịch…]`, `[CHỜ OPUS]`/`〔CẦN SOÁT〕`, `note` còn sót, `filled` lệch, `aiNotes` quá dài, file lạ, project bọc trong thư mục.
- Lệnh tạo gói tự chạy `kiem`; gói không đạt bị đổi đuôi thành `.qtpkg.loi`.

## Quy tắc đặt tên và lưu

- Lưu trong thư mục bộ truyện: `<Tên truyện> - Chương AA-BB[, CC-DD].qtpkg`; gói thay thế gói chuẩn thì giữ bản cũ thành `<Tên>.truoc_<việc>.qtpkg`.
- Không ghi đè gói cũ (script từ chối trừ `--de`), không ghi vào `D:\truyen\app\` hay `%APPDATA%\truyen-studio\` (script từ chối).
- Mỗi bộ một file `.qtpkg`. Không nén nhiều gói vào một `.zip` (app coi `.zip` là một gói truyện).

## Ghi chú cho AI của app (`settings.aiNotes`)

Viết 5–15 dòng (≤ 2000 ký tự) tóm tắt điều AI cần biết khi tra từ/phân tích người nói: giọng văn, tên hiện đại ↔ tiền kiếp, cặp xưng hô chính, đại từ ngôi ba đôi chính, từ chốt quan trọng. Không chép cả RULESET. Lưu thành file (vd `GHI_CHU_AI.md` trong thư mục bộ) rồi truyền `--ai-notes`. AI của app (ChatGPT, Claude hay Antigravity qua bộ kết nối cục bộ) nhận ghi chú này ở mỗi lần gọi.

## Checklist trước khi giao gói

- [ ] Văn bản nguồn: số đoạn khớp raw ở mọi chương có bản dịch; không còn `[CHỜ OPUS]`, `〔CẦN SOÁT`.
- [ ] Đã sao lưu gói/`.qtp` chuẩn nếu sắp thay thế nó.
- [ ] `kiem` in `KẾT QUẢ: ĐẠT`; đã đọc các cảnh báo chữ Hán/ngoặc/`[Chưa dịch…]`.
- [ ] Với `gop`: số “ghi đè” đúng như dự kiến; chương chủ truyện sửa tay đã chạy `--giu-tay`; `--ghi-de-tay` chỉ dùng khi chủ truyện đã đồng ý.
- [ ] Không ghi chú kỹ thuật/AI trong `note` hay `issues.json`.
- [ ] Mở thử trong app (kéo thả vào màn hình đầu): đủ chương, tiêu đề đúng; soát vài chương đầu/giữa/cuối xem đoạn cuối chương có thẳng hàng raw; **Cài đặt → Kết nối AI vẫn hiện tài khoản cũ**.
