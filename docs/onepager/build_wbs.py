"""배송 자동화 WBS 한 장(내부 작업용): 업무 6개 × 작업 패키지. 실행 계획(build_project_plan.py)과 같은 관문·구간 기준.

python3 docs/onepager/build_wbs.py
→ docs/html/wbs/index.html
PDF: node docs/onepager/make_pdf.js wbs 0.92 (A4 가로 한 장)

실선 패키지 = 구간 1(~3/12) 확정 수행, 점선 = 관문 통과·3/12 확정 범위만 수행. ◆ = 관문 날짜.
디자인: look.py. 작성 기준: docs/writing-guide.md.
"""
from datetime import date
from html import escape
from pathlib import Path

from look import BASE_CSS, FONTS

OUT = Path(__file__).resolve().parents[1] / "html" / "wbs" / "index.html"
AS_OF = date(2026, 12, 25)

# 업무: 번호, 이름, [(패키지, 확정 수행 여부, 관문 날짜, 일정 표기)]
WBS = [
    (1, "개념 설계", [
        ("확정 도면 대조·마감 반영", 1, "", ""),
        ("공통 인터페이스 규격", 1, "1/8", ""),
        ("OS 연동 요구사항", 1, "", ""),
        ("제어·연동 구조", 1, "", ""),
        ("방안 1 개조 개념", 1, "1/22", ""),
        ("방안 3 인증 경로·설치 요건", 1, "1/29", ""),
        ("방안 2 구조 개념", 1, "2/5", ""),
    ]),
    (2, "협력사 선정", [
        ("공급사 질의·샘플 주문", 1, "1/8", ""),
        ("데모·샘플·로봇 시운전", 1, "", ""),
        ("공급사 계약 조건", 1, "", ""),
        ("로봇·방안별 선정·계약", 0, "", "3/15~"),
    ]),
    (3, "제작·개발", [
        ("방안 1 개조 상세 설계·제작", 0, "", ""),
        ("방안 3 인증·양산·통관", 0, "", ""),
        ("방안 2 기본 설계·시제품", 0, "", ""),
        ("제어·연동 SW 개발", 0, "", ""),
        ("공장·현장 인수시험", 0, "", ""),
    ]),
    (4, "단계적 적용", [
        ("단계적 적용 안", 1, "3/5", ""),
        ("운영 절차·교육", 0, "", ""),
        ("1단계 로봇 운반", 0, "", "5/24"),
        ("2단계 자동 출고·호출 연동", 0, "", "6/7~"),
        ("3단계 완전 자동", 0, "", "11월~"),
    ]),
    (5, "비용·가격 모델", [
        ("개원 운영 실측", 1, "", ""),
        ("효과 지표·비용 상한 1차안", 1, "1/22", ""),
        ("상한 확정·배분·가격 모델", 1, "3/12", ""),
        ("운영 효과 측정", 0, "", ""),
    ]),
    (6, "추진 관리", [
        ("작업 환경·과업 보드", 1, "", ""),
        ("발주자 협의·자료 요청", 1, "", ""),
        ("주간 보고·리스크·결정 기록", 1, "", ""),
        ("구간 2 상세 계획·1단계 계약 자료", 1, "", ""),
    ]),
]


def e(s):
    return escape(str(s), quote=True)


def build():
    n = sum(len(ps) for _, _, ps in WBS)
    fixed = sum(p[1] for _, _, ps in WBS for p in ps)
    cols = []
    for no, name, ps in WBS:
        items = ""
        for i, (p, fx, g, d) in enumerate(ps, 1):
            tag = f'<em class="g">◆ {e(g)}</em>' if g else (f'<em class="d">{e(d)}</em>' if d else "")
            items += f'<li class="{"fx" if fx else "cd"}"><b>{no}.{i}</b><span>{e(p)}</span>{tag}</li>'
        cols.append(f'<div class="col"><h2><b>{no}</b>{e(name)}<small>{len(ps)}</small></h2><ul>{items}</ul></div>')
    html = TEMPLATE
    for k, v in {
        "{{FONTS}}": FONTS, "{{BASE}}": BASE_CSS, "{{PAGE}}": PAGE_CSS,
        "{{AS_OF}}": f"{AS_OF.year}-{AS_OF.month:02d}-{AS_OF.day:02d}",
        "{{COLS}}": "".join(cols), "{{N}}": str(n), "{{NF}}": str(fixed), "{{NC}}": str(n - fixed), "{{NW}}": str(len(WBS)),
    }.items():
        html = html.replace(k, v)
    assert "{{" not in html
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(OUT, len(html), f"패키지 {n}개(확정 {fixed})")


