#!/usr/bin/env python3
"""lean.py - RPG Translation Standard v2 (Lean) toolbox. Engine independent, stdlib only.

Data lives under the project root (the folder that holds AGENTS.md and tools/):
  data/project.json   config (limits, control tokens, paths)
  data/master.tsv     id  scene  speaker  kind  jp  en  status  note      (status: todo|done|keep|flag)
  data/glossary.tsv   jp  en  kind  note        (en may list variants: Edo|Yedo)
  batches/pending/B0001.tsv      batch input (read only for the translator)
  batches/pending/B0001.out.tsv  translator output: id <TAB> en [<TAB> note]
  batches/done/                  merged batches

Commands (run from anywhere; --root overrides the project root):
  init                       create data files / folders (never overwrites)
  migrate --catalog FILE     import a v1.1 ledger/catalog.tsv into data/master.tsv
  next [--size N] [--flags]  print the pending batch, or build the next one from todo (or flag) rows
  wrap  BATCH                auto line-wrap the .out.tsv for kinds with auto_wrap
  check BATCH | --all        automatic checks (BLOCK / WARN)
  merge BATCH                merge .out.tsv into master (BLOCK rows -> flag), move batch to done/
  apply FILE                 apply an audit/fix file: id  en_new  reason  [en_old]
  scenes [--kind K] [--out DIR]   export readable per-scene text for the one-pass voice read
  readback FILE              compare a ROM dump (id <TAB> text) with master en
  status                     counts + data/progress.json
  handoff                    build the handoff zip for the cross audit
"""
from __future__ import annotations
import argparse, collections, datetime, hashlib, importlib.util, json, os, re, shutil, sys, unicodedata, zipfile, zlib
from pathlib import Path

MASTER_COLS = ['id', 'scene', 'speaker', 'kind', 'jp', 'en', 'status', 'note']
BATCH_COLS = ['id', 'scene', 'speaker', 'kind', 'ctx', 'dup_of', 'jp', 'en', 'note']
GLOSS_COLS = ['jp', 'en', 'kind', 'note']
STATUSES = {'todo', 'done', 'keep', 'flag'}
JP_RE = re.compile(r'[぀-ヿ㐀-䶿一-鿿ｦ-ﾟ]')
FW_RE = re.compile(r'[！-～]')
NUM_RE = re.compile(r'\d+')
ROM_EXT = {'.sfc', '.smc', '.gba', '.gb', '.gbc', '.nes', '.nds', '.pce', '.iso', '.bin', '.cue', '.img', '.md', '.gen', '.z64', '.n64', '.chd', '.ws', '.wsc', '.srm', '.sav', '.state', '.mss'}
ZIP_LIMIT = 30 * 1024 * 1024
DEFAULT_CFG = {
    "project_id": "", "game": "", "platform": "", "revision": "",
    "clean_rom": "rom/", "clean_rom_crc32": "", "build_rom": "build/", "patch": "build/",
    "adapter_dir": "adapter",
    "batch_size": 500,
    "control_token_regex": r"\[[^\]\[]*\]|<[^<>]*>|\{[^{}]*\}",
    "line_break": "[n]", "page_break": "[p]",
    "free_token_regex": "",
    "dedupe": True, "dedupe_by_speaker": True,
    "font_widths": "", "default_px": 6,
    "token_widths": {},
    "limits": {"default": {"max_line": 0, "max_lines": 0, "auto_wrap": False, "pages": False}}
}

# ---------------------------------------------------------------- io
class Fail(Exception):
    pass

def arg_path(a, f: str) -> Path:
    p = Path(f)
    if p.is_absolute() or p.exists():
        return p
    return root_of(a) / p

def root_of(a) -> Path:
    if getattr(a, 'root', None):
        return Path(a.root).resolve()
    return Path(__file__).resolve().parent.parent

def read_tsv(p: Path, cols: list[str] | None = None, header_optional=False) -> list[dict]:
    if not p.exists():
        raise Fail(f'không thấy file {p}')
    lines = p.read_text(encoding='utf-8-sig').split('\n')
    lines = [l.rstrip('\r') for l in lines]
    while lines and not lines[-1].strip():
        lines.pop()
    if not lines:
        return []
    first = lines[0].split('\t')
    if cols is not None and first[:len(cols)] == cols[:len(first)] and first[0] == cols[0]:
        head, body, start = first, lines[1:], 2
    elif header_optional and cols is not None:
        head, body, start = cols, lines, 1
    else:
        head, body, start = first, lines[1:], 2
    rows = []
    for n, l in enumerate(body, start):
        if not l.strip():
            continue
        f = l.split('\t')
        if len(f) > len(head):
            raise Fail(f'{p.name}:{n}: thừa cột ({len(f)} > {len(head)}), có TAB thô trong chữ?')
        f += [''] * (len(head) - len(f))
        rows.append(dict(zip(head, f)))
    return rows

