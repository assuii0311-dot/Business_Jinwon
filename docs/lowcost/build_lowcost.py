"""2억 미만 자동 배송안: lowcost.json -> xlsx(수식), 페이지 데이터.
Usage: python3 build_lowcost.py   (docs/ 아래에 xlsx, html/low-cost-design/data를 쓴다)"""
import json, os, re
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


def style(ws, widths, freeze="A2"):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = HEAD
        c.alignment = WRAP
    ws.freeze_panes = freeze


def ev_links():
    """근거 ID -> (출처명, URL, 자료 시점) from evidence-log.xlsx"""
    ids = {e for it in D["items"] for e in it["ev"]} | {e for r in D.get("robots", []) for e in r.get("ev", [])}
    out = {}
    wb = load_workbook(f"{DOCS}/research/evidence-log.xlsx", read_only=True)
    for r in wb["근거 기록부"].iter_rows(values_only=True):
        if r[0] in ids:
            out[r[0]] = {"src": r[6] or "", "url": r[9] or "", "when": str(r[11] or ""), "sum": r[2] or ""}
    miss = ids - set(out)
    if miss:
        raise SystemExit(f"evidence-log에 없는 근거 ID: {sorted(miss)}")
    return out


GN = {g["id"]: g["name"] for g in D["groups"]}
P = D["params"]
RB = D.get("robots", [])
RDEF = D.get("robot_default")


