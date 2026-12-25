"""배송 자동화 WBS(내부 작업용): 표 형식(번호·작업·설명·산출물·선행·필요 입력·주도·방안 결정 의존도).
실행 계획(build_project_plan.py)과 같은 관문·구간 기준. 후행 작업 수는 선행 목록에서 계산.

python3 docs/onepager/build_wbs.py
→ docs/html/wbs/index.html
PDF: node docs/onepager/make_pdf.js wbs

방안 결정 의존도: A 방안 무관(지금 진행), B 공통 틀 먼저(세부는 선정 후), C 방안 판단 과정(관문 결정을 만드는 작업), D 3/12 확정 후.
디자인: look.py. 작성 기준: docs/writing-guide.md.
"""
from datetime import date
from html import escape
from pathlib import Path

from look import BASE_CSS, FONTS

OUT = Path(__file__).resolve().parents[1] / "html" / "wbs" / "index.html"
AS_OF = date(2026, 12, 25)

KIND = {"C": ("Claude 주도", "var(--c1)"), "J": ("공동", "var(--c2)"), "U": ("총괄 측 직접", "var(--c3)"), "X": ("외부 수행", "var(--ink2)")}
DEP = {
    "A": ("방안 무관", "지금 진행", "어느 방안이 되든 같은 결과"),
    "B": ("공통 틀 먼저", "세부는 선정 후", "모든 방안이 맞출 기준을 먼저 정하고, 회신·시험 반영해 3/12 확정"),
    "C": ("방안 판단 과정", "관문에서 결정", "방안별 개념 설계·시험 자체가 계속·축소·보류 결정을 만드는 작업"),
    "D": ("3/12 확정 후", "확정 범위만", "선정된 로봇·방안에 대해서만 수행"),
}

GROUPS = [(1, "개념 설계"), (2, "협력사 선정"), (3, "제작·개발"), (4, "단계적 적용"), (5, "비용·가격 모델"), (6, "추진 관리")]

