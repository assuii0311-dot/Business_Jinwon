"""보충 수집(S1~S5, 메우기 G01~G24)과 S6 검증 결과를 조사 기록부에 합친다.

python3 docs/research/supp/merge_supp.py
- 기준 파일: supp/base/*.xlsx (보충 수집을 합치기 전 상태). 항상 기준 파일에서 다시 만들므로 여러 번 돌려도 같은 결과다.
- 원자료: supp/raw/S[1-5]-*.json, supp/raw/G??.json (S0 기준 목록은 합치지 않는다. 재현도 측정용이다)
- 검증: supp/s6/out/V??.json
- 쓰는 곳: docs/research/의 evidence-log, player-db, case-log, price-benchmark, tech-cards, research-backlog(.xlsx)와 handoff-specs.xlsx,
  supp/merge_summary.json, supp/ev_map.json(묶음:ref → 근거 ID)
원래 요약은 고치지 않는다. 검증 결과는 '원문 대조 결과'·'원문 대조 메모' 칸에 붙인다.
"""
import collections
import glob
import json
import os
import re

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

B = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get("MERGE_OUT") or os.path.normpath(os.path.join(B, ".."))
BASE = os.path.join(B, "base")
TODAY = "2026-12-09"
HEAD_FILL = PatternFill("solid", fgColor="1F3A5F")
HEAD_FONT = Font(color="FFFFFF", bold=True)
WRAP = Alignment(wrap_text=True, vertical="top")
# 환율: 기기 유형 도감 비용과 같은 값(atlas/cost/build_cost.py, 2026-12-03)
FX = {"KRW": 1, "USD": 1319.6, "EUR": 1428.61, "JPY": 8.2115, "CNY": 198.29, "RMB": 198.29, "GBP": round(1.29649 * 1319.6, 2),
      "SGD": 1020, "INR": round(1319.6 / 92.97, 2), "CHF": round(1319.6 / 0.85), "NZD": round(0.541 * 1319.6), "CAD": 925,
      # 고정 환율 통화: 기준 통화 환율로 어림(DKK는 유로당 7.46 부근 연동, AED는 달러당 3.6725 고정)
      "DKK": round(1428.61 / 7.46, 2), "AED": round(1319.6 / 3.6725, 2)}
MULT = [("천만", 1e7), ("백만", 1e6), ("억", 1e8), ("만", 1e4), ("万", 1e4), ("千", 1e3), ("천", 1e3)]


def currency(c):
    """'KRW(백만원)', '억원', '만 CNY', 'JPY(万円)' 같은 표기를 (통화 코드, 배수)로 나눈다."""
    c = s(c)
    m = re.search(r"[A-Za-z]{3}", c)
    code = m.group(0).upper() if m else ("KRW" if "원" in c else ("JPY" if "円" in c else ("CNY" if "元" in c else "")))
    mult = 1
    for w, v in MULT:
        if w in c:
            mult = v
            break
    return code, mult


def s(v):
    if v is None:
        return ""
    if isinstance(v, (list, tuple)):
        return ", ".join(s(x) for x in v)
    return str(v).strip()


def style(ws, widths):
    for c in ws[1]:
        c.fill, c.font, c.alignment = HEAD_FILL, HEAD_FONT, WRAP
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = WRAP
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "B2"
    if ws.max_row > 1:
        ws.auto_filter.ref = ws.dimensions


def put_sheet(wb, title, header, rows, widths, index=None):
    if title in wb.sheetnames:
        del wb[title]
    ws = wb.create_sheet(title, index) if index is not None else wb.create_sheet(title)
    ws.append(header)
    for r in rows:
        ws.append([clean(x) for x in r])
    style(ws, widths)
    return ws


ILLEGAL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def clean(v):
    return ILLEGAL.sub(" ", v) if isinstance(v, str) else v


def replace_rows(ws, header, rows, widths):
    ws.delete_rows(1, ws.max_row)
    ws.append(header)
    for r in rows:
        ws.append([clean(x) for x in r])
    style(ws, widths)


