"""v5 일정(1단계 로봇 운반 먼저, 2단계 자동 출고 3개 방안 독립 진행) 기준 인력 투입·적정 비용 산정(외부 공유 가능 형식)을 만든다.

python3 docs/onepager/build_effort.py
→ docs/html/work-plan-effort/index.html
PDF: node docs/onepager/make_pdf.js work-plan-effort

데이터: effort_data.py(과업별 MD, 단가, 공휴일). 이름·공급사 이름 제외.
비용 = MD × 2026 공표 노임 × 배수(개인 전문가 계약 1.2~1.5). 하한 = MD 하한 × 1.2, 상한 = MD 상한 × 1.5,
기준값 = MD 중앙 × 1.35. 장비·제작비와 인건비 외 경비는 합계 제외.
"""
import math
from datetime import date, timedelta
from html import escape
from pathlib import Path

from effort_data import END, EXPENSES, MULT, ROLES, START, STREAMS, TASKS as ALL, workdays

OUT = Path(__file__).resolve().parents[1] / "html" / "work-plan-effort" / "index.html"
AS_OF = date(2026, 12, 15)
TASKS = ALL  # 방안 1·3 독립 진행: 모두 합산(로봇 도입·1단계 운영, 공통 OS 연동·로봇 제어는 1회)
RK = [r[0] for r in ROLES]
RATE = {r[0]: r[3] for r in ROLES}
RNAME = {r[0]: r[1] for r in ROLES}
SIDE = {r[0]: r[5] for r in ROLES}
LEAD = [r for r in RK if SIDE[r] == "총괄"]
SHORT = {"pm": "총괄", "pl": "기획·분석", "me": "기구", "fw": "펌웨어·전장", "ta": "시험 보조", "rb": "제어·연동", "sw": "OS(발주자)"}
MID = sum(MULT) / 2


def e(s):
    return escape(str(s), quote=True)


def man(won):
    """원 → '1억 2,340만' 형식(만원 반올림)."""
    m = round(won / 10000)
    eok, rest = divmod(m, 10000)
    if eok and rest:
        return f"{eok}억 {rest:,}만"
    if eok:
        return f"{eok}억"
    return f"{rest:,}만"


def cost(mds, which, side=None):
    tot = 0
    for r, (lo, hi) in mds.items():
        if side and SIDE[r] != side:
            continue
        if which == "lo":
            tot += lo * RATE[r] * MULT[0]
        elif which == "hi":
            tot += hi * RATE[r] * MULT[1]
        else:
            tot += (lo + hi) / 2 * RATE[r] * MID
    return tot


def months():
    out, m = [], date(START.year, START.month, 1)
    while m <= END:
        out.append(m)
        m = date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    return out


def mend(m):
    return date(m.year + (m.month == 12), m.month % 12 + 1, 1) - timedelta(days=1)


def monthly(tasks):
    ms = months()
    load = {r: [0.0] * len(ms) for r in RK}
    for t in tasks:
        a, b, mds = t[2], t[3], t[4]
        tot = workdays(a, b)
        for i, m in enumerate(ms):
            lo, hi = max(a, m, START), min(b, mend(m))
            if lo > hi:
                continue
            f = workdays(lo, hi) / tot
            for r, (l, h) in mds.items():
                load[r][i] += f * (l + h) / 2
    avail = [workdays(max(m, START), mend(m)) for m in ms]
    return ms, load, avail


def md_sum(tasks, r, k):
    return sum(t[4].get(r, (0, 0))[k] for t in tasks)


def totals(tasks, side=None):
    keep = [r for r in RK if side is None or next(x[5] for x in ROLES if x[0] == r) == side]
    lo = sum(md_sum(tasks, r, 0) for r in keep)
    hi = sum(md_sum(tasks, r, 1) for r in keep)
    c = {k: sum(cost({r: v for r, v in t[4].items() if r in keep}, k) for t in tasks) for k in ("lo", "mid", "hi")}
    return lo, hi, c


