# Mẫu đặt ở gốc thư mục truyện (AGENTS.md / GEMINI.md / CLAUDE.md)

Dùng cho harness **không** tự nạp Agent Skills, hoặc để nhắc agent luôn theo ruleset. Chép khối dưới vào:

- `AGENTS.md` — Codex, Cursor, Aider, Jules và nhiều agent khác đọc file này.
- `GEMINI.md` — Gemini CLI.
- `CLAUDE.md` — Claude Code.
- Antigravity: thêm khối này vào Rules của workspace.

Sửa đường dẫn `<thư mục skill>` cho đúng nơi đã cài.

---

```markdown
## Dịch truyện Trung–Việt

Mọi việc dịch, beta, audit, đóng gói `.qtpkg` trong thư mục này theo skill `truyen-ruleset`:
`<thư mục skill>/SKILL.md` (đọc trước), chi tiết ở `<thư mục skill>/references/`.

- Thứ tự ưu tiên: yêu cầu mới nhất của chủ truyện > RULESET riêng của bộ > sổ tay của bộ > skill.
- Trước khi động vào một bộ, đọc mục của bộ đó trong `references/du-an.md`.
- Đóng gói và kiểm tra gói chỉ bằng `python <thư mục skill>/scripts/qtpkg.py`; chỉ giao gói khi in `KẾT QUẢ: ĐẠT`.
- Không ghi đè đoạn chủ truyện đã sửa tay; không đụng `%APPDATA%\truyen-studio\` và `app/src/electron/`.
```
