# truyen-ruleset

Skill ruleset chung cho các dự án dịch truyện Trung–Việt (dịch, beta, audit) và công cụ đóng gói `.qtpkg` cho app Truyện Studio, giữ nguyên phần AI cục bộ của app (ChatGPT/Codex, Claude, Antigravity).

*A shared Chinese→Vietnamese novel-translation ruleset packaged as an [Agent Skill](https://agentskills.io), plus a `.qtpkg` packer for the Truyện Studio app. Works with Claude Code, OpenAI Codex, Google Antigravity and Gemini CLI.*

```
SKILL.md                  quy tắc cốt lõi (agent đọc đầu tiên)
references/du-an.md       danh sách bộ truyện, nguồn chuẩn, định dạng riêng từng bộ
references/van-phong.md   văn phong thuần Việt, dẫn thoại, Hán Việt, chính tả
references/xung-ho.md     tên, xưng hô, ngôi ba
references/dinh-dang.md   định dạng file chương, dấu câu, dòng giữ chỗ
references/quy-trinh.md   dịch / beta / audit / subagent theo harness / sao lưu / báo cáo
references/dong-goi.md    đóng gói .qtpkg bằng scripts/qtpkg.py
references/ai-local.md    giữ phần AI cục bộ của app
scripts/qtpkg.py          tao | dong | gop | xuat | kiem
scripts/kiem_tra_ai.py    kiểm tra chỉ đọc phần AI cục bộ
scripts/cai_dat.py        cài skill cho Claude Code / Codex / Gemini CLI / Antigravity
templates/RULESET_MAU.md  mẫu RULESET cho bộ mới
templates/AGENTS_MAU.md   khối dán vào AGENTS.md / GEMINI.md / CLAUDE.md
```

Cần Python 3.8+, không cài thêm thư viện. Định dạng theo chuẩn mở Agent Skills: `SKILL.md` có `name` + `description`, đường dẫn trong skill đều tương đối.

## Cài đặt

```powershell
git clone https://github.com/CharlesRix/truyen-ruleset.git
python truyen-ruleset\scripts\cai_dat.py
```

Lệnh trên chép skill vào thư mục người dùng của mọi harness:

| Harness | Cấp người dùng | Cấp dự án |
|---|---|---|
| Claude Code | `%USERPROFILE%\.claude\skills\truyen-ruleset` | `<dự án>\.claude\skills\truyen-ruleset` |
| OpenAI Codex (CLI, app, IDE) | `%USERPROFILE%\.agents\skills\truyen-ruleset` | `<dự án>\.agents\skills\truyen-ruleset` |
| Gemini CLI | `%USERPROFILE%\.agents\skills\truyen-ruleset` (hoặc `.gemini\skills`) | `<dự án>\.agents\skills\truyen-ruleset` |
| Google Antigravity (app, IDE, CLI) | `%USERPROFILE%\.gemini\config\skills\truyen-ruleset` | `<dự án>\.agents\skills\truyen-ruleset` |

Tuỳ chọn của `cai_dat.py`:

- `--harness codex,antigravity`: chỉ cài cho harness đã chọn.
- `--du-an D:\truyen`: cài vào thư mục dự án thay vì cấp người dùng.
- `--lien-ket`: tạo liên kết (junction trên Windows) tới bản đã clone thay vì chép, nên `git pull` là mọi harness thấy bản mới.
- `--de`: thay bản đã cài. Bản cũ được chuyển sang thư mục `skills-bak` bên cạnh (ngoài thư mục skills, để harness không nạp hai bản trùng tên), không bị xoá.
- `--thu`: chỉ in việc sẽ làm.
- `--zip truyen-ruleset.zip`: tạo file zip để tải lên app web có hỗ trợ skill (Claude.ai, ChatGPT).

Harness không tự nạp skill (Cursor, Aider, ChatGPT web không có skill…): dán khối trong [templates/AGENTS_MAU.md](templates/AGENTS_MAU.md) vào `AGENTS.md` ở gốc thư mục truyện, hoặc đưa `SKILL.md` cùng file cần dùng trong `references/` vào prompt.

Sau khi cài, mở lại phiên agent. Gọi skill bằng tên (`/truyen-ruleset` trong Claude Code, `$truyen-ruleset` trong Codex) hoặc chỉ cần nói việc cần làm (dịch chương, đóng gói `.qtpkg`…): agent tự chọn skill theo phần `description`.

## Đóng gói nhanh

```powershell
python scripts\qtpkg.py kiem "D:\truyen\<bộ>\<gói>.qtpkg"
python scripts\qtpkg.py dong "<thư mục .qtp>" "D:\truyen\<bộ>\<Tên> - Chương AA-BB.qtpkg"
```

Chi tiết từng lệnh ở [references/dong-goi.md](references/dong-goi.md).