def clean_cell(v: str) -> str:
    return (v or '').replace('\t', ' ').replace('\r', '').replace('\n', ' ')

def write_tsv(p: Path, rows: list[dict], cols: list[str]):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + '.tmp')
    with tmp.open('w', encoding='utf-8', newline='\n') as f:
        f.write('\t'.join(cols) + '\n')
        for r in rows:
            f.write('\t'.join(clean_cell(r.get(c, '')) for c in cols) + '\n')
    os.replace(tmp, p)

def load_cfg(root: Path) -> dict:
    p = root / 'data' / 'project.json'
    cfg = json.loads(json.dumps(DEFAULT_CFG))
    if p.exists():
        user = json.loads(p.read_text(encoding='utf-8'))
        for k, v in user.items():
            if k == 'limits' and isinstance(v, dict):
                cfg['limits'].update(v)
            else:
                cfg[k] = v
    return cfg

def load_master(root: Path) -> list[dict]:
    rows = read_tsv(root / 'data' / 'master.tsv', MASTER_COLS)
    seen = set()
    for r in rows:
        if r['id'] in seen:
            raise Fail(f'master.tsv: id trùng {r["id"]}')
        seen.add(r['id'])
        if r['status'] not in STATUSES:
            r['status'] = 'done' if r['en'] else 'todo'
    return rows

def save_master(root: Path, rows):
    write_tsv(root / 'data' / 'master.tsv', rows, MASTER_COLS)

def load_progress(root: Path) -> dict:
    p = root / 'data' / 'progress.json'
    if p.exists():
        return json.loads(p.read_text(encoding='utf-8'))
    return {'next_batch_no': 1, 'merged': []}

def save_progress(root: Path, pr: dict):
    p = root / 'data' / 'progress.json'
    tmp = p.with_suffix('.tmp')
    tmp.write_text(json.dumps(pr, ensure_ascii=False, indent=1), encoding='utf-8')
    os.replace(tmp, p)

# ---------------------------------------------------------------- text helpers
class Text:
    def __init__(self, cfg: dict, root: Path):
        self.cfg = cfg
        self.tok = re.compile(cfg['control_token_regex']) if cfg.get('control_token_regex') else None
        self.free = re.compile(cfg['free_token_regex']) if cfg.get('free_token_regex') else None
        self.lb, self.pb = cfg.get('line_break', ''), cfg.get('page_break', '')
        self.fw = {}
        if cfg.get('font_widths'):
            fp = root / cfg['font_widths']
            if fp.exists():
                self.fw = json.loads(fp.read_text(encoding='utf-8'))
        self.unit = 'px' if self.fw else 'chars'
        self.layout = None
        if cfg.get('layout_adapter'):
            path = root / cfg['layout_adapter']
            spec = importlib.util.spec_from_file_location('game_text_layout', path)
            self.layout = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(self.layout)

    def tokens(self, s: str) -> collections.Counter:
        if not self.tok:
            return collections.Counter()
        out = collections.Counter()
        for t in self.tok.findall(s):
            if t in (self.lb, self.pb) or (self.free and self.free.fullmatch(t)):
                continue
            out[t] += 1
        return out

    def strip_tokens(self, s: str) -> str:
        if self.lb:
            s = s.replace(self.lb, ' ')
        if self.pb:
            s = s.replace(self.pb, ' ')
        return self.tok.sub(' ', s) if self.tok else s

    def width(self, s: str) -> int:
        w = 0
        tw = self.cfg.get('token_widths', {})
        if self.tok:
            for t in self.tok.findall(s):
                w += int(tw.get(t, 0))
            s = self.tok.sub('', s)
        if self.fw:
            dp = int(self.cfg.get('default_px', 6))
            return w + sum(int(self.fw.get(c, dp)) for c in s)
        return w + len(s)

    def pages(self, s: str) -> list[list[str]]:
        if self.layout:
            return [page.split(self.lb) if self.lb else [page]
                    for v in self.layout.variants(s)
                    for page in (v.split(self.pb) if self.pb else [v])]
        ps = s.split(self.pb) if self.pb else [s]
        return [p.split(self.lb) if self.lb else [p] for p in ps]

    def limit(self, kind: str) -> dict:
        L = self.cfg['limits']
        return {**L.get('default', {}), **L.get(kind, {})}

    def wrap(self, s: str, kind: str) -> str:
        lim = self.limit(kind)
        ml, mn = int(lim.get('max_line') or 0), int(lim.get('max_lines') or 0)
        if not ml or not lim.get('auto_wrap'):
            return s
        if self.layout:
            return self.layout.wrap(s, ml, self)
        out_pages = []
        for page in (s.split(self.pb) if self.pb else [s]):
            flat = page.replace(self.lb, ' ') if self.lb else page
            words = [w for w in flat.split(' ') if w != '']
            lines, cur = [], ''
            for w in words:
                cand = w if not cur else cur + ' ' + w
                if cur and self.width(cand) > ml:
                    lines.append(cur); cur = w
                else:
                    cur = cand
            if cur or not lines:
                lines.append(cur)
            if mn and len(lines) > mn and lim.get('pages') and self.pb:
                for i in range(0, len(lines), mn):
                    out_pages.append(self.lb.join(lines[i:i + mn]))
            else:
                out_pages.append(self.lb.join(lines) if self.lb else ' '.join(lines))
        return self.pb.join(out_pages) if self.pb else out_pages[0]

