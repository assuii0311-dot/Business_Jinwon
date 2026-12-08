#!/usr/bin/env python3
"""키트 점검: 인용 ID가 원자료에 있는지, 번호 교차 참조, xlsx 열림."""
import re
import subprocess
import sys
from pathlib import Path

import openpyxl

FIELD = Path(__file__).resolve().parent.parent
REPO = Path("/home/user/Business_Jinwon/docs")
ok = True

# --- 원자료 ID 모으기 ---------------------------------------------------------
wb = openpyxl.load_workbook(REPO / "research/research-backlog.xlsx", read_only=True)
ws = wb[wb.sheetnames[0]]
backlog = {r[0] for r in ws.iter_rows(min_row=2, values_only=True) if r[0]}
al = openpyxl.load_workbook(REPO / "research/analysis-log.xlsx", read_only=True)
r3 = {r[0] for r in al["R3 심화 대상(R2 도출)"].iter_rows(min_row=2, values_only=True) if r[0]}
hyp = {r[0] for r in al["가설 로그(R2에서 작성)"].iter_rows(min_row=2, values_only=True) if r[0]}
guide = (REPO / "2026-12-04-decision-guide.md").read_text(encoding="utf-8")
decisions = set(re.findall(r"^### (D\d+)\.", guide, flags=re.M))
known = backlog | r3 | hyp | decisions
print(f"source ids: backlog {len(backlog)}, R3 {len(r3)}, H {len(hyp)}, D {len(decisions)}")

# --- 결과물 텍스트 모으기 --------------------------------------------------------
texts = {}
for p in sorted(FIELD.glob("*.md")):
    texts[p.name] = p.read_text(encoding="utf-8")
xl = openpyxl.load_workbook(FIELD / "observation-sheets.xlsx")
xl_cells = []
for sh in xl.worksheets:
    for row in sh.iter_rows(values_only=True):
        for v in row:
            if isinstance(v, str) and not v.startswith("="):
                xl_cells.append(v)
texts["observation-sheets.xlsx"] = "\n".join(xl_cells)

ID_RE = re.compile(r"(?<![A-Za-z0-9-])(R3-\d{2}|H-\d{2}|(?:LG|MK|EC|PL|RG|CS|SW|RS|FD)-\d{2}|TE-[A-Z]\d{2}|D\d{1,2})(?![0-9])")
cited = {}
for name, t in texts.items():
    for m in ID_RE.finditer(t):
        cited.setdefault(m.group(1), set()).add(name)
bad = {k: v for k, v in cited.items() if k not in known}
print(f"cited ids: {len(cited)} distinct")
if bad:
    ok = False
    print("UNKNOWN IDS:", bad)
else:
    print("all cited ids exist in sources")
print("by prefix:", {p: sorted(k for k in cited if k.startswith(p)) for p in ("R3-", "H-", "FD-", "LG-", "MK-", "RG-", "SW-", "EC-", "CS-", "D")})

# --- 요청 번호 ---------------------------------------------------------------
req = texts["owner-data-request.md"]
req_nums = [int(n) for n in re.findall(r"^\| (\d+) \|", req, flags=re.M)]
assert req_nums == list(range(1, len(req_nums) + 1)), req_nums
print("request items:", len(req_nums))
a1 = xl["A1 대응표"]
for row in a1.iter_rows(min_row=3, values_only=True):
    for n in re.findall(r"\d+", str(row[5] or "")):
        if not 1 <= int(n) <= len(req_nums):
            ok = False
            print("bad request ref in A1:", row[2], n)
obs = texts["observation-guide.md"]
for m in re.finditer(r"자료 (\d+)", obs + texts["interview-guide.md"]):
    if not 1 <= int(m.group(1)) <= len(req_nums):
        ok = False
        print("bad request ref:", m.group(0))

# --- 인터뷰 질문 번호 --------------------------------------------------------------
iv = texts["interview-guide.md"]
qnums = re.findall(r"^- (\d+\.\d+) ", iv, flags=re.M)
assert len(qnums) == len(set(qnums)), "duplicate question numbers"
qset = set(qnums)
print("interview questions:", len(qnums), "by section:",
      {s: sum(1 for q in qnums if q.split('.')[0] == s) for s in sorted({q.split('.')[0] for q in qnums}, key=int)})
refs = set()
for row in a1.iter_rows(min_row=3, values_only=True):
    refs |= set(re.findall(r"\d+\.\d+", str(row[6] or "")))
for c in xl["인터뷰 수치 기록"].iter_rows(min_row=3, max_row=4, values_only=True):
    refs.add(str(c[3]))
refs |= set(re.findall(r"인터뷰 (\d+\.\d+)", texts["observation-sheets.xlsx"]))
# 관련 ID 메모 안의 질문 번호
for line in iv.splitlines():
    if line.startswith("> 관련 ID"):
        refs |= set(re.findall(r"(?<![\d-])(\d\.\d{1,2})(?![\d])", line))
missing = sorted(r for r in refs if r not in qset)
if missing:
    ok = False
    print("question refs not in guide:", missing)
else:
    print("all interview question refs exist")

# --- 시트 이름 참조 -------------------------------------------------------------
sheetnames = set(xl.sheetnames)
for name in ("observation-guide.md",):
    for m in re.finditer(r'"([^"]+)"', texts[name]):
        s = m.group(1)
        if s in sheetnames:
            continue
        if any(k in s for k in ("시트", "기록", "실측", "표본", "스냅샷", "대응표")) and s not in sheetnames:
            print("quoted name not a sheet (check):", s)
sheet_refs = set()
for row in a1.iter_rows(min_row=3, values_only=True):
    sheet_refs |= {s.strip() for s in re.split(r"[,+÷]", re.sub(r"\([^)]*\)", "", str(row[4] or ""))) if s.strip() and s.strip() != "-"}
sheet_refs = {s.split(" ")[0] if s not in sheetnames else s for s in sheet_refs}
bad_sheets = sorted(s for s in sheet_refs if s not in sheetnames and not any(s in n for n in sheetnames))
print("A1 sheet refs not matched:", bad_sheets or "none")

# --- A1 양식 항목 모두 대응됐는지 ---------------------------------------------------
tmpl = (REPO / "prework/numeric-baseline-template.md").read_text(encoding="utf-8")
items = []
for line in tmpl.splitlines():
    m = re.match(r"^\| ([^|]+?) \|", line)
    if m and m.group(1) not in ("항목", "KPI", "---"):
        items.append(m.group(1).strip())
mapped = [str(r[2]) for r in a1.iter_rows(min_row=3, values_only=True)]
missing_a1 = [i for i in items if i not in mapped]
print("A1 template items:", len(items), "mapped:", len(mapped), "missing:", missing_a1 or "none")
if missing_a1:
    ok = False

# --- xlsx 열림(LibreOffice) -----------------------------------------------------
out = FIELD / "work" / "lo"
out.mkdir(exist_ok=True)
r = subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(out), str(FIELD / "observation-sheets.xlsx")],
                   capture_output=True, text=True, timeout=180)
pdf = out / "observation-sheets.pdf"
print("libreoffice:", r.returncode, (r.stdout + r.stderr).strip()[:200], "pdf exists:", pdf.exists())
if not pdf.exists():
    ok = False
print("OK" if ok else "PROBLEMS FOUND")
sys.exit(0 if ok else 1)
