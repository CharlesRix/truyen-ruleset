# Định dạng văn bản

## File chương

- Tên `chuong_N.txt` (đệm 0 hay không đều được: `chuong_7.txt`, `chuong_007.txt`), UTF-8 không BOM.
- Mỗi đoạn một dòng, giữa các đoạn **một dòng trắng**. Số đoạn = số dòng khác rỗng sau khi bỏ khoảng trắng, `　` (U+3000), BOM ở hai đầu.
- Dòng đầu là tiêu đề: `Chương N: Tên chương` (hoặc `Chương N` nếu raw không có tên). Đánh số phần `[一]`, `①`, `（1）` → `(1)`. 一更/二更/加更 theo RULESET bộ đó.
- Vị trí `ch/đoạn` trong báo cáo: chương N, đoạn k đếm từ 0 (đoạn 0 = tiêu đề).
- File chương chỉ chứa văn truyện: không chào hỏi, không Markdown, không báo cáo, không ghi chú quy trình.

## Dấu câu

- Không dấu câu CJK (，。！？：；“”‘’「」『』《》、……——), không chữ Hán, không ngoặc kiểu khác bộ đang dùng.
- Ngoặc thoại và dấu lửng: **theo bảng trong `du-an.md`** (cong/thẳng; `...`/`…`).
- `“……”` → `“...”` (hoặc `“…”` theo bộ); `“！！！”` → `“!!!”`.
- `——` mở đầu thoại/ý đột ngột: bỏ; tiếng gọi kéo dài `谢竞——！` → `Tạ Cạnh!`; gạch ngang dùng một `—`.
- Tên sách/phim 《》 → ngoặc kép.
- Giải nghĩa tên không kèm chữ Hán: “Lê trong lê minh, Hân trong hân thự”.

## Thành phần đặc biệt

- Dấu ngắt cảnh (`*`, `****`, `---------`, `◆`…): giữ nguyên, vẫn là một đoạn.
- `Lời tác giả:` / `作者有话说` : giữ thành đoạn riêng, sau dấu ngắt, đúng thứ tự.
- Tin nhắn, bình luận, khung chat: giữ định dạng; tên hiển thị/nick dịch theo RULESET; emoji `[星星眼]` → `[mắt lấp lánh sao]`.
- Bảng đen/biển/ghi chú dạng `某：…` không ngoặc → `Tên: …` (không thêm ngoặc nếu raw không có).
- Tiếng Anh trong raw giữ nguyên (OK, gay, fashion).
- Ký hiệu che từ (`风.骚`, `插/进`, `□□`, `**`, `丨`): dịch nghĩa; chưa chắc thì diễn đạt trung tính phần chắc chắn và báo trong mục chưa chắc.

## Dòng giữ chỗ

| Dòng | Ý nghĩa | Khi đóng gói |
|---|---|---|
| `[Chưa dịch: đoạn nhạy cảm cần xử lý riêng.]` | đoạn không được dịch mới | **không** đưa vào lớp `edit` (để trống ô) |
| `[CHỜ OPUS]` | agent để phiên chính quyết (tên cũ, giữ nguyên ở mọi harness) | phải xử lý xong trước khi đóng gói |
| `[Lược: …]` | chủ truyện đã lược | giữ nguyên |
| `〔CẦN SOÁT: …〕` | chỗ chưa chắc (bộ Thẩm–Tạ) | xoá/chốt trước khi đóng gói |

`qtpkg.py kiem` cảnh báo nếu còn `[CHỜ OPUS]`, `〔CẦN SOÁT` hoặc dòng `[Chưa dịch` trong lớp text.
