#!/usr/bin/env python3
"""Đóng gói / kiểm tra gói truyện .qtpkg cho Truyện Studio. Chỉ dùng thư viện chuẩn Python 3.8+.

  tao   <nguồn> <đích.qtpkg> "<Tên truyện>"   tạo gói mới từ <nguồn>/raw, tho, edit (chuong_N.txt)
  dong  <thư mục .qtp> <đích.qtpkg>           nén thư mục project .qtp thành gói
  gop   <gói nguồn> <đích> --lop L --tu DIR --chuong 1-20,25
                                              đưa bản dịch chuong_N.txt vào lớp L của gói có sẵn
  xuat  <gói> <thư mục ra> --lop L [--chuong ...]
                                              xuất một lớp ra chuong_N.txt (đoạn trống ghi [TRỐNG])
  kiem  <gói> [<gói> ...]                     kiểm cấu trúc + quét an toàn (không khoá/token/cài đặt AI)

Gói đích luôn là file mới; không ghi vào D:\\truyen\\app hay %APPDATA%\\truyen-studio (giữ nguyên phần AI cục bộ của app).
"""
import argparse
import json
import os
import re
import sys
import zipfile
from datetime import datetime, timezone

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

BASE_LAYERS = [
    {'id': 'raw', 'name': 'Trung', 'kind': 'raw'},
    {'id': 'hv', 'name': 'Hán Việt', 'kind': 'hv'},
    {'id': 'vp', 'name': 'VietPhrase một nghĩa', 'kind': 'vp'},
    {'id': 'vpall', 'name': 'VietPhrase', 'kind': 'vpall'},
]
DEFAULT_SETTINGS = {
    'engine': {'numberStyle': 'words', 'useRules': True, 'nameFirst': False},
    'targetLayer': 'edit',
    'quoteStyle': 'curly',
    'ellipsis': '...',
    'thirdPool': [],
}
SIDE_FILES = ('characters.json', 'address.json', 'glossary.json', 'issues.json')
EMPTY_MARK = '[TRỐNG]'
SENSITIVE_PREFIX = '[Chưa dịch'
AI_NOTES_MAX = 2000

ALLOWED = re.compile(r'^(project\.json|qtpkg\.json|characters\.json|address\.json|glossary\.json|issues\.json|chapters/\d{4,}\.json|dict/[^/]+\.txt)$')
FORBIDDEN = re.compile(r'(^|/)(settings\.json|notebook\.json|state\.json|config\.ya?ml|connector-tokens\.json|auth/.*|ai-proxy/.*|[^/]+\.(exe|dll|key|pem))$', re.I)
SECRET = re.compile(r'\bsk-[A-Za-z0-9_\-]{20,}|\bts-[0-9a-f]{48}\b|Bearer\s+[A-Za-z0-9._\-]{20,}|"(access|refresh|id)_token"\s*:', re.I)
CJK = re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]')
CJK_PUNCT = re.compile(r'[，。！？；：「」『』《》、]|——')  # 【】 được phép (khung chat/nick)


def die(msg):
    sys.exit('LỖI: ' + msg)


def dumps(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':'))


def paras_text(text):
    """Tách đoạn đúng như app: mỗi dòng khác rỗng là một đoạn; bỏ khoảng trắng, U+3000, BOM ở hai đầu."""
    out = []
    for line in re.split(r'\r?\n', text):
        t = re.sub(r'^[\s\u3000\ufeff]+|[\s\u3000\ufeff]+$', '', line)
        if t:
            out.append(t)
    return out


def paras(path):
    with open(path, encoding='utf-8-sig') as f:
        return paras_text(f.read())


def chapter_files(d):
    found = {}
    if d and os.path.isdir(d):
        for f in os.listdir(d):
            m = re.fullmatch(r'chuong_0*(\d+)\.txt', f, re.I)
            if m:
                found[int(m.group(1))] = os.path.join(d, f)
    return found


