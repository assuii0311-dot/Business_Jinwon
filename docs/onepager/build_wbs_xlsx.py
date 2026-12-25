"""배송 자동화 WBS 엑셀(내부 작업용). 작업 데이터는 build_wbs.py, 관문은 build_project_plan.py에서 가져옴.

python3 docs/onepager/build_wbs_xlsx.py
→ docs/html/wbs/wbs.xlsx

담당자·상태·완료일·비고는 docs/project/board.csv(과업 보드)의 패키지 행에서 가져옴.
시트: WBS(작업 표, 노란 칸 직접 입력) · 관문(결정 기록) · 요약(수식 집계) · 사용법.
후행 작업 수·업무 행 기간·진행률·요약 숫자는 모두 수식. 저장 후 recalc.py로 계산값 채움.
"""
import csv
import math
from datetime import date, datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from build_project_plan import GATES
from build_wbs import AS_OF, DEP, GROUPS, KIND, W

OUT = Path(__file__).resolve().parents[1] / "html" / "wbs" / "wbs.xlsx"
BOARD = Path(__file__).resolve().parents[1] / "project" / "board.csv"

FN = "맑은 고딕"
INK, ICE, PINK, INK2, LINE = "06222E", "DFF1F7", "C4124F", "3B5866", "B8D3DC"
INPUT = "FFF4C2"
STATUS = ["예정", "진행", "검토", "회신 대기", "완료", "보류", "제외"]
RESULT = ["계속", "축소", "보류", "확정"]

thin = Side(style="thin", color=LINE)
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
F = lambda **k: Font(name=FN, size=k.pop("size", 10), **k)
FILL = lambda c: PatternFill("solid", start_color=c, end_color=c)
TOP = Alignment(vertical="top", wrap_text=True)
TOPC = Alignment(vertical="top", horizontal="center", wrap_text=True)


def d(md):
    """'12/28' → 2026-12-28, '1/8' → 2027-01-08 (구간 1은 12월 시작)."""
    m, dd = map(int, md.split("/"))
    return date(2026 if m == 12 else 2027, m, dd)


def span(per):
    """기간 문자열 → (시작, 종료, 비고)."""
    if per.startswith("상시"):
        return d("12/28"), None, per
    a, _, b = per.partition("~")
    return d(a), (d(b) if b else None), ("" if b else "종료 미확정")


def board():
    """과업 보드 패키지 행(WBS x.y) → {WBS: 행}."""
    if not BOARD.exists():
        return {}
    with open(BOARD, encoding="utf-8-sig", newline="") as f:
        return {r["WBS"]: r for r in csv.DictReader(f) if r["WBS"].count(".") == 1}


def lines(text, width):
    """줄 수 추정(한글 1.75, 그 외 1.0 폭)."""
    if not text:
        return 1
    w = sum(1.75 if "\uac00" <= ch <= "\ud7a3" else 1.0 for ch in str(text))
    return max(1, math.ceil(w / max(width - 1.5, 1)))


def head(ws, title, sub, row_h=4):
    ws["A1"] = title
    ws["A1"].font = F(size=16, bold=True, color=INK)
    ws["A2"] = sub
    ws["A2"].font = F(color=INK2)
    ws.row_dimensions[1].height = 26


def header_row(ws, r, cols):
    for c, (name, width) in enumerate(cols, 1):
        cell = ws.cell(r, c, name)
        cell.font = F(bold=True, color="FFFFFF")
        cell.fill = FILL(INK)
        cell.alignment = Alignment(vertical="center", horizontal="center", wrap_text=True)
        cell.border = BOX
        ws.column_dimensions[get_column_letter(c)].width = width
    ws.row_dimensions[r].height = 30


# ── WBS 시트 ─────────────────────────────────────────────
COLS = [("WBS", 6), ("업무", 12), ("작업", 24), ("설명", 52), ("산출물", 24), ("시작", 8), ("종료", 8), ("관문", 8),
        ("주도", 11), ("방안 결정", 13), ("선행 작업", 13), ("필요 입력(발주자·외부)", 26), ("후행 작업 수", 8),
        ("담당자", 10), ("상태", 9), ("완료일", 9), ("비고", 24)]
