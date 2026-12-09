"""가격 점(out/C*.json)을 검사하고 원화로 바꿔 유형별 비용 요약을 만든다.
Usage: python3 build_cost.py [출력 경로]  (기본: ../atlas/cost.json, 저장소에서는 python3 build_cost.py ../cost.json)
"""
import json, glob, os, re, sys
import openpyxl

B = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get("RES_DIR") or os.path.normpath(os.path.join(B, "..", ".."))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(B, "..", "atlas", "cost.json")

HANA = "https://biz.kebhana.com/cont/hanafx/file/Daily261204.pdf"
FXNX = "https://fxnx.com/en/analysis/gbpusd-2026-12-03"
CONT = "https://continuumeconomics.com/a/ea8f2e8c/chart-usdsgd-update-extending-gains-room-to-12990-june-high"
PRINT = "https://theprint.in/economy/rupee-falls-2-paise-to-close-at-92-97-against-us-dollar/3117019/"
CHFN = "https://continuumeconomics.com/a/8d169921/chart-usdchf-update-fresh-year-high-studies-rising"
NZDN = "https://continuumeconomics.com/a/febe76d5/chart-nzdusd-update-consolidating-above-5410-low"
FX = {
    "KRW": {"rate": 1, "how": "원화", "src": ""},
    "USD": {"rate": 1319.6, "how": "달러/원 2026-12-03 종가 1,319.6", "src": HANA},
    "EUR": {"rate": 1428.61, "how": "유로/원 재정환율 2026-12-03 1,428.61", "src": HANA},
    "JPY": {"rate": 8.2115, "how": "엔/원 재정환율 2026-12-03 100엔당 821.15", "src": HANA},
    "CNY": {"rate": 198.29, "how": "위안/원 재정환율(CNH) 2026-12-03 198.29", "src": HANA},
    "GBP": {"rate": round(1.29649 * 1319.6, 2), "how": "GBP/USD 2026-12-03 종가 1.29649 × 달러/원 1,319.6", "src": FXNX},
    "SGD": {"rate": 1020, "how": "어림값: USD/SGD 약 1.2925~1.295(2026-12-03 시장 노트)로 1,319.6을 나눔", "src": CONT},
    "INR": {"rate": round(1319.6 / 92.97, 2), "how": "어림값: 검색 결과 요약의 USD/INR 2026-12-03 종가 92.97로 1,319.6을 나눔(기사 원문은 자동 접근 차단으로 열지 못함)", "src": PRINT},
    "CHF": {"rate": round(1319.6 / 0.85), "how": "어림값: USD/CHF 2026-12-03 오전 약 0.85(0.8500 부근 횡보, 시장 노트)로 1,319.6을 나눔", "src": CHFN},
    "NZD": {"rate": round(0.541 * 1319.6), "how": "어림값: NZD/USD 2026-12-03 약 0.541(0.5410 저점 위 횡보, 시장 노트) × 1,319.6", "src": NZDN},
    "DKK": {"rate": round(1428.61 / 7.46, 2), "how": "어림값: 덴마크 크로네는 유로에 묶여 있어(유로당 약 7.46) 유로/원 1,428.61을 나눔", "src": HANA},
    "AED": {"rate": round(1319.6 / 3.6725, 2), "how": "어림값: UAE 디르함은 달러당 3.6725로 고정돼 있어 달러/원 1,319.6을 나눔", "src": HANA},
    "CAD": {"rate": 925, "how": "어림값: USD/CAD 2026-12-03 장중 약 1.4265(시장 노트)로 1,319.6을 나눔", "src": "https://www.fxstreet.com/news/canadian-dollar-loses-ground-as-resilient-us-economic-data-support-greenback-202612031508"},
    "AUD": {"rate": None, "how": "2026-12-03 환율 자료를 찾지 못해 원화로 바꾸지 않음", "src": ""},
}
# 도감 원문 대조에서 가격에 쓰지 않기로 한 근거는 뺀다
DROP = {("TE-P04", "EV-1500"): "도감 원문 대조: 열리지 않음, 제3자 추정 검색 요약이라 가격에 쓰지 않음",
        ("TE-O07", "EV-0305"): "도감 원문 대조: 열리지 않음, 검색 요약이라 미사용"}