def parse_range(spec):
    out = set()
    for part in (spec or '').split(','):
        part = part.strip()
        if not part:
            continue
        a, _, b = part.partition('-')
        out.update(range(int(a), int(b or a) + 1))
    return out


def chapter_path(no):
    return f'chapters/{no:04d}.json'


def filled_of(segs, text_layers):
    return {l: sum(1 for s in segs if s.get('t', {}).get(l) or (s.get('mg') or {}).get(l)) for l in text_layers}


def real(p):
    return os.path.normcase(os.path.realpath(os.path.abspath(p)))


def guard_output(out, overwrite):
    """Không ghi vào mã nguồn app hay thư mục dữ liệu của app (nơi giữ đăng nhập AI)."""
    if not out.lower().endswith('.qtpkg'):
        die(f'đích phải có đuôi .qtpkg: {out}')
    target = real(out)
    here = os.path.dirname(os.path.abspath(__file__))
    blocked = [os.path.join(here, '..', '..', '..', '..', 'app'), r'D:\truyen\app']  # mã nguồn app
    for env in ('APPDATA', 'LOCALAPPDATA'):  # thư mục dữ liệu của app: đăng nhập AI, IndexedDB
        if os.environ.get(env):
            blocked.append(os.path.join(os.environ[env], 'truyen-studio'))
    for b in blocked:
        rb = real(b)
        if target == rb or target.startswith(rb + os.sep):
            die(f'không được ghi gói vào {os.path.normpath(b)} — nơi đó là mã nguồn/dữ liệu của app (giữ phần AI cục bộ).')
    if os.path.exists(out) and not overwrite:
        die(f'đích đã tồn tại: {out}\n  Đặt tên mới (vd thêm dải chương/ngày) hoặc thêm --de nếu chắc chắn muốn ghi đè.')
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)


def write_zip(out, files, order=None):
    names = order or list(files)
    tmp = out + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in names:
            data = files[p]
            z.writestr(p, data if isinstance(data, bytes) else data.encode('utf-8'))
    os.replace(tmp, out)