def build_xlsx(path, links):
    wb = Workbook()
    s = wb.active
    s.title = "설정"
    s.append(["항목", "값", "설명"])
    rows = [
        ("시술실 수", P["rooms"]["v"], P["rooms"]["note"]),
        ("내부 개발 일단가(만원/일)", P["md"]["v"], P["md"]["note"]),
        ("예비비 비율", P["cont"]["v"], P["cont"]["note"]),
        ("로봇 후보 ID", RDEF or "", "'로봇 후보' 시트의 ID. 고르면 아래 쓰이는 값이 바뀐다"),
        ("로봇 1대 직접 단가 하한(만원)", None, "견적을 받으면 여기에. 비우면 후보값"),
        ("로봇 1대 직접 단가 상한(만원)", None, "견적을 받으면 여기에. 비우면 후보값"),
        ("로봇 1대 하한(쓰이는 값)", "=IF(B6<>\"\",B6,IFERROR(VLOOKUP(B5,'로봇 후보'!$A:$D,3,FALSE),0))", "수식"),
        ("로봇 1대 상한(쓰이는 값)", "=IF(B7<>\"\",B7,IFERROR(VLOOKUP(B5,'로봇 후보'!$A:$D,4,FALSE),0))", "수식"),
        ("목표 상한(만원)", 20000, "2억"),
    ]
    for r in rows:
        s.append(list(r))
    for r in (2, 3, 4, 5, 6, 7, 10):
        s.cell(r, 2).fill = INP
    s["B4"].number_format = "0%"
    for r in (6, 7, 8, 9, 10):
        s.cell(r, 2).number_format = MAN
    n = s.max_row + 2
    s.cell(n, 1, "노란 칸을 고치면 '비용표'의 합계와 '로봇 1대 최고가'가 다시 계산된다. 단위는 만원, 부가세 여부는 근거마다 다르다('비용표' 출처·메모).")
    s.cell(n + 1, 1, f"작성 {D['date']}. 환율은 기기 유형 도감 비용 기준(2026-12-03)을 따른다.")
    for row in s.iter_rows(min_row=2):
        for c in row:
            c.alignment = WRAP
    style(s, [32, 16, 70])

    r = wb.create_sheet("로봇 후보")
    r.append(["ID", "후보", "1대 하한(만원)", "1대 상한(만원)", "종류", "근거 ID", "출처·메모"])
    for x in RB:
        r.append([x["id"], x["name"], x["lo"], x["hi"], x["kind"], ", ".join(x.get("ev", [])), x.get("src", "")])
    for row in r.iter_rows(min_row=2):
        for c in row:
            c.alignment = WRAP
        row[2].number_format = row[3].number_format = MAN
    style(r, [8, 34, 14, 14, 16, 18, 70], "C2")
    if RB:
        dv = DataValidation(type="list", formula1=f"='로봇 후보'!$A$2:$A${len(RB) + 1}", allow_blank=True)
        s.add_data_validation(dv)
        dv.add("B5")

    w = wb.create_sheet("비용표", 1)
    w.append(["ID", "구분", "항목", "수량", "단위", "단가 하한", "단가 상한", "합계 하한", "합계 상한",
              "LC-1", "LC-2", "LC-3", "지출", "자료 구분", "근거 ID", "출처·메모", "로봇 본체"])
    for it in D["items"]:
        i = w.max_row + 1
        q, u, lo, hi = it["q"], it["u"], it["lo"], it["hi"]
        memo = it["src"]
        if isinstance(q, list):
            q, u = 1, "식"
            lo = f"={it['q'][0]}*설정!$B$3"
            hi = f"={it['q'][1]}*설정!$B$3"
            memo = f"{it['q'][0]}~{it['q'][1]}MD × 일단가. {memo}"
        elif q == "rooms":
            q = "=설정!$B$2"
        if it.get("robot"):
            lo, hi = "=설정!$B$8", "=설정!$B$9"
            memo = "'설정'에서 고른 로봇 후보 값. " + memo
        w.append([it["id"], GN[it["g"]], it["name"], q, u, lo, hi, f"=D{i}*F{i}", f"=D{i}*G{i}",
                  *it["pk"], it["pay"], it["k"], ", ".join(it["ev"]), memo, 1 if it.get("robot") else 0])
        for c in (10, 11, 12):
            w.cell(i, c).fill = INP
        w.cell(i, 4).fill = INP if not str(w.cell(i, 4).value).startswith("=") else PatternFill()
    last = w.max_row
    for row in w.iter_rows(min_row=2, max_row=last):
        for c in row:
            c.alignment = WRAP
        for k in (5, 6, 7, 8):
            row[k].number_format = '#,##0.#'
    dv = DataValidation(type="list", formula1='"1,0"', allow_blank=False)
    w.add_data_validation(dv)
    dv.add(f"J2:L{last}")
    # 합계 블록
    t = last + 2
    w.cell(t, 2, "합계(만원)").font = Font(bold=True)
    heads = ["", "", "", "LC-1 하한", "LC-1 상한", "LC-2 하한", "LC-2 상한", "LC-3 하한", "LC-3 상한"]
    for j, h in enumerate(heads, 1):
        if h:
            c = w.cell(t + 1, j, h)
            c.font = Font(bold=True)
            c.fill = HEAD
    rng = lambda col: f"${col}$2:${col}${last}"
    labels = ["외부 지출", "내부 인건비", "예비비(외부 지출 × 비율)", "합계", "합계(억)",
              "로봇 본체 대수", "상한을 목표 미만에 두는 로봇 1대 최고가", "상한이 목표 미만인가"]
    for k, lab in enumerate(labels):
        rr = t + 2 + k
        w.cell(rr, 3, lab).font = Font(bold=(lab in ("합계", "합계(억)")))
        for p, pc in enumerate("JKL"):
            for z, sc in enumerate("HI"):
                col = 4 + p * 2 + z
                L = get_column_letter(col)
                if lab == "외부 지출":
                    f = f'=SUMPRODUCT(({rng("M")}="외부")*{rng(pc)}*{rng(sc)})'
                elif lab == "내부 인건비":
                    f = f'=SUMPRODUCT(({rng("M")}="내부")*{rng(pc)}*{rng(sc)})'
                elif lab.startswith("예비비"):
                    f = f"={L}{t + 2}*설정!$B$4"
                elif lab == "합계":
                    f = f"={L}{t + 2}+{L}{t + 3}+{L}{t + 4}"
                elif lab == "합계(억)":
                    f = f"={L}{t + 5}/10000"
                elif lab == "로봇 본체 대수":
                    f = f"=SUMPRODUCT({rng('Q')}*{rng(pc)})"
                elif lab.startswith("상한을"):
                    if sc == "H":
                        f = None
                    else:
                        f = (f"=IF({L}{t + 7}=0,\"\",(설정!$B$10-({L}{t + 5}-{L}{t + 7}*설정!$B$9*(1+설정!$B$4)))"
                             f"/({L}{t + 7}*(1+설정!$B$4)))")
                else:
                    f = None if sc == "H" else f'=IF({L}{t + 5}<설정!$B$10,"예","아니오")'
                if f:
                    c = w.cell(rr, col, f)
                    c.number_format = "0.00" if lab == "합계(억)" else (MAN if lab != "로봇 본체 대수" else "0")
                    if lab in ("합계", "합계(억)"):
                        c.fill = SUMF
                        c.font = Font(bold=True)
    # 로봇 후보 x 묶음 합계(현재 설정값으로, 로봇 단가만 후보값으로 바꿔 넣음)
    base = 8
    for p, pk in enumerate(D["packages"]):
        for z, side in enumerate(("하한", "상한")):
            r.cell(1, base + p * 2 + z, f"{pk['id']} 합계 {side}")
    r.cell(1, base + 2 * len(D["packages"]), "상한이 목표 미만인 묶음")
    for i, x in enumerate(RB, 2):
        fits = []
        for p, pk in enumerate(D["packages"]):
            for z, (pc, sc) in enumerate((("C", "B8"), ("D", "B9"))):
                L = get_column_letter(4 + p * 2 + z)
                col = base + p * 2 + z
                if x.get("pk_ok", [1] * 3)[p]:
                    f = f"=비용표!{L}{t + 5}+비용표!{L}{t + 7}*({pc}{i}-설정!${sc[0]}${sc[1:]})*(1+설정!$B$4)"
                    r.cell(i, col, f).number_format = MAN
                else:
                    r.cell(i, col, "해당 없음")
            hc = get_column_letter(base + p * 2 + 1)
            if x.get("pk_ok", [1] * 3)[p]:
                fits.append(f'IF({hc}{i}<설정!$B$10,"{pk["id"]} ","")')
        r.cell(i, base + 2 * len(D["packages"]), "=TRIM(" + "&".join(fits) + ")" if fits else "")
    for j in range(base, base + 2 * len(D["packages"]) + 1):
        r.cell(1, j).font = Font(bold=True)
        r.cell(1, j).fill = HEAD
        r.cell(1, j).alignment = WRAP
        r.column_dimensions[get_column_letter(j)].width = 12 if j < base + 2 * len(D["packages"]) else 16
    r.cell(len(RB) + 3, 1, "합계 칸은 '설정'의 시술실 수·일단가·예비비와 '비용표'의 묶음 구성을 따르고, 로봇 단가만 그 행의 후보값으로 바꾼 값이다. '해당 없음'은 롤러가 없어 출발 롤러 스테이션과 맞지 않는 후보.")
    w.cell(t + 2 + len(labels) + 1, 3, "LC 칸(1/0)과 수량은 고칠 수 있다. 로봇 단가는 '설정' 시트에서. 내부 인건비는 발주자 개발 공수를 일단가로 바꾼 값이다.")
    style(w, [6, 14, 44, 8, 6, 11, 11, 12, 12, 6, 6, 6, 6, 10, 16, 60, 6], "D2")

    # 구축 계획 대비
    c = wb.create_sheet("구축 계획 대비")
    c.append(["구축 계획 항목(A 자동 커스텀)", "구축 계획 하한", "구축 계획 상한", "이 안에서 바꾼 것", "이 안 하한", "이 안 상한", "줄어든 하한", "줄어든 상한", "남는 사람 일"])
    for x in D.get("swap", []):
        i = c.max_row + 1
        c.append([x["plan"], x["plo"], x["phi"], x["now"], x["lo"], x["hi"], f"=B{i}-E{i}", f"=C{i}-F{i}", x["left"]])
    for row in c.iter_rows(min_row=2):
        for cc in row:
            cc.alignment = WRAP
        for k in (1, 2, 4, 5, 6, 7):
            row[k].number_format = MAN
    i = c.max_row + 2
    for x in D["plan"]:
        c.cell(i, 1, x["name"]); c.cell(i, 2, x["lo"]).number_format = MAN; c.cell(i, 3, x["hi"]).number_format = MAN; c.cell(i, 4, x["note"])
        i += 1
    style(c, [36, 12, 12, 40, 12, 12, 12, 12, 44])

    a = wb.create_sheet("연간 비용")
    a.append(["항목", "하한(만원)", "상한(만원)", "산정", "출처"])
    for x in D["annual"]:
        a.append([x["name"], x.get("lo"), x.get("hi"), x.get("rule", ""), x["src"]])
    style(a, [26, 12, 12, 24, 40])

    g = wb.create_sheet("근거 링크")
    g.append(["근거 ID", "출처", "자료 시점", "URL", "내용 요약"])
    for k in sorted(links):
        v = links[k]
        g.append([k, v["src"], v["when"], v["url"], v["sum"]])
    for row in g.iter_rows(min_row=2):
        for cc in row:
            cc.alignment = WRAP
    style(g, [10, 36, 10, 60, 80])
    wb.save(path)