def field_group(f):
    """적용 분야 자유 기재를 병원·의료 / 병원 밖 / 병원·병원 밖 / 공통으로 묶는다(R1 병합과 같은 규칙)."""
    if not f:
        return ""
    if f.startswith("공통") or f in ("일반",):
        return "공통"
    hosp = bool(re.search(r"병원|의료|의원|약제부|수술|간호|요양|클리닉|헬스케어|치과|검사실|약국", f))
    other = bool(re.search(r"풀필먼트|이커머스|물류|창고|제조|공장|소매|매장|편의점|도매|유통|실험실|연구|호텔|식당|사무|공공|항공|제약|식품|3PL|다크스토어|퀵커머스|아파트|오피스|리테일|캠퍼스|도서관|소포|전자|SMT|클린룸", f))
    if hosp and other:
        return "병원·병원 밖"
    if hosp:
        return "병원·의료"
    return "병원 밖"


def label(batch):
    return ("메우기 " if batch.startswith("G") else "보충 ") + batch


# ---------------- 원자료 ----------------
batches = []
# 수집 순서(보충 S1~S5 → 메우기 G01~)대로 근거 ID를 매겨, 뒤에 묶음이 더해져도 앞 ID가 바뀌지 않게 한다
for f in sorted(glob.glob(os.path.join(B, "raw", "*.json")), key=lambda p: (os.path.basename(p).startswith("G"), os.path.basename(p))):
    stem = os.path.splitext(os.path.basename(f))[0]
    if not re.match(r"^(S[1-5]-\d\d|G\d\d)$", stem):
        continue
    d = json.load(open(f, encoding="utf-8"))
    d["batch"] = stem
    batches.append(d)
print("묶음", len(batches), [b["batch"] for b in batches][:3], "...", [b["batch"] for b in batches][-3:])

# ---------------- 근거 기록부 ----------------
ewb = load_workbook(os.path.join(BASE, "evidence-log.xlsx"))
ews = ewb["근거 기록부"]
EV_HEAD = [c.value for c in ews[1]]
for extra in ("구간", "방식(원문 표현)", "수집 차수"):
    if extra not in EV_HEAD:
        EV_HEAD.append(extra)
E = {h: i for i, h in enumerate(EV_HEAD)}
ev_rows = [list(r) + [None] * (len(EV_HEAD) - len(r)) for r in ews.iter_rows(min_row=2, values_only=True)]
for r in ev_rows:
    if not r[E["수집 차수"]]:
        r[E["수집 차수"]] = "R1"
n_base_ev = len(ev_rows)
next_ev = max(int(r[0][3:]) for r in ev_rows if r[0]) + 1
seen = {(s(r[E["URL·파일"]]), s(r[E["내용 요약"]])): r[0] for r in ev_rows}
refmap = {}
dup = 0
for b in batches:
    for e in b.get("evidence", []):
        key = (s(e.get("url")), s(e.get("summary")))
        if key in seen:
            refmap[(b["batch"], s(e.get("ref")))] = seen[key]
            dup += 1
            continue
        eid = f"EV-{next_ev:04d}"
        next_ev += 1
        seen[key] = eid
        refmap[(b["batch"], s(e.get("ref")))] = eid
        row = [None] * len(EV_HEAD)
        row[E["근거 ID"]] = eid
        row[E["조사 항목 ID"]] = s(e.get("item")) or "NEW"
        row[E["내용 요약"]] = s(e.get("summary"))
        row[E["수치"]] = s(e.get("figure"))
        row[E["단위"]] = s(e.get("unit"))
        row[E["근거 유형"]] = s(e.get("evidence_type"))
        row[E["출처명"]] = s(e.get("source_name"))
        row[E["출처 유형"]] = s(e.get("source_type"))
        row[E["언어"]] = s(e.get("lang"))
        row[E["URL·파일"]] = s(e.get("url"))
        row[E["원문 위치"]] = s(e.get("location"))
        row[E["자료 시점"]] = s(e.get("source_date"))
        row[E["확인일"]] = TODAY
        row[E["메모"]] = (s(e.get("note")) + f" [{label(b['batch'])}]").strip()
        row[E["원문 확인"]] = "원문 확인" if s(e.get("source_check")) == "원문 확인" else "미확인(검색 결과 요약에서 옮김)"
        fld = s(e.get("field"))
        if not fld:
            m = re.search(r"[(（]분야\s*[:：]\s*([^)）]+)[)）]", row[E["내용 요약"]])
            fld = m.group(1).strip() if m else ""
        row[E["적용 분야"]] = fld
        row[E["분야 구분"]] = field_group(fld)
        row[E["구간"]] = s(e.get("segment"))
        row[E["방식(원문 표현)"]] = s(e.get("method"))
        row[E["수집 차수"]] = "보충(메우기)" if b["batch"].startswith("G") else "보충"
        ev_rows.append(row)