C = {name: i for i, (name, _) in enumerate(COLS, 1)}
WRAP = {"작업", "설명", "산출물", "필요 입력(발주자·외부)", "비고", "선행 작업"}
INPUTS = ("담당자", "상태", "완료일", "비고")
HR, R0 = 4, 5  # 머리글 행, 첫 데이터 행


def build_wbs(wb):
    ws = wb.active
    ws.title = "WBS"
    head(ws, "배송 자동화 WBS", f"내부 작업용 · 계획 {AS_OF:%Y-%m-%d} 기준 · 노란 칸(담당자·상태·완료일·비고) = 과업 보드 반영 · 후행 작업 수 분홍 = 선결과제(3개 이상) · 기간은 실행 계획 기준")
    header_row(ws, HR, COLS)
    nrows = len(W) + len(GROUPS)
    last = R0 + nrows - 1
    L = lambda name: get_column_letter(C[name])
    bd = board()
    r = R0
    for g, gname in GROUPS:
        tasks = [w for w in W if w[0].startswith(f"{g}.")]
        a, b = r + 1, r + len(tasks)
        vals = {"WBS": str(g), "업무": gname, "작업": gname,
                "시작": f"=MIN({L('시작')}{a}:{L('시작')}{b})", "종료": f"=MAX({L('종료')}{a}:{L('종료')}{b})",
                "상태": f'=COUNTIF({L("상태")}{a}:{L("상태")}{b},"완료")&"/"&COUNTA({L("작업")}{a}:{L("작업")}{b})&" 완료"',
                "설명": f"작업 {len(tasks)}개"}
        for name, _ in COLS:
            cell = ws.cell(r, C[name], vals.get(name))
            cell.font = F(bold=True, color=INK, size=11 if name in ("WBS", "작업") else 10)
            cell.fill = FILL(ICE)
            cell.border = BOX
            cell.alignment = Alignment(vertical="center", horizontal="center" if name in ("WBS", "시작", "종료", "상태") else "left")
        ws.cell(r, C["WBS"]).number_format = "@"
        for name in ("시작", "종료"):
            ws.cell(r, C[name]).number_format = "m/d"
        ws.row_dimensions[r].height = 22
        r += 1
        for i, name, _sh, per, gate, k, dep, desc, out, pred, need in tasks:
            s, e, note = span(per)
            b = bd.get(i, {})
            row = {"WBS": i, "업무": gname, "작업": name, "설명": desc, "산출물": out, "시작": s, "종료": e,
                   "관문": d(gate) if gate else None, "주도": KIND[k][0], "방안 결정": DEP[dep][0],
                   "선행 작업": ", ".join(pred), "필요 입력(발주자·외부)": need or None,
                   "후행 작업 수": f'=SUMPRODUCT(--ISNUMBER(SEARCH(", "&{L("WBS")}{r}&",",", "&${L("선행 작업")}${R0}:${L("선행 작업")}${last}&",")))',
                   "담당자": b.get("담당") or None, "상태": b.get("상태") or "예정",
                   "완료일": d(b["완료일"]) if b.get("완료일") else None, "비고": b.get("메모") or note or None}
            for cname, _ in COLS:
                cell = ws.cell(r, C[cname], row.get(cname))
                cell.font = F(color=INK)
                cell.border = BOX
                cell.alignment = TOP if cname in WRAP or cname in ("업무", "주도", "방안 결정") else TOPC
                if cname in INPUTS:
                    cell.fill = FILL(INPUT)
            ws.cell(r, C["WBS"]).number_format = "@"
            ws.cell(r, C["WBS"]).font = F(bold=True, color=INK)
            ws.cell(r, C["작업"]).font = F(bold=True, color=INK)
            ws.cell(r, C["관문"]).font = F(bold=True, color=PINK)
            for cname in ("시작", "종료", "관문", "완료일"):
                ws.cell(r, C[cname]).number_format = "m/d"
            ws.cell(r, C["선행 작업"]).number_format = "@"
            ws.cell(r, C["후행 작업 수"]).number_format = '0;-0;"-"'
            n = max(lines(row.get(cn), COLS[C[cn] - 1][1]) for cn in WRAP)
            ws.row_dimensions[r].height = max(30, 14 * n + 6)
            r += 1
    # 입력 목록
    rng = lambda name: f"{L(name)}{R0}:{L(name)}{last}"
    for name, items in (("주도", [v[0] for v in KIND.values()]), ("방안 결정", [v[0] for v in DEP.values()]), ("상태", STATUS)):
        dv = DataValidation(type="list", formula1='"' + ",".join(items) + '"', allow_blank=True)
        dv.error, dv.errorTitle = "목록에서 고르세요: " + ", ".join(items), name
        ws.add_data_validation(dv)
        for rr in range(R0, last + 1):
            if "." in str(ws.cell(rr, C["WBS"]).value):
                dv.add(ws.cell(rr, C[name]))
    dvd = DataValidation(type="date", operator="greaterThan", formula1="DATE(2026,1,1)", allow_blank=True)
    dvd.error = "날짜로 입력(예: 1/8)"
    ws.add_data_validation(dvd)
    dvd.add(rng("완료일"))
    # 조건부 서식: 선결과제, 완료·보류·제외 흐리게
    full = f"A{R0}:{get_column_letter(len(COLS))}{last}"
    ws.conditional_formatting.add(f"{L('후행 작업 수')}{R0}:{L('후행 작업 수')}{last}",
                                  FormulaRule(formula=[f'AND(ISNUMBER(SEARCH(".",${L("WBS")}{R0})),${L("후행 작업 수")}{R0}>=3)'],
                                              font=Font(name=FN, bold=True, color="FFFFFF"), fill=FILL("FF2E7E")))
    ws.conditional_formatting.add(full, FormulaRule(formula=[f'${L("상태")}{R0}="완료"'], font=Font(name=FN, color="8AA0A8")))
    ws.conditional_formatting.add(full, FormulaRule(formula=[f'OR(${L("상태")}{R0}="보류",${L("상태")}{R0}="제외")'],
                                                    font=Font(name=FN, color="8AA0A8", strike=True)))
    ws.freeze_panes = ws.cell(R0, C["설명"])
    ws.auto_filter.ref = f"A{HR}:{get_column_letter(len(COLS))}{last}"
    ws.print_title_rows = f"{HR}:{HR}"
    ws.sheet_view.zoomScale = 90
    return last


