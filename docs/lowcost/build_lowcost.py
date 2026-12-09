"""2억 미만 자동 배송안(4판, 1억 검토 포함): lowcost.json -> xlsx(수식), md, 페이지.
Usage: python3 build_lowcost.py [outdir]   (기본 docs/. xlsx, md, html/low-cost-design/index.html을 쓴다)

모형
- 후보는 두 종류다: 롤러 상부 로봇(roller), 자동 출고 장치(disp). 후보 행(cand=종류)의 단가는 그 종류에서 고른 값이다.
- 묶음(P1~P4)마다 쓰는 후보 종류(types)가 있다. 롤러 로봇은 P1~P3, 출고 장치는 P1·P2·P4. P4의 선반 견인 로봇은 고정 항목이다.
- 1억 검토(under1): 구성마다 합계와, 나머지를 상한에 둔 채 1억 아래에 두는 연동 공수·개조비 한도를 계산한다.
- 수량은 숫자, 'rooms'(시술실 수), 'units'(출고 장치 대수), 이것들을 '+'로 이은 식, [하한MD, 상한MD]다.
- 지출 구분: 외부(외부 지출), 연동(외부 시스템 연동·시험·교육 내부 인건비, 합계 포함), 별도(내부 SW 개발, 합계 밖).
- 선택 추가(opt)는 해당 묶음(pk)이면서 선택을 켰을 때만 합계에 들어간다.
- 합계 = 외부 + 연동 + 예비비(외부 × 비율). '공통·인프라 제외'는 공통 기반·인프라 외부 지출과 그 예비비를 뺀 값.
"""
import json, os, re, sys
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

B = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(B)
D = json.load(open(f"{B}/lowcost.json", encoding="utf-8"))
HEAD = PatternFill("solid", fgColor="D9F2E6")
INP = PatternFill("solid", fgColor="FFF2CC")
SUMF = PatternFill("solid", fgColor="FFD6E0")
MAN = '#,##0"만"'
WRAP = Alignment(wrap_text=True, vertical="top")
TARGET = 20000
TARGET1 = 10000

GN = {g["id"]: g["name"] for g in D["groups"]}
P = D["params"]
PK = D["packages"]
CA = D["cands"]
CDEF = D["cand_default"]
TYPES = ("roller", "disp")
TNAME = D["tnames"]
OPTS = D["opts"]
BASEG = ("common", "infra")


def style(ws, widths, freeze="A2"):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = HEAD
        c.alignment = WRAP
    ws.freeze_panes = freeze


def ev_links():
    """근거 ID -> 출처명, URL, 자료 시점, 요약 (evidence-log.xlsx)"""
    ids = {e for it in D["items"] for e in it["ev"]} | {e for r in CA for e in r.get("ev", [])} | set(D.get("extra_ev", []))
    out = {}
    wb = load_workbook(f"{DOCS}/research/evidence-log.xlsx", read_only=True)
    for r in wb["근거 기록부"].iter_rows(values_only=True):
        if r[0] in ids:
            out[r[0]] = {"src": r[6] or "", "url": r[9] or "", "when": str(r[11] or ""), "sum": r[2] or ""}
    miss = ids - set(out)
    if miss:
        raise SystemExit(f"evidence-log에 없는 근거 ID: {sorted(miss)}")
    return out


# ---------- 계산(파이썬) ----------
def man(v):
    return f"{v / 10000:.2f}억" if v >= 10000 else f"{round(v):,}만"


def rng(a, b):
    return f"{a / 10000:.2f}~{b / 10000:.2f}억" if a >= 10000 and b >= 10000 else (man(a) if a == b else f"{man(a)}~{man(b)}")


def num(v):
    return f"{round(v):,}" if v >= 100 else f"{round(v, 2):g}"


def cand(cid):
    return next(x for x in CA if x["id"] == cid)


def cprice(sel=None):
    sel = sel or CDEF
    return {t: (cand(sel[t])["lo"], cand(sel[t])["hi"]) for t in TYPES}


def qty(q, units=None):
    """숫자, 'rooms', 'units', 'units+5' 같은 식"""
    if isinstance(q, (int, float)):
        return q
    v = 0
    for tok in str(q).split("+"):
        tok = tok.strip()
        v += P["rooms"]["v"] if tok == "rooms" else (P["units"]["v"] if units is None else units) if tok == "units" else float(tok)
    return v


def qcell(q):
    """엑셀 수량 칸"""
    if isinstance(q, (int, float)):
        return q
    parts = []
    for tok in str(q).split("+"):
        tok = tok.strip()
        parts.append("설정!$B$2" if tok == "rooms" else "설정!$B$5" if tok == "units" else tok)
    return "=" + "+".join(parts)


def line(it, cp, units=None):
    q = it["q"]
    if isinstance(q, list):
        return q[0] * P["md"]["v"], q[1] * P["md"]["v"]
    n = qty(q, units)
    if it.get("cand"):
        return n * cp[it["cand"]][0], n * cp[it["cand"]][1]
    return n * it["lo"], n * it["hi"]


def inc(it, pi, opts):
    return bool(it["pk"][pi]) and (not it.get("opt") or it["opt"] in opts)