def page_data(links):
    return {"meta": {k: D[k] for k in ("title", "date", "unit")}, "params": P, "packages": D["packages"],
            "groups": D["groups"], "items": D["items"], "robots": RB, "robot_default": RDEF,
            "plan": D["plan"], "swap": D.get("swap", []), "annual": D["annual"],
            "flow": D["flow"], "tradeoffs": D["tradeoffs"], "risks": D["risks"], "checks": D["checks"],
            "throughput_note": D["throughput_note"],
            "summary": [fill(x)[2:] for x in D.get("summary_md", []) if x.startswith("- ")],
            "robot_notes": [x[2:] for x in D.get("robot_md", []) if x.startswith("- ")],
            "links": {k: {"src": v["src"], "url": v["url"], "when": v["when"]} for k, v in links.items()}}


def man(v):
    return f"{v / 10000:.2f}억" if v >= 10000 else f"{round(v):,}만"


def rng(a, b):
    return f"{a / 10000:.2f}~{b / 10000:.2f}억" if a >= 10000 and b >= 10000 else (man(a) if a == b else f"{man(a)}~{man(b)}")


def num(v):
    return f"{round(v):,}" if v >= 100 else f"{round(v, 2):g}"


def robot_price(rid=None):
    r = next((x for x in RB if x["id"] == (rid or RDEF)), None)
    return (r["lo"], r["hi"]) if r else (0, 0)