# ── 관문 시트 ─────────────────────────────────────────────
GATE_TASK = {("1/8", "공통"): "1.3", ("1/8", "방안 3"): "2.1", ("1/22", "방안 1"): "1.5", ("1/22", "비용"): "5.2",
             ("1/29", "방안 3"): "1.6", ("2/5", "방안 2"): "1.7", ("3/5", "공통·로봇"): "4.1", ("3/12", "전체"): "5.3"}
GCOLS = [("날짜", 8), ("대상", 11), ("관문", 15), ("관련 작업", 9), ("질문", 40), ("계속 조건", 46), ("축소·보류 시", 38),
         ("결과", 9), ("결정일", 9), ("결정 메모", 32)]


def build_gates(wb):
    ws = wb.create_sheet("관문")
    head(ws, "관문: 계속·축소·보류 결정 기록", "결과·결정일·결정 메모 = 직접 입력(노란 칸). 3/12 = 범위·비용 확정")
    header_row(ws, HR, GCOLS)
    for r, (dt, name, tgt, q, ok, alt) in enumerate(GATES, R0):
        vals = [d(dt), tgt, name, GATE_TASK[(dt, tgt)], q, ok, alt, None, None, None]
        for c, v in enumerate(vals, 1):
            cell = ws.cell(r, c, v)
            cell.font = F(color=INK)
            cell.border = BOX
            cell.alignment = TOPC if c in (1, 4, 8, 9) else TOP
            if c >= 8:
                cell.fill = FILL(INPUT)
        ws.cell(r, 1).number_format = ws.cell(r, 9).number_format = "m/d"
        ws.cell(r, 1).font = F(bold=True, color=PINK)
        ws.cell(r, 3).font = F(bold=True, color=INK)
        ws.cell(r, 4).number_format = "@"
        ws.row_dimensions[r].height = max(30, 14 * max(lines(q, 40), lines(ok, 46), lines(alt, 38)) + 6)
    last = R0 + len(GATES) - 1
    dv = DataValidation(type="list", formula1='"' + ",".join(RESULT) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"H{R0}:H{last}")
    ws.freeze_panes = "E5"
    return last