row_by_ev = {r[0]: r for r in ev_rows}


def refs(batch, lst):
    out = []
    for r in lst or []:
        r = s(r)
        if re.match(r"^EV-\d{4}$", r):
            eid = r if r in row_by_ev else None
        elif ":" in r:
            src, ref = r.split(":", 1)
            eid = refmap.get((src.replace("r1-", ""), ref))
        else:
            eid = refmap.get((batch, r))
        if eid and eid not in out:
            out.append(eid)
    return out


def link_ids(batch, x, many):
    ids = refs(batch, x.get("refs") if many else [x.get("ref")])
    for t in re.split(r"[,\s]+", s(x.get("existing_ev"))):
        if re.match(r"^EV-\d{4}$", t) and t not in ids:
            ids.append(t)
    return ids


# ---------------- S6 검증 ----------------
vcount = collections.Counter()
alt_ok = 0
contra_rows = []
s6_in = {}
for f in sorted(glob.glob(os.path.join(B, "s6", "in", "V*.json"))):
    d = json.load(open(f, encoding="utf-8"))
    for r in d["rows"]:
        s6_in[r["id"]] = (d["chunk"], d["kind"], r)
for f in sorted(glob.glob(os.path.join(B, "s6", "out", "V*.json"))):
    vd = json.load(open(f, encoding="utf-8"))
    for v in vd.get("results", []):
        vid = s(v.get("id"))
        chunk, kind, inp = s6_in.get(vid, (vd.get("chunk"), "", {}))
        res = s(v.get("result")) or "미시도"
        if kind == "모순":
            contra_rows.append([vid, inp.get("batch", ""), inp.get("text", ""), res, s(v.get("note")), s(v.get("opened_url")),
                                s(v.get("alt_url")), s(v.get("alt_note")), chunk])
            vcount["모순 " + res] += 1
            continue
        if re.match(r"^EV-\d{4}$", vid):
            eid = vid
        else:
            bt, rf = vid.split(":", 1)
            eid = refmap.get((bt, rf))
        r = row_by_ev.get(eid)
        if not r:
            vcount["대상 없음"] += 1
            continue
        vcount[f"{kind}|{res}"] += 1
        parts = []
        for k, lab in (("original_figure", "원문 수치"), ("original_date", "원문 시점"), ("location", "위치"), ("opened_url", "연 주소")):
            if s(v.get(k)):
                parts.append(f"{lab}: {s(v.get(k))}")
        if s(v.get("note")):
            parts.append(s(v.get("note")))
        ar = s(v.get("alt_result"))
        if ar:
            alt = f"다른 원문 {ar}"
            if s(v.get("alt_url")):
                alt += f": {s(v.get('alt_url'))}"
            if s(v.get("alt_location")):
                alt += f" ({s(v.get('alt_location'))})"
            if s(v.get("alt_note")):
                alt += f" - {s(v.get('alt_note'))}"
            parts.append(alt)
        tag = f"[S6 {chunk}{' 재확인 표본' if kind == '재확인 표본' else ''} {TODAY}]"
        memo = " / ".join(parts) + " " + tag
        if kind == "재확인 표본":
            # 수집 때 이미 원문을 연 근거라 앞 결과를 덮지 않고 덧붙인다
            r[E["원문 대조 메모"]] = (s(r[E["원문 대조 메모"]]) + " / 재확인: " + res + " " + memo).strip(" /")
            if not s(r[E["원문 대조 결과"]]):
                r[E["원문 대조 결과"]] = res
            continue
        if kind == "다른 원문 찾기" and s(r[E["원문 대조 결과"]]):
            memo = f"앞 대조: {s(r[E['원문 대조 결과']])} / 다시: {res} / " + memo
        r[E["원문 대조 결과"]] = res + (f" → 다른 원문 {ar}" if ar in ("일치", "일부 다름", "원문에 없음") else "")
        r[E["원문 대조 메모"]] = memo
        if res in ("일치", "일부 다름", "원문에 없음"):
            r[E["원문 확인"]] = "원문 확인"
        elif ar in ("일치", "일부 다름"):
            r[E["원문 확인"]] = "원문 확인(다른 원문)"
            alt_ok += 1