def dkey(r: dict, cfg: dict):
    return (r['jp'], r['speaker'] if cfg.get('dedupe_by_speaker') else '')

def load_gloss(root: Path):
    p = root / 'data' / 'glossary.tsv'
    if not p.exists():
        return [], None
    g = [x for x in read_tsv(p, GLOSS_COLS) if len(x.get('jp', '')) >= 2 and x.get('en')]
    if not g:
        return [], None
    g.sort(key=lambda x: -len(x['jp']))
    by = {x['jp']: x for x in g}
    rx = re.compile('|'.join(re.escape(x['jp']) for x in g))
    return by, rx

# ---------------------------------------------------------------- checks
def check_rows(rows: list[dict], T: Text, gloss, master_by_key=None) -> list[dict]:
    """rows: dicts with id, kind, jp, en, status. Returns issues."""
    by, rx = gloss if gloss else ({}, None)
    iss = []
    def add(r, sev, code, msg):
        iss.append({'id': r['id'], 'severity': sev, 'code': code, 'detail': msg})
    for r in rows:
        en, jp, st = r.get('en', ''), r.get('jp', ''), r.get('status', '')
        if st == 'keep':
            continue
        if not en.strip():
            add(r, 'BLOCK', 'EMPTY', 'chưa có bản dịch'); continue
        if JP_RE.search(T.strip_tokens(en)):
            add(r, 'BLOCK', 'JP_LEFT', 'còn chữ Nhật trong bản Anh')
        tj, te = T.tokens(jp), T.tokens(en)
        if tj != te and 'ok:tokens' not in r.get('note', ''):
            miss = tj - te; extra = te - tj
            add(r, 'BLOCK', 'TOKENS', f'thiếu {dict(miss)} thừa {dict(extra)}'.replace("'", ''))
        lim = T.limit(r.get('kind', ''))
        ml, mn = int(lim.get('max_line') or 0), int(lim.get('max_lines') or 0)
        if ml or mn:
            for pi, page in enumerate(T.pages(en)):
                if mn and len(page) > mn:
                    add(r, 'BLOCK', 'LINES', f'trang {pi+1}: {len(page)} dòng > {mn}')
                for li, line in enumerate(page):
                    w = T.width(line)
                    if ml and w > ml:
                        add(r, 'BLOCK', 'WIDTH', f'trang {pi+1} dòng {li+1}: {w} > {ml} {T.unit}')
        if FW_RE.search(en):
            add(r, 'WARN', 'FULLWIDTH', 'có dấu/ký tự full-width trong bản Anh')
        nj = collections.Counter(NUM_RE.findall(unicodedata.normalize('NFKC', T.strip_tokens(jp))))
        ne = collections.Counter(NUM_RE.findall(T.strip_tokens(en)))
        if nj - ne:
            add(r, 'WARN', 'NUMBER', f'số trong JP không thấy trong EN: {",".join(sorted(nj - ne))}')
        if rx:
            low = en.lower()
            for term in set(rx.findall(jp)):
                g = by[term]
                if not any(v.strip().lower() in low for v in g['en'].split('|') if v.strip()):
                    add(r, 'WARN', 'GLOSSARY', f'{term} → {g["en"]}')
        if en.strip() == jp.strip() and JP_RE.search(jp):
            add(r, 'BLOCK', 'UNTRANSLATED', 'EN giống hệt JP')
    return iss

def consistency(master: list[dict], cfg) -> list[dict]:
    g = collections.defaultdict(list)
    for r in master:
        if r['status'] == 'done' and r['en']:
            g[dkey(r, cfg)].append(r)
    iss = []
    for k, rs in g.items():
        ens = collections.Counter(r['en'] for r in rs)
        if len(ens) > 1:
            main = ens.most_common(1)[0][0]
            for r in rs:
                if r['en'] != main and 'ok:diff' not in r['note']:
                    iss.append({'id': r['id'], 'severity': 'WARN', 'code': 'INCONSISTENT', 'detail': f'cùng JP, bản phổ biến: {main[:60]}'})
    return iss

