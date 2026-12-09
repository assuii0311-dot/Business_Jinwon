"""SF-03/SF-07 device pages from forms.json + atlas.json. Usage: python3 build_sfdev.py [repo_r3_dir]"""
import json, os, re, sys, shutil
from urllib.parse import quote_plus
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
B = os.path.dirname(os.path.abspath(__file__))
ATL = "/home/user/Business_Jinwon/docs/research/atlas"
REPO = sys.argv[1] if len(sys.argv) > 1 else None
F = json.load(open(f"{B}/forms/forms.json", encoding="utf-8"))
A = {t["id"]: t for t in json.load(open(f"{ATL}/atlas.json", encoding="utf-8"))}
sys.path.insert(0, ATL)
import costxl
CO = json.load(open(f"{ATL}/cost.json", encoding="utf-8"))
PICK = ["SF-03", "SF-07"]
cands, types = [], {}
for c in F["candidates"]:
    if c["id"] not in PICK:
        continue
    st = []
    for name in F["matrix"]["rows"]:
        v = c["stages"].get(name) or {}
        ids = [t["id"] for t in v.get("types", [])]
        st.append({"name": name, "how": v.get("how", ""), "manual": v.get("manual", ""), "ids": ids})
        for i in ids:
            types[i] = A[i]
    cands.append({"id": c["id"], "name": c["name"], "summary": c["summary"], "build_note": c.get("build_note", ""),
                  "mix_note": c.get("mix_note", ""), "money_cov": c["money"]["coverage"], "korea_cov": c["korea"]["coverage"].split(",")[0],
                  "whole": c["seen_where"].get("whole_combination", ""), "stages": st})