def line(it, rp):
    q = it["q"]
    if it.get("robot"):
        return rp
    if isinstance(q, list):
        return q[0] * P["md"]["v"], q[1] * P["md"]["v"]
    n = P["rooms"]["v"] if q == "rooms" else q
    return n * it["lo"], n * it["hi"]


def totals(pi, rp):
    ext, inn, rob = [0, 0], [0, 0], 0
    for it in D["items"]:
        if not it["pk"][pi]:
            continue
        a, b = line(it, rp)
        t = ext if it["pay"] == "외부" else inn
        t[0] += a; t[1] += b
        rob += 1 if it.get("robot") else 0
    c = P["cont"]["v"]
    cont = [ext[0] * c, ext[1] * c]
    tot = [ext[i] + inn[i] + cont[i] for i in (0, 1)]
    ceil = (20000 - (tot[1] - rob * rp[1] * (1 + c))) / (rob * (1 + c)) if rob else None
    return {"ext": ext, "int": inn, "cont": cont, "t": tot, "rob": rob, "ceil": ceil}


def fits(pi):
    out = []
    for x in RB:
        if x.get("pk_ok", [1] * 3)[pi] and totals(pi, (x["lo"], x["hi"]))["t"][1] < 20000:
            out.append(x.get("short", x["name"]))
    return out


def fill(s):
    rp = robot_price()
    rd = next((x for x in RB if x["id"] == RDEF), None)
    ix = {p["id"]: i for i, p in enumerate(D["packages"])}
    T = {k: totals(i, rp) for k, i in ix.items()}
    PL = {x["id"]: x for x in D["plan"]}

    def sub(m):
        k, a = m.group(1), m.group(2)
        if k == "t":
            return rng(*T[a]["t"])
        if k == "ceil":
            c = T[a]["ceil"]
            return man(int(c)) if c and c > 0 else "없음"
        if k == "fit":
            f = fits(ix[a])
            return ", ".join(f) if f else "해당 후보 없음"
        if k == "robot":
            return rd["name"] if rd else "-"
        if k == "rp":
            return rng(*rp)
        if k == "plan":
            return rng(PL[a]["lo"], PL[a]["hi"])
        if k == "intshare":
            t = T[a]
            return f"{round(t['int'][0] / t['t'][0] * 100)}~{round(t['int'][1] / t['t'][1] * 100)}%"
        raise KeyError(m.group(0))
    return re.sub(r"\{(t|ceil|fit|robot|rp|plan|intshare):?([^}]*)\}", sub, s)


