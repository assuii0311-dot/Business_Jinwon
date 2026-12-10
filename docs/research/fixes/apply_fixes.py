"""원문 대조 정정을 기술 카드·사례 기록에 적용한다.

python3 apply_fixes.py --check out/F1.json [...]   결과 파일만 확인(엑셀은 고치지 않음)
python3 apply_fixes.py [xlsx 폴더]                 out/*.json을 모두 적용(기본: docs/research)

정정은 merge_supp.py가 만든 파일 위에 적용한다. merge_supp.py를 다시 돌리면 마지막에 이 스크립트를 부른다.
적용한 내용은 각 시트의 '원문 대조 정정(2026-12-10)' 칸에 남는다.
"""
import glob
import json
import os
import sys

from openpyxl import load_workbook
from openpyxl.styles import Alignment

HERE = os.path.dirname(os.path.abspath(__file__))
FIXCOL = "원문 대조 정정(2026-12-10)"
SHEETS = {
    ("tech-cards.xlsx", "기술 카드"): "항목 ID",
    ("tech-cards.xlsx", "새 방식 카드(보충)"): "ID",
    ("case-log.xlsx", "사례"): "사례 ID",
    ("case-log.xlsx", "체인 사례"): "ID",
}
RESULT = {"고침", "그대로", "판단 불가"}


def load_inputs():
    recs = {}
    for p in sorted(glob.glob(os.path.join(HERE, "in", "F*.json"))):
        for r in json.load(open(p, encoding="utf-8"))["records"]:
            recs[(r["sheet"], str(r["id"]))] = r
    return recs


def check(path, recs):
    err = []
    d = json.load(open(path, encoding="utf-8"))
    stem = os.path.splitext(os.path.basename(path))[0]
    if d.get("batch") != stem:
        err.append(f"batch 값({d.get('batch')})이 파일 이름({stem})과 다름")
    inp = json.load(open(os.path.join(HERE, "in", stem + ".json"), encoding="utf-8"))["records"]
    want = {(r["sheet"], str(r["id"])) for r in inp}
    got = set()
    n_edit = 0
    for r in d.get("records", []):
        key = (r.get("sheet"), str(r.get("id")))
        got.add(key)
        src = recs.get(key)
        if not src:
            err.append(f"입력에 없는 레코드 {key}")
            continue
        fields = dict(src["fields"])
        for j, e in enumerate(r.get("edits", [])):
            col = e.get("col")
            if col not in fields:
                err.append(f"{key} edits[{j}] 없는 칸 {col}")
                continue
            old = e.get("old", "")
            c = fields[col].count(old) if old else 0
            if c != 1:
                err.append(f"{key} edits[{j}] '{col}'에서 old가 {c}번 나옴: {old[:60]}")
                continue
            fields[col] = fields[col].replace(old, e.get("new", ""), 1)
            n_edit += 1
        want_ev = {f["ev"] for f in src["flagged"]}
        got_ev = {}
        for c in r.get("checked", []):
            got_ev[c.get("ev")] = c
            if c.get("result") not in RESULT:
                err.append(f"{key} checked {c.get('ev')} result={c.get('result')}")
        for v in sorted(want_ev - set(got_ev)):
            err.append(f"{key} checked 빠짐: {v}")
        if any(c.get("result") == "고침" for c in got_ev.values()) and not r.get("edits"):
            err.append(f"{key} '고침'인데 edits가 없음")
    for k in sorted(want - got):
        err.append(f"레코드 빠짐: {k}")
    return d, err, n_edit


def note_of(r):
    parts = []
    for c in r.get("checked", []):
        parts.append(f"{c['ev']} {c['result']}: {c.get('why', '')}".strip())
    return " / ".join(parts)


def apply(folder):
    recs = load_inputs()
    outs = sorted(glob.glob(os.path.join(HERE, "out", "F*.json")))
    by_file = {}
    bad = 0
    for p in outs:
        d, err, _ = check(p, recs)
        if err:
            print(p, "오류가 있어 건너뜀:", err[:5])
            bad += 1
            continue
        for r in d["records"]:
            fname = recs[(r["sheet"], str(r["id"]))]["file"]
            by_file.setdefault(fname, []).append(r)
    stats = {}
    for fname, rs in by_file.items():
        path = os.path.join(folder, fname)
        wb = load_workbook(path)
        for r in rs:
            idcol = SHEETS[(fname, r["sheet"])]
            ws = wb[r["sheet"]]
            hdr = [c.value for c in ws[1]]
            if FIXCOL not in hdr:
                ws.cell(row=1, column=len(hdr) + 1, value=FIXCOL)
                ws.column_dimensions[ws.cell(row=1, column=len(hdr) + 1).column_letter].width = 50
                hdr.append(FIXCOL)
            ci = {h: i + 1 for i, h in enumerate(hdr)}
            row = None
            for rr in range(2, ws.max_row + 1):
                if str(ws.cell(row=rr, column=ci[idcol]).value) == str(r["id"]):
                    row = rr
                    break
            if row is None:
                print("행 없음:", fname, r["sheet"], r["id"])
                continue
            for e in r.get("edits", []):
                cell = ws.cell(row=row, column=ci[e["col"]])
                cur = "" if cell.value is None else str(cell.value)
                if cur.count(e["old"]) != 1:
                    print("이미 적용됐거나 글이 바뀜:", r["id"], e["col"], e["old"][:40])
                    continue
                cell.value = cur.replace(e["old"], e.get("new", ""), 1)
                stats[r["sheet"]] = stats.get(r["sheet"], 0) + 1
            c = ws.cell(row=row, column=ci[FIXCOL], value=note_of(r))
            c.alignment = Alignment(wrap_text=True, vertical="top")
        wb.save(path)
    print("적용한 고침:", stats, "건너뛴 결과 파일:", bad)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--check":
        recs = load_inputs()
        bad = 0
        for p in sys.argv[2:]:
            _, err, n = check(p, recs)
            print(p, "고칠 칸", n, "오류", len(err))
            for m in err[:40]:
                print("  오류:", m)
            bad += bool(err)
        sys.exit(1 if bad else 0)
    apply(sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(HERE, "..")))