ISS_COLS = ['id', 'severity', 'code', 'detail']

def summarize(iss, limit=25) -> str:
    c = collections.Counter((i['severity'], i['code']) for i in iss)
    s = ', '.join(f'{sev}:{code}={n}' for (sev, code), n in sorted(c.items())) or 'không có lỗi'
    lines = [s]
    for i in [x for x in iss if x['severity'] == 'BLOCK'][:limit]:
        lines.append(f"  {i['id']}  {i['code']}  {i['detail']}")
    nb = sum(1 for x in iss if x['severity'] == 'BLOCK')
    if nb > limit:
        lines.append(f'  ... còn {nb - limit} BLOCK, xem file issues')
    return '\n'.join(lines)

# ---------------------------------------------------------------- batch helpers
def bpaths(root: Path, name: str):
    pend = root / 'batches' / 'pending'
    return pend / f'{name}.tsv', pend / f'{name}.out.tsv', pend / f'{name}.issues.tsv'

def pending_batches(root: Path) -> list[str]:
    pend = root / 'batches' / 'pending'
    if not pend.exists():
        return []
    return sorted(p.name[:-4] for p in pend.glob('B*.tsv') if not p.name.endswith(('.out.tsv', '.issues.tsv')))

def joined(root: Path, name: str, cfg):
    bp, op, _ = bpaths(root, name)
    brows = read_tsv(bp, BATCH_COLS)
    work = [r for r in brows if r['ctx'] != '1']
    out = {}
    if op.exists():
        for r in read_tsv(op, ['id', 'en', 'note'], header_optional=True):
            if r['id'] in out:
                raise Fail(f'{op.name}: id trùng {r["id"]}')
            out[r['id']] = r
    ids = {r['id'] for r in work}
    stray = [i for i in out if i not in ids]
    if stray:
        raise Fail(f'{op.name}: id không thuộc mẻ: {stray[:5]}')
    rows = []
    en_by_id = {}
    for r in work:
        o = out.get(r['id'])
        en = o['en'] if o else ''
        note = o.get('note', '') if o else ''
        if en == '' and r['dup_of']:
            en = (out.get(r['dup_of']) or {}).get('en', '') or r['en']
        rows.append({**r, 'en': en, 'note': note, '_given': bool(o and o['en'])})
        en_by_id[r['id']] = en
    for r in rows:
        if not r['en'] and r['dup_of']:
            r['en'] = en_by_id.get(r['dup_of'], '')
    for r in rows:
        if r['en'] == '=':
            r['en'] = r['jp']; r['status'] = 'keep'
        else:
            r['status'] = 'done'
    return brows, rows, out

# ---------------------------------------------------------------- commands
def cmd_init(a):
    root = root_of(a)
    for d in ['data', 'batches/pending', 'batches/done', 'adapter', 'build', 'handoff', 'rom', 'review', 'audit']:
        (root / d).mkdir(parents=True, exist_ok=True)
    tpl = Path(__file__).resolve().parent.parent / 'templates'
    made = []
    def put(dst: Path, content: str | None = None, src: Path | None = None):
        if dst.exists():
            return
        if src is not None and src.exists():
            shutil.copyfile(src, dst)
        else:
            dst.write_text(content or '', encoding='utf-8')
        made.append(str(dst.relative_to(root)))
    put(root / 'data' / 'project.json', json.dumps(DEFAULT_CFG, ensure_ascii=False, indent=1), tpl / 'project.json')
    put(root / 'data' / 'master.tsv', '\t'.join(MASTER_COLS) + '\n')
    put(root / 'data' / 'glossary.tsv', '\t'.join(GLOSS_COLS) + '\n')
    put(root / 'GAME_BRIEF.md', '# GAME BRIEF\n', tpl / 'GAME_BRIEF.md')
    put(root / 'DECISIONS.md', '# DECISIONS\n\n| Ngày | Quyết định | Thay cho |\n|---|---|---|\n')
    put(root / 'KNOWN_ISSUES.md', '# KNOWN ISSUES\n\n')
    put(root / 'bugs.tsv', None, tpl / 'bugs.tsv')
    print('init xong. Tạo mới:', ', '.join(made) if made else '(không có, mọi file đã tồn tại)')