def totals(pi, cp=None, opts=(), units=None, skip=()):
    cp = cp or cprice()
    r = {"ext": [0, 0], "link": [0, 0], "sep": [0, 0], "base": [0, 0], "cnt": {t: 0 for t in TYPES}, "groups": {}}
    for it in D["items"]:
        if not inc(it, pi, opts) or it["id"] in skip:
            continue
        a, b = line(it, cp, units)
        k = {"외부": "ext", "연동": "link", "별도": "sep"}[it["pay"]]
        r[k][0] += a; r[k][1] += b
        g = r["groups"].setdefault(it["g"], [0, 0]); g[0] += a; g[1] += b
        if it["g"] in BASEG and k == "ext":
            r["base"][0] += a; r["base"][1] += b
        if it.get("cand"):
            r["cnt"][it["cand"]] += qty(it["q"], units)
    c = P["cont"]["v"]
    r["cont"] = [r["ext"][0] * c, r["ext"][1] * c]
    r["t"] = [r["ext"][i] + r["link"][i] + r["cont"][i] for i in (0, 1)]
    r["core"] = [r["t"][i] - r["base"][i] * (1 + c) for i in (0, 1)]
    r["ceil"] = {}
    for t in TYPES:
        n = r["cnt"][t]
        r["ceil"][t] = (TARGET - (r["t"][1] - n * cp[t][1] * (1 + c))) / (n * (1 + c)) if n else None
    return r


def with_cand(pi, x, opts=()):
    cp = cprice()
    cp[x["type"]] = (x["lo"], x["hi"])
    return totals(pi, cp, opts)


def has(pi, t):
    return t in PK[pi]["types"]


def fill(s):
    ix = {p["id"]: i for i, p in enumerate(PK)}
    PL = {x["id"]: x for x in D["plan"]}
    cp = cprice()

    def ce(v):
        return man(int(v)) if v and v > 0 else "없음(그 값과 무관하게 상한이 2억을 넘는다)"

    def sub(m):
        k, a = m.group(1), m.group(2)
        if k == "t":
            return rng(*totals(ix[a])["t"])
        if k == "tx":
            return rng(*totals(ix[a])["core"])
        if k == "tu":  # tu:P2:1 -> 출고 장치 대수만 바꾼 합계
            pk, n = a.split(":")
            return rng(*totals(ix[pk], units=float(n))["t"])
        if k == "tux":
            pk, n = a.split(":")
            return rng(*totals(ix[pk], units=float(n))["core"])
        if k == "tv3":  # 3판 처음 후보로 돌린 합계
            return rng(*totals(ix[a], cprice(D["cand_v3"]))["t"])
        if k == "tw":  # tw:P2:D1 -> 그 후보로 바꾼 합계
            pk, cid = a.split(":")
            return rng(*with_cand(ix[pk], cand(cid))["t"])
        if k == "ceil":  # ceil:P1:roller
            pk, t = a.split(":")
            return ce(totals(ix[pk])["ceil"][t])
        if k == "cand":
            return cand(CDEF[a])["name"]
        if k == "cp":
            return rng(*cp[a])
        if k == "units":
            return f"{P['units']['v']:g}"
        if k == "sep":
            return rng(*totals(ix[a])["sep"])
        if k == "plan":
            return rng(PL[a]["lo"], PL[a]["hi"])
        if k == "planx":
            return rng(PL[a]["xlo"], PL[a]["xhi"])
        raise KeyError(m.group(0))
    return re.sub(r"\{(tux|tu|tv3|tw|tx|t|ceil|cand|cp|units|sep|planx|plan):([^}]*)\}", sub, s)


def under1_rows():
    """1억 검토 구성마다 합계, 공통·인프라 제외, 1억 아래 조건(연동 공수·개조비 한도)"""
    ix = {p["id"]: i for i, p in enumerate(PK)}
    o2 = next(i for i in D["items"] if i["id"] == "o2")
    out = []
    for s in D.get("under1", []):
        pi = ix[s["pk"]]
        sel = dict(CDEF, **s.get("sel", {}))
        cp = cprice(sel)
        skip = tuple(s.get("drop", []))
        t = totals(pi, cp, (), s.get("units"), skip)
        c = P["cont"]["v"]
        lmd = sum(i["q"][1] for i in D["items"] if i["pay"] == "연동" and inc(i, pi, ()) and i["id"] not in skip)
        md_max = (TARGET1 - (t["core"][1] - t["link"][1])) / P["md"]["v"]
        n_o2 = qty(o2["q"], s.get("units")) if o2["pk"][pi] and "o2" not in skip else 0
        o2_max = (TARGET1 - (t["core"][1] - n_o2 * o2["hi"] * (1 + c))) / (n_o2 * (1 + c)) if n_o2 else None
        out.append(dict(s, sel=sel, t=t["t"], core=t["core"], link=t["link"], lmd=lmd, md_max=md_max, o2_hi=o2["hi"], o2_max=o2_max,
                        names={k: cand(v)["name"] for k, v in sel.items() if k in PK[pi]["types"] and any(i.get("cand") == k and inc(i, pi, ()) and i["id"] not in skip for i in D["items"])}))
        if not out[-1]["names"]:
            out[-1]["names"] = {"none": "출고 장치 없음"}
    return out


def u1_cond(x):
    """1억 아래 조건 글(공통·인프라 제외 상한 기준)"""
    if x["core"][1] < TARGET1:
        return "공통·인프라를 빼면 상한까지 1억 미만"
    ok, no = [], []
    if x["md_max"] > 0:
        ok.append(f"연동·시험·교육을 {x['lmd']}MD에서 {int(x['md_max'])}MD 이하로")
    else:
        no.append("연동 공수만으로는 안 됨")
    if x["o2_max"] is not None:
        if x["o2_max"] > 0:
            ok.append(f"출고 장치 개조비를 대당 {num(x['o2_hi'])}만에서 {num(int(x['o2_max']))}만 이하로")
        else:
            no.append("개조비만으로는 안 됨")
    if ok:
        return "공통·인프라를 빼고 " + " 줄이거나, ".join(ok) + " 줄이면 1억 미만" + (f"({', '.join(no)})" if no else "")
    return "공통·인프라를 빼도 연동 공수와 개조비 중 하나만 줄여서는 1억 아래가 안 됨(둘 다 줄여야 함)"


