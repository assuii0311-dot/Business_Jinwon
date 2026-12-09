"""보충 수집 2라운드 입력을 만든다: S6 검증 묶음(s6/in/V??.json)과 빠진 것 메우기 묶음(gap/in/G??.json).

python3 docs/research/supp/make_round2.py
입력: raw/*.json(S0~S5), ../evidence-log.xlsx, recall/recall_name_match_AL.json, recall/methods.tsv, recall/methods_mapped.tsv
"""
import collections
import csv
import json
import os
import random
import re
from urllib.parse import urlparse

from openpyxl import load_workbook

B = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(B, "raw")
random.seed(20261209)


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def dom(u):
    try:
        h = urlparse(u).netloc.lower()
    except Exception:
        return ""
    return re.sub(r"^www\.", "", h)


raws = {}
for f in sorted(os.listdir(RAW)):
    if f.endswith(".json"):
        raws[f[:-5]] = json.load(open(os.path.join(RAW, f), encoding="utf-8"))

# ---------------- S6 검증 ----------------
new_rows = []
backing = []
for b, d in raws.items():
    if not re.match(r"S[1-5]-", b):
        continue
    ok = {e["ref"] for e in d["evidence"] if e["source_check"] == "원문 확인"}
    ev = {e["ref"]: e for e in d["evidence"]}
    for e in d["evidence"]:
        if e["source_check"] != "원문 확인":
            new_rows.append(dict(id=f"{b}:{e['ref']}", kind="대조", batch=b, ref=e["ref"], url=e["url"],
                                 source_name=e.get("source_name", ""), summary=e["summary"], figure=e.get("figure", ""),
                                 unit=e.get("unit", ""), source_date=e.get("source_date", ""), location=e.get("location", "")))
    used = set()
    for x in d.get("prices", []):
        if x.get("ref") in ok:
            used.add(x["ref"])
    for sec in ("chain_cases", "cases"):
        for x in d.get(sec, []):
            for r in (x.get("refs") or x.get("evidence_refs") or []):
                if r in ok:
                    used.add(r)
    for r in sorted(used):
        e = ev[r]
        backing.append(dict(id=f"{b}:{r}", kind="재확인 표본", batch=b, ref=r, url=e["url"], source_name=e.get("source_name", ""),
                            summary=e["summary"], figure=e.get("figure", ""), unit=e.get("unit", ""),
                            source_date=e.get("source_date", ""), location=e.get("location", "")))

wb = load_workbook(os.path.join(B, "..", "evidence-log.xlsx"), read_only=True)
rows = list(wb["근거 기록부"].iter_rows(values_only=True))
H, rows = rows[0], rows[1:]
ix = H.index
old_rows = []
for r in rows:
    chk = str(r[ix("원문 확인")] or "")
    if "검색" not in chk:
        continue
    prior = r[ix("원문 대조 결과")] or ""
    old_rows.append(dict(id=r[ix("근거 ID")], kind="다른 원문 찾기" if prior else "대조", batch="", ref="",
                         url=r[ix("URL·파일")] or "", source_name=r[ix("출처명")] or "", summary=r[ix("내용 요약")] or "",
                         figure=str(r[ix("수치")] or ""), unit=r[ix("단위")] or "", source_date=str(r[ix("자료 시점")] or ""),
                         location=r[ix("원문 위치")] or "", prior_result=prior, prior_note=r[ix("원문 대조 메모")] or ""))

sample = random.sample(backing, round(len(backing) / 10))


def chunks_by_domain(items, size):
    g = collections.OrderedDict()
    for it in sorted(items, key=lambda x: (dom(x["url"]), x["url"], x["id"])):
        g.setdefault(it["url"], []).append(it)
    out, cur = [], []
    for u, its in g.items():
        if cur and len(cur) + len(its) > size:
            out.append(cur)
            cur = []
        cur += its
    if cur:
        out.append(cur)
    return out


def interleave(items, size):
    """같은 사이트가 한 묶음에 몰리지 않게 사이트별로 돌아가며 담되, 같은 URL은 한 묶음에 둔다."""
    byurl = collections.OrderedDict()
    for it in sorted(items, key=lambda x: (dom(x["url"]), x["url"], x["id"])):
        byurl.setdefault(it["url"], []).append(it)
    bydom = collections.OrderedDict()
    for u, its in byurl.items():
        bydom.setdefault(dom(u), []).append(its)
    n = max(1, round(len(items) / size))
    bins = [[] for _ in range(n)]
    k = 0
    for dm, groups in sorted(bydom.items(), key=lambda kv: -sum(len(g) for g in kv[1])):
        for grp in groups:
            bins[k % n] += grp
            k += 1
    return bins