def cmd_migrate(a):
    root = root_of(a)
    mp = root / 'data' / 'master.tsv'
    if mp.exists() and load_master(root) and not a.force:
        raise Fail('master.tsv đã có dữ liệu; dùng --force để ghi đè')
    src = read_tsv(arg_path(a, a.catalog))
    rows = []
    for r in src:
        sid = r.get('stable_id') or r.get('id')
        if not sid:
            continue
        en = r.get('english_current') or r.get('en') or r.get('reviewed_en') or ''
        rows.append({'id': sid,
                     'scene': r.get('event_id') or r.get('location_id') or r.get('scene') or r.get('chapter_or_map') or '',
                     'speaker': r.get('speaker_id') or r.get('speaker') or r.get('character_id') or '',
                     'kind': (r.get('text_kind') or r.get('kind') or 'dialogue').lower(),
                     'jp': r.get('source_jp') or r.get('jp') or '',
                     'en': en, 'status': 'done' if en else 'todo',
                     'note': r.get('comments') or r.get('note') or ''})
    save_master(root, rows)
    print(f'migrate: {len(rows)} dòng → data/master.tsv ({sum(r["status"]=="done" for r in rows)} đã có EN)')

def cmd_next(a):
    root = root_of(a); cfg = load_cfg(root)
    pend = pending_batches(root)
    if pend:
        name = pend[0]
        bp, op, _ = bpaths(root, name)
        n = sum(1 for r in read_tsv(bp, BATCH_COLS) if r['ctx'] != '1' and not r['dup_of'])
        print(f'{name}\t{n} dòng cần dịch\tđọc {bp.relative_to(root)}\tghi {op.relative_to(root)}' + ('\t(.out.tsv đã có, làm tiếp)' if op.exists() else ''))
        return
    master = load_master(root)
    want = 'flag' if a.flags else 'todo'
    size = int(a.size or cfg.get('batch_size', 500))
    canon = {}
    for r in master:
        canon.setdefault(dkey(r, cfg), r)
    idx = [i for i, r in enumerate(master) if r['status'] == want]
    if not idx:
        print(f'HẾT: không còn dòng {want}. ' + ('Chuyển sang phase tiếp theo (xem AGENTS.md).' if want == 'todo' else ''))
        return
    def dup_target(r, chosen):
        if not cfg.get('dedupe') or a.flags:
            return None
        c = canon[dkey(r, cfg)]
        if c is r:
            return None
        if c['status'] in ('done', 'keep') or c['id'] in chosen:
            return c
        return None
    sel, chosen, work = [], set(), 0
    for i in idx:
        r = master[i]
        if work >= size and r['scene'] != master[sel[-1]]['scene']:
            break
        if work >= size * 1.5:
            break
        sel.append(i); chosen.add(r['id'])
        if dup_target(r, chosen) is None:
            work += 1
    rows = []
    first = master[sel[0]]
    ctx = [r for r in master[max(0, sel[0] - 5):sel[0]] if r['scene'] == first['scene'] and r['status'] in ('done', 'keep')]
    for r in ctx:
        rows.append({**r, 'ctx': '1', 'dup_of': ''})
    for i in sel:
        r = master[i]
        c = dup_target(r, chosen)
        if c is not None:
            pre = c['en'] if c['status'] in ('done', 'keep') else ''
            rows.append({**r, 'ctx': '', 'dup_of': c['id'], 'en': pre})
        else:
            rows.append({**r, 'ctx': '', 'dup_of': '', 'en': r['en'] if a.flags else ''})
    pr = load_progress(root)
    name = f"B{pr.get('next_batch_no', 1):04d}"
    pr['next_batch_no'] = pr.get('next_batch_no', 1) + 1
    bp, op, _ = bpaths(root, name)
    write_tsv(bp, rows, BATCH_COLS)
    save_progress(root, pr)
    print(f'{name}\t{work} dòng cần dịch ({len(sel) - work} dòng trùng tự điền, {len(ctx)} dòng ngữ cảnh)\tđọc {bp.relative_to(root)}\tghi {op.relative_to(root)}')

def cmd_wrap(a):
    root = root_of(a); cfg = load_cfg(root); T = Text(cfg, root)
    brows, rows, out = joined(root, a.batch, cfg)
    kinds = {r['id']: r['kind'] for r in rows}
    n = 0
    for i, o in out.items():
        if o['en'] and o['en'] != '=':
            w = T.wrap(o['en'], kinds[i])
            if w != o['en']:
                o['en'] = w; n += 1
    _, op, _ = bpaths(root, a.batch)
    write_tsv(op, list(out.values()), ['id', 'en', 'note'])
    print(f'wrap {a.batch}: {n} dòng được xuống dòng lại')