def build_md(path, links):
    rp = robot_price()
    rd = next((x for x in RB if x["id"] == RDEF), None)
    T = [totals(i, rp) for i in range(len(D["packages"]))]
    A = next(x for x in D["plan"] if x["id"] == "A")
    o = [f"# {D['title']}", "",
         f"작성 {D['date']}. 단위 만원. 시술실 {P['rooms']['v']}실, 1개 층, 준비실 1곳 가정(수치 기준서로 확정). "
         "같은 내용의 계산 엑셀은 `2026-12-09-low-cost-design.xlsx`(노란 칸을 고치면 합계가 바뀜), "
         "공유용 페이지는 `html/low-cost-design/index.html`. 만드는 스크립트와 자료는 `lowcost/`.", ""]
    o += [fill(x) for x in D.get("summary_md", [])]
    o += ["", "## 묶음별 초기 투자", "",
          f"로봇 단가는 후보 '{rd['name'] if rd else '-'}'({rng(*rp)}/대) 기준. 다른 후보나 견적값은 엑셀 '설정' 시트와 페이지 계산표에서 바꾼다.", "",
          "| 묶음 | 구성 | 외부 지출 | 내부 인건비 | 예비비 | 합계 | 상한을 2억 미만에 두는 로봇 1대 최고가 |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    for p, t in zip(D["packages"], T):
        ce = "-" if t["ceil"] is None else (man(int(t["ceil"])) if t["ceil"] > 0 else "없음(로봇 값과 무관하게 넘음)")
        o.append(f"| {p['id']} {p['name']} | {p['line']} | {rng(*t['ext'])} | {rng(*t['int'])} | {rng(*t['cont'])} | **{rng(*t['t'])}** | {ce} |")
    o += ["", "비교: " + ", ".join(f"{x['name']} {rng(x['lo'], x['hi'])}" for x in D["plan"]) + " (2026-12-05 자동화 구축 계획 3.3).", ""]
    o += ["## 흐름", "", "| 단계 | 장비가 하는 일 | 사람 몫 |", "| --- | --- | --- |"]
    o += [f"| {f['st']} | {f['dev']} | {f['man']} |" for f in D["flow"]]
    o += ["", "## 항목", "", "| 구분 | 항목 | 수량 | 단가 | LC-1 | LC-2 | LC-3 | 지출 | 자료 | 근거 | 출처·메모 |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for it in D["items"]:
        q = it["q"]
        qt = f"{q[0]}~{q[1]}MD" if isinstance(q, list) else (f"{P['rooms']['v']}실" if q == "rooms" else f"{q} {it['u']}")
        if it.get("robot"):
            ut = rng(*rp)
        elif isinstance(q, list):
            ut = f"{P['md']['v']}/일"
        else:
            ut = num(it["lo"]) if it["lo"] == it["hi"] else f"{num(it['lo'])}~{num(it['hi'])}"
        pk = ["○" if x else "" for x in it["pk"]]
        o.append(f"| {GN[it['g']]} | {it['name']} | {qt} | {ut} | {pk[0]} | {pk[1]} | {pk[2]} | {it['pay']} | {it['k']} | {', '.join(it['ev'])} | {it['src']} |")
    o += ["", f"예비비는 외부 지출의 {round(P['cont']['v'] * 100)}%. 내부 인건비는 {P['md']['note']}.", ""]
    o += ["## 구축 계획 A에서 어디가 줄었나", "", "| A 항목 | A | 이 안 | 이 안 금액 | 줄어든 금액 | 남는 사람 일 |", "| --- | --- | --- | --- | --- | --- |"]
    for x in D.get("swap", []):
        o.append(f"| {x['plan']} | {rng(x['plo'], x['phi'])} | {x['now']} | {rng(x['lo'], x['hi'])} | {rng(x['plo'] - x['lo'], x['phi'] - x['hi'])} | {x['left']} |")
    o += ["", "## 로봇 후보", "", "| ID | 후보 | 종류 | 1대 가격 | 근거 | 메모 |", "| --- | --- | --- | --- | --- | --- |"]
    o += [f"| {r['id']} | {r['name']} | {r['kind']} | {rng(r['lo'], r['hi'])} | {', '.join(r.get('ev', []))} | {r.get('src', '')} |" for r in RB]
    o += ["", "후보마다 로봇 단가만 바꿔 넣은 묶음별 합계(나머지는 위 기본값). 굵은 값은 상한이 2억 미만.", "",
          "| 후보 | " + " | ".join(p["id"] for p in D["packages"]) + " |", "| --- |" + " --- |" * len(D["packages"])]
    for x in RB:
        cells = []
        for pi in range(len(D["packages"])):
            if not x.get("pk_ok", [1] * 3)[pi]:
                cells.append("해당 없음")
                continue
            tt = totals(pi, (x["lo"], x["hi"]))["t"]
            cells.append(f"**{rng(*tt)}**" if tt[1] < 20000 else rng(*tt))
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


def build_page(path, data):
    tpl = open(f"{B}/site.tpl.html", encoding="utf-8").read()
    js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    out = tpl.replace('<script type="application/json" id="data"></script>',
                      f'<script type="application/json" id="data">{js}</script>')
    assert out != tpl
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(out)


if __name__ == "__main__":
    import sys
    L = ev_links()
    out = sys.argv[1] if len(sys.argv) > 1 else DOCS
    xl = f"{out}/2026-12-09-low-cost-design.xlsx"
    build_xlsx(xl, L)
    build_md(f"{out}/2026-12-09-low-cost-design.md", L)
    pd = page_data(L)
    build_page(f"{out}/html/low-cost-design/index.html", pd)
    print("wrote", xl, "and page;", len(L), "evidence links")
