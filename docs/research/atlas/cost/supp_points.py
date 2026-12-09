"""보충 수집 가격 점(price-benchmark.xlsx '가격 점(보충)')을 도감 유형별 금액 점으로 바꾼다.
Usage: python3 supp_points.py [research_dir] [출력]  (기본: 저장소 docs/research, out/supp_points.json)

- 유형: 가격 근거의 조사 항목 ID가 도감 유형 ID(TE-xxx)인 것만. 다른 항목(NEW, EC, PL 등)은 세어 두고 뺀다.
- 비용 종류: 무엇(what) → 본체·상부 모듈·스테이션=구매, 설치=설치·공사, 연동=연동·통합, 유지보수=유지보수(월/연),
  렌탈 월=월 렌탈·구독, 구독=월 렌탈·구독(연 단위면 연 구독·라이선스), 사업 총액=사업비·총액, 그 밖=기타
- 유형 1개 단가: 본체이고 단위가 1대·1台·1개·1套이며 가격 유형이 추정이 아닌 것, 또는 렌탈 월이 대당·월인 것.
  다만 B2B 마켓 게시가(협상 전, 최저 옵션가일 수 있음)는 1개 단가 범위에 넣지 않고 'b2b_unit'으로 따로 센다.
  수집자가 '자리표시'(¥6.81, US$1,000,000 같은 표시용 값)라고 적은 금액은 단가에서 뺀다.
- 원문 대조 결과가 '원문에 없음'인 근거의 금액은 뺀다(이유 기록). '일부 다름'은 메모에 적고 쓴다.
- 기존 금액 점(out/C*.json)과 근거 ID·금액이 같으면 뺀다.
"""
import collections
import glob
import json
import os
import re
import sys

from openpyxl import load_workbook

B = os.path.dirname(os.path.abspath(__file__))
RES = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(B, "..", ".."))
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(B, "out", "supp_points.json")
ATLAS = os.path.normpath(os.path.join(B, "..", "atlas.json"))
UNIT = {"만": 1e4, "억": 1e8, "천": 1e3, "k": 1e3, "K": 1e3, "m": 1e6, "M": 1e6, "million": 1e6, "Mio": 1e6, "billion": 1e9, "万": 1e4, "亿": 1e8}
MULT = [("천만", 1e7), ("백만", 1e6), ("억", 1e8), ("만", 1e4), ("万", 1e4), ("千", 1e3), ("천", 1e3)]
s = lambda v: "" if v is None else str(v).strip()


def currency(c):
    m = re.search(r"[A-Za-z]{3}", c)
    code = m.group(0).upper() if m else ("KRW" if "원" in c else ("JPY" if "円" in c else ("CNY" if "元" in c else "")))
    if code == "RMB":
        code = "CNY"
    mult = next((v for w, v in MULT if w in c), 1)
    return code, mult


def parse_amount(a):
    a = s(a).replace(",", "")
    if "%" in a:
        return None, None, False
    vals, has_mult = [], False
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(만|억|천|万|亿|million|billion|Mio|[kKmM](?![a-zA-Z]))?(\+?\s*(?:대|명|개|건|台)(?!기))?", a):
        if m.group(3):
            continue
        has_mult = has_mult or bool(m.group(2))
        vals.append(float(m.group(1)) * UNIT.get(m.group(2) or "", 1))
    if not vals:
        return None, None, False
    return min(vals), max(vals), has_mult


def basis(what, per):
    w = s(what)
    if w in ("본체", "상부 모듈", "스테이션"):
        return "구매"
    if w == "설치":
        return "설치·공사"
    if w == "연동":
        return "연동·통합"
    if w == "유지보수":
        return "유지보수(연)" if re.search(r"년|연|year|annual", per) else "유지보수(월)"
    if w == "렌탈 월":
        return "월 렌탈·구독"
    if w == "구독":
        return "연 구독·라이선스" if re.search(r"^년|^연|/년|/연|year|annual", per) else "월 렌탈·구독"
    if w == "사업 총액":
        return "사업비·총액"
    return "기타"


def field(g):
    return {"병원·의료": "병원", "병원 밖": "병원 밖", "병원·병원 밖": "공통", "공통": "공통"}.get(g, "")


atlas = {t["id"]: t for t in json.load(open(ATLAS, encoding="utf-8"))}
old = set()
for f in glob.glob(os.path.join(B, "out", "C*.json")):
    for t in json.load(open(f, encoding="utf-8"))["types"]:
        for p in t.get("points") or []:
            old.add((t["id"], p.get("src"), p.get("low"), p.get("high")))
