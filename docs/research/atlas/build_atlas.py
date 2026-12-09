"""Merge out/G#.json, validate IDs and URLs against the atlas inputs, write site data,
standalone page and xlsx. Usage: python3 build_atlas.py <repo_research_dir>"""
import json, re, sys, glob, os
from urllib.parse import quote_plus
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

BASE = os.path.dirname(os.path.abspath(__file__))
REPO = sys.argv[1] if len(sys.argv) > 1 else None
EXPECT = {"G1": 17, "G2": 26, "G3": 24, "G4": 28, "G5": 23, "G6": 21}

ev_ids, ca_ids, p_ids, urls = set(), set(), set(), set()
URL_RE = re.compile(r"https?://[^\s|<>\"]+")
for f in glob.glob(f"{BASE}/in/G*/*.md"):
    for line in open(f, encoding="utf-8"):
        m = re.match(r"(EV-\d{4}|CA-\d{3,4}|P-\d{3,4})\s*\|", line)
        if m:
            i = m.group(1)
            (ev_ids if i.startswith("EV") else ca_ids if i.startswith("CA") else p_ids).add(i)
        for u in URL_RE.findall(line):
            urls.add(u.rstrip(".,;)"))
KNOWN = ev_ids | ca_ids | p_ids
ALLTEXT = "\n".join(open(f, encoding="utf-8").read() for f in glob.glob(f"{BASE}/in/G*/*.md"))
ID_RE = re.compile(r"(?<![A-Za-z0-9])(EV-\d{4}|CA-\d{3,4}|P-\d{3,4})(?![0-9])")

stats = {"types": 0, "extra": 0, "variants": 0, "products": 0, "linked": 0,
         "bad_ids": [], "bad_urls": [], "count_mismatch": []}
recs = []

def walk_ids(obj, where):
    if isinstance(obj, str):
        for i in ID_RE.findall(obj):
            if i not in KNOWN:
                stats["bad_ids"].append((where, i))
    elif isinstance(obj, list):
        for x in obj:
            walk_ids(x, where)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if not k.startswith("_"):
                walk_ids(v, where)

for g in sorted(EXPECT):
    p = f"{BASE}/out/{g}.json"
    d = json.load(open(p, encoding="utf-8"))
    types, extra = d.get("types", []), d.get("extra_types", [])
    if len(types) != EXPECT[g]:
        stats["count_mismatch"].append((g, len(types), EXPECT[g]))
    for t, new in [(t, 0) for t in types] + [(t, 1) for t in extra]:
        t = dict(t)
        for k in ("watch", "korea", "hospital", "other", "price", "size", "capacity", "scale"):
            if isinstance(t.get(k), list):
                t[k] = " / ".join(str(x) for x in t[k])
        t["_grp"] = g
        if new:
            t["_new"] = 1
        # url check: products and videos
        for coll in ("products", "videos"):
            for it in t.get(coll) or []:
                u = (it.get("url") or "").strip()
                if u and u.rstrip(".,;)") not in urls and u not in ALLTEXT:
                    stats["bad_urls"].append((t["id"], u))
                    it["url"] = ""
                    it["url_note"] = ((it.get("url_note") or "") + " 주소가 입력 자료에 없어 뺐다").strip()
                elif u:
                    it["url"] = u.replace(" ", "%20")
        t["evidence"] = [e for e in (t.get("evidence") or []) if e in KNOWN]
        walk_ids(t, t.get("id"))
        stats["types" if not new else "extra"] += 1
        stats["variants"] += len(t.get("variants") or [])
        stats["products"] += len(t.get("products") or [])
        stats["linked"] += sum(1 for x in t.get("products") or [] if x.get("url"))
        recs.append(t)