PAGE_CSS = """
.head{display:flex;flex-wrap:wrap;align-items:end;justify-content:space-between;gap:12px 32px;margin-bottom:26px}
.head h1{font-size:clamp(30px,3.8vw,46px)}
.key{display:flex;flex-wrap:wrap;gap:6px 20px;font-size:14px}
.key span{display:inline-flex;align-items:center;gap:8px}
.key i{display:inline-block;width:26px;height:16px;border-radius:4px}
.key .k1{background:var(--paper);border:1px solid var(--line)}
.key .k2{border:1.5px dashed var(--ink2)}
.key .k3{width:auto;height:auto;font-style:normal;font-weight:700;color:var(--pinkt)}
.root{display:block;width:fit-content;margin:0 auto;padding:10px 26px;border-radius:8px;background:var(--ink);color:var(--bg);font:700 20px/1.3 var(--hd);text-align:center;position:relative}
.root small{display:block;font:600 13px/1.4 var(--tx);color:color-mix(in srgb,var(--bg) 75%,var(--ink))}
.tree{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:0 14px;position:relative;margin-top:36px}
.tree::before{content:"";position:absolute;top:-18px;left:calc((100% - 70px) / 12);right:calc((100% - 70px) / 12);border-top:2px solid var(--ink)}
.root::after{content:"";position:absolute;left:50%;top:100%;height:18px;border-left:2px solid var(--ink)}
.col{position:relative}
.col::before{content:"";position:absolute;left:50%;top:-18px;height:18px;border-left:2px solid var(--ink)}
.col h2{display:flex;align-items:baseline;gap:8px;margin:0;padding:10px 12px;border-radius:8px;background:var(--ink);color:var(--bg);font-size:17px;line-height:1.25}
.col h2 b{font-size:22px;color:light-dark(#ff5c97,#c4124f)}
.col h2 small{margin-left:auto;font:600 13px var(--tx);color:color-mix(in srgb,var(--bg) 70%,var(--ink))}
.col ul{margin:0 0 0 12px;padding:6px 0 0 12px;border-left:2px solid var(--line)}
.col li{position:relative;display:grid;grid-template-columns:auto minmax(0,1fr);gap:0 8px;align-items:baseline;margin-top:8px;padding:8px 10px;border-radius:6px;font-size:15px;line-height:1.35}
.col li::before{content:"";position:absolute;left:-14px;top:50%;width:12px;border-top:2px solid var(--line)}
.col li b{font:700 13.5px var(--hd);color:var(--ink2)}
.col li em{grid-column:2;font-style:normal;font-size:13px;font-weight:700;margin-top:2px}
.col li .g{color:var(--pinkt)}.col li .d{color:var(--ink2)}
.fx{background:var(--paper);border:1px solid var(--line)}
.cd{border:1.5px dashed color-mix(in srgb,var(--ink2) 70%,transparent)}
.foot{margin-top:24px;font-size:14px;color:var(--ink2)}
@media screen and (max-width:1000px){.tree{grid-template-columns:repeat(3,minmax(0,1fr));gap:26px 14px}.tree::before,.col::before,.root::after{display:none}}
@media screen and (max-width:600px){.tree{grid-template-columns:repeat(2,minmax(0,1fr));gap:22px 10px}.col ul{margin-left:4px;padding-left:8px}.col li::before{left:-10px;width:8px}.col li{padding:7px 8px;font-size:14.5px}}
@media screen and (max-width:420px){.tree{grid-template-columns:minmax(0,1fr)}}
@media print{.band{padding:0}.head{margin-bottom:14px}.tree{margin-top:30px}.col li{margin-top:6px;padding:6px 9px}.foot{margin-top:14px}}
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>배송 자동화 WBS</title>
<meta name="claude:search" content="의원 물품 배송 자동화의 작업 분해 구조(WBS) 한 장. 업무 6개(개념 설계, 협력사 선정, 제작·개발, 단계적 적용, 비용·가격 모델, 추진 관리) 아래 작업 패키지를 나무 구조로 배치하고, 3/12까지 확정 수행할 패키지와 관문 통과 시에만 수행할 패키지를 실선·점선으로 구분, 관문 날짜 표시. 얼음색 바탕, 잉크색 상자, A4 가로 한 장.">
{{FONTS}}
<style>{{BASE}}{{PAGE}}</style></head>
<body>
<main class="band"><div class="in">
<div class="head">
<div><p class="kick">작업 분해 구조(WBS) · 내부 작업용 · {{AS_OF}} 기준</p>
<h1>배송 자동화 WBS: 업무 {{NW}}개, 작업 패키지 {{N}}개</h1></div>
<p class="key"><span><i class="k1"></i>확정 수행 {{NF}}개(구간 1, ~3/12)</span><span><i class="k2"></i>관문·3/12 확정 시 수행 {{NC}}개</span><span><i class="k3">◆</i>관문</span></p>
</div>
<div class="root">배송 자동화<small>로봇 운반 → 자동 출고 → 완전 자동</small></div>
<div class="tree">{{COLS}}</div>
<p class="foot">관문 = 계속·축소·보류 또는 확정 결정 시점. 점선 패키지는 3/12 범위·비용 확정 결과에 따라 수행·제외. 패키지별 기간·산출물·담당은 실행 계획 기준.</p>
</div></main>
</body>
</html>
"""

if __name__ == "__main__":
    build()