def table(head, rows, cls="stack"):
    th = "".join(f"<th>{e(h)}</th>" for h in head)
    body = "".join(
        "<tr>" + "".join(f'<td data-l="{e(h)}">{c}</td>' for h, c in zip(head, r)) + "</tr>" for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def sw(n):
    return f'<i class="sw" style="--c:var(--s{n})"></i>' if n else '<i class="sw" style="--c:var(--mute)"></i>'


def stream_name(n):
    return STREAMS[n - 1] if n else "공통 관리"


def stream_bars():
    rows = []
    order = [1, 2, 3, 4, 5, 0]
    data = []
    for n in order:
        ts = [t for t in TASKS if t[0] == n]
        lo = sum(cost(t[4], "lo", "총괄") for t in ts)
        hi = sum(cost(t[4], "hi", "총괄") for t in ts)
        mid = sum(cost(t[4], "mid", "총괄") for t in ts)
        mdl = sum(sum(v[0] for r, v in t[4].items() if r in LEAD) for t in ts)
        mdh = sum(sum(v[1] for r, v in t[4].items() if r in LEAD) for t in ts)
        data.append((n, lo, mid, hi, mdl, mdh))
    top = max(d[3] for d in data)
    for n, lo, mid, hi, mdl, mdh in data:
        rows.append(
            f'<li style="--c:var(--s{n})" class="{"" if n else "z"}"><span class="bn">{sw(n)}{e(stream_name(n))}</span>'
            f'<span class="bt"><i class="bm" style="width:{mid / top * 100:.1f}%"></i>'
            f'<i class="rg" style="left:{lo / top * 100:.1f}%;width:{(hi - lo) / top * 100:.1f}%"></i></span>'
            f'<span class="bv"><b>{man(mid)}</b><small>{man(lo)}~{man(hi)} · {mdl}~{mdh} MD</small></span></li>')
    return "".join(rows)


def heat():
    ms, load, avail = monthly(TASKS)
    head = "".join(f"<th>{m.month}월</th>" for m in ms)
    rows = [f'<tr class="av"><th>근무일</th>{"".join(f"<td>{a}</td>" for a in avail)}<td></td></tr>']
    for r in RK:
        cells = ""
        for i in range(len(ms)):
            v = load[r][i] / avail[i]
            over = (" ov" if v > 1.0 else "") + (" dk" if v >= 1.2 else "")
            cells += (f'<td class="hc{over}" style="--v:{min(v, 1.5) / 1.5:.3f}"><span>{v:.1f}</span></td>' if v >= 0.05
                      else '<td class="hc z"><span>·</span></td>')
        tot = sum(load[r])
        rows.append(f'<tr><th>{e(RNAME[r])}{" <small>발주자 측</small>" if r == "sw" else ""}</th>{cells}<td class="tt">{tot:.0f}</td></tr>')
    ppl = [sum(math.ceil(load[r][i] / avail[i] - 1e-9) for r in LEAD if load[r][i] / avail[i] >= 0.05) for i in range(len(ms))]
    rows.append(f'<tr class="pp"><th>총괄 측 투입 인원<small>부분 투입 포함</small></th>{"".join(f"<td><b>{n}명</b></td>" for n in ppl)}<td></td></tr>')
    return (f'<div class="tw"><table class="heat"><thead><tr><th></th>{head}<th>MD</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>'), ms, load, avail


def task_tables():
    out = []
    for n in [1, 2, 3, 4, 5, 0]:
        shown = [t for t in ALL if t[0] == n]
        ts = [t for t in TASKS if t[0] == n]
        rows = []
        for _st, name, a, b, mds, b2, alt in shown:
            cells = [f"{mds[r][0]}~{mds[r][1]}" if r in mds else "" for r in RK]
            tag = (' <em class="b2">방안 2</em>' if b2 else "") + {"A1": ' <em class="b2">방안 1</em>',
                                                                "A3": ' <em class="b2">방안 3</em>'}.get(alt, "")
            lead = cost(mds, "hi", "총괄")
            cc = f"{man(cost(mds, 'lo', '총괄'))}~{man(lead)}" if lead else ""
            if "sw" in mds:
                cc += f"<small>발주자 측 {man(cost(mds, 'lo', '발주자'))}~{man(cost(mds, 'hi', '발주자'))}</small>"
            rows.append([f"<b>{e(name)}</b>{tag}", f"{a.month}/{a.day}~{b.month}/{b.day}", *cells, cc])
        lo = sum(cost(t[4], "lo", "총괄") for t in ts)
        hi = sum(cost(t[4], "hi", "총괄") for t in ts)
        sums = [f"{md_sum(ts, r, 0)}~{md_sum(ts, r, 1)}" if md_sum(ts, r, 1) else "" for r in RK]
        rows.append(["<b>소계</b>", "", *[f"<b>{x}</b>" for x in sums], f"<b>{man(lo)}~{man(hi)}</b>"])
        head = ["과업", "기간", *[SHORT[r] for r in RK], "비용(총괄 측)"]
        out.append(f'<div class="tblk" style="--c:var(--s{n})"><h3 class="dt">{sw(n)}{e(stream_name(n))}</h3>'
                   + table(head, rows, "stack tk") + "</div>")
    return "".join(out)


def role_table():
    rows = []
    for k, name, job, rate, src, side in ROLES:
        lo, hi = md_sum(TASKS, k, 0), md_sum(TASKS, k, 1)
        rows.append([f"<b>{e(name)}</b>{' <small>발주자 측</small>' if side == '발주자' else ''}",
                     f"{e(job)}<br><small>{e(src)}</small>", f"{rate:,}원",
                     f"{round(rate * MULT[0], -3):,.0f}~{round(rate * MULT[1], -3):,.0f}원",
                     f"{lo}~{hi}", f"{man(lo * rate * MULT[0])}~{man(hi * rate * MULT[1])}",
                     man((lo + hi) / 2 * rate * MID)])
    return table(["역할", "기준 직무(출처)", "공표 노임(일)", "적용 단가(일, ×1.2~1.5)", "MD", "비용", "기준값"], rows, "stack rl")


def scenarios():
    base = TASKS
    no2 = [t for t in TASKS if not t[5]]
    rows = []
    for name, ts, note in [
        ("기준: 로봇 먼저, 3개 방안 독립 진행", base, "1단계 로봇 운반 5/24, 방안 1·3 동시 제작·설치(2단계 6/7·7/12), 방안 2 시제품·3단계"),
        ("방안 3 보류(방안 1이 범위 인수)", [t for t in TASKS if t[6] != "A3"], "방안 3 계약 이후 과업 제외, 2단계 6/7"),
        ("방안 1 보류(방안 3이 범위 인수)", [t for t in TASKS if t[6] != "A1"], "방안 1 계약 이후 과업 제외, 2단계 7/12"),
        ("방안 2 보류(2/5 구조안 확정)", no2, "방안 2 기본 설계·제작사·시제품·2호·3단계 전환 제외. 3단계 경로는 방안 1·3 인계 개조로 별도 검토"),
    ]:
        a_lo, a_hi, a_c = totals(ts, "총괄")
        b_lo, b_hi, b_c = totals(ts, "발주자")
        ms, load, avail = monthly(ts)
        pk = max(range(len(ms)), key=lambda i: load["pm"][i] / avail[i])
        peak = load["pm"][pk] / avail[pk]
        rows.append([f"<b>{e(name)}</b><br><small>{e(note)}</small>", f"{a_lo}~{a_hi} MD",
                     f"{man(a_c['lo'])}~{man(a_c['hi'])}<br><small>기준값 {man(a_c['mid'])}</small>",
                     f"{b_lo}~{b_hi} MD<br><small>{man(b_c['lo'])}~{man(b_c['hi'])}</small>",
                     f"{peak:.1f}명분({ms[pk].month}월)"])
    return table(["경우", "총괄 측 MD", "총괄 측 비용", "발주자 측 OS 연동", "자동화 총괄 월 최대 부하"], rows, "stack sc")


def expenses():
    rows = [[f"<b>{e(a)}</b>", f"{lo:,}~{hi:,}만", e(n)] for a, lo, hi, n in EXPENSES]
    lo = sum(x[1] for x in EXPENSES)
    hi = sum(x[2] for x in EXPENSES)
    rows.append(["<b>합계</b>", f"<b>{lo:,}~{hi:,}만</b>", ""])
    return table(["항목", "금액(추정)", "근거"], rows, "stack ex")


def build():
    a_lo, a_hi, a_c = totals(TASKS, "총괄")
    b_lo, b_hi, b_c = totals(TASKS, "발주자")
    pm_lo, pm_hi = md_sum(TASKS, "pm", 0), md_sum(TASKS, "pm", 1)
    heat_html, ms, load, avail = heat()
    pm_f = [load["pm"][i] / avail[i] for i in range(len(ms))]
    peak_i = max(range(len(ms)), key=lambda i: pm_f[i])
    ppl = [sum(math.ceil(load[r][i] / avail[i] - 1e-9) for r in LEAD if load[r][i] / avail[i] >= 0.05) for i in range(len(ms))]
    over = [f"{RNAME[r]} {ms[i].month}월 {load[r][i] / avail[i]:.1f}" for r in LEAD for i in range(len(ms)) if load[r][i] / avail[i] > 1.0]
    alt1 = totals([t for t in ALL if t[6] != "A3"], "총괄")
    alt3 = totals([t for t in ALL if t[6] != "A1"], "총괄")
    no2 = [t for t in TASKS if not t[5]]
    n_lo, n_hi, n_c = totals(no2, "총괄")
    facts = [
        ("산정 범위", "작업 계획 5개 업무의 총괄 측 팀: 자동화 총괄, 기획·분석 지원, 기구 설계, 장치 펌웨어·전장, 시험·측정·자료 보조, 제어·연동 SW. 발주자 측 OS 연동 개발 별도 표기"),
        ("인력 투입", "일정은 외부 요인(공급사, 휴일, 인증 기간, 시제품 제작, 로봇 납품) 기준. 역할별 월 부하 1.0명분 초과 시 인원 추가"),
        ("단가 기준", "2026 공표 노임(일) × 1.2~1.5(개인 전문가 계약). 하한 = MD 하한 × 1.2, 상한 = MD 상한 × 1.5"),
        ("진행 방식", f"1단계 로봇 운반(5/24) 먼저, 2단계 방안 1·3 독립 진행, 모두 합산(로봇·OS 연동은 공통 1회). 방안 3 보류 시 기준값 {man(alt1[2]['mid'])}, 방안 1 보류 시 {man(alt3[2]['mid'])}"),
        ("합계 제외", "장비·제작·양산비와 로봇 임대·유지비(견적, 비용 상한으로 관리), 인건비 외 경비(별도 참고), 원내 협조 시간"),
        ("기간", "2026-12-16~2027-11-30, 근무일 기준(공휴일·대체공휴일 제외)"),
    ]
    figs = [
        (f"{a_lo}~{a_hi}", "총괄 측 투입 MD", f"발주자 측 OS 연동 {b_lo}~{b_hi} MD 별도"),
        (man(a_c["mid"]), "총괄 측 적정 비용(기준값)", f"{man(a_c['lo'])}~{man(a_c['hi'])}"),
        (f"{max(ppl)}명", "총괄 측 최대 투입 인원", f"{'·'.join(f'{ms[i].month}월' for i in range(len(ms)) if ppl[i] == max(ppl))}, 부분 투입 포함"),
        (f"{pm_f[peak_i]:.1f}명분", f"자동화 총괄 월 최대 부하({ms[peak_i].month}월)", f"자동화 총괄 {pm_lo}~{pm_hi} MD"),
    ]
    html = TEMPLATE
    for k, v in {
        "{{AS_OF}}": f"{AS_OF.year}-{AS_OF.month:02d}-{AS_OF.day:02d}",
        "{{FACTS}}": "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in facts),
        "{{FIGS}}": "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span><small>{e(c)}</small></li>" for a, b, c in figs),
        "{{BARS}}": stream_bars(),
        "{{HEAT}}": heat_html,
        "{{OVER}}": ", ".join(over) or "없음",
        "{{PMPEAK}}": f"{pm_f[peak_i]:.1f}명분({ms[peak_i].month}월)",
        "{{PPL}}": f"{min(ppl)}~{max(ppl)}명",
        "{{TASKS}}": task_tables(),
        "{{ROLES}}": role_table(),
        "{{SCEN}}": scenarios(),
        "{{EXP}}": expenses(),
        "{{ATOT}}": f"{man(a_c['lo'])}~{man(a_c['hi'])}",
        "{{SAVE}}": man(a_c["mid"] - n_c["mid"]),
        "{{ALT1}}": man(a_c["mid"] - alt1[2]["mid"]),
        "{{ALT3}}": man(a_c["mid"] - alt3[2]["mid"]),
    }.items():
        html = html.replace(k, v)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(OUT, len(html))
    print(f"총괄 측 {a_lo}~{a_hi} MD, {man(a_c['lo'])}~{man(a_c['hi'])} (기준 {man(a_c['mid'])})")
    print(f"발주자 측 {b_lo}~{b_hi} MD, {man(b_c['lo'])}~{man(b_c['hi'])}")
    print("총괄 월별", " ".join(f"{m.month}:{f:.2f}" for m, f in zip(ms, pm_f)))
    print("투입 인원", " ".join(f"{m.month}:{n}" for m, n in zip(ms, ppl)))
    print("1.0 초과", over, "방안 3 보류 시 기준", man(alt1[2]["mid"]), "방안 1 보류 시 기준", man(alt3[2]["mid"]))
    print(f"방안 2 보류 시 총괄 측 {n_lo}~{n_hi} MD, 기준 {man(n_c['mid'])}")


TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>배송 자동화 인력·비용 산정</title>
<meta name="claude:search" content="의원 물품 배송 자동화 작업 계획 일정 기준 인력 투입과 적정 비용 산정(개조식). 업무별 비용 막대(기준값과 하한~상한 범위), 역할×월 투입 명분 열지도(1.0명분 초과 역할 인원 추가, 월별 투입 인원), 업무별 과업 표(역할별 MD와 비용, 1단계 로봇 운반 먼저·2단계 자동 출고 방안별 진행), 역할별 공표 노임과 적용 단가, 방안 1·3 보류·방안 2 보류 경우 비교, 인건비 외 경비 참고, 산정 전제와 근거. 흰 바탕, 세리프 제목, 업무별 색, A4 가로 PDF.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Libre+Caslon+Text:wght@400;700&family=Noto+Serif+KR:wght@600;700&family=Inter:wght@400;600;700&family=Noto+Sans+KR:wght@400;500;700&display=swap">
<style>
:root{color-scheme:light dark;
--bg:light-dark(#fff,#0d1416);--ink:light-dark(#14161a,#e6ecec);--mute:light-dark(#596068,#9aa7a9);--rule:light-dark(#d9dde0,#29373a);--soft:light-dark(#f4f6f7,#132022);--teal:light-dark(#0b5d63,#5cb7bc);--heat:light-dark(#0b5d63,#3fa3a9);
--s1:light-dark(#257de0,#338ced);--s2:light-dark(#f47230,#e76624);--s3:light-dark(#00b894,#00a888);--s4:light-dark(#f2a600,#d28e05);--s5:light-dark(#ee7fac,#e24d8b);
--hd:"Libre Caslon Text","Noto Serif KR",serif}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:60px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,"Noto Sans KR",sans-serif;word-break:keep-all;overflow-wrap:anywhere;overflow-x:clip}
.band{padding-block:clamp(28px,4vw,56px);padding-inline:max(5vw,16px)}
.in{max-width:1240px;margin:0 auto}
h1,h2,h3{font-family:var(--hd);font-weight:700;line-height:1.2;margin:0}
h1{font-size:clamp(32px,4.6vw,48px);line-height:1.1}
h2{font-size:clamp(24px,3vw,32px);margin-bottom:18px}
h3{font-size:20px}
ul,ol{margin:0;padding:0;list-style:none}
small{font-size:13px;color:var(--mute)}
.sw{display:inline-block;flex:none;width:14px;height:14px;border-radius:3px;background:var(--c);margin-right:8px;vertical-align:-1px}
.top{border-top:6px solid var(--ink)}
.kick{font-weight:600;font-size:14px;color:var(--mute);margin:0 0 10px}
.facts{margin:22px 0 0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 36px;border-top:1px solid var(--rule)}
.facts li{display:grid;grid-template-columns:7rem minmax(0,1fr);gap:14px;font-size:16px;padding:9px 0;border-bottom:1px solid var(--rule)}
.figs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0 18px;margin:28px 0 0}
.figs li{padding:12px 0 0;border-top:2px solid var(--ink)}
.figs b{display:block;font-family:var(--hd);font-size:clamp(26px,3.2vw,38px);line-height:1.15}
.figs span{display:block;font-weight:700;margin-top:6px}
.figs small{display:block;font-size:14px}
.h2s{font-size:22px;margin:38px 0 6px}
.lg{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13.5px;color:var(--mute);margin:0 0 12px}
.lg span{display:inline-flex;align-items:center;gap:6px}
.lg i.b{display:inline-block;width:24px;height:12px;border-radius:3px}
.bars li{display:grid;grid-template-columns:13rem minmax(0,1fr) 15rem;gap:14px;align-items:center;padding:9px 0;border-bottom:1px solid var(--rule)}
.bn{display:flex;align-items:center;font-weight:700;font-size:15px}
.bt{position:relative;height:22px}
.bm{position:absolute;left:0;top:0;bottom:0;background:var(--c);border-radius:0 4px 4px 0}
.rg{position:absolute;top:50%;height:2px;background:var(--ink);transform:translateY(-50%)}
.rg::before,.rg::after{content:"";position:absolute;top:-6px;width:2px;height:14px;background:var(--ink)}
.rg::before{left:0}.rg::after{right:0}
.bv b{display:block;font-size:16px}.bv small{display:block}
.z .bm{background:var(--mute)}
.toc{position:sticky;top:0;z-index:5;background:var(--bg);border-block:1px solid var(--rule);padding-inline:max(5vw,16px)}
.scroll{display:flex;gap:4px;overflow-x:auto;padding-block:6px;max-width:1240px;margin:0 auto}
.scroll a{flex:none;color:inherit;text-decoration:none;font-size:14px;font-weight:600;padding:8px 12px;border-radius:6px}
.scroll a:hover,.scroll a:focus-visible{background:var(--soft)}
.alt{background:var(--soft)}
.tw{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:14.5px}
th{text-align:left;font-size:13px;color:var(--mute);font-weight:700;padding:8px 12px 6px 0;border-bottom:2px solid var(--ink)}
td{padding:8px 12px 8px 0;border-bottom:1px solid var(--rule);vertical-align:top}
.heat{min-width:880px;font-variant-numeric:tabular-nums}
.heat th,.heat td{text-align:center;padding:6px 3px}
.heat tbody th{text-align:left;color:var(--ink);font-size:14px;border-bottom:1px solid var(--rule);white-space:nowrap;padding-right:10px}
.heat tbody th small{display:block;font-weight:400}
.heat .av td,.heat .av th{color:var(--mute);font-size:13px;font-weight:400}
.hc span{display:block;padding:7px 0;border-radius:4px;background:color-mix(in srgb,var(--heat) calc(var(--v) * 85%),var(--bg));font-weight:600;font-size:14px}
.hc span{color:var(--ink)}
.hc.dk span{color:var(--bg)}
.hc.ov span{box-shadow:inset 0 0 0 2.5px var(--ink);font-weight:700}
.hc.z span{color:var(--mute);background:none}
.heat .tt{font-weight:700}
.tk td:not(:first-child){white-space:nowrap}.tk td small{display:block;color:var(--mute)}
.heat .pp th,.heat .pp td{border-top:2px solid var(--ink);font-size:14px}.heat .pp th small{color:var(--mute)}
.call{margin:16px 0 0;padding:14px 18px;border:2px solid var(--ink);border-radius:8px;font-size:16px}
.call li{padding:3px 0 3px 18px;position:relative}.call li::before{content:"";position:absolute;left:2px;top:13px;width:7px;height:7px;background:var(--ink);border-radius:1px}
.tblk{margin-top:28px}.tblk:first-of-type{margin-top:0}
.dt{display:flex;align-items:center;font-size:19px;margin:0 0 6px}
.tk{font-variant-numeric:tabular-nums}
.tk td:nth-child(n+3):nth-child(-n+7),.tk th:nth-child(n+3):nth-child(-n+7){text-align:center;white-space:nowrap}
.tk td:nth-child(2){white-space:nowrap}
.tk td:last-child,.tk th:last-child{text-align:right;white-space:nowrap;padding-right:0}
.tk tr:last-child td{border-bottom:2px solid var(--ink)}
.b2{font-style:normal;font-size:13px;font-weight:700;padding:1px 6px;border-radius:4px;box-shadow:inset 0 0 0 1px var(--mute);color:var(--mute);margin-left:4px;white-space:nowrap}
.rl td:nth-child(n+3),.rl th:nth-child(n+3){text-align:right;white-space:nowrap}
.rl td:last-child{font-weight:700}
ul.bl li{position:relative;padding:7px 0 7px 20px;border-bottom:1px solid var(--rule)}
ul.bl li::before{content:"";position:absolute;left:2px;top:16px;width:8px;height:8px;background:var(--teal);border-radius:2px}
.src li{font-size:14px;padding:4px 0}
.src a{color:var(--teal)}
@media screen and (max-width:900px){.facts{grid-template-columns:minmax(0,1fr);gap:0}.figs{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}.bars li{grid-template-columns:minmax(0,1fr) 11rem}.bars .bt{grid-column:1/-1;grid-row:2}}
@media screen and (max-width:600px){.facts li{grid-template-columns:minmax(0,1fr);gap:0}table{font-size:14px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--rule)}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:7em;text-align:start!important;width:auto!important;white-space:normal!important}.stack td::before{content:attr(data-l);float:inline-start;width:6.5em;margin-inline-start:-7em;color:var(--mute);font-size:13px}.stack td:empty{display:none}}
@page{size:A4 landscape;margin:9mm 10mm}
@media print{
:root{color-scheme:light}
body{-webkit-print-color-adjust:exact;print-color-adjust:exact}
.band{padding:0}.alt{background:none}.toc{display:none}
#month{break-before:page}#tasks{padding-top:26px}#basis{break-before:page;padding-top:0}
#roles{padding-top:28px}.src li{font-size:13px;padding:1px 0}
.tblk,tr,.bars li,.call,.figs{break-inside:avoid}
.dt{break-after:avoid}
.heat{min-width:0}
.heat th,.heat td{padding-block:3px}h2,.h2s{break-after:avoid}
.facts li{padding:6px 0;font-size:15px}.figs{margin-top:18px}.h2s{margin-top:24px}
.bars li{padding:3px 0}
td{padding:5px 12px 5px 0}th{padding:6px 12px 4px 0}
ul.bl li{padding:3px 0 3px 20px}ul.bl li::before{top:11px}
.tblk{margin-top:20px}
}
</style></head>
<body>
<main>
<header class="band top"><div class="in">
<p class="kick">작업 계획 일정 기준 인력 투입·적정 비용 산정 · {{AS_OF}} 기준</p>
<h1>배송 자동화 인력 투입과 적정 비용</h1>
<ul class="facts">{{FACTS}}</ul>
<ul class="figs">{{FIGS}}</ul>
<h2 class="h2s">업무별 적정 비용: 총괄 측 합계 {{ATOT}}</h2>
<div class="lg"><span><i class="b" style="background:var(--mute)"></i>막대: 기준값(MD 중앙 × 1.35)</span><span><i class="b" style="height:2px;background:var(--ink)"></i>선: 하한~상한</span></div>
<ul class="bars">{{BARS}}</ul>
</div></header>

