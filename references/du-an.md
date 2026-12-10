# Danh sách dự án trong D:\truyen

Cập nhật 2026-12-10. Trạng thái có thể đã đổi — kiểm tra lại file trước khi khẳng định. Khi thêm bộ mới, thêm một mục theo mẫu ở cuối và tạo RULESET từ `../templates/RULESET_MAU.md`.

## Bảng định dạng (khác nhau giữa các bộ — không áp nhầm)

| Bộ | Ngoặc thoại | Dấu lửng | Dẫn thoại trước ngoặc | Lời kể đôi chính |
|---|---|---|---|---|
| Vận mệnh hoàn mỹ | cong `“…”` | `...` | hai chấm: `Cậu hỏi: “…?”`; dạng kịch chỉ khi raw 某：“ | Trần Lập Quả **cậu**, công **hắn** |
| Anh chồng | cong `“…”` | `...` (không `…`, `……`) | hai chấm: `Cố Thần nhíu mày: “…”`; `“Ừ.” Từ Phóng gật đầu.` | Cố Thần **cậu**, Từ Phóng (mọi nhân cách) **anh** |
| Kèm túc địch kiếp trước làm bài tập | cong `“…”` | `…` | **dấu chấm**: `X đáp. “…”` (kể cả `Có người hỏi. “…”`); bình luận/chat dạng `X: “…”` | Tạ Cạnh/Tạ Tùy An **cậu**, Thẩm Hoán/Thẩm Thời Di **hắn** |
| Thẩm Từ Thu – Tạ Linh (`truyen.qtpkg`) | **thẳng** `"…"` | `...` | theo bản edit ch40–58 | Thẩm Từ Thu **y**, Tạ Linh **hắn** |

---

## Vận mệnh hoàn mỹ (157 chương, xuyên nhanh, 12 thế giới + ngoại truyện)