# ── 요약 시트 ─────────────────────────────────────────────
def build_summary(wb, last, glast):
    ws = wb.create_sheet("요약")
    head(ws, "요약", "WBS·관문 시트에서 수식으로 집계. 상태를 바꾸면 자동 반영")
    for col, w in zip("ABCDEFG", (22, 9, 9, 3, 22, 9, 9)):
        ws.column_dimensions[col].width = w
    rng = lambda name: f"WBS!${get_column_letter(C[name])}${R0}:${get_column_letter(C[name])}${last}"
    task = f'{rng("WBS")},"*.*"'

    def block(r, c, title, rows, crit_col, extra=True):
        hdr = [title, "작업 수", "완료"] if extra else [title, "작업 수"]
        for j, h in enumerate(hdr):
            cell = ws.cell(r, c + j, h)
            cell.font = F(bold=True, color="FFFFFF")
            cell.fill = FILL(INK)
            cell.alignment = Alignment(horizontal="center" if j else "left")
        for i, label in enumerate(rows, r + 1):
            ws.cell(i, c, label).font = F(color=INK)
            ref = ws.cell(i, c).coordinate
            ws.cell(i, c + 1, f"=COUNTIFS({task},{rng(crit_col)},{ref})")
            if extra:
                ws.cell(i, c + 2, f'=COUNTIFS({task},{rng(crit_col)},{ref},{rng("상태")},"완료")')
            for j in range(len(hdr)):
                ws.cell(i, c + j).border = BOX
                if j:
                    ws.cell(i, c + j).alignment = Alignment(horizontal="center")
                    ws.cell(i, c + j).font = F(color=INK)
        t = r + len(rows) + 1
        ws.cell(t, c, "합계").font = F(bold=True, color=INK)
        for j in range(1, len(hdr)):
            col = get_column_letter(c + j)
            ws.cell(t, c + j, f"=SUM({col}{r + 1}:{col}{t - 1})").font = F(bold=True, color=INK)
            ws.cell(t, c + j).alignment = Alignment(horizontal="center")
        for j in range(len(hdr)):
            ws.cell(t, c + j).border = Border(top=Side(style="medium", color=INK))
        return t

    ws["A4"] = "전체 작업"
    ws["B4"] = f"=COUNTIF({task})"
    ws["E4"] = "완료율"
    ws["F4"] = f'=IF(B4=0,0,COUNTIFS({task},{rng("상태")},"완료")/B4)'
    ws["F4"].number_format = "0%"
    for c in ("A4", "E4"):
        ws[c].font = F(bold=True, color=INK, size=11)
    for c in ("B4", "F4"):
        ws[c].font = F(bold=True, color=PINK, size=14)
    t1 = block(6, 1, "업무", [g for _, g in GROUPS], "업무")
    block(6, 5, "방안 결정", [v[0] for v in DEP.values()], "방안 결정")
    t2 = block(t1 + 2, 1, "주도", [v[0] for v in KIND.values()], "주도")
    block(t1 + 2, 5, "상태", STATUS, "상태", extra=False)
    r = t2 + 2
    ws.cell(r, 1, "관문 결과").font = F(bold=True, color="FFFFFF")
    ws.cell(r, 2, "건수").font = F(bold=True, color="FFFFFF")
    for c in (1, 2):
        ws.cell(r, c).fill = FILL(INK)
    ws.cell(r, 2).alignment = Alignment(horizontal="center")
    for i, label in enumerate(RESULT + ["미결정"], r + 1):
        ws.cell(i, 1, label).font = F(color=INK)
        f = (f'=COUNTBLANK(관문!$H${R0}:$H${glast})' if label == "미결정" else f'=COUNTIF(관문!$H${R0}:$H${glast},A{i})')
        ws.cell(i, 2, f).alignment = Alignment(horizontal="center")
        for c in (1, 2):
            ws.cell(i, c).border = BOX