<nav class="toc"><div class="scroll"><a href="#month">월별 투입</a><a href="#tasks">과업별 투입</a><a href="#scen">경우 비교</a><a href="#roles">역할별 단가·합계</a><a href="#basis">경비·전제·근거</a></div></nav>

<section class="band alt" id="month"><div class="in">
<h2>월별 투입: 역할별 월 부하 1.0명분 이내, 총괄 측 {{PPL}}</h2>
<div class="lg"><span><i class="b" style="background:color-mix(in srgb,var(--heat) 30%,var(--bg))"></i>낮음</span><span><i class="b" style="background:var(--heat)"></i>높음(명분 = 월 MD ÷ 근무일)</span><span><i class="b" style="box-shadow:inset 0 0 0 2.5px var(--ink)"></i>1.0명분 초과: 인원 추가</span></div>
{{HEAT}}
<ul class="call">
<li><b>인력 투입 원칙:</b> 일정은 외부 요인(공급사 회신·출하, 설·춘절, 인증 처리 기간, 시제품 제작 기간, 로봇 납품) 기준, 역할별 월 부하 1.0명분 초과 시 인원 추가</li>
<li><b>자동화 총괄:</b> 결정·협의·설계 검토 중심, 월 최대 {{PMPEAK}}. 비용 상한·가격 모델·계약 조건·단계적 적용 안 초안은 기획·분석 지원, 설계 실무는 기구 설계·장치 펌웨어·전장</li>
<li><b>1.0명분 초과 역할:</b> {{OVER}} → 3월 기구 설계 2명(방안 1 개조 상세 설계 3/15~3/26, 방안 2 기본 설계와 겹침), 4~6월 제어·연동 SW 개발자 2명(공통 OS 연동·로봇 제어 3/29~6/18, 방안 1 출고 장치 연동 3/29~5/7, 방안 3 출고 장치 연동 4/19~6/11, 로봇 설정·시범 4/5~6/18)</li>
<li><b>3월 집중:</b> 로봇·방안별 선정(3/15·3/19)·계약(3/19·3/31)·상세 설계 착수가 겹침. 산정·계약 문서 실무는 기획·분석 지원, 자동화 총괄은 결정·협상 중심</li>
</ul>
<h3 class="h2s" id="scen">경우 비교: 방안 3 보류 시 기준값 {{ALT1}}, 방안 1 보류 시 {{ALT3}}, 방안 2 보류 시 {{SAVE}} 감소</h3>
{{SCEN}}
</div></section>

