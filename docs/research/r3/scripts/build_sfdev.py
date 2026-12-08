"""SF-03/SF-07 device pages from forms.json + atlas.json. Usage: python3 build_sfdev.py [repo_r3_dir]"""
import json, os, re, sys, shutil
from urllib.parse import quote_plus
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
B = os.path.dirname(os.path.abspath(__file__))
ATL = "/home/user/Business_Jinwon/docs/research/atlas"
REPO = sys.argv[1] if len(sys.argv) > 1 else None
F = json.load(open(f"{B}/forms/forms.json", encoding="utf-8"))
A = {t["id"]: t for t in json.load(open(f"{ATL}/atlas.json", encoding="utf-8"))}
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
css = "\n".join(l for l in ap.splitlines() if re.match(r"^(\.grid|\.card|\.lab|\.cl\{|\.lvl|\.new|\.cb|\.en|\.what|\.fl|dl\.sp|\.pt|\.use|\.dot|\.var|\.sl|\.links|details\.det|\.det|\.prod)", l))
m = re.search(r"^function card\(t\)\{.*?^\}\n", ap, re.S | re.M)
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
wb.save(f"{B}/site/sfdev/sf03-sf07-devices.xlsx")
both = [i for i in types if all(any(i in s["ids"] for s in c["stages"]) for c in cands)]
print("types", len(types), "both", both, {c["id"]: len({i for s in c["stages"] for i in s["ids"]}) for c in cands}, "json", len(json.dumps(data, ensure_ascii=False).encode()))
if REPO:
    shutil.copy(f"{B}/site/sfdev/standalone.html", f"{REPO}/sf03-sf07-devices.html")
    shutil.copy(f"{B}/site/sfdev/sf03-sf07-devices.xlsx", f"{REPO}/sf03-sf07-devices.xlsx")
    shutil.copy(__file__, f"{REPO}/scripts/build_sfdev.py")