# duplicates found when comparing new types across groups: source -> target (merged as a variant)
MERGE = {
    "NEW-G1-01": "TE-C03", "NEW-G1-02": "TE-B05", "NEW-G1-03": "TE-G05", "NEW-G1-04": "TE-O07",
    "NEW-G1-05": "TE-H05", "NEW-G2-03": "TE-G05", "NEW-G3-06": "TE-H03", "NEW-G4-02": "TE-K02",
    "NEW-G5-01": "TE-N02", "NEW-G5-04": "TE-C05", "NEW-G5-05": "TE-D01", "NEW-G5-06": "TE-D02",
    "NEW-G5-07": "TE-F06", "NEW-G6-03": "TE-F03", "NEW-G6-04": "NEW-G2-01", "NEW-G4-03": "NEW-G2-02",
}
byid = {r["id"]: r for r in recs}
merged_log = []
for src, dst in MERGE.items():
    S, T = byid[src], byid[dst]
    ex = [f"{p.get('name')}({p.get('maker')})" if p.get("maker") else p.get("name") for p in (S.get("products") or [])][:4]
    T.setdefault("variants", []).append({"name": S["name"], "name_en": S.get("name_en", ""), "what": S.get("what", ""),
                                         "looks": S.get("looks", ""), "examples": ex, "search_en": S.get("search_en", ""),
                                         "from": src})
    T["variants"].extend(S.get("variants") or [])
    have = {(p.get("name") or "").strip().lower() for p in T.get("products") or []}
    for p in S.get("products") or []:
        if (p.get("name") or "").strip().lower() not in have:
            T.setdefault("products", []).append(p)
    T["evidence"] = list(dict.fromkeys((T.get("evidence") or []) + (S.get("evidence") or [])))
    vu = {v.get("url") for v in T.get("videos") or []}
    T.setdefault("videos", []).extend(v for v in S.get("videos") or [] if v.get("url") not in vu)
    T.setdefault("flags", []).append(f"{src}({S['name']})는 다른 묶음에서 새 유형으로 뽑혔으나 이 유형과 겹쳐 변형으로 합쳤다")
    T.setdefault("merged_from", []).append(src)
    merged_log.append((src, S["name"], dst, T["name"]))
recs = [r for r in recs if r["id"] not in MERGE]
stats["merged"] = [f"{a} {b} -> {c} {d}" for a, b, c, d in merged_log]
stats["extra"] -= len(MERGE)
stats["types_final"] = len(recs)
stats["variants_final"] = sum(len(r.get("variants") or []) for r in recs)
stats["products_final"] = sum(len(r.get("products") or []) for r in recs)
stats["linked_final"] = sum(1 for r in recs for p in r.get("products") or [] if p.get("url"))
ids = [r["id"] for r in recs]
dup = sorted({i for i in ids if ids.count(i) > 1})
stats["dup_ids"] = dup

# 보충 수집에서 나온 새 유형(reclass/reclass.json의 new_types, ID NS-nn): 도감 칸을 입력 자료만으로 채운다
RCF = f"{BASE}/reclass/reclass.json"
RC = json.load(open(RCF, encoding="utf-8")) if os.path.exists(RCF) else None
if RC:
    for n in RC.get("new_types", []):
        items = [a for a in RC.get("assign", []) if a.get("to") == n["id"]]
        cards = [c["nc"] for c in RC.get("cards", []) if c.get("to") == n["id"]]
        recs.append({"id": n["id"], "class": n.get("class", ""), "name": n.get("name", ""), "name_en": n.get("name_en", ""),
                     "what": n.get("what", ""), "looks": n.get("looks", "자료 없음"), "how": n.get("how", ""), "flow": n.get("flow") or [],
                     "scale": "자료 없음", "size": "자료 없음", "capacity": "자료 없음", "price": "자료 없음", "price_type": "자료 없음",
                     "hospital": "자료 없음", "other": "자료 없음", "korea": "자료 없음", "cases": {"hospital": 0, "other": 0, "examples": []},
                     "watch": "", "variants": [], "products": [{"name": e, "maker": "", "country": "", "field": "", "url": "", "src": ""} for e in n.get("examples") or []],
                     "videos": [], "search_en": n.get("search_en", ""), "evidence": n.get("evidence") or [a["ev"] for a in items],
                     "flags": [f"보충 수집 근거 {len(items)}건" + (f", 새 방식 카드 {', '.join(cards)}" if cards else "") + "에서 새로 뽑은 유형(reclass)"],
                     "data_level": "얇음", "why_new": n.get("why_new", ""), "_grp": "보충", "_new": 1})
    stats["supp_new_types"] = len(RC.get("new_types", []))
    stats["types_final"] = len(recs)