<section class="band" id="tasks"><div class="in">
<h2>과업별 투입: 역할별 MD(하한~상한)와 비용</h2>
{{TASKS}}
</div></section>

<section class="band alt" id="roles"><div class="in">
<h2>역할별 단가와 합계</h2>
{{ROLES}}
</div></section>

<section class="band" id="basis"><div class="in">
<h2>인건비 외 과업 경비(참고, 합계 제외)</h2>
{{EXP}}
<h3 class="h2s">산정 전제와 한계</h3>
<ul class="bl">
<li>노임: 2026 공표값 적용. 2027 적용 SW기술자 평균임금은 12월 하순 공표 예정(2026 적용분은 전년 대비 4.7% 상승), 공표 후 갱신</li>
<li>엔지니어링 노임(기구 설계, 시험 보조): 2026 적용 등급별 단가의 2차 자료(건설부문 표기). 원문 확인 필요</li>
<li>배수 1.2~1.5: 개인 전문가 계약 기준(경비·비가동·사업 위험). 업체 외주 시 제경비·기술료 가산으로 상승(SW 제경비율 2022 개정 시 30%P 상향)</li>
<li>MD: 과업 범위·기간 기준 추정. 공급사 회신·샘플 결과·방안별 개념 확정(1/22·1/29·2/5)·로봇·방안별 선정(3/15·3/19)에 따라 조정</li>
<li>진행 방식: 로봇 먼저(선정 3/15, 납품 ~4/16, 시범 5/6~5/21, 1단계 로봇 운반 5/24 전 범위, OS 연동 없음), 방안 1·3 독립 진행(2단계 6/7·7/12, 자동 호출 연동 7/12·8/17), 모두 합산. OS 연동·로봇 제어·운영 구조는 1회 개발 후 방안 3 재사용. 공급사·제작사 인력은 견적에 포함</li>
<li>기획·분석 지원: KOSA 업무분석가 노임 기준. 비용 상한·가격 모델·계약 조건·단계적 적용 안·운영 절차서 초안, 공급사 질의·인증 서류 관리</li>
<li>제어·연동 SW: 구조 설계(1/4~1/29) → 공통 상세 설계(3/15~3/26, 방안 1 출고 장치 명세 포함) → OS 연동 API·방안 1 출고 장치 연동(3/29~5/7), 로봇 제어 연동(3/29~6/18, 4월 납품 로봇으로 시험) → 방안 3 출고 장치 명세(~4/16)·연동(4/19~6/11) → 통합 시험(방안 1 5/24~7/9, 방안 3 6/28~8/13). 출고 장치 통신 규격·로봇 관제 API 문서 제공 전제. 미제공·공급사 커스텀 개발 시 공급사 견적으로 이동 또는 MD 증가</li>
<li>OS 측 연동(발주자 측): 의원 운영 시스템(OS)의 주문 전달·완료 수신·배송 상태 표시, 연동 명세 검토, 통합 시험 참여. 발주자 내부 수행 시 내부 인건비, 외주 시 동일 단가 기준</li>
<li>원내 협조 시간(실측 기록, 시범 운영, 교육 수강) 제외</li>
</ul>
<h3 class="h2s">근거</h3>
<ul class="src">
<li>2026년 적용 SW기술자 평균임금 공표(한국인공지능·소프트웨어산업협회, 2025-12-19): <a href="https://www.sw.or.kr/site/sw/ex/board/View.do?cbIdx=304&amp;bcIdx=64717">sw.or.kr</a></li>
<li>2026년 엔지니어링 등급별 노임단가(2차 자료): <a href="https://yellowit.co.kr/%EC%A7%81%EC%9E%A5%EC%9D%B8-%EC%97%B0%EB%A7%90%EC%A0%95%EC%82%B0-%EA%B5%AD%EB%AF%BC%EB%82%B4%EC%9D%BC%EB%B0%B0%EC%9B%80%EC%B9%B4%EB%93%9C-%EB%85%B8%EB%8F%99%EB%B2%95/2026%EB%85%84-%ED%95%98%EB%B0%98%EA%B8%B0-%EC%A0%95%EB%B6%80-%EB%85%B8%EC%9E%84%EB%8B%A8%EA%B0%80%ED%91%9C-%EC%B4%9D%EC%A0%95%EB%A6%AC%EF%BD%9C%EA%B1%B4%EC%84%A4%C2%B7%EC%A0%9C%EC%A1%B0%C2%B7%EC%A0%84%EA%B8%B0%C2%B7%ED%86%B5%EC%8B%A0%C2%B7%EC%97%94%EC%A7%80%EB%8B%88%EC%96%B4%EB%A7%81-%EC%A7%81%EC%A2%85-%EA%B2%80%EC%83%89/">yellowit.co.kr</a></li>
<li>SW사업 대가산정 가이드 제경비율 상향(전자신문, 2022-03-15): <a href="https://www.etnews.com/20220315000210">etnews.com</a></li>
<li>적합성평가 시험 처리기간(접수 후 45일 이내): <a href="https://ktc.re.kr/web_united/task/task.asp?pagen=1793">ktc.re.kr</a></li>
<li>2027 설 연휴(2/6~2/9): <a href="https://www.topstarnews.net/news/articleView.html?idxno=16291365">topstarnews.net</a>, 2027 춘절(공식 2/5~2/13): <a href="https://statrys.com/blog/china-holidays">statrys.com</a></li>
</ul>
</div></section>
</main>
</body>
</html>
"""

if __name__ == "__main__":
    build()
