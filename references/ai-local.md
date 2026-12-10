# Phần AI cục bộ của Truyện Studio — cách giữ nguyên

Đọc trước khi đóng gói, build lại app, dọn dữ liệu hay hướng dẫn người khác dùng gói.

## Nó gồm những gì

| Thành phần | Ở đâu | Vai trò |
|---|---|---|
| Bộ kết nối tài khoản (CLIProxyAPI) | chạy ngầm trên `127.0.0.1:<cổng tự chọn>`; file ở `%APPDATA%\truyen-studio\ai-proxy\` (`bin\cli-proxy-api.exe`, `config.yaml`, `state.json`, `auth\`) | đăng nhập OAuth và chuyển yêu cầu tới nhà cung cấp |
| Cầu nối cục bộ | `127.0.0.1:47831` (cố định), khoá cho trang web ở `%APPDATA%\truyen-studio\connector-tokens.json` | app (và bản web đã cho phép) gọi AI mà không cần biết khoá thật |
| Cài đặt AI của app | IndexedDB của app, bản ghi chung `settings.json` (địa chỉ, khoá riêng, model) | dùng cho mọi truyện |
| Mã nguồn | `D:\truyen\app\src\electron\` (`proxy.ts`, `connector.ts`, `main.ts`, `preload.ts`), `src\ui\settings.tsx`, `src\ui\native.ts` | |

Dịch vụ đăng nhập được (nút trong **Cài đặt → Kết nối AI**, bản exe):

| Nút | id provider | Tài khoản |
|---|---|---|
| ChatGPT (Codex) | `codex` | ChatGPT Plus/Pro |
| Claude | `anthropic` | Claude Pro/Max |
| Google Antigravity | `antigravity` | tài khoản Google |
| Gemini | `gemini-cli` | tự ẩn nếu bản CLIProxyAPI không hỗ trợ |

Thư mục `%APPDATA%\truyen-studio` do `name: "truyen-studio"` trong `app/package.json` quyết định.

## Vì sao đóng gói `.qtpkg` không làm mất AI

- App nhập `.qtpkg` vào **một kho truyện mới** (chỉ ghi các file `.json`/`.txt` của project; bỏ `qtpkg.json`, `history/`, `export/`, `.tmp`). Cài đặt AI là bản ghi **chung**, không nằm trong kho truyện → không bị ghi đè.
- Xuất `.qtpkg` chỉ gói file của kho truyện → không chứa khoá hay token.
- Ghi chú văn phong riêng cho AI nằm trong `project.json → settings.aiNotes`; nó đi theo gói và được gửi kèm khi tra từ / phân tích người nói, **dù đang dùng tài khoản ChatGPT, Claude hay Antigravity**.

## Điều cấm khi làm việc với skill này

1. Không ghi, xoá, di chuyển, nén hay đọc nội dung `%APPDATA%\truyen-studio\ai-proxy\auth\*`, `state.json`, `config.yaml`, `connector-tokens.json`. Kiểm tra chỉ dùng `scripts/kiem_tra_ai.py` (đếm file, không đọc khoá).
2. Không đưa vào gói: `settings.json`, `notebook.json` chung, `state.json`, `config.yaml`, `*.exe`, thư mục `auth/`, chuỗi giống khoá (`sk-…`, `ts-` + 48 hex, `Bearer …`). `qtpkg.py kiem` chặn các trường hợp này.
3. Không ghi gói vào `D:\truyen\app\` hay `%APPDATA%\truyen-studio\` (`qtpkg.py` từ chối).
4. Không bảo người dùng “xoá dữ liệu trang/ứng dụng” để sửa lỗi nhập gói — làm vậy mất cả truyện lẫn đăng nhập AI. Lỗi gói thì sửa gói.
5. Không đổi `name`, `build.appId` trong `app/package.json`, không xoá/đổi tên `src/electron/*` hay bỏ bước `build:electron`.

## Khi build lại app

- `npm run dist` → `release/TruyenStudio-<version>.exe` (có máy chủ AI cục bộ) + `release/truyen-studio-web.zip` (không có; chỉ ghép nối với exe đang mở qua cổng 47831).
- Đóng bản exe đang chạy trước khi chạy bản mới (khoá một cửa sổ).
- Sau khi mở bản mới: **Cài đặt → Kết nối AI** phải thấy bộ kết nối “Đang chạy” và các tài khoản cũ còn trong danh sách; nếu không, chạy `python scripts/kiem_tra_ai.py` để xem thiếu gì.
- Test liên quan: `npm test` (gồm `tests/connect.test.ts` chạy proxy giả lập: codex, anthropic, antigravity, gemini-cli).

## Khi gửi gói cho người khác

- Gửi file `.qtpkg` (một bộ một file). Người nhận mở bằng exe hoặc bản web, kéo thả vào màn hình đầu.
- AI: người nhận tự đăng nhập tài khoản của họ trong bản exe. Gói không mang theo tài khoản, khoá hay cài đặt AI của bạn.
- Lưu ý điều khoản: dùng tài khoản thuê bao (ChatGPT, Claude, Google) qua proxy bên thứ ba có thể trái điều khoản của nhà cung cấp; dùng khoá API chính thức thì không vướng.