# 작업: 번호, 이름, 짧은 이름, 기간, 관문, 주도, 의존도, 설명, 산출물, 선행, 필요 입력(발주자·외부)
W = [
    ("1.1", "확정 도면 대조·마감 반영", "도면·마감", "12/28~12/30", "", "J", "A",
     "출고 장치 자리 2곳·로봇 대기·충전 위치 확인, 마감 공정에 넣을 항목(전원, 문턱 제거, 바닥, 문 열림 고정) 전달",
     "반영 요청 목록, 확인 기록", [], "시공 측 확인(마감 공정 진행 중)"),
    ("1.2", "OS 연동 요구사항", "OS 요구사항", "12/28~1/15", "", "C", "A",
     "개발 중인 의원 OS에 넣을 기능: 출고 주문·완료·실패 신호, 방 정보로 로봇 목적지 지정, 재고 차감, 월패드 물품 요청",
     "요구사항서(12/31), OS 반영 범위 합의", ["6.2"], "OS 개발 담당 지정"),
    ("1.3", "공통 인터페이스 규격", "공통 인터페이스", "12/28~1/8", "1/8", "C", "B",
     "모든 출고 장치·로봇이 맞출 기준: 트레이·통 치수, 도킹 높이·허용 오차, 출고 명령·완료·실패 신호, 로봇 적재 위치. 1/8 1차, 3/12 최종",
     "규격서, 치수 도면", ["1.1", "6.2"], "대표 품목 치수, 후보 공개 사양"),
    ("1.4", "제어·연동 구조", "제어 구조", "1/4~1/29", "", "C", "B",
     "OS–제어 서버–출고 장치–로봇 연결 구조. 장치별 차이는 어댑터로 분리해 방안이 바뀌어도 구조 유지, 인계 순서·예외 처리",
     "구성도, 연동 API 초안", ["1.2", "1.3"], ""),
    ("1.5", "방안 1 개조 개념", "방안 1 개념", "12/28~1/22", "1/22", "J", "C",
     "국내 기성 출고 장치에 배출구·도킹 개조안 2~3개, 공급사 개조 수용 여부로 계속·축소·보류 판단",
     "개조안(3D·치수), 개념 판단서", ["1.3", "2.1"], "국내 공급사 회신(1/15), 외형도"),
    ("1.6", "방안 3 인증 경로·설치 요건", "방안 3 개념", "1/4~1/29", "1/29", "J", "C",
     "해외 제품의 국내 인증(전기안전·전파) 경로·기간·비용, 설치 요건 확인 → 7월 개시 가능 여부 판단",
     "인증 경로 정리, 개념 판단서", ["2.1"], "해외 회신·기술 문서, 시험기관 상담"),
    ("1.7", "방안 2 구조 개념", "방안 2 개념", "12/28~2/5", "2/5", "J", "C",
     "독자 설계 사물함·자판기형 구조와 장치→로봇 무인 인계 방식, 구조 성립 여부 판단",
     "구조안(3D), 개념 판단서", ["1.3"], "품목 형상 자료"),
    ("2.1", "공급사 질의·샘플 주문", "공급사 질의", "12/28~1/29", "1/8", "J", "A",
     "국내(방안 1)·해외(방안 3)·로봇 공급사에 사양·개조·연동·가격 질의(발송 12/30), 방안 3 샘플 1~2대 주문(1/8)",
     "질의서, 회신 비교표, 샘플 주문", ["6.2"], "발신 명의·계정, 샘플 예산"),
    ("2.2", "데모·샘플·로봇 시운전", "시험·시운전", "2/15~3/12", "", "U", "C",
     "계속 판정된 방안의 데모(방안 1)·샘플(방안 3) 배출·통신 시험, 로봇 현장 시운전(경로·문턱·적재 위치)",
     "시험 결과 보고서", ["1.4", "1.5", "1.6", "2.1"], "데모 장비·샘플 도착, 장소·시간 허가, 원내 PC"),
    ("2.3", "공급사 계약 조건", "계약 조건", "1/18~3/12", "", "C", "A",
     "보증, 부품 공급 기간, 고장 대응 시간, 단종 통지, 개조·인증 책임, 관제 API 제공 등 모든 공급사 공통 조건",
     "계약 조건표", ["2.1"], "발주자 표준 계약 양식"),
    ("2.4", "로봇·방안별 선정·계약", "선정·계약", "3/15~3/31", "", "U", "D",
     "3/12 기준(비용 배분·시험 결과·공급 조건)으로 로봇·방안별 공급사 선정과 계약",
     "선정 보고서, 계약", ["2.2", "2.3", "5.3"], "발주자 결정·서명"),
    ("3.1", "방안 1 개조 상세 설계·제작", "방안 1 제작", "3/15~5/21", "", "J", "D",
     "개조 상세 도면 작성, 공급사 제작·공장 인수시험 관리",
     "상세 도면, 제작품", ["2.4"], "공급사 상세 치수·제작"),
    ("3.2", "방안 3 인증·양산·통관", "방안 3 도입", "3/22~6/11", "", "X", "D",
     "국내 인증 신청·취득, 양산·운송·통관 관리",
     "인증서, 통관 완료", ["2.4"], "시험기관, 관세사·운송사"),
    ("3.3", "방안 2 기본 설계·시제품", "방안 2 시제품", "2/10~7/23", "", "J", "D",
     "2/5 계속 시: 기본 설계, 제작사 선정, 시제품 1호 제작·시험, 7/23 현장 투입 판정",
     "기본 설계, 시제품, 판정서", ["1.7"], "제작사"),
    ("3.4", "제어·연동 SW 개발", "SW 개발", "3/15~6/18", "", "C", "D",
     "선정 장치·로봇의 통신 명세 확정(3/26·4/16) 후 제어 서버·모니터링·장치·로봇·OS 연동 개발",
     "연동 명세, 제어 SW, 자동 시험", ["1.4", "2.4"], "통신 규격·관제 API 문서, 실행 서버 위치"),
    ("3.5", "공장·현장 인수시험", "인수시험", "5/7~6/25", "", "U", "D",
     "대표 품목 배출, 개조부 동작, OS·로봇 연동을 기준대로 시험하고 가동 가부 판정",
     "인수시험 기록, 판정서", ["3.1", "3.2", "3.4"], "공급사 설치"),
    ("4.1", "단계적 적용 안", "적용 안", "1/18~3/5", "3/5", "C", "B",
     "로봇 운반 범위(방·경로)는 방안과 무관하게 먼저, 방안별 자동 출고 범위·전환 조건·수동 복귀 절차는 판정 반영",
     "단계적 적용 안", ["1.5", "1.6", "2.2", "5.1"], "발주자 결정"),
    ("4.2", "운영 절차·교육", "절차·교육", "3/29~5/21", "", "J", "D",
     "로봇 적재·목적지 지정·수취 확인, 장애 대응, 보충·재고 대조 절차와 직원 교육",
     "절차서, 교육 자료", ["2.4", "4.1"], "직원 교육 일정"),
    ("4.3", "1단계 로봇 운반", "1단계", "4/5~5/24", "", "U", "D",
     "로봇 납품·지도 작성·설정, 시범 운영 2주 후 5/24 전 범위 개시(사람이 키팅·적재)",
     "시범 판정서, 1단계 개시", ["2.4", "4.2"], "로봇 공급사 설치"),
    ("4.4", "2단계 자동 출고·호출 연동", "2단계", "5/24~8/17", "", "U", "D",
     "방안별 자동 출고 개시(6/7·7/12), 이후 OS 주문 → 출고 → 로봇 호출 자동 연동(7/12·8/17)",
     "시범 판정서, 연동 전환", ["3.5", "4.3"], "OS 측 연동 시험"),
    ("4.5", "3단계 완전 자동", "3단계", "9/17~", "", "U", "D",
     "방안 2 판정 통과 시 장치→로봇 무인 인계, 11월~",
     "3단계 전환 판정서", ["3.3", "4.4"], ""),
    ("5.1", "개원 운영 실측", "개원 실측", "1/4~2/26", "", "U", "A",
     "기록 도구 준비(1/22) 후 4주간 키팅·운반·인수 시간과 오류 기록 → 로봇·출고 장치 효과 판단 근거",
     "실측 보고서", ["6.2"], "개원(1/15 가정), 원내 기록 협조"),
    ("5.2", "효과 지표·비용 상한 1차안", "비용 상한 1차", "1/4~1/22", "1/22", "C", "A",
     "줄어드는 시간·오류를 금액으로 환산, 쓸 수 있는 비용 한도 = 연간 효과 × 3년과 예산 상한 중 낮은 값",
     "계산 엑셀, 상한 1차안", ["6.2"], "인건비·물량·예산 상한"),
    ("5.3", "상한 확정·배분·가격 모델", "상한 확정", "2/1~3/12", "3/12", "C", "C",
     "실측·견적 반영 상한 확정, 로봇·방안별 비용 배분, 구매·리스·구독 결정 → 3/12 범위·비용 확정",
     "5년 총비용 모델, 범위 확정 판단서", ["2.2", "4.1", "5.1", "5.2"], "공급사 견적, 발주자 결정"),
    ("5.4", "운영 효과 측정", "효과 측정", "8/18~9/30", "", "C", "D",
     "운영 기록과 개원 실측 비교로 비용 대비 효과·개선 과제 정리",
     "효과 측정 보고서", ["4.4"], "운영 기록"),
    ("6.1", "작업 환경·과업 보드", "작업 환경", "12/28~12/30", "", "C", "A",
     "프로젝트 상태 기록·과업 보드·결정 기록·연락 기록 정리, 결정일·마감일 캘린더 등록",
     "과업 보드, 캘린더", [], "개발자 저장소 접근"),
    ("6.2", "발주자 협의·자료 요청", "발주자 자료", "12/28~1/8", "", "J", "A",
     "개원일, 대표 품목·치수, 예산 상한, 발신 명의, 샘플 예산, OS 개발 담당, 원내 PC 확인 요청(회신 1/8)",
     "질의 목록, 회신 정리", [], "발주자 회신"),
    ("6.3", "주간 보고·리스크·결정 기록", "보고·기록", "상시(주 1회)", "", "J", "A",
     "과업 보드 기준 진행 요약, 리스크·발주자 대기 항목, 관문 결정 기록",
     "주간 보고, 결정 기록", ["6.1"], ""),
    ("6.4", "구간 2 상세 계획·1단계 계약 자료", "구간 2 계획", "3/1~3/12", "", "C", "D",
     "3/12 확정 범위로 구간 2 과업·일정 상세화, 1단계 계약 범위·납품물 정리",
     "구간 2 상세 계획", ["4.1", "5.3"], "발주자 1단계 계약 협의"),
]

