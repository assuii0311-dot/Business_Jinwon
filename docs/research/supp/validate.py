"""보충 수집 결과 파일 확인. python3 validate.py <결과.json> [...]
오류가 있으면 종료 코드 1. 경고는 고치지 않아도 된다."""
import json, os, re, sys

EVT = {"사실", "주장", "추정", "의견"}
CHK = {"원문 확인", "검색 요약"}
SEG = {"0", "1", "2", "3", "4", "기타", "불명"}
EVID = re.compile(r"^EV-\d{4}$")


def check(path):
    err, warn = [], []
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception as e:
        return [f"JSON 오류: {e}"], [], {}
    stem = os.path.splitext(os.path.basename(path))[0]
    if d.get("batch") != stem:
        err.append(f"batch 값({d.get('batch')})이 파일 이름({stem})과 다름")
    n = {}
    if "bench" in d:
        for i, x in enumerate(d.get("bench", [])):
            for k in ("name", "kind", "list_source"):
                if not str(x.get(k, "")).strip():
                    err.append(f"bench[{i}] {k} 비어 있음")
            if x.get("kind") not in ("회사", "제품", "방식"):
                warn.append(f"bench[{i}] kind={x.get('kind')}")
            if str(x.get("segment", "불명")) not in SEG:
                warn.append(f"bench[{i}] segment={x.get('segment')}")
        if not isinstance(d.get("search_terms", {}), dict):
            err.append("search_terms는 언어별 목록(dict)이어야 함")
        n = {"bench": len(d.get("bench", [])), "search_terms": sum(len(v) for v in d.get("search_terms", {}).values()),
             "sources_used": len(d.get("sources_used", []))}
        return err, warn, n
    refs = set()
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
        if str(e.get("segment", "")) not in SEG:
            warn.append(f"evidence {r} segment={e.get('segment')}")
        if not str(e.get("item", "")).strip():
            warn.append(f"evidence {r} item 비어 있음")
        if not str(e.get("summary", "")).strip():
            err.append(f"evidence {r} summary 비어 있음")

    def link(sec, x, i, many):
        rs = x.get("refs") if many else [x.get("ref")]
        rs = [str(v) for v in (rs or []) if v]
        ex = str(x.get("existing_ev", "") or "").strip()
        if not rs and not ex:
            err.append(f"{sec}[{i}] 근거 연결 없음(ref/refs 또는 existing_ev)")
        for v in rs:
            if v not in refs:
                err.append(f"{sec}[{i}] 없는 ref {v}")
        if ex and not all(EVID.match(t.strip()) for t in re.split(r"[,\s]+", ex) if t.strip()):
            warn.append(f"{sec}[{i}] existing_ev 형식 {ex}")

    for i, x in enumerate(d.get("prices", [])):
        link("prices", x, i, False)
        if not str(x.get("amount", "")).strip():
            err.append(f"prices[{i}] amount 비어 있음")
        if not str(x.get("currency", "")).strip():
            err.append(f"prices[{i}] currency 비어 있음")
    for i, x in enumerate(d.get("handoff_specs", [])):
        link("handoff_specs", x, i, False)
    for i, x in enumerate(d.get("chain_cases", [])):
        link("chain_cases", x, i, True)
    for i, x in enumerate(d.get("domestic_supply", [])):
        link("domestic_supply", x, i, True)
    for i, x in enumerate(d.get("players", [])):
        for v in x.get("evidence_refs", []) or []:
            if str(v) not in refs and ":" not in str(v) and not EVID.match(str(v)):
                warn.append(f"players[{i}] 없는 ref {v}")
    for i, x in enumerate(d.get("cases", [])):
        for v in x.get("evidence_refs", []) or []:
            if str(v) not in refs and ":" not in str(v) and not EVID.match(str(v)):
                warn.append(f"cases[{i}] 없는 ref {v}")
    n = {k: len(d.get(k, [])) for k in ("evidence", "prices", "handoff_specs", "chain_cases", "domestic_supply", "players", "cases", "tech_cards", "not_found")}
    if re.match(r"^G\d\d$", stem):  # 빠진 것 메우기 묶음: 입력 행이 모두 scope에 있어야 한다
        VER = {"범위 안", "부품·소재", "범위 밖", "이미 있음(다른 이름)", "확인 불가"}
        inp = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gap", "in", stem + ".json"), encoding="utf-8"))
        if inp["kind"] != "유형":
            want = {r["gid"] for r in inp["rows"]}
            got = [str(x.get("gid", "")) for x in d.get("scope", [])]
            for g in sorted(want - set(got)):
                err.append(f"scope 빠진 행: {g}")
            for g in sorted(set(got) - want):
                err.append(f"scope 입력에 없는 행: {g}")
            for x in d.get("scope", []):
                if x.get("verdict") not in VER:
                    err.append(f"scope {x.get('gid')} verdict={x.get('verdict')}")
                if x.get("verdict") == "이미 있음(다른 이름)" and not str(x.get("known_as", "")).strip():
                    warn.append(f"scope {x.get('gid')} known_as 비어 있음")
                for v in x.get("evidence_refs", []) or []:
                    if str(v) not in refs:
                        warn.append(f"scope {x.get('gid')} 없는 ref {v}")
            import collections
            n["scope"] = dict(collections.Counter(x.get("verdict") for x in d.get("scope", [])))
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
