"""배송 자동화 작업 계획 한 장 요약(외부 공유용)을 만든다.

python3 docs/onepager/build_brief.py
→ docs/html/work-plan-brief/index.html
PDF: node docs/onepager/make_pdf.js (A4 가로 1쪽)

외부 공유용이라 사람·의원 이름, 비용 숫자, 공급사 이름은 넣지 않는다.
작성 기준: 개조식·명사형 종결, 문서 자체를 설명하는 문장 없음, 작성자 관점 표현 없음, 내부 용어 대신 독자가 아는 말.
"""
from datetime import date
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "html" / "work-plan-brief" / "index.html"
AS_OF = date(2026, 12, 15)
T0, T1 = date(2026, 12, 15), date(2027, 9, 30)
TOTAL = (T1 - T0).days + 1
D = date


def e(s):
    return escape(s, quote=True)


def pct(d):
    return (d - T0).days / TOTAL * 100


GOAL = [
    ("보충", "사람", "물품 대량 보충만 수행"),
    ("선별·인계", "출고 장치", "시술별 물품 자동 선별 후 로봇 인계"),
    ("배송·복귀", "로봇", "시술실 하차 후 복귀, 반복"),
]

FACTS = [
    ("현재 단계", "개념 설계(요구 정의 대부분 완료)"),
    ("미확정", "출고 장치·로봇 기종, 적용 범위, 비용"),
    ("핵심 과제", "비용 상한 내 개념 설계, 장치→로봇 무인 인계"),
]

STAGES = [("요구 정의", "대부분 완료", "done"), ("개념 설계", "현재", "now"), ("협력사 선정", "2월", ""), ("제작", "3~7월", ""), ("단계적 적용", "방안별 5월~", "")]

DIRS = [
    ("1", "기존 제품 소폭 커스텀", "기성 출고 장치·로봇 구매 후 배출구·주문 연동·도킹만 개조", "일정 유리 / 공급사 개조 수용 여부가 관건"),
    ("2", "독자 설계·제작", "사물함·자판기형 출고 장치 설계·제작, 로봇 도킹 일체 설계", "무인 인계에 가장 근접 / 최장 기간, 품질 책임 부담"),
    ("3", "중국 제품 + 인증", "해외 기성품 도입 후 국내 인증 취득·설치", "선택 폭 넓음 / 인증 기간·국내 AS가 관건"),
]

WORK = [
    ("제품 제작", "방안별 설계 → 협력사 협의·선정 → 제작, 샘플·데모 배출 시험, 독자 설계 시제품 판정"),
    ("단계적 적용", "개원 시 수동 운영 → 자동 출고(1단계) → 로봇 운반(2단계) → 완전 자동(3단계) 순 전환. 방안별 개시 시점 상이, 장애 시 수동 복귀 절차 수립"),
    ("사업화", "효과·지출 상한 설정 → 5년 총비용 기준 제품 최종 선정, 공급·설치·운영·AS 구조 및 프로세스 설계"),
    ("공통 기반", "도면 확정 전 공간 요건 반영(문턱, 통로·문 폭, 전원, Wi-Fi, 설치 공간), 3개 방안 공통 인터페이스(트레이·도킹·명령) 정의, 의원 운영 시스템 주문·완료 연동 설계"),
]