IDX = {w[0]: w for w in W}
SUCC = {w[0]: [x[0] for x in W if w[0] in x[9]] for w in W}


def e(s):
    return escape(str(s), quote=True)


def ref(i):
    return f'<span class="rf"><b>{e(i)}</b>{e(IDX[i][2])}</span>'


def badge_kind(k):
    return f'<span class="kd" style="--c:{KIND[k][1]}">{e(KIND[k][0])}</span>'


def badge_dep(d):
    return f'<span class="dp d{d}">{e(DEP[d][0])}</span>'


def build():
    n = len(W)
    cnt = {d: [w for w in W if w[6] == d] for d in DEP}
    # 의존도 띠
    strip = "".join(
        f'<li class="s{d}"><span class="sh"><b>{len(cnt[d])}</b>{e(DEP[d][0])}</span><small>{e(DEP[d][1])} · {e(DEP[d][2])}</small>'
        f'<span class="ids">{"".join(ref(w[0]) for w in cnt[d])}</span></li>' for d in DEP)
    # 선결과제: 구간 1 작업 중 후행이 많은 순
    early = [w for w in W if w[6] != "D"]
    top = sorted(early, key=lambda w: (-len(SUCC[w[0]]), w[0]))[:4]
    pre = "".join(f'<li><span class="pk"><b>{e(w[0])}</b>{e(w[1])}</span><small>{e(w[3])}</small>'
                  f'<span class="un">끝나야 시작: {"".join(ref(s) for s in SUCC[w[0]])}</span></li>' for w in top)
    rows = ""
    for g, gname in GROUPS:
        ws = [w for w in W if w[0].startswith(f"{g}.")]
        rows += f'<tr class="grp"><td colspan="6"><b>{g}</b>{e(gname)}<small>{len(ws)}개</small></td></tr>'
        for i, name, _sh, per, gate, k, d, desc, out, pred, need in ws:
            gt = f'<span class="gt">◆ 관문 {e(gate)}</span>' if gate else ""
            pr = "".join(ref(p) for p in pred) or '<span class="none">없음</span>'
            nd = f'<span class="nd"><em>입력</em>{e(need)}</span>' if need else ""
            rows += (f'<tr class="r{d}"><td class="id" data-l="WBS">{e(i)}</td>'
                     f'<td class="nm" data-l="작업"><b>{e(name)}</b><span class="per">{e(per)}</span>{gt}</td>'
                     f'<td data-l="설명·산출물">{e(desc)}<span class="out"><em>산출물</em>{e(out)}</span></td>'
                     f'<td data-l="선행·입력"><span class="prs">{pr}</span>{nd}</td>'
                     f'<td data-l="주도">{badge_kind(k)}</td><td data-l="방안 결정">{badge_dep(d)}</td></tr>')
    html = TEMPLATE
    for k, v in {
        "{{FONTS}}": FONTS, "{{BASE}}": BASE_CSS, "{{PAGE}}": PAGE_CSS,
        "{{AS_OF}}": f"{AS_OF.year}-{AS_OF.month:02d}-{AS_OF.day:02d}",
        "{{STRIP}}": strip, "{{PRE}}": pre, "{{ROWS}}": rows, "{{N}}": str(n),
        "{{NA}}": str(len(cnt["A"]) + len(cnt["B"])), "{{NC}}": str(len(cnt["C"])), "{{ND}}": str(len(cnt["D"])),
    }.items():
        html = html.replace(k, v)
    assert "{{" not in html
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(OUT, len(html), f"작업 {n}개", {d: len(v) for d, v in cnt.items()}, "선결", [w[0] for w in top])