- Thư mục: `D:\truyen\Vận mệnh hoàn mỹ\`
- **Nguồn chuẩn: `Vận mệnh hoàn mỹ.qtpkg`** — chủ truyện beta thẳng trong app. Lớp: `mine` (bản tự edit ch1–31), `tho` (dịch thô, giữ để so), `edit` (Hiệu đính, đủ ch32–157).
- Làm việc ở `work\`: `raw\`, `dich\chuong_N.txt` (bản GPT Terra/Sonnet), `tools\verify.py N` (kiểm, chỉ đọc), `tools\beta2\pack_qtpkg.py` (gộp vào lớp edit). **Không chạy `check.py`** (ghép đè từ `parts/` cũ).
- Quy tắc: `work\HUONG_DAN_DICH.md` (bảng tên/xưng hô từng thế giới), `work\HUONG_DAN_VAN_PHONG_20261117.md`, `work\audit\soat_gpt_terra_20261119\RULESET_GPT.md` (+ `THAY_THUAT_NGU.md`, `VI_TRI_TU_NGU.md`), `beta_tg3\QUY_TAC_BETA.md`, `SO_TAY_TG11.md`, `SO_TAY_TG12.md`.
- Từ chốt: 命运之女 → nữ chính định mệnh; 宝贝 → bé yêu/cục cưng/con cưng/báu vật theo người nói (không “bảo bối”); 崩人设 → sụp hình tượng; 滚 → cút; 硬 → cứng; 嘻嘻 → hẹ hẹ hẹ; 大鸟 → Tần chim to; giữ “Thống nhi”, “tiên sinh” (Y Hoài, TG7), “Liên minh Vạn Tinh”; 一刻钟 → mười lăm phút.
- Dạng kịch `Tên: “` chỉ khi raw là 某：“; sau mỗi lượt agent chạy `work\audit\beta2_sonnet\tmp\redrama*.py` để khôi phục động từ nói, mục tiêu tag 8–15%.
- Chủ truyện tự sửa tay ch135–157 và vài đoạn ở 83/84/90/91 → khi gộp luôn dùng `--giu-tay`.
- Đóng gói: `qtpkg.py gop "Vận mệnh hoàn mỹ.qtpkg" <đích> --lop edit --tu work\dich --chuong <dải> --giu-tay`. Dòng `[Chưa dịch…]` không vào lớp edit.

## Anh chồng (55 chương, đam mỹ vườn trường, đa nhân cách)

- Thư mục: `D:\truyen\Anh chồng\work\`
- **Nguồn chuẩn: `dich\parts\chuong_NN_pK.txt`** → `tools\check.py NN` ghép thành `dich\chuong_NN.txt`. **Chỉ sửa trong parts**; trước khi chạy `check.py`, so file ghép với parts (Gemini có thể đã sửa thẳng file ghép).
- `edit\` (bản chủ truyện ch5–20, không sửa), `edit_chuan\` (chuẩn hoá máy), `raw\chuong_NN.txt`.
- Công cụ: `pair.py NN [a b] [--edit]` (xem song song), `check.py` (ghép + ghi đè), `verify.py` (tỉ lệ độ dài, chỉ đọc), `audit_validate.py`, `ghep_truyen.py`.
- Quy tắc: `HUONG_DAN_DICH.md`, `SO_TAY.md` (mục [CHỐT]), `HUONG_DAN_DICH_TUAN_TU.md`, `HUONG_DAN_AUDIT.md`.
- Riêng: tiêu đề `21. 告白` → `Chương 21: Tỏ tình`; `[一]`, `①` → `(1)`; `****` là dấu chuyển cảnh; 斤 → ký (100 斤 = 50 ký); 块/元 → tệ; tỉ lệ ký tự Việt/chữ Hán 3.2–3.9 (> 5.2 độn chữ, < 2.2 sót ý); giữ tiếng Anh raw (gay, OK…). Giữ chỗ nhạy cảm: `[CHỜ OPUS]`.
- Gói hiện có: `D:\truyen\Anh chồng\Anh chồng.qtpkg` (55 chương).
- Đóng gói từ văn bản: dựng thư mục tạm có `raw\` (từ `work\raw`), `edit\` (ch1–4, 21–55 từ `work\dich`, ch5–20 từ `work\edit_chuan`) rồi `qtpkg.py tao`.

## Kèm túc địch kiếp trước làm bài tập (110 chương, Khi Sương 欺霜, học đường + tiên hiệp)

- Thư mục: `D:\truyen\Kèm túc địch kiếp trước làm bài tập\`
- `raw\chuong_NNN.txt` (đủ 110, chương 110 chỉ có tiêu đề), `edit\` (bản Việt), thư mục `.qtp` (project app), gói `… - Chương 06-10, 21-60.qtpkg` mới nhất.
- Quy tắc: `RULESET.md` (gồm các mục “Bổ sung từ chương …” và “Quy ước chốt khi đối soát”), `SO_TAY_CH11_20.md`, `TIEN_DO.md`, `BAO_CAO_DOI_SOAT.md`.
- Riêng: bản Việt chỉ ở lớp **Hiệu đính**, lớp Dịch thô để trống; dẫn thoại dấu chấm trước ngoặc; giữ `*`, `---------`, `Lời tác giả:`; 一更/二更 → “(lần đăng thứ nhất/thứ hai)”, 加更 → “(đăng thêm)”; 修真界 → giới tu chân; 现世 → hiện thế; 初一–初三 → lớp bảy–chín; 高一–高三 → lớp mười–mười hai; giữ “canh giờ”, “khắc”.
- Đồng bộ `.qtp` từ `edit\`: so theo từng đoạn rồi ghi lớp edit (sao lưu `.qtp` vào `backup_qtp_truoc_…` trước). Đóng gói: `qtpkg.py dong "<…>.qtp" "<Tên> - Chương 06-10, 21-NN.qtpkg"`.
- Tiếp theo: ch61; ch11–20 chưa dịch.

## Thẩm Từ Thu – Tạ Linh (146 chương, tu chân; gói `truyen.qtpkg` ở gốc)

- Thư mục gốc `D:\truyen\`: `raw\chuong_NN.txt` (+ `gioi_thieu.txt`), `edit\` (bản người dùng ch1–58), `dich_58_100\`, `dich_101_146\`, `ban_dich_tiep_noi\` (ch59–62), `audit_60_146\`, `fix_60_146_20261112\`, thư mục `truyen.qtp`.
- Quy tắc: `ban_dich_tiep_noi\QUY_TAC_SUBAGENT.md`, `ban_dich_tiep_noi\GHI_CHU_BIEN_DICH.md`, `audit_60_146\AUDIT_INSTRUCTIONS.md`.
- Riêng (chốt 12/11/2026): Tạ nói với Thẩm **ta–huynh**; Thẩm nói với Tạ **ta–ngươi**, kể cả khi trêu hay giả vai. Ngoặc **thẳng**. Chỗ chưa chắc: `〔CẦN SOÁT: …〕` (xoá trước khi đóng gói). 妖皇 → Yêu Hoàng; 炽焰皇 → Sí Diễm Hoàng.

---

## Mẫu mục cho bộ mới

```
## <Tên bộ> (<số> chương, <thể loại>)
- Thư mục:
- Nguồn chuẩn: (file/thư mục nào là bản chính; công cụ nào ghép/ghi đè)
- Quy tắc: (RULESET, sổ tay)
- Riêng: (ngoặc, dấu lửng, dẫn thoại, đại từ đôi chính, từ chốt)
- Đóng gói: (lệnh qtpkg.py)
```