def cmd_check(a):
    root = root_of(a); cfg = load_cfg(root); T = Text(cfg, root); gl = load_gloss(root)
    if a.all:
        master = load_master(root)
        rows = [r for r in master if r['status'] in ('done', 'keep', 'flag')]
        iss = check_rows(rows, T, gl) + consistency(master, cfg)
        p = root / 'audit' / 'issues_all.tsv'
        write_tsv(p, iss, ISS_COLS)
        print(f'check --all: {len(rows)} dòng đã dịch / {len(master)}; ' + summarize(iss))
        print(f'chi tiết: {p.relative_to(root)}')
        return 1 if any(i['severity'] == 'BLOCK' for i in iss) else 0
    brows, rows, out = joined(root, a.batch, cfg)
    given = [r for r in rows if r['_given'] or r['dup_of']]
    missing = [r for r in rows if not r['en'] and not r['dup_of']]
    iss = check_rows([r for r in rows if r['en'] or r['dup_of']], T, gl)
    _, _, ip = bpaths(root, a.batch)
    write_tsv(ip, iss, ISS_COLS)
    print(f'check {a.batch}: {len(given)}/{len(rows)} dòng có bản dịch' + (f', {len(missing)} dòng chưa dịch' if missing else '') + '; ' + summarize(iss))
    return 1 if any(i['severity'] == 'BLOCK' for i in iss) else 0

def cmd_merge(a):
    root = root_of(a); cfg = load_cfg(root); T = Text(cfg, root); gl = load_gloss(root)
    brows, rows, out = joined(root, a.batch, cfg)
    master = load_master(root)
    pos = {r['id']: i for i, r in enumerate(master)}
    have = [r for r in rows if r['en']]
    left = [r for r in rows if not r['en']]
    iss = check_rows(have, T, gl)
    blocked = collections.defaultdict(list)
    for i in iss:
        if i['severity'] == 'BLOCK':
            blocked[i['id']].append(f"{i['code']}: {i['detail']}")
    c = collections.Counter()
    for r in have:
        if r['id'] not in pos:
            raise Fail(f'id {r["id"]} không có trong master')
        m = master[pos[r['id']]]
        m['en'] = r['en']
        note = r['note']
        if r['id'] in blocked:
            m['status'] = 'flag'
            note = ('BLOCK ' + '; '.join(blocked[r['id']]) + (' | ' + note if note else ''))[:400]
        else:
            m['status'] = r['status']
        if note or m['status'] != 'flag':
            m['note'] = note
        c[m['status']] += 1
    # propagate to later duplicates still todo (keeps whole-game consistency)
    if cfg.get('dedupe'):
        best = {}
        for m in master:
            if m['status'] in ('done', 'keep'):
                best.setdefault(dkey(m, cfg), m)
        for m in master:
            if m['status'] == 'todo':
                b = best.get(dkey(m, cfg))
                if b is not None:
                    m['en'], m['status'] = b['en'], b['status']; c['auto_dup'] += 1
    save_master(root, master)
    bp, op, ip = bpaths(root, a.batch)
    done = root / 'batches' / 'done'
    done.mkdir(parents=True, exist_ok=True)
    for p in (bp, op, ip):
        if p.exists():
            shutil.move(str(p), str(done / p.name))
    pr = load_progress(root)
    pr.setdefault('merged', []).append(a.batch)
    pr['last_batch'] = a.batch
    save_progress(root, pr)
    stat = write_status(root, master, quiet=True)
    print(f"merge {a.batch}: done {c['done']}, keep {c['keep']}, flag {c['flag']}, tự điền trùng {c['auto_dup']}"
          + (f', {len(left)} dòng chưa dịch → giữ todo cho mẻ sau' if left else '')
          + f" | toàn game: {stat['done'] + stat['keep']}/{stat['total']} ({stat['pct']}%), flag {stat['flag']}, còn {stat['todo']}")

def cmd_apply(a):
    root = root_of(a); cfg = load_cfg(root); T = Text(cfg, root); gl = load_gloss(root)
    fx = read_tsv(arg_path(a, a.file))
    if fx and 'en_new' not in fx[0]:
        raise Fail('file sửa cần cột: id  en_new  reason  [en_old]')
    master = load_master(root)
    pos = {r['id']: i for i, r in enumerate(master)}
    applied, conflict, missing = [], [], []
    for f in fx:
        i = pos.get(f['id'])
        if i is None:
            missing.append(f['id']); continue
        m = master[i]
        if f.get('en_old') and f['en_old'] != m['en'] and not a.force:
            conflict.append(f['id']); continue
        m['en'] = m['jp'] if f['en_new'] == '=' else f['en_new']
        m['status'] = 'keep' if f['en_new'] == '=' else 'done'
        m['note'] = (a.tag + ': ' + f.get('reason', '')).strip()[:400]
        applied.append(m)
    iss = check_rows(applied, T, gl)
    for i in iss:
        if i['severity'] == 'BLOCK':
            m = master[pos[i['id']]]; m['status'] = 'flag'; m['note'] = (f"BLOCK {i['code']}: {i['detail']} | " + m['note'])[:400]
    save_master(root, master)
    write_status(root, master, quiet=True)
    print(f'apply: {len(applied)} dòng; xung đột en_old {len(conflict)} {conflict[:5]}; không thấy id {len(missing)} {missing[:5]}; ' + summarize(iss, 10))