HARD = [
    ("장치→로봇 무인 인계 사례 부재", "출고 장치에서 로봇으로 사람 없이 물품을 넘기는 상용 사례 미확인(전 방안). 완전 자동의 핵심 과제, 해결 전까지 건당 1회 수작업 잔존"),
    ("의료 키팅용 기성품 부재", "기성 자판기·불출기는 결제 후 단품 배출 구조. 시술별 다품목 선별에 개조 또는 독자 설계 필요, 품목 형상·크기 상이"),
    ("현 시점 비용 산정 불가", "설계 미완료, 적용 범위·예산 상한·효과 실측 부재. 공통 비용 항목 선확정, 비용 상한은 개원 4주 실측 후 확정(2/24)"),
    ("개원 시점 자동화 불가", "설계·제작·인증 기간상 개원은 수동 운영. 자동 출고 개시는 방안 1 선정 시 5월, 방안 3 선정 시 6월"),
    ("3개 방안 병행 부담", "설계·협력사 협의 동시 진행. 공통 인터페이스·비용 항목으로 통합 관리, 1/29 판정으로 범위 축소"),
    ("인증·규제 미확인", "수입품 전파·전기 인증 기간, 장치의 의료기기 해당 여부, 전문의약품·마약류 보관 기준 미확인. 해당 품목은 자동 출고 대상에서 제외"),
    ("공급·AS 중단 위험", "단종, 해외 AS 지연, 제작사 의존. 계약 시 부품 공급 기간·고장 대응 시간 명시 필요"),
    ("도면 확정 전 공간 반영 필요", "12/20경 도면 확정 전 통로·전원·설치 공간 미반영 시 재공사 발생"),
]

# 일정: 이름, 보조 이름, [(시작, 끝, 막대 글, 종류)]. 종류: "" 설계·선정·제작, "k" 자동화 가동, "o" 수동 운영, "d" 조건부
TL = [
    ("방안 1", "커스텀", [(D(2026, 12, 16), D(2027, 1, 22), "설계", ""), (D(2027, 1, 23), D(2027, 2, 26), "공급사 협의·선정", ""),
                       (D(2027, 3, 2), D(2027, 4, 30), "개조 제작·설치", ""), (D(2027, 5, 1), D(2027, 5, 31), "1단계 자동 출고", "k"),
                       (D(2027, 6, 1), D(2027, 9, 30), "2단계 로봇 운반(인계 개조 시 3단계)", "k")]),
    ("방안 3", "중국+인증", [(D(2026, 12, 16), D(2027, 1, 15), "설계·인증 경로", ""), (D(2027, 1, 16), D(2027, 2, 26), "샘플 시험·선정", ""),
                        (D(2027, 3, 2), D(2027, 5, 31), "양산·인증·통관·설치", ""), (D(2027, 6, 1), D(2027, 6, 30), "1단계 자동 출고", "k"),
                        (D(2027, 7, 1), D(2027, 9, 30), "2단계 로봇 운반(인계 개조 시 3단계)", "k")]),
    ("방안 2", "독자 설계", [(D(2026, 12, 16), D(2027, 3, 12), "설계·제작사 선정", ""), (D(2027, 3, 15), D(2027, 4, 30), "시제품 1호", ""),
                        (D(2027, 5, 3), D(2027, 5, 28), "시험·판정", ""), (D(2027, 6, 1), D(2027, 7, 30), "2호·인증·현장 설치", ""),
                        (D(2027, 8, 2), D(2027, 9, 30), "3단계 완전 자동(판정 통과 시)", "d")]),
    ("개원 운영", "", [(D(2027, 1, 15), D(2027, 4, 30), "0단계 수동 운영", "o"), (D(2027, 5, 1), D(2027, 5, 31), "방안 3 선정 시 연장", "d")]),
    ("사업화", "", [(D(2027, 1, 4), D(2027, 2, 26), "비용 상한·제품 선정", ""), (D(2027, 3, 1), D(2027, 4, 30), "공급·설치·운영 구조", ""),
                 (D(2027, 6, 1), D(2027, 7, 30), "3단계 제품 선정", "")]),
]

MILES = [
    (D(2026, 12, 20), "도면 확정"), (D(2027, 1, 15), "개원"), (D(2027, 1, 29), "개념 판정"),
    (D(2027, 2, 26), "제품 선정"), (D(2027, 5, 28), "시제품 판정"), (D(2027, 7, 30), "3단계 선정"),
]

COND = [
    ("1·2단계", "2/26 방안 1·3 중 1개 선정. 자동 출고 개시: 방안 1은 5월, 방안 3은 6월(인증 기간에 따라 지연 가능). 방안 1·3 모두 불가 시 8월까지 수동 운영"),
    ("3단계", "5/28 시제품 판정 통과 시 방안 2로 8월 개시, 또는 방안 1·3의 인계 개조 시 개시"),
]