VDIFF = {r[0]: s(r[E["원문 대조 결과"]]) for r in ev_rows if re.search(r"일부 다름|원문에 없음", s(r[E["원문 대조 결과"]]))}


def vflag(ids):
    return ", ".join(f"{i}({VDIFF[i]})" for i in ids if i in VDIFF)


replace_rows(ews, EV_HEAD, ev_rows, [10, 11, 50, 14, 10, 12, 26, 14, 6, 40, 12, 10, 11, 10, 10, 12, 24, 16, 16, 12, 14, 50, 6, 30, 10])

# 공백 기록
gws = ewb["공백·미수행 기록"]
GH = [c.value for c in gws[1]]
g_rows = [list(r) for r in gws.iter_rows(min_row=2, values_only=True) if not s(r[1]).startswith("보충")]
for b in batches:
    for n in b.get("not_found", []):
        g_rows.append([s(n.get("item")), "보충(메우기)" if b["batch"].startswith("G") else "보충", "찾았으나 없음(남은 공백)",
                       s(n.get("queries")), s(n.get("note")), b["batch"], TODAY])
replace_rows(gws, GH, g_rows, [11, 10, 22, 60, 60, 10, 11])
if contra_rows:
    put_sheet(ewb, "S6 모순 정리", ["ID", "수집 묶음", "수집자 메모·가격 차이", "결과", "출처별로 적힌 값", "연 주소", "1차 자료 주소", "1차 자료 메모", "검증 묶음"],
              contra_rows, [6, 12, 60, 12, 70, 30, 30, 40, 8])
ewb.save(os.path.join(RES, "evidence-log.xlsx"))

# ---------------- 가격 점 ----------------
UNIT = {"만": 1e4, "억": 1e8, "천": 1e3, "k": 1e3, "K": 1e3, "m": 1e6, "M": 1e6, "million": 1e6, "Mio": 1e6, "billion": 1e9, "万": 1e4, "亿": 1e8}


def parse_amount(a):
    """금액 글에서 숫자를 모두 뽑아 (최저, 최고, 금액에 배수 단위가 있었는지)를 돌려준다. 대수·인원·비율 숫자는 뺀다."""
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


price_rows = []
for b in batches:
    for x in b.get("prices", []):
        ids = link_ids(b["batch"], x, False)
        lo, hi, has_mult = parse_amount(x.get("amount"))
        cur, mult = currency(x.get("currency"))
        rate = FX.get(cur) * (1 if has_mult else mult) if FX.get(cur) else None
        ev0 = row_by_ev.get(ids[0]) if ids else None
        price_rows.append([ids[0] if ids else "", ", ".join(ids[1:]), s(ev0[E["조사 항목 ID"]]) if ev0 else "",
                           s(x.get("product")), s(x.get("maker")), s(x.get("seller")), s(x.get("what")), s(x.get("amount")), s(x.get("currency")),
                           s(x.get("per")), s(x.get("vat")), s(x.get("moq")), s(x.get("config")), s(x.get("price_type")), s(x.get("date")),
                           s(x.get("country")), round(lo * rate) if (lo is not None and rate) else None,
                           round(hi * rate) if (hi is not None and rate) else None,
                           s(ev0[E["원문 확인"]]) if ev0 else "", s(ev0[E["원문 대조 결과"]]) if ev0 else "", b["batch"]])
price_rows = [[f"PR-{i:04d}"] + r for i, r in enumerate(price_rows, 1)]
pbw = load_workbook(os.path.join(BASE, "price-benchmark.xlsx"))
put_sheet(pbw, "가격 점(보충)", ["가격 ID", "근거 ID", "같은 가격의 다른 근거", "조사 항목 ID", "제품", "제조사", "판매처", "무엇", "금액(원문)", "통화(원문)",
                              "단위", "부가세", "최소 주문", "구성", "가격 유형", "시점", "판매 국가", "원화 최저", "원화 최고", "원문 확인", "원문 대조",
                              "수집 묶음"], price_rows,
          [8, 10, 12, 10, 30, 20, 16, 12, 16, 6, 8, 8, 8, 30, 18, 9, 8, 13, 13, 12, 14, 8])
