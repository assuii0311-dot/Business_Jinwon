"""S0 기준 목록 대비 재현도. python3 recall.py <bench_dir> <raw_dir> [out.json]
'후'는 보충 수집(S1~S5)과, 있으면 빠진 것 메우기(G01~G24) 결과까지 더한 것이다."""
import json, glob, re, sys, os, unicodedata, collections
from openpyxl import load_workbook
# '전' 말뭉치는 보충 수집을 합치기 전 기록부(supp/base)다. 합친 뒤 docs/research의 기록부를 읽으면 '전'이 부풀려진다
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'base')
bench_dir, raw_dir = sys.argv[1], sys.argv[2]
out = sys.argv[3] if len(sys.argv) > 3 else None

SUF = r'(gmbh\s*&\s*co\.?\s*kg|gmbh|ag|inc\.?|incorporated|co\.?,?\s*ltd\.?|ltd\.?|limited|llc|corp\.?|corporation|s\.?r\.?l\.?|s\.?p\.?a\.?|b\.?v\.?|n\.?v\.?|s\.?a\.?s?|oy|ab|a/s|kg|plc|pty|k\.?k\.?|company|co\.?|group|holdings?)$'
CJK_SUF = ['股份有限公司', '有限责任公司', '有限公司', '株式会社', '(株)', '（株）', '주식회사', '(주)', '㈜', '集团', '科技', '公司']

def norm(s):
    s = unicodedata.normalize('NFKC', s or '').lower()
    return re.sub(r'[\s\W_]+', '', s)

def variants(name):
    name = unicodedata.normalize('NFKC', name or '')
    parts = re.split(r'[()（）/|,;·]| - | – ', name)
    vs = set()
    for p in [name] + parts:
        p = p.strip()
        if not p:
            continue
        for _ in range(3):
            p2 = re.sub(SUF, '', p.strip(), flags=re.I).strip(' ,.')
            for cs in CJK_SUF:
                p2 = p2.replace(cs, '')
            p2 = re.sub(r'^.{1,3}[省市]', '', p2) if re.search(r'[一-鿿]', p2) else p2
            if p2 == p:
                break
            p = p2
        n = norm(p)
        cjk = len(re.findall(r'[぀-ヿ一-鿿가-힯]', n))
        if (cjk >= 3) or (cjk == 0 and len(n) >= 4) or (0 < cjk < 3 and len(n) >= 4):
            vs.add(n)
    return vs

def corpus_before():
    names, text = set(), []
    ws = load_workbook(f'{R}/player-db.xlsx', read_only=True)['롱리스트']
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r[0]:
            continue
        names |= variants(str(r[1] or ''))
        text.append(' '.join(str(x) for x in (r[1], r[4], r[23]) if x))
    ws = load_workbook(f'{R}/evidence-log.xlsx', read_only=True)['근거 기록부']
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r[0]:
            continue
        text.append(' '.join(str(x) for x in (r[2], r[6], r[9], r[16]) if x))
    return names, text

def walk(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)

def corpus_supp():
    names, text = set(), []
    for f in sorted(glob.glob(f'{raw_dir}/S[1-5]-*.json') + glob.glob(f'{raw_dir}/G[0-9][0-9].json')):
        d = json.load(open(f, encoding='utf-8'))
        for p in d.get('players') or []:
            names |= variants(p.get('name', ''))
        for k in ('evidence', 'prices', 'handoff_specs', 'chain_cases', 'domestic_supply', 'players', 'cases', 'tech_cards'):
            text.extend(walk(d.get(k) or []))
    return names, text

def hit(vs, names, blob):
    if vs & names:
        return 'name'
    for v in vs:
        for n in names:
            if len(v) >= 5 and len(n) >= 5 and (v in n or n in v):
                return 'name'
    for v in vs:
        if v in blob:
            return 'text'
    return None

bench = []
for f in sorted(glob.glob(f'{bench_dir}/S0-*.json')):
    for b in json.load(open(f, encoding='utf-8'))['bench']:
        b['_batch'] = os.path.basename(f)[:5]
        bench.append(b)
# 같은 이름 하나로
seen, uniq = set(), []
for b in bench:
    k = (b['kind'], norm(b['name']))
    if k in seen:
        continue
    seen.add(k); uniq.append(b)

bn, bt = corpus_before()
sn, st = corpus_supp()
blob_b = norm(' '.join(bt))
blob_a = blob_b + norm(' '.join(st))
names_a = bn | sn
res = collections.defaultdict(lambda: collections.Counter())
rows = []
for b in uniq:
    vs = variants(b['name']) | (variants(b.get('maker', '')) if b['kind'] == '제품' else set())
    if not vs:
        continue
    h0 = hit(vs, bn, blob_b)
    h1 = h0 or hit(vs, names_a, blob_a)
    seg = b['segment'] if b['segment'] in ('0', '1', '2', '3', '4') else '불명'
    for key in (('전체', b['kind']), ('구간 ' + seg, b['kind']), ('전체', '모두'), ('구간 ' + seg, '모두'), (b['_batch'], '모두')):
        c = res[key]; c['n'] += 1; c['before'] += bool(h0); c['after'] += bool(h1); c['before_name'] += h0 == 'name'; c['after_name'] += h1 == 'name'
    rows.append({'name': b['name'], 'kind': b['kind'], 'segment': seg, 'batch': b['_batch'], 'country': b.get('country', ''), 'list_source': b.get('list_source', ''),
                 'before': h0, 'after': h1})
print('기준 항목(이름 중복 제거)', len(rows))
for k in sorted(res, key=lambda x: (x[0], x[1])):
    c = res[k]
    print(f"{k[0]:8} {k[1]:3} n={c['n']:5}  전 {c['before']/c['n']*100:5.1f}% (이름 {c['before_name']/c['n']*100:5.1f}%)  후 {c['after']/c['n']*100:5.1f}% (이름 {c['after_name']/c['n']*100:5.1f}%)")
if out:
    json.dump({'rows': rows, 'summary': {f'{a}|{b}': dict(c) for (a, b), c in res.items()}}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
