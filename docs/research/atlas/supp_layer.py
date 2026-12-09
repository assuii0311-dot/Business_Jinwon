"""보충 수집 결과를 도감 유형별로 모아 supp.json을 쓴다(웹 검색 없음, 합친 기록부만 읽음).
Usage: python3 supp_layer.py [research_dir] [출력] [cost.json]   (기본: 저장소 docs/research, atlas/supp.json, atlas/cost.json)

유형에 붙이는 기준: 근거의 '조사 항목 ID'가 도감 유형 ID(TE-xxx)인 것. 인계 사양·체인 사례·국내 공급·가격은
그 행이 가리키는 근거들의 조사 항목으로 유형을 정한다(근거가 여러 유형이면 모두에 붙인다).
결정 칸(3.5 끝내는 기준 3): 단가 · 사례 · 사양 · 국내 공급. 유형마다 채워졌는지와 무엇으로 채워졌는지 적는다.
- 단가: 비용(cost.json)에 1개 구매·월 렌탈·연 구독·B2B 게시 단가 중 하나가 있다
- 사례: 도감의 사례 수(병원+병원 밖) > 0, 또는 보충 사례·체인 사례가 있다
- 사양: 인계 사양 행이 있거나, 도감의 크기·용량 칸이 둘 다 '자료 없음'이 아니다
- 국내 공급: 국내 공급 행이 있거나, 도감의 국내 칸이 '국내 자료 없음'이 아니다
"""
import collections
import json
import os
import re
import sys

from openpyxl import load_workbook

B = os.path.dirname(os.path.abspath(__file__))
RES = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(B, ".."))
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(B, "supp.json")
s = lambda v: "" if v is None else str(v).strip()
atlas = json.load(open(os.path.join(B, "atlas.json"), encoding="utf-8"))
AT = {t["id"]: t for t in atlas}
COSTF = sys.argv[3] if len(sys.argv) > 3 else os.path.join(B, "cost.json")
cost = json.load(open(COSTF, encoding="utf-8"))["types"] if os.path.exists(COSTF) else {}


def sheet(book, name):
    ws = load_workbook(os.path.join(RES, book), read_only=True)[name]
    rows = list(ws.iter_rows(values_only=True))
    h = [s(x) for x in rows[0]]
    return [dict(zip(h, r)) for r in rows[1:] if r and r[0]]


ev = {r["근거 ID"]: r for r in sheet("evidence-log.xlsx", "근거 기록부")}
SUPP_EV = {k for k, r in ev.items() if s(r.get("수집 차수")).startswith("보충")}
RC = os.path.join(B, "reclass", "reclass.json")
RECL = {a["ev"]: a["to"] for a in json.load(open(RC, encoding="utf-8"))["assign"]} if os.path.exists(RC) else {}


def item(e):
    """근거의 조사 항목. 도감 유형 나누기(reclass)에 있는 근거는 그 결과(기존 유형·NS-)를 쓴다(NEW로 적힌 것과 G24에서 옮긴 것)."""
    if e not in ev:
        return ""
    i = s(ev[e]["조사 항목 ID"])
    return RECL[e] if RECL.get(e) in AT else i
ids = lambda v: re.findall(r"EV-\d{4}", s(v))


def types_of(evs):
    return sorted({item(e) for e in evs if item(e) in AT})


L = collections.defaultdict(lambda: collections.defaultdict(list))
seg = collections.defaultdict(collections.Counter)
methods = collections.defaultdict(collections.Counter)
segm = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
unassigned = collections.defaultdict(lambda: collections.defaultdict(list))
SEGS = ("0", "1", "2", "3", "4", "기타")
for e in sorted(SUPP_EV):
    t = item(e)
    r = ev[e]
    sg = s(r.get("구간")) or "불명"
    m = s(r.get("방식(원문 표현)"))
    if t in AT:
        L[t]["ev"].append(e)
        seg[t][sg] += 1
        if m:
            methods[t][m] += 1
            segm[t][sg][m] += 1
    elif m:
        unassigned[sg][m].append(e)
for r in sheet("handoff-specs.xlsx", "인계 사양"):
    for t in types_of(ids(r["근거 ID"])):
        L[t]["hs"].append({"id": r["ID"], "p": s(r["제품·장치"]), "m": s(r["제조사"]), "h": s(r["인계 방식(원문 표현)"]),
                           "z": s(r["인계 높이(mm)"]), "pr": s(r["반복 정밀도(mm)"]), "kg": s(r["최대 무게(kg)"]),
                           "cy": s(r["1회 인계 시간(s)"]), "sg": s(r["신호"]), "src": ids(r["근거 ID"])[:3]})
for r in sheet("case-log.xlsx", "체인 사례"):
    for t in types_of(ids(r["근거 ID"])):
        L[t]["cc"].append({"id": r["ID"], "w": s(r["도입처"]), "f": s(r["분야 구분"]), "c": s(r["국가"]), "st": s(r["상태"]),
                           "ht": s(r["건당 사람 손"]), "src": ids(r["근거 ID"])[:3]})
for r in sheet("player-db.xlsx", "국내 공급"):
    for t in types_of(ids(r["근거 ID"])):
        L[t]["ds"].append({"id": r["ID"], "p": s(r["제품·방식"]), "m": s(r["제조사"]), "im": s(r["국내 수입·유통사"]),
                           "cert": s(r["KC·전파·안전 인증"]), "src": ids(r["근거 ID"])[:3]})