rd = [["가격 점(보충)", "보충 수집(2026-12-09)에서 거둔 가격을 한 줄에 하나씩 적었다. 금액(원문)은 자료에 적힌 그대로이고, 원화는 기기 유형 도감과 같은 2026-12-03 환율로 바꾼 값이다(호주 달러 등 환율이 없는 통화는 비움). 'B2B 마켓 게시가(협상 전)'는 실거래가가 아니다. 같은 제품이 여러 줄이면 출처나 시점이 다른 것이다."]]
rws = pbw["읽는 법"]
if not any(s(c.value) == "가격 점(보충)" for c in rws["A"]):
    for r in rd:
        rws.append(r)
pbw.save(os.path.join(RES, "price-benchmark.xlsx"))

# ---------------- 인계 사양 ----------------
hs_rows = []
for b in batches:
    for x in b.get("handoff_specs", []):
        ids = link_ids(b["batch"], x, False)
        hs_rows.append([", ".join(ids), s(x.get("product")), s(x.get("maker")), s(x.get("handoff")), s(x.get("height_mm")),
                        s(x.get("precision_mm")), s(x.get("max_kg")), s(x.get("max_size")), s(x.get("cycle_s")), s(x.get("signal")),
                        s(x.get("safety")), s(x.get("note")), b["batch"], vflag(ids)])
hs_rows = [[f"HS-{i:04d}"] + r for i, r in enumerate(hs_rows, 1)]
hwb = Workbook()
hwb.remove(hwb.active)
put_sheet(hwb, "인계 사양", ["ID", "근거 ID", "제품·장치", "제조사", "인계 방식(원문 표현)", "인계 높이(mm)", "반복 정밀도(mm)", "최대 무게(kg)", "최대 크기",
                         "1회 인계 시간(s)", "신호", "안전 기능", "메모", "수집 묶음", "원문 대조로 다르게 나온 근거"], hs_rows,
          [9, 12, 26, 18, 36, 10, 10, 9, 14, 10, 24, 20, 40, 8, 18])
put_sheet(hwb, "읽는 법", ["항목", "설명"], [
    ["인계 사양", "물건을 넣어 둔 곳과 로봇, 로봇과 목적지 사이에서 물건을 주고받는 장치의 사양이다. 보충 수집(2026-12-09)에서 거뒀다. 칸은 자료에 적힌 그대로이며 단위를 바꾸지 않았다."],
    ["근거 ID", "근거 기록부(evidence-log.xlsx)의 행이다. 원문 확인 여부와 원문 대조 결과는 그쪽에 있다."]], [14, 100])
hwb.save(os.path.join(RES, "handoff-specs.xlsx"))

# ---------------- 사례·체인 사례 ----------------
cwb = load_workbook(os.path.join(BASE, "case-log.xlsx"))
cws = cwb["사례"]
CH = [c.value for c in cws[1]]
c_rows = [list(r) for r in cws.iter_rows(min_row=2, values_only=True)]
n_base_case = len(c_rows)
nxt = max(int(r[0][3:]) for r in c_rows) + 1
for b in batches:
    for c in b.get("cases", []):
        ids = refs(b["batch"], c.get("evidence_refs"))
        c_rows.append([f"CA-{nxt:03d}", s(c.get("item")), s(c.get("where")), s(c.get("what")), s(c.get("period")), s(c.get("status")),
                       s(c.get("detail")), ", ".join(ids), b["batch"], vflag(ids)])
        nxt += 1
replace_rows(cws, CH, c_rows, [9, 11, 30, 34, 14, 10, 60, 20, 9, 22])
cc_rows = []
for b in batches:
    for x in b.get("chain_cases", []):
        ids = link_ids(b["batch"], x, True)
        cc_rows.append([", ".join(ids), s(x.get("where")), s(x.get("field")), field_group(s(x.get("field"))), s(x.get("country")),
                        s(x.get("period")), s(x.get("status")), s(x.get("step1")), s(x.get("step2")), s(x.get("step3")), s(x.get("step4")),
                        s(x.get("human_touches")), s(x.get("throughput")), s(x.get("uptime")), s(x.get("failures")), s(x.get("cost")),
                        s(x.get("note")), b["batch"], vflag(ids)])