BASES = ["구매", "월 렌탈·구독", "연 구독·라이선스", "설치·공사", "연동·통합", "유지보수(월)", "유지보수(연)",
         "개발·커스텀", "소모품·부품", "이용료(건당)", "사업비·총액", "기타"]

atlas = json.load(open(os.path.join(B, "..", "atlas.json"), encoding="utf-8"))
AT = {t["id"]: t for t in atlas}
wb = openpyxl.load_workbook(f"{RES}/evidence-log.xlsx", read_only=True)
rows = list(wb["근거 기록부"].iter_rows(values_only=True))
H = rows[0]
EV = {r[0]: dict(zip(H, r)) for r in rows[1:] if r[0]}

errs, warn = [], []
types = {}
for f in sorted(glob.glob(f"{B}/out/C*.json")):
    g = json.load(open(f, encoding="utf-8"))
    for t in g["types"]:
        if t["id"] in types:
            errs.append(f"중복 유형 {t['id']} ({f})")
        types[t["id"]] = t
# 보충 수집 가격 점(supp_points.py가 만든 것): 같은 유형의 금액 점 뒤에 붙인다
SUPPF = os.path.join(B, "out", "supp_points.json")
if os.path.exists(SUPPF):
    for st in json.load(open(SUPPF, encoding="utf-8"))["types"]:
        if st["id"] not in types:
            if st["id"] in AT and not st["id"].startswith("TE-"):
                types[st["id"]] = {"id": st["id"], "unit": "", "points": [], "dropped": []}
            else:
                errs.append(f"보충 가격의 유형이 비용 묶음에 없음 {st['id']}")
                continue
        types[st["id"]] = dict(types[st["id"]])
        types[st["id"]]["points"] = list(types[st["id"]].get("points") or []) + st["points"]
        types[st["id"]]["dropped"] = list(types[st["id"]].get("dropped") or []) + st["dropped"]
for i in AT:  # 보충에서 새로 생긴 유형(NS-)은 비용 묶음이 없어 빈 값으로 둔다
    if i.startswith("NS-") and i not in types:
        types[i] = {"id": i, "unit": "", "points": [], "dropped": [], "no_data": "보충 수집에서 새로 나온 유형, 가격 자료 없음"}
missing = [i for i in AT if i not in types]
extra = [i for i in types if i not in AT]
if missing:
    errs.append(f"빠진 유형 {missing}")
if extra:
    errs.append(f"도감에 없는 유형 {extra}")


def num_forms(v):
    """금액 숫자가 원문 텍스트에 나오는지 볼 때 쓸 표기들"""
    out = set()
    v = float(v)
    for x in (v, v / 1e4, v / 1e8, v / 1e3, v / 1e6, v / 1e9):
        if x <= 0:
            continue
        for s in (f"{x:,.0f}", f"{x:.0f}", f"{x:,.2f}".rstrip("0").rstrip("."), f"{x:.2f}".rstrip("0").rstrip("."),
                  f"{x:,.1f}".rstrip("0").rstrip("."), f"{x:.1f}".rstrip("0").rstrip(".")):
            if x == round(x) or "." in s:
                out.add(s)
    return {s for s in out if s and s != "0"}


def won(v):
    return None if v is None else int(round(v))