new_chunks = interleave(new_rows, 50)
old_cmp = [r for r in old_rows if r["kind"] == "대조"]
old_alt = [r for r in old_rows if r["kind"] == "다른 원문 찾기"]
alt_chunks = interleave(old_alt, 36)
alt_chunks[0] = old_cmp + alt_chunks[0]
sample_chunks = interleave(sample, 41)

# 모순 목록
contra = []
for b, d in raws.items():
    if not re.match(r"S[1-5]-", b):
        continue
    for n in d.get("collection_notes", []):
        if re.search(r"어긋|모순|엇갈|상충|불일치|서로 다르|다르게 (적|나|표)|차이가|맞지 않", str(n)):
            contra.append(dict(id=f"C{len(contra) + 1:02d}", kind="모순", batch=b, text=str(n)))
P = collections.defaultdict(list)
for b, d in raws.items():
    if not re.match(r"S[1-5]-", b):
        continue
    for x in d.get("prices", []):
        k = (re.sub(r"\W+", "", str(x.get("product", "")).lower()), x.get("currency"), x.get("what"), str(x.get("per", "")))
        nums = [float(v) for v in re.findall(r"\d+(?:\.\d+)?", str(x.get("amount", "")).replace(",", ""))]
        if len(k[0]) >= 3 and nums:
            P[k].append((b, x.get("ref") or x.get("existing_ev"), x.get("product"), x.get("amount"), x.get("currency"), min(nums), max(nums)))
for k, v in P.items():
    lo, hi = min(t[5] for t in v), max(t[6] for t in v)
    if len(v) > 1 and lo > 0 and hi / lo >= 1.5 and len({t[0] for t in v}) > 1:
        txt = f"{v[0][2]} 가격이 묶음마다 다름: " + "; ".join(f"{t[0]} {t[1]} {t[3]} {t[4]}" for t in v)
        contra.append(dict(id=f"C{len(contra) + 1:02d}", kind="모순", batch=",".join(sorted({t[0] for t in v})), text=txt))

V = []
for c in new_chunks:
    V.append(("대조", c))
for c in alt_chunks:
    V.append(("다른 원문 찾기", c))
for c in sample_chunks:
    V.append(("재확인 표본", c))
V.append(("모순", contra))
s6_index = []
for i, (kind, rows_) in enumerate(V, 1):
    cid = f"V{i:02d}"
    budget = {"대조": 12, "다른 원문 찾기": 40, "재확인 표본": 8, "모순": 40}[kind]
    dump(os.path.join(B, "s6", "in", cid + ".json"), {"chunk": cid, "kind": kind, "search_budget": budget, "rows": rows_})
    s6_index.append({"chunk": cid, "kind": kind, "rows": len(rows_), "search_budget": budget,
                     "input": f"docs/research/supp/s6/in/{cid}.json", "out": f"docs/research/supp/s6/out/{cid}.json"})

# ---------------- 빠진 것 메우기 ----------------
bench = {}
for b in ("S0-01", "S0-02", "S0-03", "S0-04"):
    for x in raws[b]["bench"]:
        bench.setdefault((x["name"], x["kind"]), []).append(dict(x, batch=b))
rec = json.load(open(os.path.join(B, "recall", "recall_name_match_AL.json"), encoding="utf-8"))["rows"]
miss = [r for r in rec if not r["after"] and r["kind"] in ("회사", "제품")]
gap_rows = {"회사": [], "제품": []}
for r in miss:
    src = bench.get((r["name"], r["kind"]), [{}])
    x = src[0]
    gap_rows[r["kind"]].append(dict(name=r["name"], kind=r["kind"], maker=x.get("maker", ""), segment=r["segment"],
                                    country=r.get("country", "") or x.get("country", ""), list_source=r["list_source"],
                                    source_term=x.get("source_term", ""), url=x.get("url", ""), note=x.get("note", ""),
                                    bench_batch=r["batch"]))
mt = {x["mid"]: x for x in csv.DictReader(open(os.path.join(B, "recall", "methods.tsv"), encoding="utf-8"), delimiter="\t")}
mm = list(csv.DictReader(open(os.path.join(B, "recall", "methods_mapped.tsv"), encoding="utf-8"), delimiter="\t"))
meth = [dict(name=mt[m["mid"]]["name"], kind="방식", mid=m["mid"], segment=mt[m["mid"]]["segment"],
             list_source=mt[m["mid"]]["list_source"], source_term=mt[m["mid"]]["source_term"], url=mt[m["mid"]]["url"],
             note=m["reason"], bench_batch="S0-04") for m in mm if m["match"] == "판단 불가"]