cc_rows = [[f"CC-{i:03d}"] + r for i, r in enumerate(cc_rows, 1)]
put_sheet(cwb, "체인 사례", ["ID", "근거 ID", "도입처", "분야", "분야 구분", "국가", "시점", "상태", "1 넣어 둔 곳 → 로봇", "2 이동", "3 두고 돌아오기",
                          "4 반복(충전·회수·예외)", "건당 사람 손", "처리량", "가동률", "고장·실패", "비용", "메모", "수집 묶음", "원문 대조로 다르게 나온 근거"],
          cc_rows, [7, 14, 28, 16, 12, 6, 12, 9, 36, 30, 30, 30, 20, 16, 12, 24, 20, 30, 8, 18], index=1)
cwb.save(os.path.join(RES, "case-log.xlsx"))

# ---------------- 플레이어 ----------------
pwb = load_workbook(os.path.join(BASE, "player-db.xlsx"))
pws = pwb["롱리스트"]
PF = [c.value for c in pws[1]]
P = {h: i for i, h in enumerate(PF)}
prow = [list(r) for r in pws.iter_rows(min_row=2, values_only=True)]
n_base_pl = len(prow)
cat_name = {r[0]: r[1] for r in pwb["카테고리"].iter_rows(min_row=2, values_only=True)}


def norm(n):
    n = s(n).lower()
    n = re.sub(r"\(.*?\)|（.*?）|㈜|주식회사|股份有限公司|有限责任公司|有限公司|株式会社|\binc\.?|\bco\.?,?|\bltd\.?|\bcorp(oration)?\.?|\bgmbh|\bllc|\bag\b|[\s,.\-·]", "", n)
    return n


by_norm = {norm(r[P["이름"]]): r for r in prow}
src_type_of = {r[0]: r[E["출처 유형"]] for r in ev_rows}
pl_added = pl_updated = 0
nxt = max(int(r[0][2:]) for r in prow) + 1


def add_to(r, fld, val, sep="; "):
    v = s(val)
    if v and v not in s(r[P[fld]]):
        r[P[fld]] = (s(r[P[fld]]) + sep + v).strip(sep.strip() + " ")


for b in batches:
    for p in b.get("players", []):
        name = s(p.get("name"))
        if not name:
            continue
        cat = s(p.get("category")).split()[0] if s(p.get("category")) else ""
        cat_label = f"{cat} {cat_name.get(cat, '')}".strip()
        eids = refs(b["batch"], p.get("evidence_refs"))
        note = s(p.get("note"))
        note = f"[{b['batch']}] {note}" if note else ""
        k = norm(name)
        if k in by_norm:
            r = by_norm[k]
            if cat and cat not in s(r[P["카테고리"]]):
                r[P["카테고리"]] = f"{s(r[P['카테고리']])} / {cat_label}".strip(" /")
            add_to(r, "의료 레퍼런스(현재 운영 여부)", p.get("medical_reference"))
            add_to(r, "API·연동", p.get("api"))
            add_to(r, "국내 유통·지원", p.get("korea"))
            if not s(r[P["대표 제품"]]) and s(p.get("product")):
                r[P["대표 제품"]] = s(p.get("product"))
            add_to(r, "출처", "; ".join(x for x in [s(p.get("url"))] + eids if x))
            add_to(r, "수집 메모", note, " / ")
            if s(r[P["상태"]]) == "시드":
                r[P["상태"]] = "수집"
            r[P["확인일"]] = TODAY
            pl_updated += 1
        else:
            r = [None] * len(PF)
            r[P["ID"]] = f"P-{nxt:04d}"
            nxt += 1
            r[P["이름"]] = name
            r[P["카테고리"]] = cat_label
            r[P["국가"]] = s(p.get("country"))
            r[P["대표 제품"]] = s(p.get("product"))
            r[P["국내 유통·지원"]] = s(p.get("korea"))
            r[P["의료 레퍼런스(현재 운영 여부)"]] = s(p.get("medical_reference"))
            r[P["API·연동"]] = s(p.get("api"))
            r[P["출처"]] = "; ".join(x for x in [s(p.get("url"))] + eids if x)
            r[P["출처 유형"]] = ", ".join(sorted({src_type_of[e] for e in eids if src_type_of.get(e)}))
            r[P["상태"]] = "수집"
            r[P["확인일"]] = TODAY
            r[P["수집 메모"]] = (note + f" [{label(b['batch'])}]").strip()
            prow.append(r)
            by_norm[k] = r
            pl_added += 1
