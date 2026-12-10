#!/usr/bin/env python3
"""Kiểm tra (CHỈ ĐỌC) phần AI cục bộ của Truyện Studio: mã nguồn, bản build, bộ kết nối trên máy này.

Không đọc nội dung file token, không in khoá. Chỉ đếm file đăng nhập theo tiền tố tên file.
Dùng: python kiem_tra_ai.py [--app D:\\truyen\\app]
"""
import argparse
import json
import os
import re
import sys
import urllib.request

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

NEED_PROVIDERS = {'codex': 'ChatGPT (Codex)', 'anthropic': 'Claude', 'antigravity': 'Google Antigravity'}
ELECTRON_FILES = ('proxy.ts', 'connector.ts', 'main.ts', 'preload.ts')
CONNECTOR = 'http://127.0.0.1:47831/ts/hello'

ok_all = True


def line(ok, text):
    global ok_all
    if ok is False:
        ok_all = False
    mark = {True: 'ĐỦ ', False: 'THIẾU', None: 'LƯU Ý'}[ok]
    print(f'  [{mark}] {text}')


def read(p):
    try:
        with open(p, encoding='utf-8') as f:
            return f.read()
    except OSError:
        return ''


def check_source(app):
    print(f'Mã nguồn app ({app})')
    pkg = {}
    try:
        pkg = json.loads(read(os.path.join(app, 'package.json')) or '{}')
    except ValueError:
        pass
    line(pkg.get('name') == 'truyen-studio', f'package.json name = {pkg.get("name")!r} (phải "truyen-studio" để giữ thư mục dữ liệu %APPDATA%\\truyen-studio)')
    line(pkg.get('main') == 'dist/electron-main.cjs', f'package.json main = {pkg.get("main")!r}')
    line('build:electron' in (pkg.get('scripts') or {}), 'có lệnh build:electron')
    for f in ELECTRON_FILES:
        line(os.path.isfile(os.path.join(app, 'src', 'electron', f)), f'src/electron/{f}')
    proxy = read(os.path.join(app, 'src', 'electron', 'proxy.ts'))
    native = read(os.path.join(app, 'src', 'ui', 'native.ts'))
    m = re.search(r'ALL_PROVIDERS\s*=\s*\[([^\]]*)\]', proxy)
    have = set(re.findall(r"'([\w-]+)'", m.group(1))) if m else set()
    for pid, label in NEED_PROVIDERS.items():
        line(pid in have and f"id: '{pid}'" in native, f'đăng nhập {label} ({pid}) có trong proxy.ts và nút giao diện')
    conn = read(os.path.join(app, 'src', 'electron', 'connector.ts'))
    line('47831' in conn and "'127.0.0.1'" in conn, 'cầu nối cục bộ cổng 47831 chỉ nghe 127.0.0.1')


def check_build(app):
    print('Bản build')
    main_cjs = os.path.join(app, 'dist', 'electron-main.cjs')
    built = read(main_cjs)
    line(bool(built), 'dist/electron-main.cjs')
    if built:
        for pid, label in NEED_PROVIDERS.items():
            line(pid in built, f'{label} có trong bản build')
    rel = os.path.join(app, 'release')
    exes = sorted(f for f in os.listdir(rel) if f.lower().endswith('.exe')) if os.path.isdir(rel) else []
    line(bool(exes), 'file exe trong release/: ' + (', '.join(exes) or 'không có'))
    unpacked = read(os.path.join(rel, 'win-unpacked', 'resources', 'app', 'dist', 'electron-main.cjs'))
    if unpacked:
        line(all(p in unpacked for p in NEED_PROVIDERS), 'release/win-unpacked có đủ ChatGPT, Claude, Antigravity')
    if os.path.isfile(os.path.join(rel, 'truyen-studio-web.zip')):
        line(None, 'truyen-studio-web.zip không có máy chủ AI cục bộ — chỉ ghép nối với bản exe đang mở')


def check_machine():
    print('Máy này')
    appdata = os.environ.get('APPDATA', '')
    base = os.path.join(appdata, 'truyen-studio')
    if not os.path.isdir(base):
        line(None, f'chưa có {base} (app chưa từng chạy bằng exe trên máy này)')
        return
    proxy_dir = os.path.join(base, 'ai-proxy')
    state = {}
    try:
        state = json.loads(read(os.path.join(proxy_dir, 'state.json')) or '{}')
    except ValueError:
        line(False, 'ai-proxy/state.json hỏng')
    binary = state.get('binary') or ''
    if binary and os.path.isfile(binary):
        line(True, f'bộ kết nối CLIProxyAPI đã cài {state.get("version") or ""}'.rstrip())
    else:
        line(None, 'chưa cài bộ kết nối — mở exe → Cài đặt → Kết nối AI → “Tải và cài tự động”')
    auth = os.path.join(proxy_dir, 'auth')
    counts = {}
    if os.path.isdir(auth):
        for f in os.listdir(auth):
            if not f.lower().endswith('.json'):
                continue
            low = f.lower()
            key = next((k for k in ('codex', 'claude', 'antigravity', 'gemini') if low.startswith(k)), 'khác')
            counts[key] = counts.get(key, 0) + 1
    if counts:
        line(True, 'tài khoản đã đăng nhập (đếm theo tên file): ' + ', '.join(f'{k} {v}' for k, v in sorted(counts.items())))
    else:
        line(None, 'chưa có tài khoản nào đăng nhập')
    line(None if not os.path.isfile(os.path.join(base, 'connector-tokens.json')) else True, 'connector-tokens.json (khoá cho trang web đã ghép nối)')
    try:
        with urllib.request.urlopen(CONNECTOR, timeout=2) as r:
            hello = json.loads(r.read().decode('utf-8'))
        line(True, f'cầu nối 47831 đang chạy: app {hello.get("version")}, bộ kết nối {"chạy" if hello.get("running") else "chưa chạy"}, {hello.get("accounts", 0)} tài khoản')
    except Exception:
        line(None, 'cầu nối 47831 không phản hồi (exe đang tắt — bình thường nếu chưa mở app)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--app', default=r'D:\truyen\app')
    a = ap.parse_args()
    check_source(a.app)
    check_build(a.app)
    check_machine()
    print('KẾT QUẢ:', 'ĐỦ phần AI cục bộ (mã nguồn + bản build)' if ok_all else 'THIẾU — xem các dòng [THIẾU] ở trên')
    sys.exit(0 if ok_all else 1)


if __name__ == '__main__':
    main()
