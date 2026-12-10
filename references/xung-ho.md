# Tên, xưng hô, ngôi ba

## Tên riêng

- Hán–Việt theo **đúng chữ Hán của lần gọi** (đổi tên hiện đại ↔ tiền kiếp, biệt danh, gọi tắt đều theo raw). Không đoán âm từ pinyin; chữ đa âm xét theo vai trò họ/tên.
- Tên đã có trong bảng tên/sổ tay: dùng y nguyên, kể cả khi thấy cách khác hay hơn → đề xuất trong báo cáo, không tự đổi.
- Tên mới: phiên chuẩn, dùng nhất quán trong cả chương, báo `TÊN MỚI: 汉字 → bản dịch (chương)`; phiên chính ghi vào RULESET/sổ tay và `dict/Names.txt` của gói.
- Tên ngoại quốc/thương hiệu có dạng quen thì dùng dạng quen (Hawaii, QQ, Qzone).
- Lỗi chữ trong raw (gõ sai họ, sai chữ): dịch theo nghĩa đúng, ghi vào mục “raw lỗi” của sổ tay.

## Xưng hô

- Gắn với **cặp người nói → người nghe + phạm vi chương + hoàn cảnh** (nói riêng/trước mặt người khác, trêu, giả vai, cảnh mộng). Không gắn cố định với 你/我.
- Không mặc định đam mỹ là anh–em, ngôn tình là anh–em. Không suy tuổi/giới/vai vế từ một đại từ hay tag thể loại.
- Đổi xưng hô chỉ khi raw có lý do (quan hệ đổi, trêu, nhờ vả, giận). Ghi mốc đổi vào RULESET (vd “Từ lúc gọi ‘Lộ sư huynh’ để nhờ vả (ch23–24), cậu xưng đệ”).
- Bảng xưng hô trong app (`address.json`) dùng để tra theo cặp và chương; **mặc định tắt đề xuất thay hàng loạt** (`enabled: false`) để không phá chuyển giọng có chủ ý.
- Nhắc người thứ ba trong thoại (“cậu ấy”, “nó”, “cô ta”) theo thái độ người nói, ghi vào RULESET khi đã chốt.

## Ngôi ba trong lời kể

- Theo bảng nhân vật (`characters.json → third`) và RULESET.
- Khi có nhiều nhân vật cùng đại từ trong một đoạn: gọi tên để gỡ mơ hồ.
- Chương đổi điểm nhìn: đổi đại từ theo người kể như RULESET quy định (vd Anh chồng, chương POV Từ Tinh Lan: Tinh Lan = cậu, Cố Thần = gọi tên/cậu ấy).
- Phân biệt 他 trong lời kể với 他 trong thoại.

### Quy ước mặc định (chỉ khi nhân vật chưa có mục riêng)

- Thụ **cậu**, công **anh** hoặc **hắn** (theo bộ: Vận mệnh hoàn mỹ, Kèm túc địch dùng **hắn** cho công; Anh chồng dùng **anh**).
- Nam phụ **hắn/hắn ta/y**; nữ **cô**; phản diện **cô ta/gã** theo sắc thái.
- Người lớn tuổi **ông/bà** (ông ta, bà ấy… theo cảnh); trẻ nhỏ **bé/nhóc**; mẹ trẻ không dùng “bà”.
- Tiên hiệp: sư tôn – đồ nhi, sư huynh – sư đệ, tiên sinh – trò; ngang hàng đối đầu ta–ngươi.
- Học đường: học sinh – giáo viên em–thầy/cô; với cha mẹ con–bố/mẹ; với chủ quán cháu–chú.
