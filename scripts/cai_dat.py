#!/usr/bin/env python3
"""Cài skill truyen-ruleset cho nhiều harness agent (chỉ thư viện chuẩn).

Nơi mỗi harness tìm skill (thư mục chứa SKILL.md):
  claude       ~/.claude/skills/            dự án: <dự án>/.claude/skills/
  codex        ~/.agents/skills/            dự án: <dự án>/.agents/skills/
  gemini       ~/.agents/skills/ (alias)    dự án: <dự án>/.agents/skills/
  antigravity  ~/.gemini/config/skills/     dự án: <dự án>/.agents/skills/

Ví dụ:
  python scripts/cai_dat.py                         # cài cho mọi harness, cấp người dùng
  python scripts/cai_dat.py --harness codex,antigravity
  python scripts/cai_dat.py --du-an D:\\truyen --lien-ket   # liên kết vào dự án, không chép
  python scripts/cai_dat.py --zip truyen-ruleset.zip  # gói zip để tải lên Claude.ai / ChatGPT
  python scripts/cai_dat.py --thu                   # chỉ in việc sẽ làm

Không bao giờ xoá: đích đã có thì bỏ qua; với --de thì chuyển bản cũ sang
<thư mục skills>-bak/<tên>-<thời gian> (ngoài thư mục skills) rồi mới cài bản mới.
"""
import argparse
import datetime
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

NAME = 'truyen-ruleset'
SRC = Path(__file__).resolve().parent.parent
HOME = Path.home()
USER_DIRS = {
    'claude': HOME / '.claude' / 'skills',
    'codex': HOME / '.agents' / 'skills',
    'gemini': HOME / '.agents' / 'skills',
    'antigravity': HOME / '.gemini' / 'config' / 'skills',
}
PROJECT_SUB = {
    'claude': Path('.claude') / 'skills',
    'codex': Path('.agents') / 'skills',
    'gemini': Path('.agents') / 'skills',
    'antigravity': Path('.agents') / 'skills',
}
SKIP = {'.git', '__pycache__', '.gitignore', '.gitattributes'}


def ignore(_dir, names):
    return [n for n in names if n in SKIP or n.endswith(('.pyc', '.tmp')) or n.endswith('.qtpkg')]


def same_place(a: Path, b: Path) -> bool:
    try:
        return a.exists() and a.resolve() == b.resolve()
    except OSError:
        return False


def link(target: Path, src: Path):
    if os.name == 'nt':
        # Junction: không cần quyền quản trị, Codex/Antigravity/Gemini đều đi theo được.
        r = subprocess.run(['cmd', '/c', 'mklink', '/J', str(target), str(src)], capture_output=True, text=True)
        if r.returncode:
            raise OSError(r.stdout + r.stderr)
    else:
        target.symlink_to(src, target_is_directory=True)


def install(target: Path, args) -> str:
    if same_place(target, SRC):
        return 'đã là bản gốc / đã liên kết tới bản gốc, bỏ qua'
    if target.exists() or target.is_symlink():
        if not args.de:
            return 'đã có, bỏ qua (dùng --de để thay; bản cũ được chuyển sang skills-bak, không xoá)'
        # Bản cũ ra ngoài thư mục skills, để harness không nạp hai skill trùng tên.
        bak = target.parent.parent / f'{target.parent.name}-bak' / f'{target.name}-{datetime.datetime.now():%Y%m%d-%H%M%S}'
        if not args.thu:
            bak.parent.mkdir(parents=True, exist_ok=True)
            target.rename(bak)
        note = f'bản cũ → {bak}; '
    else:
        note = ''
    if args.thu:
        return note + ('sẽ liên kết' if args.lien_ket else 'sẽ chép')
    target.parent.mkdir(parents=True, exist_ok=True)
    if args.lien_ket:
        link(target, SRC)
        return note + 'đã liên kết'
    shutil.copytree(SRC, target, ignore=ignore)
    return note + 'đã chép'


def make_zip(out: Path):
    out = out.resolve()
    if out.exists():
        sys.exit(f'Đích {out} đã có, chọn tên khác.')
    if SRC in out.parents:
        sys.exit('Không ghi zip vào trong thư mục skill.')
    n = 0
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for p in sorted(SRC.rglob('*')):
            rel = p.relative_to(SRC)
            if p.is_dir() or any(part in SKIP for part in rel.parts) or ignore(None, [p.name]):
                continue
            z.write(p, f'{NAME}/{rel.as_posix()}')
            n += 1
    print(f'Đã tạo {out} ({n} file, thư mục gốc trong zip: {NAME}/).')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--harness', default='tat-ca', help='claude,codex,gemini,antigravity hoặc tat-ca (mặc định)')
    ap.add_argument('--du-an', help='cài vào thư mục dự án này thay vì cấp người dùng')
    ap.add_argument('--lien-ket', action='store_true', help='tạo liên kết (junction/symlink) tới bản này thay vì chép')
    ap.add_argument('--de', action='store_true', help='thay bản đã có (bản cũ chuyển sang skills-bak/, không xoá)')
    ap.add_argument('--thu', action='store_true', help='chỉ in việc sẽ làm')
    ap.add_argument('--zip', help='tạo file zip của skill để tải lên app web, rồi dừng')
    args = ap.parse_args()

    if not (SRC / 'SKILL.md').is_file():
        sys.exit(f'Không thấy SKILL.md trong {SRC}')
    if args.zip:
        make_zip(Path(args.zip))
        return

    names = list(USER_DIRS) if args.harness in ('tat-ca', 'all') else [h.strip() for h in args.harness.split(',') if h.strip()]
    bad = [h for h in names if h not in USER_DIRS]
    if bad:
        sys.exit(f'Harness không biết: {", ".join(bad)}. Chọn trong: {", ".join(USER_DIRS)}')

    targets = {}
    for h in names:
        base = Path(args.du_an).resolve() / PROJECT_SUB[h] if args.du_an else USER_DIRS[h]
        targets.setdefault(base / NAME, []).append(h)

    print(f'Nguồn: {SRC}')
    for target, hs in targets.items():
        try:
            res = install(target, args)
        except OSError as e:
            res = f'LỖI: {e}'.strip()
        print(f'  [{", ".join(hs)}] {target}: {res}')
    print('Mở lại phiên agent để nó nạp skill. Cập nhật: git pull trong bản gốc rồi chạy lại với --de (bản chép) — bản liên kết tự cập nhật.')


if __name__ == '__main__':
    main()