data = {"cands": cands, "types": types}
# page: copy card CSS and card() from the atlas page
ap = open(f"{ATL}/index.html", encoding="utf-8").read()
css = "\n".join(l for l in ap.splitlines() if re.match(r"^(\.grid|\.card|\.lab|\.cl\{|\.lvl|\.new|\.cb|\.en|\.what|\.fl|dl\.sp|\.pt|\.use|\.dot|\.var|\.sl|\.links|details\.det|\.det|\.prod|\.cost)", l))
m = re.search(r"^function won\(v\).*?^function card\(t\)\{.*?^\}\n", ap, re.S | re.M)
tpl = open(f"{B}/site/sfdev.tpl.html", encoding="utf-8").read().replace("/*CARDCSS*/", css).replace("/*CARDFN*/", m.group(0))
os.makedirs(f"{B}/site/sfdev", exist_ok=True)
open(f"{B}/site/sfdev/index.html", "w", encoding="utf-8").write(tpl)
open(f"{B}/site/sfdev/data.json", "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False))
emb = tpl.replace('<script type="application/json" id="embedded"></script>',
                  '<script type="application/json" id="embedded">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>")
open(f"{B}/site/sfdev/standalone.html", "w", encoding="utf-8").write(emb)
# xlsx
gi = lambda q: "https://www.google.com/search?tbm=isch&q=" + quote_plus(q) if q else ""
yt = lambda q: "https://www.youtube.com/results?search_query=" + quote_plus(q) if q else ""
wb = Workbook(); wb.remove(wb.active)
def sheet(name, head, rows, widths):
    ws = wb.create_sheet(name); ws.append(head)
    for r in rows: ws.append(r)
    for i, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = w
    for c in ws[1]: c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor="D9F2E6")
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "D2"; ws.auto_filter.ref = ws.dimensions
for c in cands:
    rows = []
    for s in c["stages"]:
        if not s["ids"]:
            rows.append([s["name"], "", "(기기 없음)", s["how"] or "현행 수작업 유지", s["manual"]] + [""] * 16)
        for i in s["ids"]:
            t = A[i]; cs = t.get("cases") or {}
            rows.append([s["name"], i, t["name"], s["how"], s["manual"], t.get("what"), t.get("looks"), t.get("how"), t.get("size"),
                         t.get("capacity"), t.get("price"), t.get("price_type"), t.get("scale"), t.get("hospital"), t.get("other"),
                         t.get("korea"), t.get("watch"), f"{cs.get('hospital', 0)}/{cs.get('other', 0)}", len(t.get("variants") or []),
                         gi(t.get("search_en")), yt(t.get("search_en"))])
    sheet(f"{c['id']} {c['name']}"[:31], ["단계", "유형 ID", "기기 유형", "이 후보에서 하는 일", "사람 몫", "무엇", "생김새", "작동", "크기", "용량",
          "가격", "가격 유형", "도입 단위", "병원", "병원 밖", "국내", "알려진 문제", "사례(병원/병원 밖)", "변형 수", "이미지 검색", "영상 검색"], rows,
          [10, 9, 22, 30, 24, 34, 38, 38, 30, 28, 36, 10, 26, 36, 36, 32, 32, 9, 6, 30, 30])
sheet("변형", ["후보", "유형 ID", "기기 유형", "변형", "영어 이름", "무엇", "생김새", "제품 예", "이미지 검색", "영상 검색"],
      [[",".join(c["id"] for c in cands if any(i in s["ids"] for s in c["stages"])), i, A[i]["name"], v.get("name"), v.get("name_en"), v.get("what"),
        v.get("looks"), ", ".join(v.get("examples") or []), gi(v.get("search_en")), yt(v.get("search_en"))]
       for i in types for v in (A[i].get("variants") or [])], [12, 9, 22, 22, 22, 34, 38, 34, 30, 30])
sheet("대표 제품", ["후보", "유형 ID", "기기 유형", "제품", "회사", "국가", "분야", "URL", "URL 메모", "출처"],
      [[",".join(c["id"] for c in cands if any(i in s["ids"] for s in c["stages"])), i, A[i]["name"], p.get("name"), p.get("maker"),
        p.get("country"), p.get("field"), p.get("url"), p.get("url_note"), p.get("src")]
       for i in types for p in (A[i].get("products") or [])], [12, 9, 22, 26, 20, 10, 10, 50, 24, 12])
# 예상 비용: 후보마다 계산 시트(방식·수량·직접 단가는 노란 칸), 비용 근거, 환율
for c in cands:
    ids = list(dict.fromkeys(i for s in c["stages"] for i in s["ids"]))
    ws = wb.create_sheet(f"{c['id']} 예상 비용")
    ws.append(["유형 ID", "기기 유형", "단계", "1개 단위", "방식", "수량", "직접 넣은 1개 단가(원)", "1개 구매 최저(원)", "1개 구매 최고(원)",
               "월 렌탈 최저(원)", "월 렌탈 최고(원)", "초기 비용 최저(원)", "초기 비용 최고(원)", "월 비용 최저(원)", "월 비용 최고(원)",
               "상태", "최고/최저 배수", "금액 근거 수", "비용 메모"])
    for n, i in enumerate(ids, 2):
        co = A[i].get("cost") or {}
        mode = "구매" if co.get("buy") else "월 렌탈" if co.get("rent") else "구매"
        st = next(s["name"] for s in c["stages"] if i in s["ids"])
        a = f"$A{n}"
        ws.append([i, A[i]["name"], st, co.get("unit", ""), mode, 1, None,
                   costxl.unit_formula(a, "구매", "MINIFS"), costxl.unit_formula(a, "구매", "MAXIFS"),
                   costxl.unit_formula(a, "월 렌탈·구독", "MINIFS"), costxl.unit_formula(a, "월 렌탈·구독", "MAXIFS"),
                   f'=IF(E{n}="구매",IF(G{n}<>"",F{n}*G{n},IF(H{n}<>"",F{n}*H{n},0)),0)',
                   f'=IF(E{n}="구매",IF(G{n}<>"",F{n}*G{n},IF(I{n}<>"",F{n}*I{n},0)),0)',
                   f'=IF(E{n}="월 렌탈",IF(G{n}<>"",F{n}*G{n},IF(J{n}<>"",F{n}*J{n},0)),0)',
                   f'=IF(E{n}="월 렌탈",IF(G{n}<>"",F{n}*G{n},IF(K{n}<>"",F{n}*K{n},0)),0)',
                   f'=IF(OR(E{n}="빼기",F{n}=0),"뺌",IF(G{n}<>"","직접 단가",IF(IF(E{n}="구매",H{n},J{n})="","견적 필요","")))',
                   f'=IF(E{n}="구매",IF(AND(H{n}<>"",H{n}>0),ROUND(I{n}/H{n},1),""),IF(AND(J{n}<>"",J{n}>0),ROUND(K{n}/J{n},1),""))',
                   costxl.count_formula(a), co.get("note") or co.get("nodata") or ""])
    last = len(ids) + 1
    dv = DataValidation(type="list", formula1='"구매,월 렌탈,빼기"', allow_blank=False)
    ws.add_data_validation(dv); dv.add(f"E2:E{last}")
    for r in range(2, last + 1):
        for col in (5, 6, 7):
            ws.cell(r, col).fill = costxl.INPUT_FILL
        for col in range(7, 16):
            ws.cell(r, col).number_format = costxl.WON
        for col in range(1, 20):
            ws.cell(r, col).alignment = Alignment(wrap_text=True, vertical="top")
    t0 = last + 2
    summ = [("초기 비용(구매) 최저", f"=SUM(L2:L{last})"), ("초기 비용(구매) 최고", f"=SUM(M2:M{last})"),
            ("월 비용(렌탈) 최저", f"=SUM(N2:N{last})"), ("월 비용(렌탈) 최고", f"=SUM(O2:O{last})"),
            ("연 비용(월×12) 최저", f"=B{t0+2}*12"), ("연 비용(월×12) 최고", f"=B{t0+3}*12"),
            ("견적 필요 유형 수", f'=COUNTIF(P2:P{last},"견적 필요")')]
    for k, (lab, f) in enumerate(summ):
        ws.cell(t0 + k, 1, lab).font = Font(bold=True)
        cl = ws.cell(t0 + k, 2, f); cl.font = Font(bold=True)
        if k < 6:
            cl.number_format = costxl.WON
    ws.cell(t0 + len(summ) + 1, 1, "노란 칸(방식: 구매·월 렌탈·빼기, 수량, 직접 넣은 1개 단가)을 고치면 합계가 바뀐다. 직접 단가를 넣으면 그 값을 쓰고(월 렌탈이면 월 단가), 비우면 '비용 근거' 시트에서 유형 1개 단가인 금액의 최저~최고를 쓴다. 최고/최저 배수가 큰 유형은 규모가 다른 제품이 섞인 것이라 '비용 근거'에서 금액 하나를 골라 직접 단가에 넣을 수 있다.")
    ws.cell(t0 + len(summ) + 2, 1, "1개 단가가 있는 유형만 더하고, 설치·연동·유지보수 같은 부대 금액은 '비용 근거' 시트에만 있다. 점수·추천이 아니라 자료에 있는 금액의 합이다.")
    for i_, w in enumerate([10, 22, 10, 16, 10, 7, 14, 14, 14, 14, 14, 15, 15, 15, 15, 10, 9, 8, 40], 1):
        ws.column_dimensions[get_column_letter(i_)].width = w
    for cl in ws[1]:
        cl.font = Font(bold=True); cl.fill = PatternFill("solid", fgColor="D9F2E6"); cl.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"
costxl.add_points_sheet(wb, [(i, A[i]["name"], A[i].get("cost")) for i in types])
costxl.add_fx_sheet(wb, CO)
wb.calculation.fullCalcOnLoad = True
wb.save(f"{B}/site/sfdev/sf03-sf07-devices.xlsx")
both = [i for i in types if all(any(i in s["ids"] for s in c["stages"]) for c in cands)]
print("types", len(types), "both", both, {c["id"]: len({i for s in c["stages"] for i in s["ids"]}) for c in cands}, "json", len(json.dumps(data, ensure_ascii=False).encode()))
if REPO:
    shutil.copy(f"{B}/site/sfdev/standalone.html", f"{REPO}/sf03-sf07-devices.html")
    shutil.copy(f"{B}/site/sfdev/sf03-sf07-devices.xlsx", f"{REPO}/sf03-sf07-devices.xlsx")
    shutil.copy(__file__, f"{REPO}/scripts/build_sfdev.py")
