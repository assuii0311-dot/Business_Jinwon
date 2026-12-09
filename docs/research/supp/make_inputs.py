"""보충 수집 입력 파일을 만든다(중복 확인·유형 꼬리표·가격 공백 목록).

python3 make_inputs.py   (docs/research/supp/ 에서)
"""
import csv, json, os
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(HERE)
OUT = os.path.join(HERE, "inputs")
os.makedirs(OUT, exist_ok=True)


def w(name, header, rows):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as f:
        t = csv.writer(f, delimiter="\t", lineterminator="\n")
        t.writerow(header)
        for r in rows:
            t.writerow(["" if v is None else str(v).replace("\t", " ").replace("\n", " ") for v in r])
    print(name, len(rows))


# 1) 이미 모은 근거의 URL(중복 확인용)
ws = load_workbook(os.path.join(R, "evidence-log.xlsx"), read_only=True)["근거 기록부"]
hdr = next(ws.iter_rows(max_row=1, values_only=True))
H = {h: i for i, h in enumerate(hdr)}
rows = []
for r in ws.iter_rows(min_row=2, values_only=True):
    if not r[0]:
        continue
    rows.append([r[H["근거 ID"]], r[H["조사 항목 ID"]], r[H["언어"]], r[H["원문 확인"]], r[H["URL·파일"]]])
w("known_urls.tsv", ["근거 ID", "조사 항목 ID", "언어", "원문 확인", "URL"], rows)

# 2) 이미 아는 회사·기관(이름만, 중복 확인용)
ws = load_workbook(os.path.join(R, "player-db.xlsx"), read_only=True)["롱리스트"]
hdr = next(ws.iter_rows(max_row=1, values_only=True))
H = {h: i for i, h in enumerate(hdr)}
rows = [[r[H["ID"]], r[H["이름"]], r[H["국가"]], r[H["카테고리"]]] for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
w("known_players.tsv", ["ID", "이름", "국가", "카테고리"], rows)

# 3) 조사 항목 ID(근거에 붙이는 꼬리표)
rows = [[r["ID"], r["영역"], r["세부 분류"], r["주제"]] for r in csv.DictReader(open(os.path.join(R, "research-backlog.csv"), encoding="utf-8-sig"))]
w("items.tsv", ["ID", "영역", "세부 분류", "주제"], rows)

# 4) 1개 단가가 없는 도감 유형(가격 묶음용)
atlas = json.load(open(os.path.join(R, "atlas", "atlas.json"), encoding="utf-8"))
cost = json.load(open(os.path.join(R, "atlas", "cost.json"), encoding="utf-8"))["types"]
rows = []
for t in atlas:
    c = cost.get(t["id"]) or {}
    if c.get("buy"):
        continue
    prods = []
    for p in (t.get("products") or [])[:8]:
        prods.append(f'{p.get("name","")}({p.get("maker","")})')
    has = "월 렌탈 있음" if c.get("rent") else ""
    other = "단가 아닌 금액만 있음" if (c.get("pts") and not c.get("buy")) else "금액 없음"
    rows.append([t["id"], t["class"], t["name"], t.get("name_en", ""), t.get("what", ""), other, has, "; ".join(prods)])
w("price_gaps.tsv", ["유형 ID", "분류", "이름", "영문", "무엇", "현재 금액 자료", "렌탈", "대표 제품(최대 8)"], rows)