os.makedirs(f"{BASE}/site", exist_ok=True)
COSTF = f"{BASE}/cost.json"
CO = json.load(open(COSTF, encoding="utf-8")) if os.path.exists(COSTF) else None
if CO:
    for r in recs:
        r["cost"] = CO["types"].get(r["id"])
    stats["cost_points"] = sum(len((r.get("cost") or {}).get("pts") or []) for r in recs)
    stats["cost_unit_buy"] = sum(1 for r in recs if (r.get("cost") or {}).get("buy"))
    stats["cost_unit_rent"] = sum(1 for r in recs if (r.get("cost") or {}).get("rent"))
# 보충 수집 층(supp_layer.py가 만든 supp.json): 결정 칸, 보충 근거 수, 인계 사양·체인 사례·국내 공급, 보충 제품
SUPPF = f"{BASE}/supp.json"
SU = json.load(open(SUPPF, encoding="utf-8")) if os.path.exists(SUPPF) else None
if SU:
    for r in recs:
        if r["id"] in SU["types"]:
            r["sup"] = SU["types"][r["id"]]
    stats["supp"] = SU["summary"]
body = "[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in recs) + "\n]\n"
open(f"{BASE}/site/atlas.json", "w", encoding="utf-8").write(body)

# standalone page with embedded data
page = open(f"{BASE}/site/index.html", encoding="utf-8").read()
emb = json.dumps(recs, ensure_ascii=False).replace("</", "<\\/")
standalone = page.replace('<script type="application/json" id="embedded"></script>',
                          '<script type="application/json" id="embedded">' + emb + "</script>")
assert standalone != page
open(f"{BASE}/site/device-atlas.html", "w", encoding="utf-8").write(standalone)

# xlsx
gi = lambda q: "https://www.google.com/search?tbm=isch&q=" + quote_plus(q) if q else ""
yt = lambda q: "https://www.youtube.com/results?search_query=" + quote_plus(q) if q else ""
wb = Workbook()
ws0 = wb.active
ws0.title = "읽는 법"
for row in [[
    "기기 유형 도감 (2026-12-09, 보충 수집 반영)" if SU else "기기 유형 도감 (2026-12-08)"],
    ["목적", "서비스 형상을 정하기 전에 기기 유형을 최대한 많이, 빨리 알아보기 위한 자료. 평가·추천이 아니다. 점수는 형상이 정해진 뒤 같은 유형 안에서만 매긴다."],
    ["자료", "R1 기술 카드·근거·사례·플레이어 목록만 옮겼다. 각 값은 근거 ID(EV), 사례 ID(CA), 플레이어 ID(P)로 거슬러 간다."],
    ["원문 대조", "원문 대조 결과가 '일부 다름'·'원문에 없음'인 근거는 대조 메모의 값을 썼고 '원문 대조' 칸에 적었다."],
    ["새 유형", "어느 기술 카드에도 맞지 않아 근거·사례·플레이어에서 새로 뽑은 유형은 ID가 NEW-G#-nn 이다." + (" 보충 수집에서 수집자가 'NEW'로 적은 근거와 새 방식 카드를 기존 유형과 대조해 새로 뽑은 유형은 NS-nn 이다(reclass/reclass.json, 근거만 있고 크기·가격 칸은 비어 있다)." if RC else "")],
    ["도입 사례", "사례 기록부에 병원 도입 사례가 있으면 병원, 병원 밖 사례가 있으면 병원 밖. 병원·병원 밖 칸의 서술은 사례가 없어도 근거에 나온 쓰임을 적은 것이다."],
    ["시트", "유형(한 줄에 유형 하나), 변형(유형 안의 형태), 제품(대표 제품과 링크), 비용 근거(가격 근거의 금액 하나가 한 줄), 환율"],
    ["예상 비용", "유형 시트의 '1개 구매'·'월 렌탈' 칸은 비용 근거 시트에서 유형 1개 단가인 금액만 골라 원화 최저~최고를 낸 수식이다. 설치·연동·유지보수·부품·사업 총액은 비용 근거 시트에만 있다. 환율 시트의 노란 칸을 고치면 다시 계산된다. 물가 보정 없음."],
    ["집계", f"카드 유형 {stats['types']} + 새 유형 {stats['extra']} = {stats['types_final']}, 변형 {stats['variants_final']}, 제품 {stats['products_final']} (링크 {stats['linked_final']})"],
] + ([
    ["보충 수집", "2026-12-09 보충 수집의 근거·가격·인계 사양·체인 사례·국내 공급을 근거의 조사 항목(유형 ID)으로 유형에 붙였다. '보충 제품' 시트는 가격·인계 사양에 나온 제품이고 주소는 그 근거의 출처 주소다(제품 페이지가 아닐 수 있다)."],
    ["결정 칸", "단가(1개 구매·월 렌탈·연 구독·B2B 게시가 중 하나), 사례(도감 사례·보충 사례·체인 사례), 사양(인계 사양 또는 크기·용량), 국내 공급(국내 공급 행 또는 도감 국내 칸)이 채워졌는지. 채움률 " + str(round(SU["summary"]["fill_rate"] * 100, 1)) + "%"],
    ["B2B 게시가", "1688·알리바바 같은 B2B 마켓 게시가는 협상 전·최저 옵션가일 수 있어 1개 구매가 범위에 넣지 않았다. 비용 근거 시트에서 '유형 1개 단가'가 '아니오'이고 메모에 'B2B 마켓 게시가'로 적혀 있다."],
] if SU else []) + [
    ["겹친 새 유형", "묶음끼리 겹친 새 유형 " + str(len(merged_log)) + "개는 가까운 유형의 변형으로 합쳤다: " + "; ".join(f"{a} {b} → {c}" for a, b, c, d in merged_log)],
]:
    ws0.append(row)