def split(items, size):
    n = max(1, round(len(items) / size))
    items = sorted(items, key=lambda x: (x["bench_batch"], x["list_source"], x["name"]))
    k, m = divmod(len(items), n)
    out, s = [], 0
    for i in range(n):
        e = s + k + (1 if i < m else 0)
        out.append(items[s:e])
        s = e
    return out


G = [("회사", c) for c in split(gap_rows["회사"], 60)] + [("제품", c) for c in split(gap_rows["제품"], 55)] + [("방식", meth)]
types = [
    {"name": "차량 적재함 자동 적재·하역", "note": "배송 차량·밴·트럭 적재함 안에서 화물을 자동으로 옮기거나 내리는 장치(차량 탑재 컨베이어·선반·로봇, 차량→배송 로봇 인계)"},
    {"name": "배송 로봇 온도 유지 적재함", "note": "보온·보냉·냉장 칸을 가진 배송·서빙 로봇, 로봇용 온도 유지 상부 모듈·박스"},
    {"name": "팔레트·박스 자동 하역(디팔레타이저)", "note": "팔레트나 대차에 쌓인 박스를 자동으로 내려 컨베이어·로봇에 넘기는 장치(소형·저가 포함)"},
]
G.append(("유형", [dict(t, kind="유형", bench_batch="", list_source="재현도 측정에서 새 유형으로 판정") for t in types]))
gap_index = []
for i, (kind, rows_) in enumerate(G, 1):
    cid = f"G{i:02d}"
    budget = {"회사": 34, "제품": 34, "방식": 10, "유형": 45}[kind]
    for j, r in enumerate(rows_, 1):
        r["gid"] = f"{cid}-{j:03d}"
    dump(os.path.join(B, "gap", "in", cid + ".json"), {"chunk": cid, "kind": kind, "search_budget": budget, "rows": rows_})
    gap_index.append({"chunk": cid, "kind": kind, "rows": len(rows_), "search_budget": budget,
                      "input": f"docs/research/supp/gap/in/{cid}.json", "out": f"docs/research/supp/raw/{cid}.json"})


def sessions(index, letters, per):
    out = {}
    for i, c in enumerate(index):
        out.setdefault(letters[i // per], []).append(c["chunk"])
    return out


# 세션 배정: 세션 하나의 WebSearch 합이 170회를 넘지 않게 한다(앞 차수 세션들이 153~168회를 썼다)
S6_SES = {"VA": ["V01", "V02", "V03", "V04", "V27", "V28"], "VB": ["V05", "V06", "V07", "V08", "V29", "V30"],
          "VC": ["V09", "V10", "V11", "V12", "V31", "V32"], "VD": ["V13", "V14", "V15", "V16", "V33", "V34"],
          "VE": ["V17", "V18", "V19", "V20", "V35", "V36"], "VF": ["V21", "V22", "V23", "V24", "V37", "V38"],
          "VG": ["V25", "V26", "V39"]}
GAP_SES = {"GA": ["G01", "G02", "G03", "G04", "G05"], "GB": ["G06", "G07", "G08", "G09", "G10"],
           "GC": ["G11", "G12", "G13", "G14", "G15"], "GD": ["G16", "G17", "G18", "G19", "G23"], "GE": ["G20", "G21", "G22", "G24"]}
for ses, index in ((S6_SES, s6_index), (GAP_SES, gap_index)):
    names = [c for v in ses.values() for c in v]
    assert sorted(names) == sorted(c["chunk"] for c in index), "세션 배정이 묶음과 맞지 않음"
    bud = {c["chunk"]: c["search_budget"] for c in index}
    for k, v in ses.items():
        assert sum(bud[c] for c in v) <= 170, (k, sum(bud[c] for c in v))
dump(os.path.join(B, "s6", "index.json"), {"sessions": S6_SES, "chunks": s6_index, "counts": {"새 검색 요약": len(new_rows), "기존 검색 요약": len(old_rows),
                                                                         "가격·사례 근거(원문 확인)": len(backing), "표본": len(sample), "모순": len(contra)}})
dump(os.path.join(B, "gap", "index.json"), {"sessions": GAP_SES, "chunks": gap_index, "counts": {"회사": len(gap_rows["회사"]), "제품": len(gap_rows["제품"]),
                                                                           "방식(판단 불가)": len(meth), "새 유형": len(types)}})
print("S6", len(s6_index), "chunks", collections.Counter(c["kind"] for c in s6_index), "rows", sum(c["rows"] for c in s6_index))
print("GAP", len(gap_index), "chunks", collections.Counter(c["kind"] for c in gap_index), "rows", sum(c["rows"] for c in gap_index))
print("searches S6", sum(c["search_budget"] for c in s6_index), "GAP", sum(c["search_budget"] for c in gap_index))