def cmd_scenes(a):
    root = root_of(a)
    master = load_master(root)
    kinds = set(a.kind.split(',')) if a.kind else None
    out = root / (a.out or 'review')
    out.mkdir(parents=True, exist_ok=True)
    by = collections.OrderedDict()
    for r in master:
        if kinds and r['kind'] not in kinds:
            continue
        by.setdefault(r['scene'] or '_noscene', []).append(r)
    for sc, rs in by.items():
        safe = re.sub(r'[^A-Za-z0-9_.-]+', '_', sc)[:80]
        lines = [f"{r['id']} | {r['speaker'] or '-'} | {r['en'] or '(TODO)'}" for r in rs]
        (out / f'{safe}.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'scenes: {len(by)} file trong {out.relative_to(root)}/')

def cmd_readback(a):
    root = root_of(a)
    master = load_master(root)
    dump = {r['id']: r for r in read_tsv(arg_path(a, a.file), ['id', 'text'], header_optional=True)}
    bad, miss = [], []
    for m in master:
        if m['status'] not in ('done', 'keep'):
            continue
        d = dump.get(m['id'])
        if d is None:
            miss.append({'id': m['id'], 'severity': 'BLOCK', 'code': 'NOT_IN_ROM', 'detail': 'không có trong dump'})
        elif d['text'].rstrip() != (m['jp'] if m['en'] == '=' else m['en']).rstrip():
            bad.append({'id': m['id'], 'severity': 'BLOCK', 'code': 'READBACK', 'detail': f"ROM: {d['text'][:80]}"})
    p = root / 'build' / 'readback_issues.tsv'
    write_tsv(p, bad + miss, ISS_COLS)
    print(f'readback: {len(dump)} dòng trong dump; lệch {len(bad)}; thiếu {len(miss)} → {p.relative_to(root)}')
    return 1 if bad or miss else 0

def write_status(root: Path, master=None, quiet=False) -> dict:
    master = master if master is not None else load_master(root)
    c = collections.Counter(r['status'] for r in master)
    tot = len(master)
    st = {'total': tot, 'done': c['done'], 'keep': c['keep'], 'flag': c['flag'], 'todo': c['todo'],
          'pct': round(100 * (c['done'] + c['keep']) / tot, 1) if tot else 0.0,
          'uncertain': sum(1 for r in master if r['note'].startswith('?'))}
    pr = load_progress(root)
    pr.update(st)
    pr['updated'] = datetime.datetime.now().isoformat(timespec='seconds')
    save_progress(root, pr)
    if not quiet:
        kinds = collections.Counter((r['kind'], r['status']) for r in master)
        print(f"tổng {tot}: done {c['done']}, keep {c['keep']}, flag {c['flag']}, todo {c['todo']} ({st['pct']}%), ghi chú '?' {st['uncertain']}")
        ks = sorted({k for k, _ in kinds})
        for k in ks:
            print(f"  {k or '-'}: " + ', '.join(f'{s} {kinds[(k, s)]}' for s in ('done', 'keep', 'flag', 'todo') if kinds[(k, s)]))
        print(f"mẻ đã merge: {len(pr.get('merged', []))}; mẻ đang chờ: {', '.join(pending_batches(root)) or 'không'}")
    return st

def cmd_status(a):
    write_status(root_of(a))

def file_info(p: Path) -> dict:
    h = hashlib.sha1(); c = 0
    with p.open('rb') as f:
        for ch in iter(lambda: f.read(1 << 20), b''):
            h.update(ch); c = zlib.crc32(ch, c)
    return {'path': str(p), 'size': p.stat().st_size, 'crc32': f'{c & 0xffffffff:08X}', 'sha1': h.hexdigest()}

def find_file(root: Path, spec: str, exts=None) -> list[Path]:
    if not spec:
        return []
    p = root / spec
    if p.is_file():
        return [p]
    if p.is_dir():
        fs = [x for x in p.iterdir() if x.is_file() and (exts is None or x.suffix.lower() in exts)]
        return sorted(fs)
    return []

def cmd_handoff(a):
    root = root_of(a); cfg = load_cfg(root)
    master = load_master(root)
    st = write_status(root, master, quiet=True)
    T = Text(cfg, root); gl = load_gloss(root)
    iss = check_rows([r for r in master if r['status'] in ('done', 'keep', 'flag')], T, gl) + consistency(master, cfg)
    write_tsv(root / 'audit' / 'issues_all.tsv', iss, ISS_COLS)
    info = {'project': cfg.get('project_id'), 'game': cfg.get('game'), 'platform': cfg.get('platform'), 'revision': cfg.get('revision'),
            'created': datetime.datetime.now().isoformat(timespec='seconds'), 'progress': st,
            'issues': dict(collections.Counter(f"{i['severity']}:{i['code']}" for i in iss)),
            'clean_rom': [file_info(p) for p in find_file(root, cfg.get('clean_rom', ''), ROM_EXT)],
            'build_rom': [file_info(p) for p in find_file(root, cfg.get('build_rom', ''), ROM_EXT)],
            'patch': [file_info(p) for p in find_file(root, cfg.get('patch', ''), {'.ips', '.bps', '.xdelta', '.ppf', '.ups'})]}
    exp = cfg.get('clean_rom_crc32', '').upper()
    if exp and info['clean_rom'] and all(x['crc32'] != exp for x in info['clean_rom']):
        info['warning'] = f'ROM sạch không khớp CRC32 {exp}'
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M')
    zp = root / 'handoff' / f"handoff_{cfg.get('project_id') or 'project'}_{stamp}.zip"
    zp.parent.mkdir(parents=True, exist_ok=True)
    files = []
    for rel in ['AGENTS.md', 'GAME_BRIEF.md', 'DECISIONS.md', 'KNOWN_ISSUES.md', 'bugs.tsv',
                'data/master.tsv', 'data/glossary.tsv', 'data/project.json', 'data/progress.json', 'audit/issues_all.tsv',
                'build/readback_issues.tsv']:
        if (root / rel).is_file():
            files.append(root / rel)
    for p in info['patch']:
        files.append(Path(p['path']))
    ad = root / cfg.get('adapter_dir', 'adapter')
    skipped = []
    if ad.is_dir():
        for p in sorted(ad.rglob('*')):
            if not p.is_file() or '__pycache__' in p.parts:
                continue
            if p.suffix.lower() in ROM_EXT or p.stat().st_size > 5 * 1024 * 1024:
                skipped.append(str(p.relative_to(root))); continue
            files.append(p)
    if cfg.get('font_widths') and (root / cfg['font_widths']).is_file():
        files.append(root / cfg['font_widths'])
    info['adapter_skipped'] = skipped
    for d in ('clean_rom', 'build_rom', 'patch'):
        for x in info[d]:
            x['path'] = str(Path(x['path']).relative_to(root))
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
        seen = set()
        for p in files:
            arc = str(p.relative_to(root))
            if arc in seen:
                continue
            seen.add(arc); z.write(p, arc)
        z.writestr('handoff_info.json', json.dumps(info, ensure_ascii=False, indent=1))
    with zipfile.ZipFile(zp) as z:
        bad = z.testzip()
    if bad:
        raise Fail(f'zip hỏng ở {bad}')
    size = zp.stat().st_size
    print(f'handoff: {zp.relative_to(root)} ({size/1048576:.1f} MiB, {len(seen)+1} file) | '
          f"{st['done']+st['keep']}/{st['total']} ({st['pct']}%), flag {st['flag']}, todo {st['todo']} | " + summarize(iss, 0).split('\n')[0])
    if size > ZIP_LIMIT:
        print('CẢNH BÁO: zip > 30 MiB, bỏ bớt file lớn trong adapter/')
    if info.get('warning'):
        print('CẢNH BÁO:', info['warning'])

def main(argv=None):
    ap = argparse.ArgumentParser(description='RPG Translation Standard v2 (Lean) toolbox')
    ap.add_argument('--root')
    sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('init')
    p = sp.add_parser('migrate'); p.add_argument('--catalog', required=True); p.add_argument('--force', action='store_true')
    p = sp.add_parser('next'); p.add_argument('--size', type=int); p.add_argument('--flags', action='store_true')
    p = sp.add_parser('wrap'); p.add_argument('batch')
    p = sp.add_parser('check'); p.add_argument('batch', nargs='?'); p.add_argument('--all', action='store_true')
    p = sp.add_parser('merge'); p.add_argument('batch')
    p = sp.add_parser('apply'); p.add_argument('file'); p.add_argument('--force', action='store_true'); p.add_argument('--tag', default='fix')
    p = sp.add_parser('scenes'); p.add_argument('--kind'); p.add_argument('--out')
    p = sp.add_parser('readback'); p.add_argument('file')
    sp.add_parser('status')
    sp.add_parser('handoff')
    a = ap.parse_args(argv)
    if a.cmd == 'check' and not a.all and not a.batch:
        ap.error('check cần tên mẻ hoặc --all')
    fn = globals()['cmd_' + a.cmd]
    try:
        return fn(a) or 0
    except Fail as e:
        print('LỖI:', e, file=sys.stderr)
        return 2

if __name__ == '__main__':
    sys.exit(main())