def swap_rows():
    out = []
    for x in D["swap"]:
        ids = x.get("ids") or []
        vals = []
        for pi in range(len(PK)):
            its = [i for i in D["items"] if i["id"] in ids and inc(i, pi, ())]
            if its:
                vals.append((sum(line(i, cprice())[0] for i in its), sum(line(i, cprice())[1] for i in its)))
        lo = min(v[0] for v in vals) if vals else 0
        hi = max(v[1] for v in vals) if vals else 0
        out.append(dict(x, lo=lo, hi=hi))
    return out


# ---------- 엑셀 ----------
def build_xlsx(path, links):
    wb = Workbook()
    s = wb.active
    s.title = "설정"
    s.append(["항목", "값", "설명"])
    rows = [
        ("시술실 수", P["rooms"]["v"], P["rooms"]["note"]),                                   # B2
        ("내부 인건비 일단가(만원/일)", P["md"]["v"], P["md"]["note"]),                         # B3
        ("예비비 비율", P["cont"]["v"], P["cont"]["note"] + ". 외부 지출에만 붙는다"),            # B4
        (P["units"]["label"], P["units"]["v"], P["units"]["note"]),                          # B5
        ("롤러 상부 로봇 후보 ID", CDEF["roller"], "'후보' 시트의 R로 시작하는 ID"),              # B6
        ("롤러 로봇 1대 직접 단가 하한", None, "견적을 받으면 여기에(만원). 비우면 후보값"),        # B7
        ("롤러 로봇 1대 직접 단가 상한", None, "견적을 받으면 여기에(만원). 비우면 후보값"),        # B8
        ("롤러 로봇 1대 하한(쓰이는 값)", "=IF(B7<>\"\",B7,IFERROR(VLOOKUP(B6,'후보'!$A:$E,4,FALSE),0))", "수식"),  # B9
        ("롤러 로봇 1대 상한(쓰이는 값)", "=IF(B8<>\"\",B8,IFERROR(VLOOKUP(B6,'후보'!$A:$E,5,FALSE),0))", "수식"),  # B10
        ("자동 출고 장치 후보 ID", CDEF["disp"], "'후보' 시트의 D로 시작하는 ID"),                # B11
        ("출고 장치 1대 직접 단가 하한", None, "견적을 받으면 여기에(만원). 비우면 후보값"),        # B12
        ("출고 장치 1대 직접 단가 상한", None, "견적을 받으면 여기에(만원). 비우면 후보값"),        # B13
        ("출고 장치 1대 하한(쓰이는 값)", "=IF(B12<>\"\",B12,IFERROR(VLOOKUP(B11,'후보'!$A:$E,4,FALSE),0))", "수식"),  # B14
        ("출고 장치 1대 상한(쓰이는 값)", "=IF(B13<>\"\",B13,IFERROR(VLOOKUP(B11,'후보'!$A:$E,5,FALSE),0))", "수식"),  # B15
        ("목표 상한(만원)", TARGET, "2억"),                                                    # B16
        ("검토 상한(만원)", TARGET1, "1억 검토"),                                              # B17
    ]
    for o in OPTS:                                                                            # B18~
        rows.append((f"선택 추가: {o['name']}(1=넣음, 0=뺌)", 0, o["note"]))
    for r in rows:
        s.append(list(r))
    OPTROW = {o["id"]: 18 + i for i, o in enumerate(OPTS)}
    EFF = {"roller": ("$B$9", "$B$10"), "disp": ("$B$14", "$B$15")}
    for r in (2, 3, 4, 5, 6, 7, 8, 11, 12, 13, 16, 17, *OPTROW.values()):
        s.cell(r, 2).fill = INP
    s["B4"].number_format = "0%"
    for r in (7, 8, 9, 10, 12, 13, 14, 15, 16, 17):
        s.cell(r, 2).number_format = MAN
    n = s.max_row + 2
    s.cell(n, 1, "노란 칸을 고치면 '비용표'의 합계와 1대 최고가, '후보'의 묶음별 합계가 다시 계산된다. 단위는 만원, 부가세 여부는 근거마다 다르다('비용표' 출처·메모).")
    s.cell(n + 1, 1, "합계 = 외부 지출 + 연동·시험·교육(내부 인건비) + 예비비. 내부 소프트웨어 개발은 '별도'로 합계 밖이다.")
    s.cell(n + 2, 1, f"작성 {D['date']} ({D['version']}). 해외 가격은 기기 유형 도감 비용 기준(2026-12-03 환율).")
    for row in s.iter_rows(min_row=2):
        for c in row:
            c.alignment = WRAP
    style(s, [36, 16, 70])

    # 후보
    r = wb.create_sheet("후보")
    r.append(["ID", "종류", "후보", "1대 하한(만원)", "1대 상한(만원)", "설명", "근거 ID", "출처·메모"])
    ordered = [x for t in TYPES for x in CA if x["type"] == t]
    for x in ordered:
        r.append([x["id"], TNAME[x["type"]], x["name"], x["lo"], x["hi"], x["kind"], ", ".join(x.get("ev", [])), x.get("src", "")])
    nr = sum(1 for x in CA if x["type"] == "roller")
    for cell, a, b in (("B6", 2, nr + 1), ("B11", nr + 2, len(CA) + 1)):
        dv = DataValidation(type="list", formula1=f"='후보'!$A${a}:$A${b}", allow_blank=True)
        s.add_data_validation(dv)
        dv.add(cell)

    # 비용표
    w = wb.create_sheet("비용표", 1)
    hdr = ["ID", "구분", "항목", "수량", "단위", "단가 하한", "단가 상한", "합계 하한", "합계 상한"] + [p["id"] for p in PK] + \
          ["지출", "자료 구분", "근거 ID", "출처·메모", "로봇 본체", "출고 장치 본체", "선택 추가"]
    w.append(hdr)
    NP = len(PK)
    PC = [get_column_letter(10 + i) for i in range(NP)]               # J,K,L
    cM = get_column_letter(10 + NP)                                    # 지출
    cR = get_column_letter(14 + NP)                                    # 로봇 본체
    cDp = get_column_letter(15 + NP)                                   # 출고 장치 본체
    FLAG = {"roller": cR, "disp": cDp}
    for it in D["items"]:
        i = w.max_row + 1
        q, u, lo, hi, memo = it["q"], it["u"], it.get("lo"), it.get("hi"), it["src"]
        if isinstance(q, list):
            q, u = 1, "식"
            lo, hi = f"={it['q'][0]}*설정!$B$3", f"={it['q'][1]}*설정!$B$3"
            memo = f"{it['q'][0]}~{it['q'][1]}MD × 일단가. {memo}"
        else:
            q = qcell(q)
        if it.get("cand"):
            lo, hi = "=설정!" + EFF[it["cand"]][0], "=설정!" + EFF[it["cand"]][1]
            memo = f"'설정'에서 고른 {TNAME[it['cand']]} 값. {memo}"
        flags = []
        for pi in range(NP):
            if not it["pk"][pi]:
                flags.append(0)
            elif it.get("opt"):
                flags.append(f"=설정!$B${OPTROW[it['opt']]}")
            else:
                flags.append(1)
        optname = next((o["name"] for o in OPTS if o["id"] == it.get("opt")), "")
        w.append([it["id"], GN[it["g"]], it["name"], q, u, lo, hi, f"=D{i}*F{i}", f"=D{i}*G{i}", *flags,
                  it["pay"], it["k"], ", ".join(it["ev"]), memo,
                  1 if it.get("cand") == "roller" else 0, 1 if it.get("cand") == "disp" else 0, optname])
        for pi in range(NP):
            if not it.get("opt"):
                w.cell(i, 10 + pi).fill = INP
    last = w.max_row
    for row in w.iter_rows(min_row=2, max_row=last):
        for c in row:
            c.alignment = WRAP
        for k in (5, 6, 7, 8):
            row[k].number_format = '#,##0.#'
    R = lambda col: f"${col}$2:${col}${last}"
    t = last + 2
    w.cell(t, 2, "합계(만원)").font = Font(bold=True)
    for p, pk in enumerate(PK):
        for z, side in enumerate(("하한", "상한")):
            c = w.cell(t + 1, 4 + p * 2 + z, f"{pk['id']} {side}")
            c.font = Font(bold=True); c.fill = HEAD
    labels = ["외부 지출", "연동·시험·교육(내부 인건비)", "예비비(외부 지출 × 비율)", "합계", "합계(억)", "상한이 목표 미만인가", "상한이 검토 상한(1억) 미만인가",
              "공통 기반·인프라 외부 지출(합계에 포함)", "공통·인프라를 뺀 합계", "공통·인프라를 뺀 상한이 1억 미만인가",
              "로봇 대수", "로봇 본체 합(상한)", "상한을 목표 미만에 두는 로봇 1대 최고가",
              "출고 장치 대수", "출고 장치 본체 합(상한)", "상한을 목표 미만에 두는 출고 장치 1대 최고가",
              "별도: 내부 소프트웨어 개발(합계 밖)"]
    T = {lab: t + 2 + k for k, lab in enumerate(labels)}
    CNT = {"roller": "로봇 대수", "disp": "출고 장치 대수"}
    SUMH = {"roller": "로봇 본체 합(상한)", "disp": "출고 장치 본체 합(상한)"}
    CEIL = {"roller": "상한을 목표 미만에 두는 로봇 1대 최고가", "disp": "상한을 목표 미만에 두는 출고 장치 1대 최고가"}
    for lab, rr in T.items():
        w.cell(rr, 3, lab).font = Font(bold=(lab in ("합계", "합계(억)")))
        for p in range(NP):
            pc = PC[p]
            for z, sc in enumerate("HI"):
                L = get_column_letter(4 + p * 2 + z)
                f = None
                if lab == "외부 지출":
                    f = f'=SUMPRODUCT(({R(cM)}="외부")*{R(pc)}*{R(sc)})'
                elif lab.startswith("연동"):
                    f = f'=SUMPRODUCT(({R(cM)}="연동")*{R(pc)}*{R(sc)})'
                elif lab.startswith("예비비"):
                    f = f"={L}{T['외부 지출']}*설정!$B$4"
                elif lab == "합계":
                    f = f"={L}{T['외부 지출']}+{L}{T['연동·시험·교육(내부 인건비)']}+{L}{T['예비비(외부 지출 × 비율)']}"
                elif lab == "합계(억)":
                    f = f"={L}{T['합계']}/10000"
                elif lab == "상한이 목표 미만인가" and sc == "I":
                    f = f'=IF({L}{T["합계"]}<설정!$B$16,"예","아니오")'
                elif lab == "상한이 검토 상한(1억) 미만인가" and sc == "I":
                    f = f'=IF({L}{T["합계"]}<설정!$B$17,"예","아니오")'
                elif lab == "공통·인프라를 뺀 상한이 1억 미만인가" and sc == "I":
                    f = f'=IF({L}{T["공통·인프라를 뺀 합계"]}<설정!$B$17,"예","아니오")'
                elif lab.startswith("공통 기반"):
                    f = (f'=SUMPRODUCT((({R("B")}="{GN["common"]}")+({R("B")}="{GN["infra"]}"))*({R(cM)}="외부")*{R(pc)}*{R(sc)})')
                elif lab == "공통·인프라를 뺀 합계":
                    f = f"={L}{T['합계']}-{L}{T['공통 기반·인프라 외부 지출(합계에 포함)']}*(1+설정!$B$4)"
                elif lab.startswith("별도"):
                    f = f'=SUMPRODUCT(({R(cM)}="별도")*{R(pc)}*{R(sc)})'
                else:
                    for ty in TYPES:
                        if lab == CNT[ty] and sc == "I":
                            f = f"=SUMPRODUCT({R(FLAG[ty])}*{R(pc)}*{R('D')})"
                        elif lab == SUMH[ty] and sc == "I":
                            f = f"=SUMPRODUCT({R(FLAG[ty])}*{R(pc)}*{R('I')})"
                        elif lab == CEIL[ty] and sc == "I":
                            n_ = f"{L}{T[CNT[ty]]}"
                            f = (f"=IF({n_}=0,\"\",(설정!$B$16-({L}{T['합계']}-{L}{T[SUMH[ty]]}*(1+설정!$B$4)))"
                                 f"/({n_}*(1+설정!$B$4)))")
                if f:
                    c = w.cell(rr, 4 + p * 2 + z, f)
                    c.number_format = "0.00" if lab == "합계(억)" else ("0" if lab in CNT.values() else MAN)
                    if lab in ("합계", "합계(억)"):
                        c.fill = SUMF; c.font = Font(bold=True)
    w.cell(T[labels[-1]] + 2, 3, "묶음 칸(1/0)과 수량은 고칠 수 있다. 후보 단가, 출고 장치 대수, 선택 추가는 '설정' 시트에서. 1대 최고가가 0보다 작으면 그 값과 무관하게 상한이 목표를 넘는다.")
    style(w, [6, 16, 44, 8, 6, 11, 11, 12, 12] + [6] * NP + [7, 10, 16, 60, 6, 6, 12], "D2")

    # 후보 x 묶음 합계
    base = 9
    for p, pk in enumerate(PK):
        for z, side in enumerate(("하한", "상한")):
            r.cell(1, base + p * 2 + z, f"{pk['id']} 합계 {side}")
    r.cell(1, base + 2 * NP, "상한이 목표 미만인 묶음")
    for i, x in enumerate(ordered, 2):
        fl = []
        eff = EFF[x["type"]]
        for p, pk in enumerate(PK):
            cntc = f"비용표!{get_column_letter(5 + p * 2)}{T[CNT[x['type']]]}"
            for z, (pc, ec) in enumerate((("D", eff[0]), ("E", eff[1]))):
                L = get_column_letter(4 + p * 2 + z)
                col = base + p * 2 + z
                if x["type"] in pk["types"]:
                    f = f"=비용표!{L}{T['합계']}+{cntc}*({pc}{i}-설정!{ec})*(1+설정!$B$4)"
                    r.cell(i, col, f).number_format = MAN
                else:
                    r.cell(i, col, "해당 없음")
            if x["type"] in pk["types"]:
                hc = get_column_letter(base + p * 2 + 1)
                fl.append(f'IF({hc}{i}<설정!$B$16,"{pk["id"]} ","")')
        r.cell(i, base + 2 * NP, "=TRIM(" + "&".join(fl) + ")" if fl else "")
    for row in r.iter_rows(min_row=2):
        for c in row:
            c.alignment = WRAP
        row[3].number_format = row[4].number_format = MAN
    style(r, [6, 16, 32, 12, 12, 30, 18, 60] + [12] * (2 * NP) + [16], "D2")
    r.cell(len(CA) + 3, 1, "묶음별 합계는 '설정'의 값과 '비용표'의 묶음 구성을 따르고, 그 종류의 단가만 이 행의 후보값으로 바꾼 값이다. 묶음이 쓰지 않는 종류는 '해당 없음'.")

    # 기준·사람 손·뺀 것
    k = wb.create_sheet("기준과 사람 손")
    k.append(["기준"] + D["touch_cols"])
    for c in D["crit"]:
        k.append([c["c"], *c["cells"]])
    k.append([])
    k.append(["단계"] + D["touch_cols"])
    hr = k.max_row
    for c in k[hr]:
        c.font = Font(bold=True); c.fill = HEAD
    for x in D["touches"]:
        k.append([x["st"], *[f"{c} [{h}]" for c, h in zip(x["c"], x["h"])]])
    k.append(["사람 손(건당)", *[sum(x["h"][j] for x in D["touches"]) for j in range(len(D["touch_cols"]))]])
    k.append([D["touch_note"]])
    for row in k.iter_rows(min_row=2):
        for c in row:
            c.alignment = WRAP
    style(k, [30, 36, 36, 36, 30])
    cu = wb.create_sheet("뺀 것과 이유")
    cu.append(["장비·기능", "기준 구간의 사람 손에 미치는 영향", "처리"])
    for x in D["cuts"]:
        cu.append([x["what"], x["why"], x["now"]])
    for row in cu.iter_rows(min_row=2):
        for c in row:
            c.alignment = WRAP
    style(cu, [30, 70, 34])

    # 구축 계획 대비
    c = wb.create_sheet("구축 계획 대비")
    c.append(["구축 계획 항목(A 자동 커스텀)", "구축 계획 하한", "구축 계획 상한", "이 안에서 바꾼 것", "이 안 하한", "이 안 상한", "줄어든 하한", "줄어든 상한", "남는 사람 일"])
    for x in swap_rows():
        i = c.max_row + 1
        c.append([x["plan"], x["plo"], x["phi"], x["now"], round(x["lo"], 1), round(x["hi"], 1), f"=B{i}-E{i}", f"=C{i}-F{i}", x["left"]])
    for row in c.iter_rows(min_row=2):
        for cc in row:
            cc.alignment = WRAP
        for kk in (1, 2, 4, 5, 6, 7):
            row[kk].number_format = MAN
    i = c.max_row + 2
    c.cell(i, 1, "구축 계획 합계"); c.cell(i, 2, "하한"); c.cell(i, 3, "상한"); c.cell(i, 4, "구성"); c.cell(i, 5, "내부 SW 개발 제외 하한"); c.cell(i, 6, "제외 상한"); c.cell(i, 7, "뺀 것")
    for x in D["plan"]:
        i += 1
        c.cell(i, 1, x["name"]); c.cell(i, 2, x["lo"]).number_format = MAN; c.cell(i, 3, x["hi"]).number_format = MAN; c.cell(i, 4, x["note"])
        c.cell(i, 5, x["xlo"]).number_format = MAN; c.cell(i, 6, x["xhi"]).number_format = MAN; c.cell(i, 7, x["xnote"])
    c.cell(i + 1, 1, "'이 안' 값은 처음 설정값에서 그 항목이 있는 묶음 중 가장 낮은 하한~가장 높은 상한이다.")
    style(c, [36, 12, 12, 44, 12, 12, 12, 12, 40])

    u = wb.create_sheet("1억 검토")
    u.append(["ID", "구성", "묶음", "출고 장치 대수", "고른 후보", "합계 하한", "합계 상한", "공통·인프라 제외 하한", "공통·인프라 제외 상한",
              "연동·시험·교육(MD 상한)", "1억 아래 조건(공통·인프라 제외 상한 기준)", "메모"])
    for x in under1_rows():
        u.append([x["id"], x["label"], x["pk"], x.get("units"), " / ".join(x["names"].values()), round(x["t"][0]), round(x["t"][1]),
                  round(x["core"][0]), round(x["core"][1]), x["lmd"], u1_cond(x), x.get("note", "")])
    for row in u.iter_rows(min_row=2):
        for cc in row:
            cc.alignment = WRAP
        for kk in (5, 6, 7, 8):
            row[kk].number_format = MAN
    n = u.max_row + 2
    u.cell(n, 1, "처음 설정값(내부 일단가, 예비비, 시술실 수)으로 계산한 고정값이다. '설정'을 바꿔도 이 시트는 바뀌지 않는다. 조건은 나머지를 상한에 둔 채 그 값 하나만 줄일 때의 한도다.")
    for i, t in enumerate(D.get("under1_notes", []), 1):
        u.cell(n + i, 1, t)
    style(u, [6, 40, 6, 8, 30, 11, 11, 11, 11, 10, 50, 36])

    a = wb.create_sheet("연간 비용")
    a.append(["항목", "하한(만원)", "상한(만원)", "산정", "출처"])
    for x in D["annual"]:
        a.append([x["name"], x.get("lo"), x.get("hi"), x.get("rule", ""), x["src"]])
    style(a, [30, 12, 12, 24, 40])

    g = wb.create_sheet("근거 링크")
    g.append(["근거 ID", "출처", "자료 시점", "URL", "내용 요약"])
    for kk in sorted(links):
        v = links[kk]
        g.append([kk, v["src"], v["when"], v["url"], v["sum"]])
    for row in g.iter_rows(min_row=2):
        for cc in row:
            cc.alignment = WRAP
    style(g, [10, 36, 10, 60, 80])
    wb.save(path)


