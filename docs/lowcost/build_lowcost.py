"""2억 미만 자동 배송안(2판): lowcost.json -> xlsx(수식), md, 페이지.
Usage: python3 build_lowcost.py [outdir]   (기본 docs/. xlsx, md, html/low-cost-design/index.html을 쓴다)

모형
- 묶음(P1·P2·P3)마다 쓰는 로봇 종류(rtype: roller/shelf)가 있다. 로봇 행(robot=roller/shelf)의 단가는
  그 종류에서 고른 후보값이다.
- 지출 구분: 외부(외부 지출), 연동(외부 시스템 연동·시험·교육 내부 인건비, 합계 포함), 별도(내부 SW 개발, 합계 밖).
- 선택 추가(opt)는 해당 묶음(pk)이면서 선택을 켰을 때만 합계에 들어간다.
- 합계 = 외부 + 연동 + 예비비(외부 × 비율).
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

GN = {g["id"]: g["name"] for g in D["groups"]}
P = D["params"]
PK = D["packages"]
RB = D["robots"]
RDEF = D["robot_default"]
TYPES = ("roller", "shelf")
TNAME = {"roller": "롤러 상부 로봇", "shelf": "선반·카트 운반 로봇"}
OPTS = D["opts"]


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
    ids = {e for it in D["items"] for e in it["ev"]} | {e for r in RB for e in r.get("ev", [])}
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


def cand(rid):
    return next(x for x in RB if x["id"] == rid)


def rprice(sel=None):
    sel = sel or RDEF
    return {t: (cand(sel[t])["lo"], cand(sel[t])["hi"]) for t in TYPES}


def qty(q):
    if q == "rooms":
        return P["rooms"]["v"]
    if q == "rooms+buf":
        return P["rooms"]["v"] + P["buf"]["v"]
    return q


def line(it, rp):
    if it.get("robot"):
        return rp[it["robot"]]
    q = it["q"]
    if isinstance(q, list):
        return q[0] * P["md"]["v"], q[1] * P["md"]["v"]
    n = qty(q)
    return n * it["lo"], n * it["hi"]


def inc(it, pi, opts):
    return bool(it["pk"][pi]) and (not it.get("opt") or it["opt"] in opts)


def totals(pi, rp=None, opts=()):
    rp = rp or rprice()
    r = {"ext": [0, 0], "link": [0, 0], "sep": [0, 0], "rob": 0, "groups": {}}
    for it in D["items"]:
        if not inc(it, pi, opts):
            continue
        a, b = line(it, rp)
        k = {"외부": "ext", "연동": "link", "별도": "sep"}[it["pay"]]
        r[k][0] += a; r[k][1] += b
        g = r["groups"].setdefault(it["g"], [0, 0]); g[0] += a; g[1] += b
        r["rob"] += 1 if it.get("robot") else 0
    c = P["cont"]["v"]
    r["cont"] = [r["ext"][0] * c, r["ext"][1] * c]
    r["t"] = [r["ext"][i] + r["link"][i] + r["cont"][i] for i in (0, 1)]
    rh = rp[PK[pi]["rtype"]][1]
    r["ceil"] = (TARGET - (r["t"][1] - r["rob"] * rh * (1 + c))) / (r["rob"] * (1 + c)) if r["rob"] else None
    return r


def with_cand(pi, x, opts=()):
    rp = rprice()
    rp[x["type"]] = (x["lo"], x["hi"])
    return totals(pi, rp, opts)


def fits(pi):
    t = PK[pi]["rtype"]
    return [x.get("short", x["name"]) for x in RB if x["type"] == t and with_cand(pi, x)["t"][1] < TARGET]


def fill(s):
    ix = {p["id"]: i for i, p in enumerate(PK)}
    PL = {x["id"]: x for x in D["plan"]}
    rp = rprice()

    def sub(m):
        k, a = m.group(1), m.group(2)
        if k == "t":
            return rng(*totals(ix[a])["t"])
        if k == "tw":  # tw:P3:S2  -> 그 후보로 바꾼 합계
            pk, rid = a.split(":")
            return rng(*with_cand(ix[pk], cand(rid))["t"])
        if k == "ceil":
            c = totals(ix[a])["ceil"]
            return man(int(c)) if c and c > 0 else "없음"
        if k == "fit":
            f = fits(ix[a])
            return ", ".join(f) if f else "해당 후보 없음"
        if k == "robot":
            return cand(RDEF[a])["name"]
        if k == "rp":
            return rng(*rp[a])
        if k == "sep":
            return rng(*totals(ix[a])["sep"])
        if k == "plan":
            return rng(PL[a]["lo"], PL[a]["hi"])
        if k == "planx":
            return rng(PL[a]["xlo"], PL[a]["xhi"])
        raise KeyError(m.group(0))
    return re.sub(r"\{(tw|t|ceil|fit|robot|rp|sep|planx|plan):([^}]*)\}", sub, s)


def swap_rows():
    out = []
    for x in D["swap"]:
        c = x.get("calc")
        lo = hi = 0
        if c in ("origin", "dest"):
            vals = [totals(i)["groups"].get(c, [0, 0]) for i in range(len(PK))]
            lo, hi = min(v[0] for v in vals), max(v[1] for v in vals)
        elif c == "link_w12":
            its = [i for i in D["items"] if i["id"] in ("w1", "w2")]
            lo = sum(line(i, rprice())[0] for i in its); hi = sum(line(i, rprice())[1] for i in its)
        elif c == "sep_x1":
            i = next(i for i in D["items"] if i["id"] == "x1")
            lo, hi = line(i, rprice())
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
        ("출발 대기 선반 수(P3)", P["buf"]["v"], P["buf"]["note"]),                            # B5
        ("롤러 상부 로봇 후보 ID", RDEF["roller"], "'로봇 후보' 시트의 R로 시작하는 ID"),          # B6
        ("롤러 로봇 1대 직접 단가 하한", None, "견적을 받으면 여기에(만원). 비우면 후보값"),        # B7
        ("롤러 로봇 1대 직접 단가 상한", None, "견적을 받으면 여기에(만원). 비우면 후보값"),        # B8
        ("롤러 로봇 1대 하한(쓰이는 값)", "=IF(B7<>\"\",B7,IFERROR(VLOOKUP(B6,'로봇 후보'!$A:$E,4,FALSE),0))", "수식"),  # B9
        ("롤러 로봇 1대 상한(쓰이는 값)", "=IF(B8<>\"\",B8,IFERROR(VLOOKUP(B6,'로봇 후보'!$A:$E,5,FALSE),0))", "수식"),  # B10
        ("선반·카트 로봇 후보 ID", RDEF["shelf"], "'로봇 후보' 시트의 S로 시작하는 ID"),          # B11
        ("선반 로봇 1대 직접 단가 하한", None, "견적을 받으면 여기에(만원). 비우면 후보값"),        # B12
        ("선반 로봇 1대 직접 단가 상한", None, "견적을 받으면 여기에(만원). 비우면 후보값"),        # B13
        ("선반 로봇 1대 하한(쓰이는 값)", "=IF(B12<>\"\",B12,IFERROR(VLOOKUP(B11,'로봇 후보'!$A:$E,4,FALSE),0))", "수식"),  # B14
        ("선반 로봇 1대 상한(쓰이는 값)", "=IF(B13<>\"\",B13,IFERROR(VLOOKUP(B11,'로봇 후보'!$A:$E,5,FALSE),0))", "수식"),  # B15
        ("목표 상한(만원)", TARGET, "2억"),                                                    # B16
    ]
    for o in OPTS:                                                                            # B17~
        rows.append((f"선택 추가: {o['name']}(1=넣음, 0=뺌)", 0, o["note"]))
    for r in rows:
        s.append(list(r))
    OPTROW = {o["id"]: 17 + i for i, o in enumerate(OPTS)}
    ROB = {"roller": ("$B$9", "$B$10"), "shelf": ("$B$14", "$B$15")}
    for r in (2, 3, 4, 5, 6, 7, 8, 11, 12, 13, 16, *OPTROW.values()):
        s.cell(r, 2).fill = INP
    s["B4"].number_format = "0%"
    for r in (7, 8, 9, 10, 12, 13, 14, 15, 16):
        s.cell(r, 2).number_format = MAN
    n = s.max_row + 2
    s.cell(n, 1, "노란 칸을 고치면 '비용표'의 합계와 '로봇 1대 최고가', '로봇 후보'의 묶음별 합계가 다시 계산된다. 단위는 만원, 부가세 여부는 근거마다 다르다('비용표' 출처·메모).")
    s.cell(n + 1, 1, "합계 = 외부 지출 + 연동·시험·교육(내부 인건비) + 예비비. 내부 소프트웨어 개발은 '별도'로 합계 밖이다.")
    s.cell(n + 2, 1, f"작성 {D['date']} ({D['version']}). 해외 가격은 기기 유형 도감 비용 기준(2026-12-03 환율).")
    for row in s.iter_rows(min_row=2):
        for c in row:
            c.alignment = WRAP
    style(s, [36, 16, 70])

    # 로봇 후보
    r = wb.create_sheet("로봇 후보")
    r.append(["ID", "종류", "후보", "1대 하한(만원)", "1대 상한(만원)", "설명", "근거 ID", "출처·메모"])
    ordered = [x for t in TYPES for x in RB if x["type"] == t]
    for x in ordered:
        r.append([x["id"], TNAME[x["type"]], x["name"], x["lo"], x["hi"], x["kind"], ", ".join(x.get("ev", [])), x.get("src", "")])
    nr = sum(1 for x in RB if x["type"] == "roller")
    for t, cell, a, b in (("roller", "B6", 2, nr + 1), ("shelf", "B11", nr + 2, len(RB) + 1)):
        dv = DataValidation(type="list", formula1=f"='로봇 후보'!$A${a}:$A${b}", allow_blank=True)
        s.add_data_validation(dv)
        dv.add(cell)

    # 비용표
    w = wb.create_sheet("비용표", 1)
    hdr = ["ID", "구분", "항목", "수량", "단위", "단가 하한", "단가 상한", "합계 하한", "합계 상한"] + [p["id"] for p in PK] + \
          ["지출", "자료 구분", "근거 ID", "출처·메모", "로봇 본체", "선택 추가"]
    w.append(hdr)
    PC = [get_column_letter(10 + i) for i in range(len(PK))]          # J,K,L
    cM = get_column_letter(10 + len(PK))                               # 지출
    cQ = get_column_letter(14 + len(PK))                               # 로봇 본체
    for it in D["items"]:
        i = w.max_row + 1
        q, u, lo, hi, memo = it["q"], it["u"], it.get("lo"), it.get("hi"), it["src"]
        if isinstance(q, list):
            q, u = 1, "식"
            lo, hi = f"={it['q'][0]}*설정!$B$3", f"={it['q'][1]}*설정!$B$3"
            memo = f"{it['q'][0]}~{it['q'][1]}MD × 일단가. {memo}"
        elif q == "rooms":
            q = "=설정!$B$2"
        elif q == "rooms+buf":
            q = "=설정!$B$2+설정!$B$5"
        if it.get("robot"):
            lo, hi = "=설정!" + ROB[it["robot"]][0], "=설정!" + ROB[it["robot"]][1]
            memo = f"'설정'에서 고른 {TNAME[it['robot']]} 값. {memo}"
        flags = []
        for pi in range(len(PK)):
            if not it["pk"][pi]:
                flags.append(0)
            elif it.get("opt"):
                flags.append(f"=설정!$B${OPTROW[it['opt']]}")
            else:
                flags.append(1)
        optname = next((o["name"] for o in OPTS if o["id"] == it.get("opt")), "")
        w.append([it["id"], GN[it["g"]], it["name"], q, u, lo, hi, f"=D{i}*F{i}", f"=D{i}*G{i}", *flags,
                  it["pay"], it["k"], ", ".join(it["ev"]), memo, 1 if it.get("robot") else 0, optname])
        for pi in range(len(PK)):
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
    labels = ["외부 지출", "연동·시험·교육(내부 인건비)", "예비비(외부 지출 × 비율)", "합계", "합계(억)",
              "로봇 본체 대수", "로봇 본체 합(상한)", "상한을 목표 미만에 두는 로봇 1대 최고가", "상한이 목표 미만인가",
              "별도: 내부 소프트웨어 개발(합계 밖)", "공통 기반 소계(합계에 포함)"]
    T = {lab: t + 2 + k for k, lab in enumerate(labels)}
    for lab, rr in T.items():
        w.cell(rr, 3, lab).font = Font(bold=(lab in ("합계", "합계(억)")))
        for p in range(len(PK)):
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
                elif lab == "로봇 본체 대수":
                    f = f"=SUMPRODUCT({R(cQ)}*{R(pc)})"
                elif lab == "로봇 본체 합(상한)" and sc == "I":
                    f = f"=SUMPRODUCT({R(cQ)}*{R(pc)}*{R('I')})"
                elif lab.startswith("상한을") and sc == "I":
                    n_ = f"{L}{T['로봇 본체 대수']}"
                    f = (f"=IF({n_}=0,\"\",(설정!$B$16-({L}{T['합계']}-{L}{T['로봇 본체 합(상한)']}*(1+설정!$B$4)))"
                         f"/({n_}*(1+설정!$B$4)))")
                elif lab == "상한이 목표 미만인가" and sc == "I":
                    f = f'=IF({L}{T["합계"]}<설정!$B$16,"예","아니오")'
                elif lab.startswith("별도"):
                    f = f'=SUMPRODUCT(({R(cM)}="별도")*{R(pc)}*{R(sc)})'
                elif lab.startswith("공통"):
                    f = f'=SUMPRODUCT(({R("B")}="{GN["common"]}")*{R(pc)}*{R(sc)})'
                if f:
                    c = w.cell(rr, 4 + p * 2 + z, f)
                    c.number_format = "0.00" if lab == "합계(억)" else ("0" if lab == "로봇 본체 대수" else MAN)
                    if lab in ("합계", "합계(억)"):
                        c.fill = SUMF; c.font = Font(bold=True)
    w.cell(T[labels[-1]] + 2, 3, "묶음 칸(1/0)과 수량은 고칠 수 있다. 로봇 단가와 선택 추가는 '설정' 시트에서.")
    style(w, [6, 16, 44, 8, 6, 11, 11, 12, 12] + [6] * len(PK) + [7, 10, 16, 60, 6, 12], "D2")

    # 로봇 후보 x 묶음 합계
    base = 9
    for p, pk in enumerate(PK):
        for z, side in enumerate(("하한", "상한")):
            r.cell(1, base + p * 2 + z, f"{pk['id']} 합계 {side}")
    r.cell(1, base + 2 * len(PK), "상한이 목표 미만인 묶음")
    for i, x in enumerate(ordered, 2):
        fl = []
        eff = ROB[x["type"]]
        for p, pk in enumerate(PK):
            for z, (pc, ec) in enumerate((("D", eff[0]), ("E", eff[1]))):
                L = get_column_letter(4 + p * 2 + z)
                col = base + p * 2 + z
                if pk["rtype"] == x["type"]:
                    f = (f"=비용표!{L}{T['합계']}+비용표!{get_column_letter(5 + p * 2)}{T['로봇 본체 대수']}"
                         f"*({pc}{i}-설정!{ec})*(1+설정!$B$4)")
                    r.cell(i, col, f).number_format = MAN
                else:
                    r.cell(i, col, "해당 없음")
            if pk["rtype"] == x["type"]:
                hc = get_column_letter(base + p * 2 + 1)
                fl.append(f'IF({hc}{i}<설정!$B$16,"{pk["id"]} ","")')
        r.cell(i, base + 2 * len(PK), "=TRIM(" + "&".join(fl) + ")" if fl else "")
    for row in r.iter_rows(min_row=2):
        for c in row:
            c.alignment = WRAP
        row[3].number_format = row[4].number_format = MAN
    style(r, [6, 16, 32, 12, 12, 30, 18, 60] + [12] * (2 * len(PK)) + [16], "D2")
    r.cell(len(RB) + 3, 1, "묶음별 합계는 '설정'의 값과 '비용표'의 묶음 구성을 따르고, 로봇 단가만 그 행의 후보값으로 바꾼 값이다. 묶음이 쓰지 않는 종류는 '해당 없음'.")

    # 기준·사람 손·뺀 것
    k = wb.create_sheet("기준과 사람 손")
    k.append(["기준"] + [p["id"] for p in PK] + ["앞 판 LC-1"])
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
    c.cell(i + 1, 1, "'이 안' 값은 처음 설정값에서 세 묶음 중 가장 낮은 하한~가장 높은 상한이다(로봇 제외 항목).")
    style(c, [36, 12, 12, 44, 12, 12, 12, 12, 40])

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
def build_md(path, links):
    rp = rprice()
    Tt = [totals(i) for i in range(len(PK))]
    o = [f"# {D['title']} ({D['version']})", "",
         f"작성 {D['date']}. 단위 만원. 시술실 {P['rooms']['v']}실, 1개 층, 준비실 1곳 가정(수치 기준서로 확정). "
         "같은 내용의 계산 엑셀은 `2026-12-09-low-cost-design.xlsx`(노란 칸을 고치면 합계가 바뀜), "
         "공유용 페이지는 `html/low-cost-design/index.html`. 만드는 스크립트와 자료는 `lowcost/`. "
         "1판(손으로 싣는 LC-1 포함)은 저장소 기록에 남아 있다.", ""]
    o += ["## 설계 기준", ""] + [f"{i}. {t}" for i, t in enumerate(D["criteria_text"], 1)] + [""]
    o += [f"- {t}" for t in D["rules"]] + [""]
    o += [fill(x) for x in D["summary_md"]]
    o += ["", "## 기준 충족", "", "| 기준 | " + " | ".join(p["id"] + " " + p["name"] for p in PK) + " | 앞 판 LC-1 |",
          "| --- |" + " --- |" * (len(PK) + 1)]
    o += [f"| {c['c']} | " + " | ".join(c["cells"]) + " |" for c in D["crit"]]
    o += ["", "## 사람 손이 가는 곳", "", "| 단계 | " + " | ".join(D["touch_cols"]) + " |", "| --- |" + " --- |" * len(D["touch_cols"])]
    o += [f"| {x['st']} | " + " | ".join(x["c"]) + " |" for x in D["touches"]]
    o += ["| **사람 손(건당)** | " + " | ".join(f"**{sum(x['h'][j] for x in D['touches'])}**" for j in range(len(D["touch_cols"]))) + " |"]
    o += ["", D["touch_note"], ""]
    o += ["## 묶음별 초기 투자", "",
          f"로봇 단가: 롤러 '{cand(RDEF['roller'])['name']}'({rng(*rp['roller'])}/대), 선반·카트 '{cand(RDEF['shelf'])['name']}'({rng(*rp['shelf'])}/대). "
          "선택 추가는 넣지 않은 값이다.", "",
          "| 묶음 | 구성 | 외부 지출 | 연동·시험·교육 | 예비비 | 합계 | 상한을 2억 미만에 두는 로봇 1대 최고가 | 별도: 내부 SW 개발 |",
          "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for p, t in zip(PK, Tt):
        ce = "-" if t["ceil"] is None else (man(int(t["ceil"])) if t["ceil"] > 0 else "없음")
        o.append(f"| {p['id']} {p['name']} | {p['line']} | {rng(*t['ext'])} | {rng(*t['link'])} | {rng(*t['cont'])} | **{rng(*t['t'])}** | {ce} | {rng(*t['sep'])} |")
    o += ["", "선택 추가를 넣으면:", "", "| 선택 추가 | " + " | ".join(p["id"] for p in PK) + " |", "| --- |" + " --- |" * len(PK)]
    for op in OPTS:
        cells = []
        for pi in range(len(PK)):
            d = [totals(pi, None, (op["id"],))["t"][j] - Tt[pi]["t"][j] for j in (0, 1)]
            cells.append(f"+{rng(*d)}")
        o.append(f"| {op['name']} ({op['note']}) | " + " | ".join(cells) + " |")
    o += ["", "비교: " + ", ".join(f"{x['name']} {rng(x['lo'], x['hi'])}(내부 SW 개발 제외 {rng(x['xlo'], x['xhi'])})" for x in D["plan"]) +
          ". 구축 계획 값은 2026-12-05 자동화 구축 계획 3.3, 제외 값은 3.2 표에서 WMS·WCS 커스텀 개발 행을 뺀 값.", ""]
    o += ["## 뺀 것과 이유", "", "| 장비·기능 | 기준 구간의 사람 손에 미치는 영향 | 처리 |", "| --- | --- | --- |"]
    o += [f"| {x['what']} | {x['why']} | {x['now']} |" for x in D["cuts"]]
    o += ["", "## 항목", "", "| 구분 | 항목 | 수량 | 단가 | " + " | ".join(p["id"] for p in PK) + " | 지출 | 자료 | 근거 | 출처·메모 |",
          "| --- | --- | --- | --- |" + " --- |" * len(PK) + " --- | --- | --- | --- |"]
    for it in D["items"]:
        q = it["q"]
        qt = (f"{q[0]}~{q[1]}MD" if isinstance(q, list) else f"{P['rooms']['v']}실" if q == "rooms"
              else f"{P['rooms']['v'] + P['buf']['v']}대" if q == "rooms+buf" else f"{q} {it['u']}")
        if it.get("robot"):
            ut = rng(*rp[it["robot"]])
        elif isinstance(q, list):
            ut = f"{P['md']['v']}/일"
        else:
            ut = num(it["lo"]) if it["lo"] == it["hi"] else f"{num(it['lo'])}~{num(it['hi'])}"
        pk = [("선택" if it.get("opt") else "○") if x else "" for x in it["pk"]]
        o.append(f"| {GN[it['g']]} | {it['name']} | {qt} | {ut} | " + " | ".join(pk) +
                 f" | {it['pay']} | {it['k']} | {', '.join(it['ev'])} | {it['src']} |")
    o += ["", f"예비비는 외부 지출의 {round(P['cont']['v'] * 100)}%. 내부 인건비는 {P['md']['note']}. "
          "지출 '연동'은 합계에 넣는 내부 인건비, '별도'는 합계 밖 내부 소프트웨어 개발.", ""]
    o += ["## 구축 계획 A에서 어디가 줄었나", "", "| A 항목 | A | 이 안 | 이 안 금액 | 줄어든 금액 | 남는 사람 일 |", "| --- | --- | --- | --- | --- | --- |"]
    for x in swap_rows():
        o.append(f"| {x['plan']} | {rng(x['plo'], x['phi'])} | {x['now']} | {rng(x['lo'], x['hi']) if x['hi'] else '0'} | "
                 f"{rng(x['plo'] - x['lo'], x['phi'] - x['hi'])} | {x['left']} |")
    o += ["", "'이 안 금액'은 세 묶음 중 가장 낮은 하한~가장 높은 상한.", ""]
    o += ["## 로봇 후보", "", "| ID | 종류 | 후보 | 설명 | 1대 가격 | 근거 | 메모 |", "| --- | --- | --- | --- | --- | --- | --- |"]
    o += [f"| {r['id']} | {TNAME[r['type']]} | {r['name']} | {r['kind']} | {rng(r['lo'], r['hi'])} | {', '.join(r.get('ev', []))} | {r.get('src', '')} |" for r in RB]
    o += ["", "후보마다 로봇 단가만 바꿔 넣은 묶음별 합계(나머지는 위 기본값, 선택 추가 없음). 굵은 값은 상한이 2억 미만.", "",
          "| 후보 | " + " | ".join(p["id"] for p in PK) + " |", "| --- |" + " --- |" * len(PK)]
    for x in RB:
        cells = []
        for pi, pk in enumerate(PK):
            if pk["rtype"] != x["type"]:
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
    keys = ("criteria_text", "rules", "packages", "opts", "groups", "items", "robots", "robot_default", "plan",
            "touch_cols", "touches", "touch_note", "crit", "cuts", "annual", "tradeoffs", "risks", "checks", "throughput_note")
    d = {k: D[k] for k in keys}
    d.update({"meta": {k: D[k] for k in ("title", "version", "date", "unit")}, "params": P,
              "swap": swap_rows(), "tname": TNAME,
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


if __name__ == "__main__":
    L = ev_links()
    out = sys.argv[1] if len(sys.argv) > 1 else DOCS
    xl = f"{out}/2026-12-09-low-cost-design.xlsx"
    build_xlsx(xl, L)
    build_md(f"{out}/2026-12-09-low-cost-design.md", L)
    build_page(f"{out}/html/low-cost-design/index.html", page_data(L))
    for i, p in enumerate(PK):
        t = totals(i)
        print(p["id"], "합계", [round(x) for x in t["t"]], "외부", [round(x) for x in t["ext"]], "연동", [round(x) for x in t["link"]],
              "별도", [round(x) for x in t["sep"]], "ceil", round(t["ceil"]) if t["ceil"] else None)
    print("wrote", xl, "and md, page;", len(L), "evidence links")