ew = load_workbook(os.path.join(RES, "evidence-log.xlsx"), read_only=True)["근거 기록부"]
rows = list(ew.iter_rows(values_only=True))
H = {h: i for i, h in enumerate(rows[0])}
EV = {r[0]: r for r in rows[1:] if r[0]}
pw = load_workbook(os.path.join(RES, "price-benchmark.xlsx"), read_only=True)["가격 점(보충)"]
prow = list(pw.iter_rows(values_only=True))
PH = {h: i for i, h in enumerate(prow[0])}
g = lambda r, k: s(r[PH[k]])

# 도감 유형 나누기(reclass): 조사 항목이 NEW인 근거를 기존 유형·새 유형(NS-)으로 옮긴 결과
RC = os.path.normpath(os.path.join(B, "..", "reclass", "reclass.json"))
RECL = {a["ev"]: a["to"] for a in json.load(open(RC, encoding="utf-8"))["assign"]} if os.path.exists(RC) else {}
types = collections.defaultdict(lambda: {"points": [], "dropped": []})
cnt = collections.Counter()
for r in prow[1:]:
    item, src = g(r, "조사 항목 ID"), g(r, "근거 ID")
    if item.startswith("NEW") and RECL.get(src) in atlas:
        item = RECL[src]
    if item not in atlas:
        cnt["도감 유형 아님:" + (item.split("-")[0] if "-" in item else item)] += 1
        continue
    ev = EV.get(src)
    label = " ".join(x for x in [g(r, "제품"), f"({g(r, '제조사')})" if g(r, "제조사") else "", g(r, "무엇")] if x)
    vres = s(ev[H["원문 대조 결과"]]) if ev else ""
    if "원문에 없음" in vres.split("→")[0] and "다른 원문 일치" not in vres and "다른 원문 일부 다름" not in vres:
        types[item]["dropped"].append({"text": f"{label} {g(r, '금액(원문)')} {g(r, '통화(원문)')} ({src})", "why": "S6 원문 대조: 원문에 없음"})
        cnt["뺌: 원문에 없음"] += 1
        continue
    lo, hi, has_mult = parse_amount(g(r, "금액(원문)"))
    if lo is None:
        types[item]["dropped"].append({"text": f"{label} {g(r, '금액(원문)')} {g(r, '통화(원문)')} ({src})", "why": "금액을 숫자로 읽지 못함(비율·서술)"})
        cnt["뺌: 숫자 아님"] += 1
        continue
    cur, mult = currency(g(r, "통화(원문)"))
    if not has_mult and mult != 1:
        lo, hi = lo * mult, hi * mult
    if (item, src, lo, hi) in old or (item, src, int(lo) if lo == int(lo) else lo, int(hi) if hi == int(hi) else hi) in old:
        cnt["뺌: 기존 금액과 같음"] += 1
        continue
    per, what, ptype = g(r, "단위"), g(r, "무엇"), g(r, "가격 유형")
    b = basis(what, per)
    unitlike = (what == "본체" and re.fullmatch(r"1\s*(대|台|개|套|units?|unit)", per) is not None and ptype != "추정") or \
               (what == "렌탈 월" and re.fullmatch(r"월(/대)?|월\(.*\)|/월", per) is not None)
    placeholder = "자리표시" in label + g(r, "구성")
    b2b = ptype.startswith("게시가(협상 전")
    unit = unitlike and not b2b and not placeholder
    y = re.search(r"(19|20)\d\d", g(r, "시점"))
    note = [ptype, g(r, "구성"), g(r, "판매처") and "판매처 " + g(r, "판매처"), g(r, "부가세") and "부가세 " + g(r, "부가세"),
            g(r, "최소 주문") and "최소 주문 " + g(r, "최소 주문"), g(r, "판매 국가"),
            "원문 미확인(검색 결과 요약)" if g(r, "원문 확인").startswith("미확인") else "",
            "자리표시 가격으로 보여 단가에서 뺌" if placeholder else "",
            "B2B 마켓 게시가라 1개 단가 범위와 따로 셈" if (b2b and unitlike and not placeholder) else "",
            vres and "원문 대조 " + vres, "보충 수집 " + g(r, "가격 ID")]
    types[item]["points"].append({
        "label": label, "low": int(lo) if lo == int(lo) else lo, "high": int(hi) if hi == int(hi) else hi, "currency": cur, "basis": b,
        "per": per, "year": int(y.group(0)) if y else None, "src": src, "field": field(s(ev[H["분야 구분"]])) if ev else "",
        "is_unit": bool(unit), "note": "; ".join(x for x in note if x), "supp": 1,
        **({"b2b_unit": 1} if (b2b and unitlike and not placeholder) else {})})
    cnt["점"] += 1
    cnt["단가 점"] += bool(unit)
    cnt["B2B 게시 단가 점"] += bool(b2b and unitlike and not placeholder)
    cnt["자리표시"] += placeholder
out = {"built": "2026-12-09", "types": [{"id": k, **v} for k, v in sorted(types.items())], "count": dict(cnt)}
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(json.dumps(dict(cnt), ensure_ascii=False), "유형", len(types))
