# -*- coding: utf-8 -*-
import json, re, sys, openpyxl
OUT = '<작업 폴더>/forms'
R = '/home/user/Business_Jinwon/docs/research'
W = OUT + '/work'

data = json.load(open(OUT + '/forms.json'))
text = json.dumps(data, ensure_ascii=False) + open(OUT + '/forms.md').read()

ev = set(json.load(open(W + '/ev.json')).keys())
ca = set()
for line in open(W + '/cases.tsv'):
    m = re.match(r'(CA-\d{3})\t', line)
    if m:
        ca.add(m.group(1))
atlas = {x['id'] for x in json.load(open(R + '/atlas/atlas.json'))}

wb = openpyxl.load_workbook(R + '/analysis-log.xlsx', read_only=True)
H, R3 = set(), set()
for row in wb['가설 로그(R2에서 작성)'].iter_rows(values_only=True):
    for v in row[:2]:
        if isinstance(v, str) and re.fullmatch(r'H-\d{2}', v.strip()):
            H.add(v.strip())
for row in wb['R3 심화 대상(R2 도출)'].iter_rows(values_only=True):
    for v in row[:2]:
        if isinstance(v, str) and re.fullmatch(r'R3-\d{2}', v.strip()):
            R3.add(v.strip())
syn = open(R + '/r2/synthesis.md').read()
XY = set(re.findall(r'\b([XY]-\d{2})\b', syn))
ev_crit = openpyxl.load_workbook(R + '/evaluation-criteria.xlsx', read_only=True)

pats = {
    'EV': (r'\bEV-\d{4}\b', ev), 'CA': (r'\bCA-\d{3}\b', ca), 'TE': (r'\bTE-[A-Z]\d{2}\b', atlas),
    'NEW': (r'\bNEW-G\d-\d{2}\b', atlas), 'H': (r'\bH-\d{2}\b', H), 'R3': (r'\bR3-\d{2}\b', R3),
    'XY': (r'\b[XY]-\d{2}\b', XY),
}
total = 0
bad = []
for k, (p, s) in pats.items():
    found = sorted(set(re.findall(p, text)))
    miss = [x for x in found if x not in s]
    total += len(found)
    print(k, 'unique', len(found), 'missing', miss)
    bad += miss
print('TOTAL unique IDs', total, 'missing', len(bad))
print('H known', len(H), 'R3 known', len(R3), 'XY known', len(XY))

# 길이 검사
for c in data['candidates']:
    if len(c['name']) > 20: print('NAME>20', c['id'], len(c['name']))
    if len(c['summary']) > 80: print('SUMMARY>80', c['id'], len(c['summary']))
    for s, v in c['stages'].items():
        if len(v['how']) > 60: print('HOW>60', c['id'], s, len(v['how']), v['how'])
        if len(v['manual']) > 60: print('MANUAL>60', c['id'], s, len(v['manual']))
    if len(c['seen_where']['items']) > 5: print('SEEN>5', c['id'])
    if len(c['known_problems']) > 4: print('PROB>4', c['id'])
    assert len(c['stages']) == 8
print('forks', len(data['forks']), 'common', len(data['common']))
# 평가어 검사
for w in ['좋다', '좋은', '적합', '유망', '추천', '권장', '최적', '우수']:
    if w in text: print('WORD', w, [m.start() for m in re.finditer(w, text)][:5])