NOW = [("12/18", "도면 대조·공간 반영 요청"), ("12/22", "공급사 질의 발송"), ("1/8", "공통 인터페이스·비용 항목 확정"), ("1/22", "방안별 개념안 3건")]


def timeline():
    months = []
    m = D(2027, 1, 1)
    while m <= T1:
        months.append(m)
        m = D(m.year + (m.month == 12), m.month % 12 + 1, 1)
    grid = "".join(f'<i class="vl" style="left:{pct(d):.2f}%"></i>' for d in months)
    keys = "".join(f'<i class="vl key" style="left:{pct(d):.2f}%"></i>' for d, _ in MILES)
    head = '<div class="tr th"><div class="tl"></div><div class="tk"><span class="mo" style="left:0">12월</span>'
    head += "".join(f'<span class="mo" style="left:{pct(d):.2f}%">{d.month}월</span>' for d in months) + "</div></div>"
    rows = [head]
    for name, sub, bars in TL:
        bs = ""
        for s, t, lab, kind in bars:
            left, width = pct(s), pct(t) - pct(s) + 100 / TOTAL
            bs += f'<b class="bar {kind}" style="left:{left:.2f}%;width:{width:.2f}%" title="{e(lab)}">{e(lab)}</b>'
        lab = f"{e(name)}<small>{e(sub)}</small>" if sub else e(name)
        rows.append(f'<div class="tr"><div class="tl">{lab}</div><div class="tk">{grid}{keys}{bs}</div></div>')
    ms = "".join(
        f'<span class="ms{" r" if i == len(MILES) - 1 else ""}" style="left:{pct(d):.2f}%"><i></i><em>{d.month}/{d.day}</em>{e(t)}</span>'
        for i, (d, t) in enumerate(MILES)
    )
    rows.append(f'<div class="tr tm"><div class="tl">판정 시점</div><div class="tk">{ms}</div></div>')
    return "".join(rows)


def build():
    goal = "".join(f"<li><span>{i + 1} {e(a)} · {e(who)}</span>{e(g)}</li>" for i, (a, who, g) in enumerate(GOAL))
    facts = "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in FACTS)
    cond = "".join(f"<li><b>{e(a)}</b>{e(b)}</li>" for a, b in COND)
    stages = "".join(f'<li class="{c}"><b>{e(a)}</b><span>{e(b)}</span></li>' for a, b, c in STAGES)
    dirs = "".join(
        f'<li><b>방안 {n} {e(name)}</b><span>{e(what)}<small>{e(note)}</small></span></li>' for n, name, what, note in DIRS
    )
    work = "".join(f'<li><b>{e(a)}</b> {e(b)}</li>' for a, b in WORK)
    hard = "".join(f'<li><b>{e(a)}</b><span>{e(b)}</span></li>' for a, b in HARD)
    now = "".join(f'<li><em>{e(d)}</em>{e(t)}</li>' for d, t in NOW)
    html = TEMPLATE
    for k, v in {
        "{{AS_OF}}": f"{AS_OF.year}-{AS_OF.month:02d}-{AS_OF.day:02d}",
        "{{GOAL}}": goal, "{{FACTS}}": facts, "{{COND}}": cond, "{{STAGES}}": stages, "{{DIRS}}": dirs, "{{WORK}}": work,
        "{{HARD}}": hard, "{{TIMELINE}}": timeline(), "{{NOW}}": now,
    }.items():
        html = html.replace(k, v)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(OUT, len(html))


TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>배송 자동화 작업 계획 요약</title>
<meta name="claude:search" content="의원 물품 배송 자동화 작업 계획 한 장 요약(개조식). 목표 구조(보충은 사람, 선별·인계는 출고 장치, 배송·복귀는 로봇), 진행 단계(개념 설계), 업무 범위(3개 방안 개념 설계, 제품 제작, 단계적 적용, 사업화, 공통 기반), 주요 난관 8가지, 방안별 2026년 12월부터 2027년 9월까지 진행 일정과 판정 시점. 민트 색 머리, 2단 본문, 간트형 일정. A4 가로 1쪽 PDF로 인쇄된다.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Noto+Sans+KR:wght@400;500;700&display=swap">
<style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#0b0b0b);--ink:light-dark(#111,#f1f1f1);--mute:light-dark(#555,#a8a8a8);--line:light-dark(#e2e2e2,#2b2b2b);--soft:light-dark(#f3f3f3,#171717);--mint:#b8f5d0;--field:light-dark(#b8f5d0,#0f1a14);--hd:"Space Grotesk","Noto Sans KR",sans-serif}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 "Noto Sans KR",sans-serif;word-break:keep-all;overflow-wrap:anywhere}
.sheet{max-width:1180px;margin:0 auto;padding:28px 28px 32px}
h1,h2,h3{font-family:var(--hd);letter-spacing:-.01em;margin:0}
ul,ol{margin:0;padding:0;list-style:none}
.top{background:var(--field);border-radius:10px;padding:20px 22px;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.12fr);gap:22px;align-items:start}
.kick{font-size:12.5px;font-weight:700;margin:0 0 4px}
h1{font-size:30px;line-height:1.2}
.facts{display:grid;grid-template-columns:auto minmax(0,1fr);gap:3px 12px;margin:10px 0 0;font-size:14px}
.facts dt{font-weight:700}.facts dd{margin:0}
.goal h2,.stg h2{font-size:12.5px;margin:0 0 6px;font-family:inherit}
.goal ol{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
.goal li{border:1.5px solid var(--ink);border-radius:6px;padding:7px 9px;font-size:13.5px;line-height:1.4;font-weight:500;background:var(--bg)}
.goal li span{display:block;font-family:var(--hd);font-weight:700;font-size:13px}
.stg{margin-top:10px}
.stg ol{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:4px}
.stg li{padding:5px 7px;border-radius:5px;font-size:12.5px;line-height:1.3;border:1px solid color-mix(in srgb,var(--ink) 30%,transparent)}
.stg li b{display:block;font-size:13px}.stg li span{font-size:11.5px}
.stg li.done{opacity:.6}
.stg li.now{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:26px;margin-top:20px}
h2.sec{font-size:18px;padding-bottom:6px;border-bottom:2px solid var(--ink);margin-bottom:10px}
h2.sec small{font-family:"Noto Sans KR",sans-serif;font-weight:400;font-size:12.5px;color:var(--mute);margin-left:8px}
.sub{font-size:13.5px;margin:0 0 6px}
.dirs li{display:grid;grid-template-columns:9.4em minmax(0,1fr);gap:8px;padding:5px 0;border-bottom:1px solid var(--line);font-size:13.5px;line-height:1.45}
.dirs li b{font-size:13.5px}
.dirs li small{display:block;font-size:12.5px;color:var(--mute)}
.work{margin-top:10px;counter-reset:w 1}
.work li{counter-increment:w;padding:6px 0 6px 1.6em;position:relative;font-size:13.5px;line-height:1.5;border-bottom:1px solid var(--line)}
.work li::before,.w1::before{content:counter(w);position:absolute;left:0;font-family:var(--hd);font-weight:700}
.w1{position:relative;padding-left:1.6em;font-weight:700;margin:0 0 4px;font-size:14px}.w1::before{content:"1"}
.work li:last-child{border-bottom:0}
.hard{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.hard li{border:1px solid var(--line);border-left:3px solid var(--ink);border-radius:4px;padding:7px 10px;font-size:13px;line-height:1.48}
.hard li b{display:block;font-size:13.5px;margin-bottom:2px}
.hard li span{color:color-mix(in srgb,var(--ink) 82%,var(--bg))}
.plan{margin-top:20px}
.tlw{overflow-x:auto}
.tlin{min-width:760px}
.tr{display:grid;grid-template-columns:8.6rem minmax(0,1fr);align-items:center;min-height:25px}
.tr:not(.th):not(.tm) .tk{height:30px}.tr:not(.th):not(.tm) .bar{top:6px}
.tl{font-size:12.5px;font-weight:700;line-height:1.15}
.tl small{font-weight:400;font-size:11px;color:var(--mute);margin-left:4px}
.ch{font-size:12.5px;font-family:inherit;margin:0 0 2px}
.cond{font-size:12.5px;line-height:1.5}
.cond li{display:grid;grid-template-columns:4.2em minmax(0,1fr);gap:6px}
.tk{position:relative;height:25px;border-bottom:1px solid var(--line)}
.th .tk{height:20px;border-bottom:1.5px solid var(--ink)}
.mo{position:absolute;bottom:2px;font-size:11.5px;font-weight:700;padding-left:3px}
.vl{position:absolute;top:0;bottom:0;width:1px;background:var(--line)}
.vl.key{background:none;border-left:1.3px dashed color-mix(in srgb,var(--ink) 55%,transparent)}
.bar{position:absolute;top:4px;height:17px;border-radius:3px;border:1.2px solid var(--ink);background:var(--soft);font-size:11px;font-weight:500;line-height:15px;padding:0 5px;white-space:nowrap;overflow:hidden;text-overflow:clip}
.bar.k{background:var(--mint);color:#0b0b0b}
.bar.o{background:var(--bg)}
.bar.d{background:var(--bg);border-style:dashed}
.tm .tk{height:46px;border-bottom:0}
.ms{position:absolute;top:2px;transform:translateX(-50%);font-size:11px;font-weight:700;text-align:center;white-space:nowrap;line-height:1.2;display:flex;flex-direction:column;align-items:center}
.ms i{width:9px;height:9px;border:1.5px solid var(--ink);background:var(--bg);transform:rotate(45deg);margin-bottom:3px}
.ms em{font-style:normal;font-family:var(--hd);font-weight:700}
.ms.r{transform:translateX(-50%)}
.pfoot{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:18px;align-items:start;margin-top:8px}
.nowl{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12.5px;margin-top:12px;padding-top:8px;border-top:1px solid color-mix(in srgb,var(--ink) 25%,transparent)}
.nowl::before{content:"단기 일정";font-weight:700}
.nowl em{font-style:normal;font-family:var(--hd);font-weight:700;margin-right:4px}
.note{font-size:11.5px;color:var(--mute);margin:6px 0 0}
.lg{display:grid;grid-template-columns:auto auto;gap:2px 12px;font-size:11.5px;color:var(--mute);white-space:nowrap}
.lg i{display:inline-block;width:18px;height:9px;border:1.2px solid var(--ink);border-radius:2px;margin-right:4px;vertical-align:-1px}
.lg .k{background:var(--mint)}.lg .o{background:var(--bg)}.lg i:not(.k):not(.o):not(.d){background:var(--soft)}.lg .d{border-style:dashed}
@media screen and (max-width:860px){.top,.cols{grid-template-columns:minmax(0,1fr)}.sheet{padding:16px}h1{font-size:25px}.pfoot{grid-template-columns:minmax(0,1fr)}}
@media screen and (max-width:560px){.goal ol,.hard{grid-template-columns:minmax(0,1fr)}.stg ol{grid-template-columns:repeat(2,minmax(0,1fr))}.dirs li{grid-template-columns:minmax(0,1fr);gap:0}}
@page{size:A4 landscape;margin:8mm 9mm}
@media print{
:root{color-scheme:light}
body{font-size:8.6pt;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.sheet{max-width:none;padding:0}
.top{padding:3.2mm 4mm;gap:5mm;border-radius:2mm}
.kick{font-size:7.4pt;margin:0 0 .5mm}
h1{font-size:17pt}
.facts{font-size:8.2pt;margin-top:1.6mm;gap:.4mm 3mm}
.goal h2,.stg h2{font-size:7.4pt;margin-bottom:1mm}
.goal li{font-size:8pt;padding:1.2mm 1.8mm}.goal li span{font-size:7.6pt}
.stg{margin-top:2mm}
.stg li{padding:.9mm 1.4mm}.stg li b{font-size:7.8pt}.stg li span{font-size:7pt}
.cols{gap:6mm;margin-top:2.6mm}
h2.sec{font-size:10.4pt;padding-bottom:1mm;margin-bottom:1.6mm}
h2.sec small{font-size:7.4pt}
.sub,.w1{font-size:8.1pt;margin-bottom:1mm}
.dirs li{font-size:7.8pt;padding:.8mm 0;line-height:1.38}.dirs li b{font-size:7.9pt}.dirs li small{font-size:7.3pt}
.work{margin-top:1.4mm}
.work li{font-size:7.9pt;padding:.9mm 0 .9mm 1.6em;line-height:1.42}
.hard{gap:1.6mm}
.hard li{font-size:7.6pt;padding:1.2mm 2mm;line-height:1.4}.hard li b{font-size:8pt;margin-bottom:.3mm}
.plan{margin-top:2.4mm}
.tlin{min-width:0}
.tr{grid-template-columns:27mm minmax(0,1fr);min-height:0}
.tl{font-size:7.4pt}.tl small{font-size:6.6pt;margin-left:1mm}
.ch{font-size:7.4pt;margin-bottom:.3mm}.cond{font-size:7.3pt;line-height:1.38}
.tk{height:4.6mm}.th .tk{height:4mm}.tr:not(.th):not(.tm) .tk{height:5mm}.tr:not(.th):not(.tm) .bar{top:.9mm}
.mo{font-size:7pt}
.bar{top:.7mm;height:3.2mm;line-height:2.9mm;font-size:6.6pt;padding:0 1.2mm}
.tm .tk{height:8.6mm}
.ms{font-size:6.8pt}.ms i{width:2mm;height:2mm;margin-bottom:.6mm}
.pfoot{margin-top:1.4mm}
.nowl{font-size:7.6pt;margin-top:2.2mm;padding-top:1.4mm;gap:.6mm 3.4mm}
.note,.lg{font-size:6.9pt}.note{margin-top:1mm}
}
</style></head>
<body>
<main class="sheet">
<header class="top">
<div>
<p class="kick">작업 계획 요약 · {{AS_OF}} 기준</p>
<h1>의원 물품 배송 자동화 작업 계획</h1>
<dl class="facts">{{FACTS}}</dl>
<ul class="nowl">{{NOW}}</ul>
</div>
<div>
<div class="goal"><h2>목표 구조</h2><ol>{{GOAL}}</ol></div>
<div class="stg"><h2>진행 단계</h2><ol>{{STAGES}}</ol></div>
</div>
</header>

<div class="cols">
<section>
<h2 class="sec">업무 범위</h2>
<p class="w1">개념 설계: 3개 방안 병행 설계, 동일 요구·비용 항목 기준 비교, 1/29 방안별 계속·축소·보류 판정</p>
<ul class="dirs">{{DIRS}}</ul>
<ol class="work">{{WORK}}</ol>
</section>
<section>
<h2 class="sec">주요 난관</h2>
<ul class="hard">{{HARD}}</ul>
</section>
</div>

<section class="plan">
<h2 class="sec">진행 계획<small>2026.12~2027.9 · 일정은 추정치, 자료·결정 시점, 공급사 회신, 샘플 도착, 인증 기간에 따라 변동</small></h2>
<div class="tlw"><div class="tlin">{{TIMELINE}}</div></div>
<div class="pfoot">
<div><h3 class="ch">방안별 적용 시점</h3><ul class="cond">{{COND}}</ul></div>
<div class="lg"><span><i></i>설계·선정·제작</span><span><i class="k"></i>자동화 가동</span><span><i class="o"></i>수동 운영</span><span><i class="d"></i>조건부</span></div>
</div>
</section>
</main>
</body>
</html>
"""

if __name__ == "__main__":
    build()