res = {}
cnt = {"points": 0, "unit_buy": 0, "unit_rent": 0, "no_points": 0, "unconv": 0, "numcheck_fail": 0}
for i, t in types.items():
    if i not in AT:
        continue
    pts = []
    dropped = list(t.get("dropped") or [])
    for p in t.get("points") or []:
        if (i, p.get("src")) in DROP:
            dropped.append({"text": f"{p.get('label')} {p.get('low')}~{p.get('high')} {p.get('currency')} ({p.get('src')})", "why": DROP[(i, p.get("src"))]})
            cnt["dropped_by_atlas_flag"] = cnt.get("dropped_by_atlas_flag", 0) + 1
            continue
        cur = (p.get("currency") or "").upper().strip()
        if p.get("basis") not in BASES:
            errs.append(f"{i} basis 이상: {p.get('basis')}")
        if p.get("src") not in EV:
            errs.append(f"{i} 근거 없음: {p.get('src')}")
        lo, hi = p.get("low"), p.get("high")
        if lo is None and hi is None:
            errs.append(f"{i} 금액 없음: {p.get('label')}")
            continue
        lo = hi if lo is None else lo
        hi = lo if hi is None else hi
        if lo > hi:
            lo, hi = hi, lo
        if cur not in FX:
            warn.append(f"{i} 환율 표에 없는 통화 {cur}")
            FX.setdefault(cur, {"rate": None, "how": "환율 자료 없음", "src": ""})
        r = FX[cur]["rate"]
        # 숫자 대조: 근거 행 텍스트 + 유형 price 서술
        ev = EV.get(p.get("src")) or {}
        hay = " ".join(str(ev.get(k) or "") for k in ("수치", "단위", "내용 요약", "메모", "원문 대조 메모")) + " " + str(AT[i].get("price") or "")
        hay2 = hay.replace(" ", "")
        for v in ({lo, hi} if not p.get("supp") else set()):
            if not any(s in hay or s in hay2 for s in num_forms(v)):
                warn.append(f"{i} {p.get('src')} 금액 {v} {cur} 원문 텍스트에서 못 찾음 ({p.get('label')})")
                cnt["numcheck_fail"] += 1
        q = {"l": p.get("label", ""), "lo": lo, "hi": hi, "c": cur, "b": p.get("basis"), "per": p.get("per", ""),
             "y": p.get("year"), "s": p.get("src"), "f": p.get("field", ""), "u": bool(p.get("is_unit")),
             "n": p.get("note", ""), "klo": won(lo * r) if r else None, "khi": won(hi * r) if r else None}
        if p.get("b2b_unit"):
            q["bb"] = 1
        if p.get("supp"):
            q["sp"] = 1
            cnt["supp_points"] = cnt.get("supp_points", 0) + 1
        if r is None:
            cnt["unconv"] += 1
        pts.append(q)
    cnt["points"] += len(pts)

    def rng(basis):
        ps = [q for q in pts if q["u"] and q["b"] == basis and q["klo"] is not None]
        if not ps:
            return None
        return {"lo": min(q["klo"] for q in ps), "hi": max(q["khi"] for q in ps), "n": len(ps),
                "src": sorted({q["s"] for q in ps}), "y": sorted({q["y"] for q in ps if q["y"]})}

    buy, rent, sub = rng("구매"), rng("월 렌탈·구독"), rng("연 구독·라이선스")
    bps = [q for q in pts if q.get("bb") and q["b"] == "구매" and q["klo"] is not None]
    b2b = {"lo": min(q["klo"] for q in bps), "hi": max(q["khi"] for q in bps), "n": len(bps),
           "src": sorted({q["s"] for q in bps}), "y": sorted({q["y"] for q in bps if q["y"]})} if bps else None
    cnt["unit_b2b"] = cnt.get("unit_b2b", 0) + bool(b2b)
    cnt["unit_buy"] += bool(buy)
    cnt["unit_rent"] += bool(rent)
    cnt["no_points"] += not pts
    res[i] = {"unit": t.get("unit", ""), "note": t.get("cost_note", ""), "nodata": t.get("no_data", ""),
              "buy": buy, "rent": rent, "sub": sub, "b2b": b2b, "pts": pts,
              "drop": [{"t": d.get("text", ""), "w": d.get("why", "")} for d in dropped]}

out = {"fx": FX, "fx_date": "2026-12-03", "built": "2026-12-09" if os.path.exists(SUPPF) else "2026-12-08", "types": res}
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(json.dumps(cnt, ensure_ascii=False))
print("유형", len(res), "오류", len(errs), "경고", len(warn))
for e in errs[:40]:
    print("ERR", e)
for w in warn[:80]:
    print("WARN", w)
if errs:
    sys.exit(1)