# ---------- 문서 ----------
def qtext(it):
    q = it["q"]
    if isinstance(q, list):
        return f"{q[0]}~{q[1]}MD"
    if q == "rooms":
        return f"{P['rooms']['v']}실"
    if isinstance(q, str):
        return f"{qty(q):g} {it['u']}({q.replace('units', '장치 대수').replace('rooms', '시술실 수')})"
    return f"{q:g} {it['u']}"


def build_md(path, links):
    cp = cprice()
    Tt = [totals(i) for i in range(len(PK))]
    o = [f"# {D['title']} ({D['version']})", "",
         f"작성 {D['date']}. 단위 만원. 시술실 {P['rooms']['v']}실, 1개 층, 준비실 1곳, 출고 장치 {P['units']['v']:g}대 가정(수치 기준서·품목 목록으로 확정). "
         "같은 내용의 계산 엑셀은 `2026-12-09-low-cost-design.xlsx`(노란 칸을 고치면 합계가 바뀜), "
         "공유용 페이지는 `html/low-cost-design/index.html`. 만드는 스크립트와 자료는 `lowcost/`. "
         "1~3판은 저장소 기록에 남아 있다.", ""]
    o += ["## 설계 기준", ""] + [f"{i}. {t}" for i, t in enumerate(D["criteria_text"], 1)] + [""]
    o += [f"- {t}" for t in D["rules"]] + [""]
    o += [fill(x) for x in D["summary_md"]]
    o += ["", "## 기준 충족", "", "| 기준 | " + " | ".join(D["touch_cols"]) + " |", "| --- |" + " --- |" * len(D["touch_cols"])]
    o += [f"| {c['c']} | " + " | ".join(c["cells"]) + " |" for c in D["crit"]]
    o += ["", "## 사람 손이 가는 곳", "", "| 단계 | " + " | ".join(D["touch_cols"]) + " |", "| --- |" + " --- |" * len(D["touch_cols"])]
    o += [f"| {x['st']} | " + " | ".join(x["c"]) + " |" for x in D["touches"]]
    o += ["| **사람 손(건당)** | " + " | ".join(f"**{sum(x['h'][j] for x in D['touches'])}**" for j in range(len(D["touch_cols"]))) + " |"]
    o += ["", D["touch_note"], ""]
    o += ["## 묶음별 초기 투자", "",
          f"후보 단가: 롤러 '{cand(CDEF['roller'])['name']}'({rng(*cp['roller'])}/대), 출고 장치 '{cand(CDEF['disp'])['name']}'({rng(*cp['disp'])}/대 × {P['units']['v']:g}대). "
          "선택 추가는 넣지 않은 값이다.", "",
          "| 묶음 | 구성 | 외부 지출 | 연동·시험·교육 | 예비비 | 합계 | 공통·인프라를 뺀 합계 | 상한을 2억 미만에 두는 1대 최고가 | 별도: 내부 SW 개발 |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for p, t in zip(PK, Tt):
        cs = []
        for ty in p["types"]:
            v = t["ceil"][ty]
            cs.append(f"{TNAME[ty]} {man(int(v)) if v and v > 0 else '없음'}")
        o.append(f"| {p['id']} {p['name']} | {p['line']} | {rng(*t['ext'])} | {rng(*t['link'])} | {rng(*t['cont'])} | **{rng(*t['t'])}** | "
                 f"{rng(*t['core'])} | {'; '.join(cs)} | {rng(*t['sep'])} |")
    o += ["", "'없음'은 그 후보값을 0으로 해도 상한이 2억을 넘는다는 뜻이다.", "",
          "출고 장치 대수만 바꾸면(나머지 처음 값):", "", "| 출고 장치 대수 | " + " | ".join(p["id"] for p in PK if "disp" in p["types"]) + " |",
          "| --- |" + " --- |" * sum(1 for p in PK if "disp" in p["types"])]
    for n in (1, 2, 3):
        o.append(f"| {n}대 | " + " | ".join(f"{rng(*totals(i, units=n)['t'])} (공통·인프라 제외 {rng(*totals(i, units=n)['core'])})"
                                         for i, p in enumerate(PK) if "disp" in p["types"]) + " |")
    o += ["", "선택 추가를 넣으면:", "", "| 선택 추가 | " + " | ".join(p["id"] for p in PK) + " |", "| --- |" + " --- |" * len(PK)]
    for op in OPTS:
        cells = []
        for pi in range(len(PK)):
            d = [totals(pi, None, (op["id"],))["t"][j] - Tt[pi]["t"][j] for j in (0, 1)]
            cells.append(f"+{rng(*d)}" if d[1] else "해당 없음")
        o.append(f"| {op['name']} ({op['note']}) | " + " | ".join(cells) + " |")
    o += ["", "비교: " + ", ".join(f"{x['name']} {rng(x['lo'], x['hi'])}(내부 SW 개발 제외 {rng(x['xlo'], x['xhi'])})" for x in D["plan"]) +
          ". 구축 계획 값은 2026-12-05 자동화 구축 계획 3.3, 제외 값은 3.2 표에서 WMS·WCS 커스텀 개발 행을 뺀 값.", ""]
    o += ["## 1억 미만 검토", "",
          "처음 설정값으로 계산했다. '1억 아래 조건'은 공통·인프라를 뺀 상한 기준이며, 나머지를 상한에 둔 채 그 값 하나만 줄일 때의 한도다.", "",
          "| ID | 구성 | 후보 | 합계 | 공통·인프라 제외 | 1억 아래 조건 | 메모 |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for x in under1_rows():
        core = rng(*x["core"])
        o.append(f"| {x['id']} | {x['label']} | {' / '.join(x['names'].values())} | {rng(*x['t'])} | "
                 f"{'**' + core + '**' if x['core'][1] < TARGET1 else core} | {u1_cond(x)} | {x.get('note', '')} |")
    o += [""] + [f"- {t}" for t in D.get("under1_notes", [])] + [""]
    o += ["## 뺀 것과 이유", "", "| 장비·기능 | 기준 구간의 사람 손에 미치는 영향 | 처리 |", "| --- | --- | --- |"]
    o += [f"| {x['what']} | {x['why']} | {x['now']} |" for x in D["cuts"]]
    o += ["", "## 항목", "", "| 구분 | 항목 | 수량 | 단가 | " + " | ".join(p["id"] for p in PK) + " | 지출 | 자료 | 근거 | 출처·메모 |",
          "| --- | --- | --- | --- |" + " --- |" * len(PK) + " --- | --- | --- | --- |"]
    for it in D["items"]:
        q = it["q"]
        if it.get("cand"):
            ut = rng(*cp[it["cand"]])
        elif isinstance(q, list):
            ut = f"{P['md']['v']}/일"
        else:
            ut = num(it["lo"]) if it["lo"] == it["hi"] else f"{num(it['lo'])}~{num(it['hi'])}"
        pk = [("선택" if it.get("opt") else "○") if x else "" for x in it["pk"]]
        o.append(f"| {GN[it['g']]} | {it['name']} | {qtext(it)} | {ut} | " + " | ".join(pk) +
                 f" | {it['pay']} | {it['k']} | {', '.join(it['ev'])} | {it['src']} |")
    o += ["", f"예비비는 외부 지출의 {round(P['cont']['v'] * 100)}%. 내부 인건비는 {P['md']['note']}. "
          "지출 '연동'은 합계에 넣는 내부 인건비, '별도'는 합계 밖 내부 소프트웨어 개발.", ""]
    o += ["## 구축 계획 A에서 어디가 바뀌었나", "", "| A 항목 | A | 이 안 | 이 안 금액 | 줄어든 금액 | 남는 사람 일 |", "| --- | --- | --- | --- | --- | --- |"]
    for x in swap_rows():
        o.append(f"| {x['plan']} | {rng(x['plo'], x['phi'])} | {x['now']} | {rng(x['lo'], x['hi']) if x['hi'] else '0'} | "
                 f"{rng(x['plo'] - x['lo'], x['phi'] - x['hi'])} | {x['left']} |")
    o += ["", "'이 안 금액'은 그 항목이 있는 묶음 중 가장 낮은 하한~가장 높은 상한(처음 값).", ""]
    o += ["## 후보", "", "| ID | 종류 | 후보 | 설명 | 1대 가격 | 근거 | 메모 |", "| --- | --- | --- | --- | --- | --- | --- |"]
    o += [f"| {r['id']} | {TNAME[r['type']]} | {r['name']} | {r['kind']} | {rng(r['lo'], r['hi'])} | {', '.join(r.get('ev', []))} | {r.get('src', '')} |" for r in CA]
    o += ["", "후보마다 그 종류의 단가만 바꿔 넣은 묶음별 합계(나머지는 위 기본값, 선택 추가 없음). 굵은 값은 상한이 2억 미만.", "",
          "| 후보 | " + " | ".join(p["id"] for p in PK) + " |", "| --- |" + " --- |" * len(PK)]
    for x in CA:
        cells = []
        for pi, pk in enumerate(PK):
            if x["type"] not in pk["types"]:
                cells.append("해당 없음")
                continue
            tt = with_cand(pi, x)["t"]
            cells.append(f"**{rng(*tt)}**" if tt[1] < TARGET else rng(*tt))
        o.append(f"| {x['id']} {x['name']} | " + " | ".join(cells) + " |")
    o += D.get("robot_md", [])
    o += ["", "## 포기하는 것", ""] + [f"- {t}" for t in D["tradeoffs"]]
    o += ["", "## 처리량", "", D["throughput_note"]]
    o += ["", "## 위험과 확인 방법", "", "| 위험 | 무엇이 문제인가 | 확인·대응 |", "| --- | --- | --- |"]
    o += [f"| {r['r']} | {r['what']} | {r['check']} |" for r in D["risks"]]
    o += ["", "## 확인 순서", ""] + [f"{i}. {c}" for i, c in enumerate(D["checks"], 1)]
    o += ["", "## 연간 비용(초기 투자 밖)", ""] + [f"- {a['name']}: {a.get('rule') or (rng(a['lo'], a['hi']) if a.get('lo') is not None else '금액 미기재')} ({a['src']})" for a in D["annual"]]
    o += ["", "## 근거", "", "근거 ID는 `research/evidence-log.xlsx`의 행. 해외 가격은 기기 유형 도감과 같은 2026-12-03 환율로 바꿨다. "
          "'추정'은 구축 계획 3.2의 추정치이거나 이 안에서 처음 잡은 값이라 견적으로 바꿔야 한다.", ""]
    o += [f"- {k} {v['src']}{' (' + v['when'] + ')' if v['when'] and v['when'] != 'None' else ''}: {v['url']}" for k, v in sorted(links.items())]
    open(path, "w", encoding="utf-8").write("\n".join(o) + "\n")


# ---------- 페이지 ----------
def page_data(links):
    keys = ("criteria_text", "rules", "packages", "opts", "groups", "items", "cands", "cand_default", "tnames", "plan",
            "touch_cols", "touches", "touch_note", "crit", "cuts", "annual", "tradeoffs", "risks", "checks", "throughput_note", "cand_v3", "under1_notes")
    d = {k: D[k] for k in keys}
    d.update({"meta": {k: D[k] for k in ("title", "version", "date", "unit")}, "params": P,
              "swap": swap_rows(), "target1": TARGET1,
              "under1": [dict(id=x["id"], label=x["label"], pk=x["pk"], units=x.get("units"), names=list(x["names"].values()),
                              t=x["t"], core=x["core"], cond=u1_cond(x), note=x.get("note", "")) for x in under1_rows()],
              "summary": [fill(x)[2:] for x in D["summary_md"] if x.startswith("- ")],
              "robot_notes": [x[2:] for x in D.get("robot_md", []) if x.startswith("- ")],
              "links": {k: {"src": v["src"], "url": v["url"], "when": v["when"]} for k, v in links.items()}})
    return d


def build_page(path, data):
    tpl = open(f"{B}/site.tpl.html", encoding="utf-8").read()
    js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    out = tpl.replace('<script type="application/json" id="data"></script>',
                      f'<script type="application/json" id="data">{js}</script>')
    assert out != tpl
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(out)


def report():
    for i, p in enumerate(PK):
        t = totals(i)
        print(p["id"], "합계", [round(x) for x in t["t"]], "공통·인프라 제외", [round(x) for x in t["core"]],
              "외부", [round(x) for x in t["ext"]], "연동", [round(x) for x in t["link"]], "별도", [round(x) for x in t["sep"]],
              "ceil", {k: (round(v) if v else None) for k, v in t["ceil"].items()}, "cnt", t["cnt"])


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--report":
        report()
        for n in (1, 2, 3):
            print("units", n, [[round(x) for x in totals(i, units=n)["t"]] for i in range(len(PK))],
                  "core", [[round(x) for x in totals(i, units=n)["core"]] for i in range(len(PK))])
        for x in under1_rows():
            print(x["id"], [round(v) for v in x["t"]], "core", [round(v) for v in x["core"]], u1_cond(x))
        for x in CA:
            print(x["id"], [[round(v) for v in with_cand(i, x)["t"]] if x["type"] in PK[i]["types"] else None for i in range(len(PK))])
        sys.exit()
    L = ev_links()
    out = sys.argv[1] if len(sys.argv) > 1 else DOCS
    xl = f"{out}/2026-12-09-low-cost-design.xlsx"
    build_xlsx(xl, L)
    build_md(f"{out}/2026-12-09-low-cost-design.md", L)
    build_page(f"{out}/html/low-cost-design/index.html", page_data(L))
    report()
    print("wrote", xl, "and md, page;", len(L), "evidence links")