ws0.column_dimensions["A"].width = 14
ws0.column_dimensions["B"].width = 120
ws0["A1"].font = Font(bold=True, size=14)

def field(t):
    c = t.get("cases") or {}
    has = lambda s: bool(s) and not str(s).strip().startswith("자료 없음")
    h = (c.get("hospital") or 0) > 0
    o = (c.get("other") or 0) > 0
    return "둘 다" if h and o else "병원만" if h else "병원 밖만" if o else "사례 없음"

def sheet(name, head, rows, widths):
    ws = wb.create_sheet(name)
    ws.append(head)
    for r in rows:
        ws.append(r)
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="D9F2E6")
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions

j = lambda x: ", ".join(x) if isinstance(x, list) else (x or "")
sys.path.insert(0, BASE)
import costxl
COSTH = ["1개 단위", "1개 구매 최저(원)", "1개 구매 최고(원)", "월 렌탈 최저(원)", "월 렌탈 최고(원)", "금액 근거 수", "비용 메모"] if CO else []
COSTW = [16, 14, 14, 14, 14, 8, 40] if CO else []
DECH = ["결정 칸 수", "단가", "사례", "사양", "국내 공급", "보충 근거 수", "보충 제품 수", "B2B 게시 최저(원)", "B2B 게시 최고(원)"] if SU else []
DECW = [8, 14, 22, 14, 14, 8, 8, 14, 14] if SU else []
def deccols(t):
    if not SU:
        return []
    s = t.get("sup") or {}
    f = s.get("fill") or {}
    b = (t.get("cost") or {}).get("b2b") or {}
    return [sum(1 for v in f.values() if v), f.get("단가", ""), f.get("사례", ""), f.get("사양", ""), f.get("국내 공급", ""),
            s.get("n_ev", 0), s.get("n_prod", 0), b.get("lo"), b.get("hi")]
def costcols(t, n):
    if not CO:
        return []
    c = t.get("cost") or {}
    a = f"$A{n}"
    return [c.get("unit", ""), costxl.unit_formula(a, "구매", "MINIFS"), costxl.unit_formula(a, "구매", "MAXIFS"),
            costxl.unit_formula(a, "월 렌탈·구독", "MINIFS"), costxl.unit_formula(a, "월 렌탈·구독", "MAXIFS"),
            costxl.count_formula(a), c.get("note") or c.get("nodata") or ""]