replace_rows(pws, PF, prow, [8, 26, 30, 8, 34] + [16] * 13 + [30, 12, 9, 14, 11, 40])
cat_count = collections.Counter()
for r in prow:
    for part in s(r[P["카테고리"]]).split(" / "):
        if part:
            cat_count[part.split()[0]] += 1
cws2 = pwb["카테고리"]
chead = [c.value for c in cws2[1]]
crow = [list(r) for r in cws2.iter_rows(min_row=2, values_only=True)]
ci = chead.index("현재 수(시드+수집)")
for r in crow:
    r[ci] = cat_count.get(r[0], 0)
replace_rows(cws2, chead, crow, [8, 34, 46, 12, 18, 18, 12])

ds_rows = []
for b in batches:
    for x in b.get("domestic_supply", []):
        ids = link_ids(b["batch"], x, True)
        ds_rows.append([", ".join(ids), s(x.get("product")), s(x.get("maker")), s(x.get("importer")), s(x.get("si")), s(x.get("service")),
                        s(x.get("cert")), s(x.get("domestic_sites")), s(x.get("note")), b["batch"], vflag(ids)])
ds_rows = [[f"DS-{i:03d}"] + r for i, r in enumerate(ds_rows, 1)]
put_sheet(pwb, "국내 공급", ["ID", "근거 ID", "제품·방식", "제조사", "국내 수입·유통사", "국내 SI", "AS 거점·방식", "KC·전파·안전 인증", "국내 도입처", "메모",
                         "수집 묶음", "원문 대조로 다르게 나온 근거"], ds_rows, [7, 14, 28, 20, 22, 18, 20, 20, 26, 36, 8, 18], index=1)

# 범위 판정(빠진 것 메우기)
gap_in = {}
for f in sorted(glob.glob(os.path.join(B, "gap", "in", "G*.json"))):
    d = json.load(open(f, encoding="utf-8"))
    for r in d["rows"]:
        if "gid" in r:
            gap_in[r["gid"]] = r
sc_by = {}
for b in batches:  # 묶음 순서대로: 메우기 2차(G25~)의 판정이 1차 '미시도' 판정을 덮는다
    for x in b.get("scope", []):
        g = gap_in.get(s(x.get("gid")), {})
        ids = refs(b["batch"], x.get("evidence_refs"))
        prev = sc_by.get(s(x.get("gid")))
        note = s(x.get("note")) + (f" [앞 판정 {prev[3]}({prev[13]})]" if prev else "")
        sc_by[s(x.get("gid"))] = [s(x.get("gid")), s(x.get("name")) or g.get("name", ""), g.get("kind", ""), s(x.get("verdict")), s(x.get("what")),
                                  s(x.get("segment")), s(x.get("country")) or g.get("country", ""), s(x.get("known_as")), s(x.get("url")),
                                  ", ".join(ids), g.get("list_source", ""), g.get("bench_batch", ""), note.strip(), b["batch"]]
sc_rows = list(sc_by.values())
sc_count = collections.Counter((r[2], r[3]) for r in sc_rows)
if sc_rows:
    put_sheet(pwb, "기준 목록 범위 판정", ["ID", "이름(목록 표기)", "종류", "판정", "무엇을 만들거나 파는지", "구간", "국가", "다른 이름(이미 있음)", "확인 출처",
                                    "근거 ID", "목록 출처", "기준 목록 묶음", "메모", "판정 묶음"], sc_rows, [10, 28, 6, 14, 50, 6, 6, 20, 30, 12, 36, 8, 30, 8], index=1)
pwb.save(os.path.join(RES, "player-db.xlsx"))

# ---------------- 새 방식 카드 ----------------
twb = load_workbook(os.path.join(BASE, "tech-cards.xlsx"))
ATTRS = ["기능", "작동 원리", "대표 제품·공급사", "용량·처리량", "크기·설치 조건", "적용 사례", "연동 방식", "가격", "알려진 문제"]
nc_rows = []
for b in batches:
    for c in b.get("tech_cards", []):
        ids = refs(b["batch"], c.get("evidence_refs"))
        nc_rows.append([s(c.get("item")) or "NEW", s(c.get("name"))] + [s(c.get(a)) for a in ATTRS] + [", ".join(ids), vflag(ids), b["batch"]])
