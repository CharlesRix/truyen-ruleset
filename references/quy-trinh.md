# Quy trình làm việc

## A. Dịch chương mới

1. Đọc RULESET của bộ (gồm mọi mục bổ sung), sổ tay, mục bộ đó trong `du-an.md`.
2. Đọc ~40 đoạn cuối bản dịch chương liền trước để nối giọng, xưng hô, mạch truyện.
3. Xem raw có đánh số đoạn (công cụ `pair.py` của dự án nếu có).
4. Dịch theo cảnh: xác định người nói, người nghe, điểm nhìn, thứ tự thời gian; áp tên/thuật ngữ đã chốt; dịch.
5. Rà nghĩa từng đoạn với raw: ai làm gì với ai, phủ định, điều kiện, số liệu, chủ thể bị lược, người nói.
6. Nhuận sắc: đọc liền mạch như độc giả Việt; sửa câu convert, dẫn thoại lặp, dấu phẩy thừa (xem `van-phong.md`). Sửa xong câu nào có thể đổi nghĩa thì đối chiếu lại raw.
7. Kiểm máy: số đoạn bằng raw, không chữ Hán/ngoặc sai/`——` (`check.py`/`verify.py` của dự án, hoặc `qtpkg.py kiem` sau khi đóng gói).
8. Cập nhật RULESET bằng mục mới `## Bổ sung từ chương X–Y` (tên riêng, thuật ngữ, xưng hô, ngôi ba, định dạng). **Chỉ thêm, không xoá** mục cũ trong sổ tay.
9. Dịch dài: làm tuần tự; chương chưa xong thì báo chính xác điểm dừng.

## B. Beta / đối soát / sửa văn phong

- Đọc **trọn** raw và bản Việt của chương; không dừng ở các vị trí đã liệt kê trong ghi chú.
- Học sở thích chủ truyện từ diff `tho → edit` ở các chương chủ truyện đã tự sửa (đọc bằng `qtpkg.py xuat` cả hai lớp rồi so).
- Được viết lại cả câu/nhiều câu trong đoạn, đổi trật tự vế, tách/nối câu; không thêm/bớt tình tiết; không gộp/tách đoạn.
- Không thay hàng loạt các mục cần ngữ cảnh. Thay đồng loạt chỉ mục ghi rõ.
- Sau đối soát cả bộ: thêm mục `## Quy ước chốt khi đối soát (chương …)` vào RULESET và viết `BAO_CAO_DOI_SOAT.md` (số cụm sửa, loại lỗi, ví dụ).

## C. Audit (chỉ ghi, không sửa)

- Đọc **mọi đoạn**, chia lượt 40–60 đoạn để khỏi bị cắt output. Không lấy mẫu, không chỉ grep.
- Không sửa bản dịch, raw, hướng dẫn; không chạy công cụ ghép đè (`check.py`).
- Mỗi lỗi một mục JSON:

```json
{"chapter": 21, "summary": "1–3 câu nhận xét chung.",
 "issues": [{"seg": 40, "type": "meaning", "severity": "medium",
   "raw_quote": "cụm Hán trích raw", "vi_quote": "cụm Việt trích NGUYÊN VĂN",
   "explanation": "raw nói gì, bản dịch sai ở đâu", "suggestion": "cụm thay cho vi_quote"}]}
```

- `type`: `meaning` (sai nghĩa, ngược ý, sai số), `omission`, `addition`, `speaker`, `pronoun`, `name_title`, `style` (convert nặng, tối nghĩa — không ghi vì sở thích từ), `format`.
- `severity`: `high` (sai cốt truyện/quan hệ, ngược ý, nhầm người nói), `medium` (sai nghĩa cục bộ, sót chi tiết, xưng hô/tên lệch), `low` (thiếu sắc thái, câu cứng nhưng đúng ý). Lỗi lặp: ghi một lần, `explanation` ghi “lặp lại ở đoạn …”.
- Tách riêng: lỗi thật / gợi ý văn phong / chưa chắc / lỗi raw.

## D. Giao việc cho subagent

- Nguyên tắc chung: agent con dùng model **tầm trung**; model **mạnh nhất** chỉ chạy ở phiên chính, tuần tự (rà, chốt phần khó). Không sinh model mạnh nhất làm agent con, không chạy nhiều phiên model mạnh song song.

  | Harness | Agent con | Phiên chính |
  |---|---|---|
  | Claude Code | Sonnet (`model: "sonnet"`). Alias `haiku` đang lỗi 404: báo người dùng nếu phải bỏ qua | Opus |
  | OpenAI Codex | model mặc định hoặc mức suy luận thấp/vừa | model mạnh nhất, suy luận cao |
  | Google Antigravity / Gemini CLI | Gemini bản Flash | Gemini bản Pro |
  | Harness không có agent con (ChatGPT web, Claude.ai…) | — | tự làm từng chương, đúng thứ tự dưới đây |

  Dấu `[CHỜ OPUS]` và mục `CẦN OPUS CHỐT` là tên cũ, giữ nguyên trong mọi harness vì công cụ kiểm tra tìm đúng chuỗi này; nghĩa là “chờ phiên chính chốt”.
- **Tuần tự một chương một agent** khi dịch mới: chương sau chỉ giao khi chương trước đã xong và phiên chính đã rà, để không mất mạch.
- Lệnh giao gồm: phạm vi chương; file quy tắc phải đọc; chương trước phải đọc; đường dẫn raw và nơi ghi; công cụ kiểm phải chạy đến khi ĐẠT; **danh sách file được sửa** (mọi thứ khác cấm); mẫu báo cáo.
- Agent gặp chỗ khó (chơi chữ, ai nói, xưng hô cặp mới, tên quan trọng): vẫn dịch phương án tốt nhất, ghi `CẦN OPUS CHỐT: đoạn | raw | bản dịch | phương án khác`.
- Phiên chính sau mỗi agent: chạy lại kiểm tra, đọc các đoạn cảnh báo và mục CẦN OPUS CHỐT, quyết, ghi quyết định mới vào RULESET/sổ tay ([CHỐT]).
- Sau lượt beta của agent: đếm tỉ lệ tag dẫn thoại; khôi phục động từ nói nếu agent lạm dụng dạng kịch.
- Chỉ hỏi chủ truyện các quyết định thật sự quan trọng (đổi quy ước lớn, ghi đè bản tay, nội dung nhạy cảm).

## E. Sao lưu và ghi vào bản chính

- Trước khi ghi `.qtp`, `.qtpkg` hay thư mục bản chính: sao lưu vào `backup_<việc>_<ngày>\` hoặc `<tên>.truoc_<việc>.qtpkg`.
- Không ghi đè chương đã có bản dịch hay đoạn chủ truyện đã sửa tay (`edit ≠ tho`) trừ khi được bảo; dùng `qtpkg.py gop --giu-tay`.
- Đồng bộ `.qtp` từ thư mục văn bản: so từng đoạn, chỉ ghi đoạn đổi; báo số đoạn ghi/giữ.

## F. Báo cáo

- Chương đã xong + kết quả công cụ kiểm (ĐẠT/cảnh báo), tỉ lệ độ dài nếu dự án dùng.
- Số đoạn đã đọc/đổi; 3–5 ví dụ trước/sau ở đoạn **không nhạy cảm**.
- `TÊN MỚI:`; `CẦN OPUS CHỐT:` (hoặc “không”); đoạn giữ chỗ còn lại; chỗ chưa chắc nghĩa raw.
- Không tuyên bố “đã đọc” khi output bị cắt hoặc mới đọc mẫu. Chỉ báo thành công khi file đã lưu và kiểm tra đạt.
