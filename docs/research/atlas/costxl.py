"""예상 비용을 xlsx에 넣는 공용 함수: 환율 시트, 비용 근거 시트(원화 환산 수식), 유형별 단가 수식.
환율 시트의 값을 고치면 원화 금액과 합계가 다시 계산된다."""
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

PTS = "'비용 근거'"
FXS = "'환율'"
HEAD_FILL = PatternFill("solid", fgColor="D9F2E6")
INPUT_FILL = PatternFill("solid", fgColor="FFF2CC")
WON = '#,##0"원"'


def _style(ws, widths, freeze="B2"):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = HEAD_FILL
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = freeze


def add_fx_sheet(wb, co):
    ws = wb.create_sheet("환율")
    ws.append(["통화", "1단위 원화", "어떻게 정했나", "근거 링크"])
    for cur, f in co["fx"].items():
        ws.append([cur, f["rate"], f["how"], f["src"]])
    for r in ws.iter_rows(min_row=2):
        r[1].number_format = "#,##0.00##"
        r[1].fill = INPUT_FILL
        for c in r:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    n = ws.max_row + 2
    ws.cell(n, 1, "노란 칸을 고치면 '비용 근거'의 원화 금액과 단가·합계 수식이 다시 계산된다. 빈 칸 통화는 원화로 바꾸지 않는다.")
    ws.cell(n + 1, 1, f"기준일 {co['fx_date']}, 물가 보정 없음.")
    _style(ws, [8, 14, 70, 60])
    return ws


def add_points_sheet(wb, recs):
    """recs: [(id, name, cost)]"""
    ws = wb.create_sheet("비용 근거")
    ws.append(["유형 ID", "유형 이름", "항목", "최저(원래 통화)", "최고(원래 통화)", "통화", "비용 종류", "무엇 1개당",
               "유형 1개 단가", "자료 시점", "근거 ID", "쓰임", "조건·메모", "원화 최저", "원화 최고"])
    r = 1
    for i, name, c in recs:
        for p in (c or {}).get("pts") or []:
            r += 1
            k = f"VLOOKUP($F{r},{FXS}!$A:$B,2,FALSE)"
            ws.append([i, name, p["l"], p["lo"], p["hi"], p["c"], p["b"], p["per"], "예" if p["u"] else "아니오",
                       p["y"], p["s"], p["f"], p["n"],
                       f'=IFERROR(IF({k}>0,D{r}*{k},""),"")', f'=IFERROR(IF({k}>0,E{r}*{k},""),"")'])
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        row[3].number_format = row[4].number_format = "#,##0.##"
        row[13].number_format = row[14].number_format = WON
    _style(ws, [10, 20, 34, 14, 14, 7, 14, 12, 8, 9, 10, 8, 40, 16, 16], "C2")
    ws.auto_filter.ref = ws.dimensions
    return ws


def unit_formula(idcell, basis, fn):
    """유형 1개 단가(원화) 최저/최고. 금액이 없으면 빈 칸."""
    crit = f'{PTS}!$A:$A,{idcell},{PTS}!$G:$G,"{basis}",{PTS}!$I:$I,"예"'
    return (f'=IF(COUNTIFS({crit},{PTS}!$N:$N,">0")=0,"",'
            f'_xlfn.{fn}({PTS}!$N:$N,{crit}))') if fn == "MINIFS" else (
            f'=IF(COUNTIFS({crit},{PTS}!$O:$O,">0")=0,"",_xlfn.{fn}({PTS}!$O:$O,{crit}))')


def count_formula(idcell):
    return f"=COUNTIF({PTS}!$A:$A,{idcell})"