PAGE_CSS = """
h1{font-size:clamp(28px,3.6vw,44px)}
.lede{max-width:none}
.two{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(0,1fr);gap:28px;margin:26px 0 30px}
.two h2{font-size:19px;margin-bottom:10px}
.strip{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.strip li{display:flex;flex-direction:column;gap:6px;padding:12px 14px;border-radius:8px}
.sA{background:var(--ink);color:var(--bg)}
.sB{background:var(--paper);box-shadow:inset 0 0 0 2px var(--ink)}
.sC{background:var(--paper);box-shadow:inset 0 0 0 2px var(--pink)}
.sD{box-shadow:inset 0 0 0 1.5px var(--ink2);background-image:repeating-linear-gradient(135deg,transparent 0 7px,color-mix(in srgb,var(--ink) 6%,transparent) 7px 9px)}
.sh{font-weight:700;font-size:16px;display:flex;align-items:baseline;gap:8px}
.sh b{font:700 30px/1 var(--hd)}
.sC .sh b{color:var(--pinkt)}
.strip small{font-size:13px;line-height:1.4;color:inherit;opacity:1}
.sA small{color:color-mix(in srgb,var(--bg) 78%,var(--ink))}.sB small,.sC small,.sD small{color:var(--ink2)}
.ids{display:flex;flex-wrap:wrap;gap:4px;margin-top:2px}
.rf{display:inline-flex;gap:4px;align-items:baseline;font-size:13px;line-height:1.3;padding:2px 7px;border-radius:4px;background:color-mix(in srgb,var(--ink) 8%,transparent);white-space:nowrap}
.sA .rf{background:color-mix(in srgb,var(--bg) 16%,transparent)}
.rf b{font-family:var(--hd)}
.pre li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 10px;padding:9px 0;border-top:1px solid var(--line)}
.pre li:first-child{border-top:2px solid var(--ink)}
.pk{font-weight:700;font-size:15px}.pk b{font-family:var(--hd);color:var(--pinkt);margin-right:6px}
.pre small{font-size:13px;color:var(--ink2);font-weight:600}
.un{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:4px;align-items:baseline;font-size:13px;font-weight:700;color:var(--ink2)}
.pre .note{border:0}
.wt{table-layout:fixed;font-size:14.5px}
.wt th:nth-child(1){width:3.6rem}.wt th:nth-child(2){width:15%}.wt th:nth-child(3){width:37%}.wt th:nth-child(4){width:21%}.wt th:nth-child(5){width:8.5rem}
.wt td{padding:10px 12px 10px 0}
.wt .id{font:700 15px var(--hd)}
.wt .nm b{display:block;font-size:15.5px;line-height:1.35}
.per{display:block;font-size:13.5px;color:var(--ink2);font-weight:600;margin-top:2px}
.gt{display:inline-block;margin-top:4px;font-size:13px;font-weight:700;color:var(--pinkt)}
.out,.nd{display:block;margin-top:4px;font-size:13.5px}
.out em,.nd em{font-style:normal;font-weight:700;font-size:13px;color:var(--ink2);margin-right:6px}
.prs{display:flex;flex-wrap:wrap;gap:4px}
.none{font-size:13.5px;color:var(--ink2)}
.grp td{padding:16px 0 8px;border-bottom:2px solid var(--ink)}
.grp b{font:700 22px var(--hd);color:var(--pinkt);margin-right:8px}
.grp td{font:700 19px var(--hd)}.grp small{font:600 13px var(--tx);color:var(--ink2);margin-left:8px}
.dp{display:inline-block;font-size:13px;font-weight:700;padding:2px 8px;border-radius:4px;white-space:nowrap}
.dA{background:var(--ink);color:var(--bg)}.dB{box-shadow:inset 0 0 0 1.5px var(--ink)}.dC{box-shadow:inset 0 0 0 1.5px var(--pink);color:var(--pinkt)}.dD{box-shadow:inset 0 0 0 1.5px var(--ink2);color:var(--ink2)}
tr.rD td{background:repeating-linear-gradient(135deg,transparent 0 9px,color-mix(in srgb,var(--ink) 4%,transparent) 9px 11px)}
.foot{margin-top:18px;font-size:14px;color:var(--ink2)}
@media screen and (max-width:1000px){.two{grid-template-columns:minmax(0,1fr)}.strip{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media screen and (max-width:760px){.wt thead{display:none}.wt tr{display:grid;grid-template-columns:3rem minmax(0,1fr);gap:4px 10px;padding:12px 0;border-bottom:1px solid var(--line)}.wt td{border:0;padding:0;width:auto!important}.wt td:nth-child(n+3){grid-column:2}.wt td:nth-child(n+3)::before{content:attr(data-l);display:block;font-size:13px;font-weight:700;color:var(--ink2)}.wt td:nth-child(5),.wt td:nth-child(6){display:inline-block}.wt .grp{display:block;padding:0}.wt .grp td{display:block}}
@media screen and (max-width:480px){.strip{grid-template-columns:minmax(0,1fr)}}
@media print{.band{padding:0}h1{font-size:30px}.lede{font-size:14.5px;margin-top:8px}.two{margin:14px 0 14px;gap:20px}.strip li{padding:9px 11px}.sh b{font-size:24px}
.wt td{padding:6px 10px 6px 0}.grp td{padding:10px 0 5px}thead{display:table-header-group}}
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>배송 자동화 WBS</title>
<meta name="claude:search" content="의원 물품 배송 자동화의 작업 분해 구조(WBS) 표. 업무 6개 아래 작업마다 설명·산출물·선행 작업·필요 입력·주도·방안 결정 의존도(방안 무관, 공통 틀 먼저, 방안 판단 과정, 3/12 확정 후)를 적고, 뒤 작업이 많이 기다리는 선결과제와 관문 날짜를 표시. 얼음색 바탕, 잉크색 표, 분홍 강조, A4 가로 PDF.">
{{FONTS}}
<style>{{BASE}}{{PAGE}}</style></head>
<body>
<main class="band"><div class="in">
<p class="kick">작업 분해 구조(WBS) · 내부 작업용 · {{AS_OF}} 기준</p>
<h1>배송 자동화 WBS: 방안 결정 전 {{NA}}개, 결정을 만드는 {{NC}}개, 결정 후 {{ND}}개</h1>
<p class="lede">방안 결정은 개념 설계의 결과. 방안과 무관한 작업과 모든 방안이 맞출 공통 틀은 지금 진행하고, 방안별 개념 설계·시험이 관문에서 계속·축소·보류를 정함. 제작·적용은 3/12 확정 범위만 수행.</p>
<div class="two">
<div><h2>방안 결정과의 관계</h2><ul class="strip">{{STRIP}}</ul></div>
<div class="pre"><h2>선결과제: 끝나야 뒤 작업이 풀리는 것</h2><ul>{{PRE}}</ul></div>
</div>
<div class="tw"><table class="wt"><thead><tr><th>WBS</th><th>작업·기간</th><th>설명·산출물</th><th>선행 작업·필요 입력</th><th>주도</th><th>방안 결정</th></tr></thead><tbody>{{ROWS}}</tbody></table></div>
<p class="foot">선행 작업 = 끝나야 시작할 수 있는 작업. 입력 = 발주자·외부에서 받아야 할 것. ◆ = 관문(계속·축소·보류 또는 확정). 빗금 행 = 3/12 확정 범위만 수행. 패키지별 담당 상세는 실행 계획 기준.</p>
</div></main>
</body>
</html>
"""

if __name__ == "__main__":
    build()
