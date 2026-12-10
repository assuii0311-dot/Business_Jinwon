"""R3 데스크 결과 확인. python3 validate_desk.py <결과.json> [...]
오류가 있으면 종료 코드 1. 경고는 고치지 않아도 된다."""
import json, os, re, sys

EVT = {"사실", "주장", "추정", "의견"}
CHK = {"원문 확인", "검색 요약"}
STANCE = {"지지", "반대", "조건", "무관"}
STATUS = {"찾음", "일부", "못 찾음"}
EVID = re.compile(r"^EV-\d{4}$")
HERE = os.path.dirname(os.path.abspath(__file__))


def check(path):
    err, warn = [], []
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception as e:
        return [f"JSON 오류: {e}"], [], {}
    stem = os.path.splitext(os.path.basename(path))[0]
    if d.get("batch") != stem:
        err.append(f"batch 값({d.get('batch')})이 파일 이름({stem})과 다름")
    try:
        inp = json.load(open(os.path.join(HERE, "in", stem + ".json"), encoding="utf-8"))
    except Exception:
        return err + [f"입력 파일 in/{stem}.json 없음"], warn, {}
    want_t = {t["id"] for t in inp["targets"]}
    want_h = {h["id"] for h in inp["hypotheses"]}
    refs = set()
    st = {k: 0 for k in STANCE}
    for i, e in enumerate(d.get("evidence", [])):
        r = str(e.get("ref", ""))
        if not r:
            err.append(f"evidence[{i}] ref 없음")
        elif r in refs:
            err.append(f"evidence ref 중복: {r}")
        refs.add(r)
        if not str(e.get("url", "")).startswith("http"):
            err.append(f"evidence {r} url 형식")
        if e.get("evidence_type") not in EVT:
            err.append(f"evidence {r} evidence_type={e.get('evidence_type')}")
        if e.get("source_check") not in CHK:
            err.append(f"evidence {r} source_check={e.get('source_check')}")
        if not str(e.get("summary", "")).strip():
            err.append(f"evidence {r} summary 비어 있음")
        ex = str(e.get("existing_ev", "") or "").strip()
        if ex and not all(EVID.match(t) for t in re.split(r"[,\s]+", ex) if t):
            warn.append(f"evidence {r} existing_ev 형식 {ex}")
        s = e.get("stance", {}) or {}
        if not isinstance(s, dict):
            err.append(f"evidence {r} stance는 {{가설 ID: 방향}} 형식이어야 함")
            s = {}
        for h, v in s.items():
            if v not in STANCE:
                err.append(f"evidence {r} stance {h}={v}")
            else:
                st[v] += 1
            if h not in want_h:
                warn.append(f"evidence {r} 입력에 없는 가설 {h}")
        for t in e.get("targets", []) or []:
            if t not in want_t:
                warn.append(f"evidence {r} 입력에 없는 대상 {t}")
        if not s and not e.get("targets"):
            warn.append(f"evidence {r} 대상·가설 연결 없음")
    got_t = {}
    for t in d.get("targets", []):
        got_t[t.get("id")] = t
        for j, n in enumerate(t.get("need", [])):
            if n.get("status") not in STATUS:
                err.append(f"targets {t.get('id')} need[{j}] status={n.get('status')}")
            for v in n.get("refs", []) or []:
                if v not in refs and not EVID.match(str(v)):
                    err.append(f"targets {t.get('id')} need[{j}] 없는 ref {v}")
    for t in sorted(want_t - set(got_t)):
        err.append(f"targets 빠짐: {t}")
    got_h = {}
    for h in d.get("hypotheses", []):
        got_h[h.get("id")] = h
        q = h.get("queries", {}) or {}
        if not q.get("support") or not q.get("oppose"):
            warn.append(f"hypotheses {h.get('id')} 한쪽 방향 검색어 없음")
        for k in ("support_refs", "oppose_refs", "condition_refs"):
            for v in h.get(k, []) or []:
                if v not in refs and not EVID.match(str(v)):
                    err.append(f"hypotheses {h.get('id')} {k} 없는 ref {v}")
    for h in sorted(want_h - set(got_h)):
        err.append(f"hypotheses 빠짐: {h}")
    for i, x in enumerate(d.get("prices", [])):
        if str(x.get("ref", "")) not in refs:
            err.append(f"prices[{i}] 없는 ref {x.get('ref')}")
        if not str(x.get("amount", "")).strip():
            err.append(f"prices[{i}] amount 비어 있음")
    for i, x in enumerate(d.get("cases", [])):
        for v in x.get("evidence_refs", []) or []:
            if v not in refs and not EVID.match(str(v)):
                warn.append(f"cases[{i}] 없는 ref {v}")
    n = {"evidence": len(d.get("evidence", [])), "stance": st, "prices": len(d.get("prices", [])),
         "cases": len(d.get("cases", [])), "not_found": len(d.get("not_found", [])),
         "searches_used": d.get("searches_used")}
    if want_t:
        import collections
        n["need"] = dict(collections.Counter(x.get("status") for t in d.get("targets", []) for x in t.get("need", [])))
    return err, warn, n


bad = 0
for p in sys.argv[1:]:
    err, warn, n = check(p)
    print(p, n)
    for m in err[:40]:
        print("  오류:", m)
    for m in warn[:15]:
        print("  경고:", m)
    if len(warn) > 15:
        print(f"  경고 {len(warn) - 15}건 더")
    bad += bool(err)
sys.exit(1 if bad else 0)
