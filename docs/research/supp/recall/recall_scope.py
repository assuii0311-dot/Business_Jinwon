"""범위 기준 재현도. python3 recall_scope.py [이름 대조 json] [out.json]

이름 대조(recall.py 결과, 보충 수집 S1~S5 뒤)에서 빠진 회사·제품을 메우기 묶음(G01~G22)이 출처를 열어 판정했다.
- 분모(범위 안 기준 항목) = 이름이 맞은 것 + 빠진 것 중 '범위 안' + '이미 있음(다른 이름)' (+ '확인 불가'를 넣은 보수 값을 따로 적는다)
- 메우기 전 = (이름이 맞은 것 + 이미 있음) / 분모
- 메우기 후 = (이름이 맞은 것 + 이미 있음 + 범위 안이고 플레이어로 적힌 것) / 분모
이름이 맞은 것은 모두 범위 안으로 본다(따로 판정하지 않았다). 방식(특허)은 methods.tsv 대응표로 따로 잰다.
"""
import collections, glob, json, os, re, sys, unicodedata

B = os.path.dirname(os.path.abspath(__file__))
SUPP = os.path.join(B, '..')
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(B, 'recall_name_match_AL.json')
out = sys.argv[2] if len(sys.argv) > 2 else None
norm = lambda s: re.sub(r'[\s\W_]+', '', unicodedata.normalize('NFKC', s or '').lower())

rows = json.load(open(src, encoding='utf-8'))['rows']
gap = {}
for f in sorted(glob.glob(os.path.join(SUPP, 'gap', 'in', 'G*.json'))):
    for r in json.load(open(f, encoding='utf-8'))['rows']:
        if 'gid' in r and r['kind'] in ('회사', '제품'):
            gap[(r['kind'], norm(r['name']))] = r['gid']
verdict, collected = {}, set()
for f in sorted(glob.glob(os.path.join(SUPP, 'raw', 'G[0-9][0-9].json'))):
    d = json.load(open(f, encoding='utf-8'))
    pn = {norm(p.get('name', '')) for p in d.get('players', [])}
    for x in d.get('scope', []):
        g = x.get('gid', '')
        verdict[g] = x.get('verdict', '') or '확인 불가'
        n = norm(x.get('name', ''))
        if x.get('evidence_refs') or any(n and (n in q or q in n) for q in pn if len(q) >= 3):
            collected.add(g)

res = collections.defaultdict(collections.Counter)
detail = []
for r in rows:
    if r['kind'] not in ('회사', '제품'):
        continue
    if r['after']:
        st = '이름 맞음'
    else:
        g = gap.get((r['kind'], norm(r['name'])))
        v = verdict.get(g, '판정 없음')
        st = v + ('·적음' if v == '범위 안' and g in collected else '')
        detail.append({'gid': g, 'name': r['name'], 'kind': r['kind'], 'segment': r['segment'], 'verdict': st})
    for key in (('전체', r['kind']), ('전체', '모두'), ('구간 ' + r['segment'], '모두')):
        res[key][st] += 1
        res[key]['n'] += 1


def rate(c):
    hit0 = c['이름 맞음'] + c['이미 있음(다른 이름)']
    ins = c['범위 안'] + c['범위 안·적음']
    d = hit0 + ins
    d2 = d + c['확인 불가'] + c['판정 없음']
    f = lambda a, b: round(a / b * 100, 1) if b else None
    return {'분모': d, '메우기 전': f(hit0, d), '메우기 후': f(hit0 + c['범위 안·적음'], d),
            '분모(확인 불가 포함)': d2, '메우기 후(확인 불가 포함)': f(hit0 + c['범위 안·적음'], d2)}


summary = {}
for k in sorted(res):
    c = res[k]
    summary[f'{k[0]}|{k[1]}'] = {**{kk: v for kk, v in c.items()}, **rate(c)}
    print(k, dict(c), rate(c))
if out:
    json.dump({'summary': summary, 'missing_detail': detail}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