# ── 사용법 시트 ────────────────────────────────────────────
def build_guide(wb):
    ws = wb.create_sheet("사용법")
    ws.column_dimensions["A"].width = 20
    ws.column_dimensions["B"].width = 92
    head(ws, "사용법", "열 뜻, 입력 칸, 분류 기준")
    rows = [("입력 칸", None),
            ("노란 칸", "WBS 시트의 담당자·상태·완료일·비고, 관문 시트의 결과·결정일·결정 메모. 그 외 칸도 수정 가능"),
            ("상태", "예정 · 진행 · 검토 · 회신 대기 · 완료 · 보류 · 제외 중 선택. 완료는 흐린 글씨, 보류·제외는 취소선"),
            ("과업 보드", "노란 칸 값은 docs/project/board.csv에서 다시 만들 때 덮어씀. 계속 쓸 상태는 과업 보드에 기록"),
            ("작업 추가", "업무 행 아래 같은 업무 범위 안에 행 삽입. WBS 번호는 '1.8'처럼 텍스트, 후행 작업 수는 위 행 수식 복사"),
            ("선행 작업", "끝나야 시작할 수 있는 작업의 WBS 번호를 쉼표+공백으로 구분(예: 1.3, 6.2). 후행 작업 수가 이 값으로 계산됨"),
            ("열 뜻", None),
            ("후행 작업 수", "이 작업이 끝나야 시작하는 작업 수(수식). 3개 이상 분홍 = 선결과제"),
            ("업무 행", "시작 = 하위 작업 최소, 종료 = 최대, 상태 = 완료 수/작업 수(모두 수식)"),
            ("관문", "계속·축소·보류 또는 확정 결정 날짜. 질문·조건은 관문 시트"),
            ("필요 입력", "발주자·외부에서 받아야 시작·완료할 수 있는 것"),
            ("주도", None)]
    rows += [(v[0], t) for v, t in zip(KIND.values(), ("Claude가 초안·분석을 만들고 총괄 측이 검토·결정",
                                                       "총괄 측과 Claude가 함께 수행(현장·대외 확인은 총괄 측, 정리·설계는 Claude)",
                                                       "현장 시험·발주자 대면·계약처럼 총괄 측이 직접 수행, Claude는 준비물 지원",
                                                       "시험기관·관세사·운송사 등 외부가 수행, 총괄 측이 관리"))]
    rows += [("방안 결정", None)]
    rows += [(v[0], f"{v[1]} · {v[2]}") for v in DEP.values()]
    r = 4
    for k, v in rows:
        a, b = ws.cell(r, 1, k), ws.cell(r, 2, v)
        if v is None:
            a.font = F(bold=True, color="FFFFFF")
            a.fill = b.fill = FILL(INK)
        else:
            a.font = F(bold=True, color=INK)
            b.font = F(color=INK)
            b.alignment = Alignment(wrap_text=True, vertical="top")
            a.alignment = Alignment(vertical="top")
            a.border = b.border = BOX
            if k == "노란 칸":
                a.fill = FILL(INPUT)
            ws.row_dimensions[r].height = max(18, 14 * lines(v, 92) + 4)
        r += 1


def build():
    wb = Workbook()
    wb._named_styles["Normal"].font = Font(name=FN, size=10)
    last = build_wbs(wb)
    glast = build_gates(wb)
    build_summary(wb, last, glast)
    build_guide(wb)
    for ws in wb.worksheets:  # 인쇄: A4 가로, 너비 한 장
        ws.page_setup.orientation = "landscape"
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.properties.title = "배송 자동화 WBS"
    wb.properties.created = wb.properties.modified = datetime(2026, 12, 25)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    print(OUT, f"WBS 행 {R0}~{last}, 관문 {len(GATES)}")


if __name__ == "__main__":
    build()