def stamp():
    return dumps({'format': 'qtpkg', 'version': 1, 'created': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')})


def read_notes(path):
    with open(path, encoding='utf-8-sig') as f:
        text = f.read().strip()
    if len(text) > AI_NOTES_MAX:
        print(f'CẢNH BÁO: ghi chú AI dài {len(text)} ký tự (> {AI_NOTES_MAX}); app gửi kèm mỗi lần tra AI, nên rút gọn.')
    return text


# ---------------------------------------------------------------- kiem

def check(path, quiet=False):
    err, warn = [], []
    try:
        z = zipfile.ZipFile(path)
    except Exception as e:
        print(f'== {path}\nLỖI: không mở được như file zip ({e})\nKẾT QUẢ: CHƯA ĐẠT')
        return False
    names = [n for n in z.namelist() if not n.endswith('/')]
    nameset = set(names)
    prefix = ''
    if 'project.json' not in nameset:
        hits = sorted((n for n in names if n.endswith('/project.json')), key=len)
        if hits:
            prefix = hits[0][:-len('project.json')]
            warn.append(f'project.json không nằm ở gốc zip (bọc trong "{prefix}") — app vẫn mở được nhưng nên nén lại')
    for n in names:
        rel = n[len(prefix):] if n.startswith(prefix) else n
        if FORBIDDEN.search(rel):
            err.append(f'gói chứa file không được phép (cài đặt/khoá/chương trình): {n}')
        elif rel.startswith(('history/', 'export/')) or rel.endswith('.tmp'):
            warn.append(f'gói chứa {n} — app bỏ qua khi nhập, nên loại khỏi gói')
        elif not ALLOWED.match(rel):
            warn.append(f'file lạ trong gói: {n}')

    def load(p, default=None):
        p = prefix + p
        if p not in nameset:
            return default
        try:
            return json.loads(z.read(p).decode('utf-8-sig'))
        except Exception as e:
            err.append(f'{p}: JSON hỏng ({e})')
            return default

    # quét khoá/token trong mọi file văn bản
    for n in names:
        if n.lower().endswith(('.json', '.txt', '.yaml', '.yml')):
            text = z.read(n).decode('utf-8', 'replace')
            m = SECRET.search(text)
            if m:
                err.append(f'{n}: có chuỗi giống khoá/token ("{m.group(0)[:12]}…") — không được đưa vào gói')

    proj = load('project.json')
    if proj is None:
        print(f'== {path}\nLỖI: thiếu hoặc hỏng project.json\nKẾT QUẢ: CHƯA ĐẠT')
        return False
    for k in ('version', 'name', 'layers', 'chapters', 'settings'):
        if k not in proj:
            err.append(f'project.json thiếu khóa "{k}"')
    layers = proj.get('layers', [])
    layer_ids = [l.get('id') for l in layers]
    text_layers = [l['id'] for l in layers if l.get('kind') == 'text']
    if 'raw' not in layer_ids:
        err.append('layers phải có lớp id "raw"')
    if len(set(layer_ids)) != len(layer_ids):
        err.append(f'trùng id lớp: {layer_ids}')
    settings = proj.get('settings', {}) or {}
    if settings.get('targetLayer') not in text_layers:
        err.append(f'settings.targetLayer = {settings.get("targetLayer")!r} không phải lớp text nào {text_layers}')
    if 'ai' in settings or 'apiKey' in json.dumps(settings):
        err.append('project.json → settings chứa cài đặt AI/khoá — cài đặt AI là của app, không đi theo gói')
    notes = settings.get('aiNotes') or ''
    if len(notes) > AI_NOTES_MAX:
        warn.append(f'settings.aiNotes dài {len(notes)} ký tự (> {AI_NOTES_MAX})')
    quote = settings.get('quoteStyle', 'curly')

    content = {k: [] for k in ('chữ Hán', 'dấu câu CJK/——', 'ngoặc lệch kiểu', 'dòng [Chưa dịch…]', '[CHỜ OPUS]/〔CẦN SOÁT〕', 'note')}
    seen, total_segs = set(), 0
    for m in proj.get('chapters', []):
        cid = m.get('id')
        if not isinstance(cid, int):
            err.append(f'id chương không phải số nguyên: {cid!r}')
            continue
        if cid in seen:
            err.append(f'chương {cid} khai báo hai lần')
        seen.add(cid)
        ch = load(chapter_path(cid))
        if ch is None:
            err.append(f'thiếu {chapter_path(cid)}')
            continue
        if ch.get('id') != cid:
            err.append(f'{chapter_path(cid)}: id {ch.get("id")} ≠ {cid}')
        segs = ch.get('segs', [])
        total_segs += len(segs)
        if m.get('n') != len(segs):
            err.append(f'chương {cid}: project.json ghi n={m.get("n")} nhưng có {len(segs)} đoạn')
        if m.get('title') != ch.get('title'):
            warn.append(f'chương {cid}: tiêu đề khác nhau giữa project.json và file chương')
        bad = False
        for i, s in enumerate(segs):
            if s.get('id') != i:
                err.append(f'chương {cid}: đoạn thứ {i} có id {s.get("id")} (phải 0,1,2… liên tục)')
                bad = True
                break
            if not isinstance(s.get('raw'), str) or not isinstance(s.get('t'), dict):
                err.append(f'chương {cid} đoạn {i}: thiếu "raw" (chuỗi) hoặc "t" (object)')
                bad = True
                break
            for l, v in s['t'].items():
                if l not in text_layers:
                    err.append(f'chương {cid} đoạn {i}: lớp "{l}" không có trong layers (kind text)')
                    bad = True
                    continue
                if not isinstance(v, str):
                    err.append(f'chương {cid} đoạn {i} lớp {l}: nội dung không phải chuỗi')
                    continue
                pos = f'{cid}/{i}/{l}'
                if CJK.search(v):
                    content['chữ Hán'].append(pos)
                if CJK_PUNCT.search(v):
                    content['dấu câu CJK/——'].append(pos)
                if (quote == 'curly' and '"' in v) or (quote == 'straight' and ('“' in v or '”' in v)):
                    content['ngoặc lệch kiểu'].append(pos)
                if v.startswith(SENSITIVE_PREFIX):
                    content['dòng [Chưa dịch…]'].append(pos)
                if '[CHỜ OPUS]' in v or '〔CẦN SOÁT' in v:
                    content['[CHỜ OPUS]/〔CẦN SOÁT〕'].append(pos)
            if s.get('note'):
                content['note'].append(f'{cid}/{i}')
        if bad:
            continue
        if m.get('filled') != filled_of(segs, text_layers):
            warn.append(f'chương {cid}: filled ghi {m.get("filled")}, đếm được {filled_of(segs, text_layers)} (app tự sửa khi lưu)')
    extra = sorted(n for n in names if re.fullmatch(re.escape(prefix) + r'chapters/\d+\.json', n) and int(re.sub(r'\D', '', n[len(prefix):])) not in seen)
    if extra:
        warn.append(f'{len(extra)} file chương không khai báo trong project.json (app không hiện): {extra[:5]}')
    for p in SIDE_FILES:
        v = load(p, [])
        if not isinstance(v, list):
            err.append(f'{p} phải là mảng JSON')
    for p in (n for n in names if n[len(prefix):].startswith('dict/')):
        for k, line in enumerate(z.read(p).decode('utf-8-sig', 'replace').splitlines(), 1):
            if line.strip() and not line.startswith(('#', '//')) and '=' not in line:
                warn.append(f'{p} dòng {k} không có dấu "=": {line[:30]}')
                break
    for kind, pos in content.items():
        if pos:
            more = f' … (+{len(pos) - 5})' if len(pos) > 5 else ''
            warn.append(f'{kind}: {len(pos)} chỗ, vd {", ".join(pos[:5])}{more}')

    print(f'== {path}')
    print(f'"{proj.get("name")}": {len(seen)} chương, {total_segs} đoạn, lớp text {text_layers}, ngoặc {quote}, dấu lửng {settings.get("ellipsis")!r}, aiNotes {len(notes)} ký tự')
    if not quiet:
        for w in warn[:40]:
            print('CẢNH BÁO:', w)
        if len(warn) > 40:
            print(f'CẢNH BÁO: … và {len(warn) - 40} cảnh báo khác')
    for e in err[:40]:
        print('LỖI:', e)
    print('KẾT QUẢ:', 'ĐẠT' if not err else f'CHƯA ĐẠT ({len(err)} lỗi)')
    return not err


def cmd_kiem(a):
    ok = all([check(p, a.it) for p in a.goi])
    sys.exit(0 if ok else 1)


def finish(out):
    print()
    if not check(out):
        bad = out + '.loi'
        os.replace(out, bad)
        die(f'gói vừa tạo không đạt kiểm tra — đã đổi tên thành {bad} để không bị dùng nhầm.')


# ---------------------------------------------------------------- nạp metadata từ project có sẵn

def read_project_source(src):
    """Đọc file của một thư mục .qtp hoặc gói .qtpkg: trả {đường dẫn: bytes}."""
    files = {}
    if os.path.isdir(src):
        for root, _, fs in os.walk(src):
            for f in fs:
                full = os.path.join(root, f)
                rel = os.path.relpath(full, src).replace(os.sep, '/')
                with open(full, 'rb') as fh:
                    files[rel] = fh.read()
    else:
        with zipfile.ZipFile(src) as z:
            for n in z.namelist():
                if not n.endswith('/'):
                    files[n] = z.read(n)
    return files


def side_from(src):
    """Lấy characters/address/glossary/dict và settings (trừ cài đặt AI) từ project có sẵn."""
    files = read_project_source(src)
    side = {p: files[p] for p in files if p in SIDE_FILES or (p.startswith('dict/') and p.endswith('.txt'))}
    settings = {}
    if 'project.json' in files:
        settings = json.loads(files['project.json'].decode('utf-8-sig')).get('settings', {}) or {}
        settings.pop('ai', None)
    side.pop('issues.json', None)  # danh sách lỗi cũ không mang sang gói mới
    return side, settings


# ---------------------------------------------------------------- tao

def cmd_tao(a):
    guard_output(a.dich, a.de)
    raw_f = chapter_files(os.path.join(a.nguon, 'raw'))
    if not raw_f:
        die(f'không có file chuong_N.txt trong {os.path.join(a.nguon, "raw")}')
    chs = parse_range(a.chuong) if a.chuong else set(raw_f)
    missing = sorted(chs - set(raw_f))
    if missing:
        die(f'thiếu raw cho chương {missing[:10]}')
    layer_defs = [('tho', a.ten_tho, 'tho', os.path.join(a.nguon, 'tho')), ('edit', a.ten_edit, 'edit', os.path.join(a.nguon, 'edit'))]
    for spec in a.them_lop or []:
        try:
            lid, lname, ldir = spec.split(':', 2)
        except ValueError:
            die(f'--them-lop phải dạng id:Tên lớp:thư mục — nhận "{spec}"')
        layer_defs.insert(0, (lid, lname, 'ref', ldir))
    src_layers = [(lid, chapter_files(d)) for lid, _, _, d in layer_defs]
    text_ids = [lid for lid, *_ in layer_defs]

    side, settings = ({}, {})
    if a.kem:
        side, settings = side_from(a.kem)
    settings = {**DEFAULT_SETTINGS, **settings}
    if a.ngoac:
        settings['quoteStyle'] = a.ngoac
    if a.dau_lung:
        settings['ellipsis'] = a.dau_lung
    if a.ai_notes:
        settings['aiNotes'] = read_notes(a.ai_notes)
    if settings.get('targetLayer') not in text_ids:
        settings['targetLayer'] = 'edit'

    files, metas, errors, skipped = {}, [], [], 0
    for no in sorted(chs):
        raw = paras(raw_f[no])
        vals = {}
        for lid, src in src_layers:
            if no in src:
                vi = paras(src[no])
                if len(vi) != len(raw):
                    errors.append(f'chương {no}: lớp {lid} có {len(vi)} đoạn, raw có {len(raw)} đoạn')
                    continue
                vals[lid] = vi
        title = f'Chương {no}'
        for lid in ('edit', 'tho', *text_ids):
            if lid in vals and vals[lid][0].startswith('Chương'):
                title = vals[lid][0]
                break
        segs = []
        for i, r in enumerate(raw):
            t = {}
            for lid, v in vals.items():
                s = v[i]
                if not s or s == EMPTY_MARK:
                    continue
                if s.startswith(SENSITIVE_PREFIX) and lid == 'edit':
                    skipped += 1
                    continue
                t[lid] = s
            segs.append({'id': i, 'raw': r, 't': t})
        files[chapter_path(no)] = dumps({'id': no, 'title': title, 'segs': segs})
        metas.append({'id': no, 'title': title, 'n': len(segs), 'filled': filled_of(segs, text_ids), 'done': 0})
    if errors:
        die('lệch đoạn — sửa văn bản rồi chạy lại:\n  ' + '\n  '.join(errors))

    layers = BASE_LAYERS + [{'id': lid, 'name': name, 'kind': 'text', 'role': role} for lid, name, role, _ in layer_defs]
    project = {'version': 1, 'name': a.ten, 'layers': layers, 'chapters': metas, 'settings': settings}
    out = {'project.json': dumps(project)}
    out.update(files)
    for p in SIDE_FILES:
        out[p] = side.get(p, b'[]')
    for p, data in side.items():
        if p.startswith('dict/'):
            out[p] = data
    if a.names:
        with open(a.names, 'rb') as f:
            out['dict/Names.txt'] = f.read()
    out.setdefault('dict/Names.txt', b'')
    out.setdefault('dict/VietPhrase.txt', b'')
    out['qtpkg.json'] = stamp()
    write_zip(a.dich, out)
    n_layer = {lid: sum(1 for m in metas if m['filled'].get(lid)) for lid in text_ids}
    print(f'Đã tạo {a.dich}: {len(metas)} chương; số chương có nội dung theo lớp {n_layer}' + (f'; bỏ {skipped} dòng [Chưa dịch…] khỏi lớp edit' if skipped else ''))
    finish(a.dich)


# ---------------------------------------------------------------- dong

def cmd_dong(a):
    if not os.path.isfile(os.path.join(a.qtp, 'project.json')):
        die(f'không thấy project.json trong {a.qtp}')
    guard_output(a.dich, a.de)
    files = read_project_source(a.qtp)
    out = {}
    for p in sorted(files):
        if p == 'qtpkg.json' or p.startswith(('history/', 'export/')) or p.endswith('.tmp') or not re.search(r'\.(json|txt)$', p, re.I):
            continue
        if FORBIDDEN.search(p):
            die(f'thư mục project chứa {p} — không đóng gói file cài đặt/khoá.')
        out[p] = files[p]
    if a.ai_notes:
        proj = json.loads(out['project.json'].decode('utf-8-sig'))
        proj.setdefault('settings', {})['aiNotes'] = read_notes(a.ai_notes)
        out['project.json'] = dumps(proj)
    out['qtpkg.json'] = stamp()
    order = ['project.json'] + [p for p in out if p != 'project.json']
    write_zip(a.dich, out, order)
    print(f'Đã tạo {a.dich} từ {a.qtp}: {sum(1 for p in out if p.startswith("chapters/"))} file chương')
    finish(a.dich)


# ---------------------------------------------------------------- gop

def cmd_gop(a):
    guard_output(a.dich, a.de)
    if real(a.dich) == real(a.goi):
        die('đích trùng gói nguồn — luôn ghi ra file mới.')
    chs = parse_range(a.chuong)
    if not chs:
        die('--chuong trống')
    tr = chapter_files(a.tu)
    raw_f = chapter_files(a.raw) if a.raw else {}
    zin = zipfile.ZipFile(a.goi)
    infos = [i for i in zin.infolist() if not i.filename.endswith('/')]
    names = {i.filename for i in infos}
    proj = json.loads(zin.read('project.json').decode('utf-8-sig'))
    layers = proj['layers']
    created = False
    if not any(l['id'] == a.lop for l in layers):
        if not a.tao_lop:
            die(f'gói không có lớp "{a.lop}" — thêm --tao-lop "Tên lớp" để tạo lớp text mới.')
        layers.append({'id': a.lop, 'name': a.tao_lop, 'kind': 'text', 'role': 'ref'})
        created = True
    elif next(l for l in layers if l['id'] == a.lop).get('kind') != 'text':
        die(f'lớp "{a.lop}" không phải lớp text')
    text_ids = [l['id'] for l in layers if l.get('kind') == 'text']
    metas = {c['id']: c for c in proj['chapters']}

    newdata, report, problems, risky = {}, [], [], []
    for no in sorted(chs):
        if no not in tr:
            problems.append(f'chương {no}: không có chuong_{no}.txt trong {a.tu}')
            continue
        vi = paras(tr[no])
        path = chapter_path(no)
        if path in names:
            ch = json.loads(zin.read(path).decode('utf-8-sig'))
        elif no in raw_f:
            raw = paras(raw_f[no])
            ch = {'id': no, 'title': f'Chương {no}', 'segs': [{'id': i, 'raw': r, 't': {}} for i, r in enumerate(raw)]}
        else:
            problems.append(f'chương {no}: gói chưa có chương này (thêm --raw <thư mục raw> để tạo mới)')
            continue
        segs = ch['segs']
        if len(vi) != len(segs):
            problems.append(f'chương {no}: bản dịch {len(vi)} đoạn, gói có {len(segs)} đoạn')
            continue
        new = over = kept = held = 0
        for i, s in enumerate(segs):
            t = s.setdefault('t', {})
            v = vi[i]
            old = t.get(a.lop)
            if v == EMPTY_MARK or (v.startswith(SENSITIVE_PREFIX) and a.lop == 'edit'):
                held += 1
                continue
            if old == v:
                continue
            if old:
                hand = a.lop == 'tho' or old != t.get('tho')  # khác lớp tho (hoặc gói không có tho) = có thể là bản tay
                if a.chi_o_trong or (a.giu_tay and hand) or (i == 0 and not a.tieu_de):
                    kept += 1
                    continue
                if hand and not a.ghi_de_tay:
                    risky.append(f'{no}/{i}')
                    continue
                over += 1
            else:
                new += 1
            t[a.lop] = v
        if a.lop in (segs[0].get('t') or {}) and segs[0]['t'][a.lop].startswith('Chương') and (a.tieu_de or path not in names):
            ch['title'] = segs[0]['t'][a.lop]
        newdata[path] = dumps(ch).encode('utf-8')
        meta = metas.get(no) or {'id': no, 'done': 0}
        meta.update({'title': ch['title'], 'n': len(segs), 'filled': filled_of(segs, text_ids)})
        metas[no] = meta
        report.append(f'  chương {no}: ghi mới {new}, ghi đè {over}, giữ nguyên {kept}, bỏ qua {held} (đoạn [TRỐNG]/[Chưa dịch…])')
    if problems:
        die('không gộp được — sửa rồi chạy lại:\n  ' + '\n  '.join(problems))
    if risky:
        die(f'{len(risky)} đoạn đã có nội dung khác lớp tho (có thể chủ truyện sửa tay), vd {", ".join(risky[:8])}.\n'
            '  Chọn rõ: --giu-tay (giữ các đoạn đó) hoặc --ghi-de-tay (ghi đè, chỉ khi chủ truyện đồng ý). Chưa ghi gì.')

    if created:  # lớp vừa tạo: chương không gộp có 0 đoạn ở lớp đó
        for meta in metas.values():
            meta.setdefault('filled', {}).setdefault(a.lop, 0)
    proj['chapters'] = [metas[k] for k in sorted(metas)]
    newdata['project.json'] = dumps(proj).encode('utf-8')
    newdata['qtpkg.json'] = stamp().encode('utf-8')
    tmp = a.dich + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zout:
        written = set()
        for info in infos:  # giữ nguyên thứ tự và nội dung mọi file không đổi
            data = newdata.get(info.filename)
            if data is None:
                zout.writestr(info, zin.read(info.filename))
            else:
                zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
                zi.compress_type = zipfile.ZIP_DEFLATED
                zout.writestr(zi, data)
            written.add(info.filename)
        for p in sorted(set(newdata) - written):
            zout.writestr(p, newdata[p])
    os.replace(tmp, a.dich)
    print(f'Đã gộp lớp "{a.lop}" từ {a.tu} vào {a.dich} (nguồn {a.goi} không đổi):')
    print('\n'.join(report))
    finish(a.dich)


# ---------------------------------------------------------------- xuat

def cmd_xuat(a):
    z = zipfile.ZipFile(a.goi)
    proj = json.loads(z.read('project.json').decode('utf-8-sig'))
    ids = [c['id'] for c in proj['chapters']]
    chs = sorted(parse_range(a.chuong)) if a.chuong else ids
    if a.lop != 'raw' and not any(l['id'] == a.lop for l in proj['layers']):
        die(f'gói không có lớp "{a.lop}"; có: {[l["id"] for l in proj["layers"]]}')
    os.makedirs(a.ra, exist_ok=True)
    n = 0
    for no in chs:
        if no not in ids:
            continue
        out = os.path.join(a.ra, f'chuong_{no:03d}.txt')
        if os.path.exists(out) and not a.de:
            die(f'{out} đã có — chọn thư mục khác hoặc thêm --de')
        segs = json.loads(z.read(chapter_path(no)).decode('utf-8-sig'))['segs']
        lines = [(s['raw'] if a.lop == 'raw' else s.get('t', {}).get(a.lop)) or EMPTY_MARK for s in segs]
        with open(out, 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n\n'.join(lines) + '\n')
        n += 1
    print(f'Đã xuất lớp "{a.lop}" của {n} chương vào {a.ra} (đoạn trống ghi {EMPTY_MARK} để giữ số đoạn).')


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)

    p = sub.add_parser('tao', help='tạo gói mới từ thư mục raw/tho/edit')
    p.add_argument('nguon')
    p.add_argument('dich')
    p.add_argument('ten')
    p.add_argument('--chuong', help='chỉ đóng các chương này, vd 1-20,25')
    p.add_argument('--kem', help='thư mục .qtp hoặc gói .qtpkg có sẵn để lấy nhân vật, xưng hô, sổ tay, từ điển, cài đặt truyện')
    p.add_argument('--names', help='file Names.txt (汉字=Tên) cho dict/Names.txt')
    p.add_argument('--ai-notes', help='file ghi chú văn phong ngắn cho AI của app (settings.aiNotes)')
    p.add_argument('--ngoac', choices=['curly', 'straight'])
    p.add_argument('--dau-lung', choices=['...', '…'])
    p.add_argument('--ten-tho', default='Dịch thô')
    p.add_argument('--ten-edit', default='Hiệu đính')
    p.add_argument('--them-lop', action='append', metavar='id:Tên:thư_mục', help='thêm lớp tham khảo, lặp được')
    p.add_argument('--de', action='store_true', help='cho ghi đè đích đã có')
    p.set_defaults(fn=cmd_tao)

    p = sub.add_parser('dong', help='nén thư mục .qtp thành gói')
    p.add_argument('qtp')
    p.add_argument('dich')
    p.add_argument('--ai-notes')
    p.add_argument('--de', action='store_true')
    p.set_defaults(fn=cmd_dong)

    p = sub.add_parser('gop', help='đưa bản dịch chuong_N.txt vào một lớp của gói có sẵn, ghi ra gói mới')
    p.add_argument('goi')
    p.add_argument('dich')
    p.add_argument('--lop', required=True)
    p.add_argument('--tu', required=True, help='thư mục chứa chuong_N.txt')
    p.add_argument('--chuong', required=True)
    p.add_argument('--raw', help='thư mục raw để tạo chương gói chưa có')
    p.add_argument('--giu-tay', action='store_true', help='giữ đoạn mà lớp đích đã khác lớp tho (chủ truyện sửa tay)')
    p.add_argument('--ghi-de-tay', action='store_true', help='cho ghi đè cả đoạn có thể là bản tay (cần chủ truyện đồng ý)')
    p.add_argument('--chi-o-trong', action='store_true', help='chỉ điền đoạn còn trống, không ghi đè gì')
    p.add_argument('--tieu-de', action='store_true', help='cho ghi đè đoạn 0 (tiêu đề) và tiêu đề chương')
    p.add_argument('--tao-lop', metavar='TÊN', help='tạo lớp text mới nếu gói chưa có')
    p.add_argument('--de', action='store_true')
    p.set_defaults(fn=cmd_gop)

    p = sub.add_parser('xuat', help='xuất một lớp ra chuong_N.txt')
    p.add_argument('goi')
    p.add_argument('ra')
    p.add_argument('--lop', required=True, help='id lớp (raw, tho, edit, mine…)')
    p.add_argument('--chuong')
    p.add_argument('--de', action='store_true')
    p.set_defaults(fn=cmd_xuat)

    p = sub.add_parser('kiem', help='kiểm tra gói')
    p.add_argument('goi', nargs='+')
    p.add_argument('--it', action='store_true', help='chỉ in lỗi và kết quả')
    p.set_defaults(fn=cmd_kiem)

    a = ap.parse_args()
    a.fn(a)


if __name__ == '__main__':
    main()