sheet("유형", ["ID", "분류", "이름", "영어 이름", "새 유형", "무엇", "생김새", "작동", "흐름 단계", "도입 단위",
              "크기", "용량", "가격", "가격 유형", "도입 사례", "병원", "병원 밖", "국내", "병원 사례 수",
              "병원 밖 사례 수", "사례 예", "알려진 문제", "변형 수", "제품 수", "자료 두께", "새 유형인 이유",
              "이미지 검색", "영상 검색", "근거", "원문 대조"] + COSTH + DECH,
      [[t.get("id"), t.get("class"), t.get("name"), t.get("name_en"), "예" if t.get("_new") else "",
        t.get("what"), t.get("looks"), t.get("how"), j(t.get("flow")), t.get("scale"), t.get("size"),
        t.get("capacity"), t.get("price"), t.get("price_type"), field(t), t.get("hospital"), t.get("other"),
        t.get("korea"), (t.get("cases") or {}).get("hospital"), (t.get("cases") or {}).get("other"),
        j((t.get("cases") or {}).get("examples")), t.get("watch"), len(t.get("variants") or []),
        len(t.get("products") or []), t.get("data_level"), t.get("why_new", ""),
        gi(t.get("search_en")), yt(t.get("search_en")), j(t.get("evidence")), " / ".join(t.get("flags") or [])] + costcols(t, n) + deccols(t)
       for n, t in enumerate(recs, 2)],
      [11, 16, 22, 22, 6, 36, 40, 40, 16, 24, 24, 24, 30, 10, 10, 36, 36, 30, 8, 8, 16, 30, 6, 6, 8, 30, 30, 30, 30, 40] + COSTW + DECW)
if SU:
    sheet("보충 제품", ["유형 ID", "유형 이름", "제품", "회사", "국가", "출처 URL", "근거 ID", "원문 확인"],
          [[t.get("id"), t.get("name"), p.get("name"), p.get("maker"), p.get("country"), p.get("url"), p.get("src"), p.get("chk")]
           for t in recs for p in ((t.get("sup") or {}).get("prod") or [])],
          [11, 22, 40, 22, 8, 50, 10, 10])
sheet("변형", ["유형 ID", "유형 이름", "변형", "영어 이름", "무엇", "생김새", "제품 예", "검색어", "이미지 검색", "영상 검색"],
      [[t.get("id"), t.get("name"), v.get("name"), v.get("name_en"), v.get("what"), v.get("looks"),
        j(v.get("examples")), v.get("search_en"), gi(v.get("search_en")), yt(v.get("search_en"))]
       for t in recs for v in (t.get("variants") or [])],
      [11, 22, 22, 22, 36, 40, 36, 30, 30, 30])
sheet("제품", ["유형 ID", "유형 이름", "제품", "회사", "국가", "분야", "URL", "URL 메모", "출처"],
      [[t.get("id"), t.get("name"), p.get("name"), p.get("maker"), p.get("country"), p.get("field"),
        p.get("url"), p.get("url_note"), p.get("src")]
       for t in recs for p in (t.get("products") or [])],
      [11, 22, 26, 20, 10, 10, 50, 24, 12])
if CO:
    wsT = wb["유형"]
    nc = len(COSTH) + len(DECH)
    for row in wsT.iter_rows(min_row=2):
        for c in row[-nc + 1:-nc + 5]:
            c.number_format = costxl.WON
        if SU:
            for c in row[-2:]:
                c.number_format = costxl.WON
    costxl.add_points_sheet(wb, [(t["id"], t["name"], t.get("cost")) for t in recs])
    costxl.add_fx_sheet(wb, CO)
    wb.calculation.fullCalcOnLoad = True
wb.save(f"{BASE}/site/device-atlas.xlsx")

if REPO:
    import shutil
    for f in ("device-atlas.html", "device-atlas.xlsx"):
        shutil.copy(f"{BASE}/site/{f}", f"{REPO}/{f}")
    os.makedirs(f"{REPO}/atlas", exist_ok=True)
    shutil.copy(f"{BASE}/site/atlas.json", f"{REPO}/atlas/atlas.json")
    shutil.copy(f"{BASE}/ATLAS_RULES.md", f"{REPO}/atlas/ATLAS_RULES.md")
    if CO:
        shutil.copy(f"{BASE}/costxl.py", f"{REPO}/atlas/costxl.py")
        shutil.copy(COSTF, f"{REPO}/atlas/cost.json")
    if SU:
        shutil.copy(SUPPF, f"{REPO}/atlas/supp.json")


print(json.dumps({k: (v if not isinstance(v, list) else (len(v), v[:12])) for k, v in stats.items()},
                 ensure_ascii=False, indent=1))
print("atlas.json bytes", len(body.encode()))