for r in sheet("case-log.xlsx", "사례"):
    cid = s(r["사례 ID"]) if "사례 ID" in r else s(list(r.values())[0])
    if int(re.sub(r"\D", "", cid) or 0) > 765 and s(r.get("조사 항목 ID")) in AT:
        L[s(r["조사 항목 ID"])]["ca"].append(cid)

# 보충 제품: 가격·인계 사양에 나온 제품 이름(도감 제품과 이름이 같으면 뺌)
normn = lambda n: re.sub(r"[\s\W_]+", "", s(n).lower())
prod = collections.defaultdict(dict)


def add_prod(t, name, maker, e, country=""):
    k = normn(name)
    if not k or len(k) < 3 or e not in ev:
        return
    if any(normn(p.get("name")) == k for p in AT[t].get("products") or []) or k in prod[t]:
        return
    r = ev[e]
    prod[t][k] = {"name": s(name)[:80], "maker": s(maker), "country": country, "url": s(r.get("URL·파일")), "src": e,
                  "chk": "원문 확인" if s(r.get("원문 확인")).startswith("원문 확인") else "원문 미확인"}


for r in sheet("price-benchmark.xlsx", "가격 점(보충)"):
    e = s(r["근거 ID"])
    t = item(e)
    if t in AT and s(r["무엇"]) in ("본체", "상부 모듈", "스테이션", "렌탈 월", "구독"):
        add_prod(t, r["제품"], r["제조사"], e, s(r["판매 국가"]))
for r in sheet("handoff-specs.xlsx", "인계 사양"):
    for e in ids(r["근거 ID"])[:1]:
        if item(e) in AT:
            add_prod(item(e), r["제품·장치"], r["제조사"], e)

res, fill = {}, collections.Counter()
for t, a in AT.items():
    c = cost.get(t) or {}
    l = L.get(t, {})
    ncase = ((a.get("cases") or {}).get("hospital") or 0) + ((a.get("cases") or {}).get("other") or 0)
    has = lambda v: bool(s(v)) and not s(v).startswith("자료 없음")
    f = {
        "단가": "1개 구매" if c.get("buy") else "월 렌탈" if c.get("rent") else "연 구독" if c.get("sub") else "B2B 게시가" if c.get("b2b") else "",
        "사례": (f"도감 사례 {ncase}" if ncase else "") + (f" 보충 사례 {len(l.get('ca', []))}" if l.get("ca") else "") +
                (f" 체인 사례 {len(l.get('cc', []))}" if l.get("cc") else ""),
        "사양": f"인계 사양 {len(l.get('hs', []))}" if l.get("hs") else ("크기·용량" if has(a.get("size")) and has(a.get("capacity")) else ""),
        "국내 공급": f"국내 공급 {len(l.get('ds', []))}" if l.get("ds") else ("도감 국내 칸" if has(a.get("korea")) and not s(a.get("korea")).startswith("국내 자료 없음") else ""),
    }
    f = {k: v.strip() for k, v in f.items()}
    for k, v in f.items():
        fill[k] += bool(v)
    fill["all4"] += all(f.values())
    res[t] = {"fill": f, "n_ev": len(l.get("ev", [])), "seg": dict(seg[t]), "methods": [m for m, _ in methods[t].most_common(12)],
              "segm": {k: [m for m, _ in v.most_common(6)] for k, v in segm[t].items()},
              "hs": l.get("hs", [])[:40], "cc": l.get("cc", [])[:40], "ds": l.get("ds", [])[:40], "ca": l.get("ca", []),
              "prod": list(prod[t].values())[:40], "n_prod": len(prod[t])}
n = len(AT)
cells = sum(fill[k] for k in ("단가", "사례", "사양", "국내 공급"))
summary = {"types": n, "fill": {k: fill[k] for k in ("단가", "사례", "사양", "국내 공급")}, "all4": fill["all4"],
           "fill_rate": round(cells / (4 * n), 4), "supp_ev_on_types": sum(v["n_ev"] for v in res.values()),
           "supp_products": sum(v["n_prod"] for v in res.values())}
# 유형에 붙지 않은 방식(조사 항목이 NEW·기타): 구간별, 같은 원문 표현끼리
un = {sg: sorted(({"m": m, "n": len(es), "ev": es[:4]} for m, es in d.items()), key=lambda x: (-x["n"], x["m"]))
      for sg, d in unassigned.items()}
summary["unassigned"] = {sg: sum(x["n"] for x in v) for sg, v in un.items()}
# 체인 사례 전부(구간 지도 페이지용)
chain = [{"id": r["ID"], "w": s(r["도입처"]), "fd": s(r["분야"]), "f": s(r["분야 구분"]), "c": s(r["국가"]), "p": s(r["시점"]),
          "st": s(r["상태"]), "s1": s(r["1 넣어 둔 곳 → 로봇"]), "s2": s(r["2 이동"]), "s3": s(r["3 두고 돌아오기"]),
          "s4": s(r["4 반복(충전·회수·예외)"]), "ht": s(r["건당 사람 손"]), "tp": s(r["처리량"]), "up": s(r["가동률"]),
          "fl": s(r["고장·실패"]), "cost": s(r["비용"]), "src": ids(r["근거 ID"])[:4], "vd": s(r["원문 대조로 다르게 나온 근거"]),
          "t": types_of(ids(r["근거 ID"]))} for r in sheet("case-log.xlsx", "체인 사례")]
json.dump({"built": "2026-12-09", "summary": summary, "types": res, "unassigned": un, "chain": chain},
          open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(json.dumps(summary, ensure_ascii=False))
