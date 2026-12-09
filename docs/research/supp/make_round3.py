"""메우기 2차: 1차 메우기(G01~G22)에서 검색 예산이 떨어져 시도하지 못한 행('확인 불가' + 메모 '미시도')만 다시 묶는다.
python3 docs/research/supp/make_round3.py
- 입력 행은 1차 입력(gap/in/G??.json) 그대로이고 gid도 같다. 결과의 scope 판정은 1차 판정을 덮는다(merge_supp.py가 뒤 묶음을 우선).
- 묶음 G25부터, 묶음당 30행 안팎, 검색 예산 34. 세션당 묶음 5개(170회)까지.
"""
import glob
import json
import os
import re

B = os.path.dirname(os.path.abspath(__file__))
gap_in = {}
for f in sorted(glob.glob(os.path.join(B, "gap", "in", "G*.json"))):
    d = json.load(open(f, encoding="utf-8"))
    for r in d["rows"]:
        if "gid" in r:
            gap_in[r["gid"]] = (d["kind"], r)
todo = []
for f in sorted(glob.glob(os.path.join(B, "raw", "G[0-2][0-9].json"))):
    if int(os.path.basename(f)[1:3]) > 22:
        continue
    for x in json.load(open(f, encoding="utf-8")).get("scope", []):
        if x.get("verdict") == "확인 불가" and re.search(r"미시도", x.get("note", "")) and x.get("gid") in gap_in:
            todo.append(gap_in[x["gid"]])
# 같은 국가·출처끼리 모이도록 정렬하고 30행 안팎으로 자른다
todo.sort(key=lambda kr: (kr[0], kr[1].get("country", ""), kr[1].get("list_source", ""), kr[1]["gid"]))
n = max(1, round(len(todo) / 30))
size = -(-len(todo) // n)
index = []
for i in range(n):
    part = todo[i * size:(i + 1) * size]
    if not part:
        continue
    cid = f"G{25 + i:02d}"
    kind = "회사" if all(k == "회사" for k, _ in part) else "제품" if all(k == "제품" for k, _ in part) else "회사"
    json.dump({"chunk": cid, "kind": kind, "search_budget": 34, "round": "메우기 2차(1차 미시도 행)", "rows": [r for _, r in part]},
              open(os.path.join(B, "gap", "in", cid + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    index.append({"chunk": cid, "kind": kind, "rows": len(part), "search_budget": 34, "out": f"docs/research/supp/raw/{cid}.json"})
ses = {}
for j, c in enumerate(index):
    ses.setdefault("GF" if j < 5 else "GG", []).append(c["chunk"])
idx = json.load(open(os.path.join(B, "gap", "index.json"), encoding="utf-8"))
idx["chunks"] = [c for c in idx["chunks"] if int(c["chunk"][1:]) < 25] + index
idx["sessions"] = {k: v for k, v in idx["sessions"].items() if k not in ("GF", "GG")}
idx["sessions"].update(ses)
idx["round3"] = {"rows": len(todo), "chunks": [c["chunk"] for c in index], "sessions": ses}
json.dump(idx, open(os.path.join(B, "gap", "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("미시도 행", len(todo), "묶음", [(c["chunk"], c["rows"]) for c in index], "세션", ses)