nc_rows = [[f"NC-{i:02d}"] + r for i, r in enumerate(nc_rows, 1)]
put_sheet(twb, "새 방식 카드(보충)", ["ID", "항목", "이름(원문 표현)"] + ATTRS + ["출처(근거 ID)", "원문 대조로 다르게 나온 출처", "수집 묶음"], nc_rows,
          [7, 8, 26] + [30] * len(ATTRS) + [24, 20, 8])
twb.save(os.path.join(RES, "tech-cards.xlsx"))

# ---------------- 조사 항목·수집 메모 ----------------
bwb = load_workbook(os.path.join(BASE, "research-backlog.xlsx"))
bws = bwb["조사 항목"]
BH = [c.value for c in bws[1]]
items = [list(r) for r in bws.iter_rows(min_row=2, values_only=True)]
new_by_item = collections.defaultdict(list)
for r in ev_rows[n_base_ev:]:
    new_by_item[s(r[E["조사 항목 ID"]])].append(r[0])
ki = BH.index("근거 ID")
for r in items:
    add = new_by_item.get(r[0], [])
    if add:
        r[ki] = ", ".join(x for x in [s(r[ki])] + add if x)
replace_rows(bws, BH, items, [9, 20, 18, 22, 52, 40, 12, 22, 12, 20, 10, 12, 20, 20])
notes = [[b["batch"], s(n)] for b in batches for n in b.get("collection_notes", [])]
put_sheet(bwb, "보충 수집 메모", ["수집 묶음", "메모(자료 충돌, 공백, 더 볼 출처, 새 질문 후보)"], notes, [10, 120])
bwb.save(os.path.join(RES, "research-backlog.xlsx"))

# ---------------- 요약 ----------------
chk = collections.Counter(s(r[E["원문 확인"]]) for r in ev_rows)
chk_new = collections.Counter(s(r[E["원문 확인"]]) for r in ev_rows[n_base_ev:])
seg = collections.Counter(s(r[E["구간"]]) for r in ev_rows[n_base_ev:])
summary = {
    "batches": len(batches), "evidence_total": len(ev_rows), "evidence_new": len(ev_rows) - n_base_ev, "evidence_dup_skipped": dup,
    "check_all": dict(chk), "check_new": dict(chk_new),
    "unverified_ratio_all": round(sum(v for k, v in chk.items() if k.startswith("미확인") or not k) / len(ev_rows), 4),
    "unverified_ratio_new": round(sum(v for k, v in chk_new.items() if k.startswith("미확인") or not k) / max(1, len(ev_rows) - n_base_ev), 4),
    "s6": dict(vcount), "s6_alt_ok": alt_ok, "contradictions": len(contra_rows),
    "prices": len(price_rows), "handoff_specs": len(hs_rows), "chain_cases": len(cc_rows), "domestic_supply": len(ds_rows),
    "cases_total": len(c_rows), "cases_new": len(c_rows) - n_base_case, "players_total": len(prow), "players_added": pl_added,
    "players_updated": pl_updated, "new_cards": len(nc_rows), "notes": len(notes), "segments_new": dict(seg),
    "scope": {f"{k[0]}|{k[1]}": v for k, v in sorted(sc_count.items())},
}
json.dump(summary, open(os.path.join(B, "merge_summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({f"{k[0]}:{k[1]}": v for k, v in sorted(refmap.items())}, open(os.path.join(B, "ev_map.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=0)
print(json.dumps(summary, ensure_ascii=False))

# 원문 대조 정정(2026-12-10, fixes/)을 다시 적용한다. 기준 파일에서 다시 만들면 정정이 사라지기 때문이다.
import subprocess
import sys
FIX = os.path.normpath(os.path.join(B, "..", "fixes", "apply_fixes.py"))
if os.path.exists(FIX) and glob.glob(os.path.join(os.path.dirname(FIX), "out", "F*.json")):
    subprocess.run([sys.executable, FIX, RES], check=True)
DESK = os.path.normpath(os.path.join(B, "..", "r3", "desk", "merge_desk.py"))
if os.path.exists(DESK) and glob.glob(os.path.join(os.path.dirname(DESK), "out", "D*.json")):
    subprocess.run([sys.executable, DESK, RES], check=True)
