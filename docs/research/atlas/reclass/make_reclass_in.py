"""보충 수집의 NEW 근거·새 방식 카드·G24 결과를 도감 유형 나누기(RECLASS_RULES.md) 입력으로 쓴다.
Usage: python3 make_reclass_in.py [research_dir] [작업 폴더]   (기본: 저장소 docs/research, reclass/in)
"""
import json
import os
import sys

from openpyxl import load_workbook

B = os.path.dirname(os.path.abspath(__file__))
RES = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(B, "..", ".."))
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(B, "in")
os.makedirs(OUT, exist_ok=True)
s = lambda v: "" if v is None else str(v).strip().replace("\n", " ").replace("|", "/")
atlas = json.load(open(os.path.join(B, "..", "atlas.json"), encoding="utf-8"))

with open(os.path.join(OUT, "types.md"), "w", encoding="utf-8") as f:
    f.write("# 도감 유형 목록\n\nID | 분류 | 이름 | 무엇 | 작동 | 변형(이름: 무엇)\n--- | --- | --- | --- | --- | ---\n")
    for t in atlas:
        vs = "; ".join(f"{v.get('name')}: {v.get('what', '')}" for v in t.get("variants") or [])
        f.write(f"{t['id']} | {s(t.get('class'))} | {s(t['name'])} ({s(t.get('name_en'))}) | {s(t.get('what'))} | {s(t.get('how'))} | {s(vs)}\n")

ws = load_workbook(os.path.join(RES, "evidence-log.xlsx"), read_only=True)["근거 기록부"]
rows = list(ws.iter_rows(values_only=True))
H = {h: i for i, h in enumerate(rows[0])}
items = [r for r in rows[1:] if r[0] and s(r[H["수집 차수"]]).startswith("보충") and s(r[H["조사 항목 ID"]]).startswith("NEW")]
with open(os.path.join(OUT, "items.md"), "w", encoding="utf-8") as f:
    f.write(f"# NEW 근거 {len(items)}건\n\n근거 ID | 구간 | 방식(원문 표현) | 요약 | 출처명 | URL\n--- | --- | --- | --- | --- | ---\n")
    for r in items:
        f.write(" | ".join(s(r[H[k]]) for k in ("근거 ID", "구간", "방식(원문 표현)", "내용 요약", "출처명", "URL·파일")) + "\n")

tw = load_workbook(os.path.join(RES, "tech-cards.xlsx"), read_only=True)["새 방식 카드(보충)"]
trows = list(tw.iter_rows(values_only=True))
with open(os.path.join(OUT, "cards.md"), "w", encoding="utf-8") as f:
    f.write(f"# 새 방식 카드 {len(trows) - 1}장\n\n")
    for r in trows[1:]:
        f.write(f"## {s(r[0])} {s(r[2])}\n\n" + "\n".join(f"- {s(h)}: {s(v)}" for h, v in zip(trows[0][3:], r[3:]) if s(v)) + "\n\n")

SUPP = os.path.join(RES, "supp") if os.path.isdir(os.path.join(RES, "supp")) else os.path.normpath(os.path.join(B, "..", "..", "supp"))
g24 = os.path.join(SUPP, "raw", "G24.json")
gin = os.path.join(SUPP, "gap", "in", "G24.json")
with open(os.path.join(OUT, "g24.md"), "w", encoding="utf-8") as f:
    f.write("# 새 유형 묶음(G24)\n\n## 입력 유형\n\n")
    if os.path.exists(gin):
        for r in json.load(open(gin, encoding="utf-8"))["rows"]:
            f.write(f"- {s(r.get('name'))}: {s(r.get('note'))}\n")
    if os.path.exists(g24):
        d = json.load(open(g24, encoding="utf-8"))
        f.write("\n## 결과 카드\n\n")
        for c in d.get("tech_cards", []):
            f.write(f"### {s(c.get('name'))}\n\n" + "\n".join(f"- {k}: {s(v)}" for k, v in c.items() if k not in ("name", "evidence_refs") and s(v)) + "\n\n")
        f.write("## 결과 근거의 방식(원문 표현)\n\n")
        for e in d.get("evidence", []):
            f.write(f"- {s(e.get('method'))}: {s(e.get('summary'))[:160]}\n")
print("유형", len(atlas), "NEW 근거", len(items), "카드", len(trows) - 1, "->", OUT)
