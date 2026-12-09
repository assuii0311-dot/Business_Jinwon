"""S6 검증 결과 확인. python3 validate_s6.py <out/V??.json> [...]
입력 파일(in/V??.json)의 행이 모두 결과에 있는지, 판정 값이 맞는지 본다. 오류가 있으면 종료 코드 1."""
import collections
import json
import os
import sys

B = os.path.dirname(os.path.abspath(__file__))
RES = {"일치", "일부 다름", "원문에 없음", "페이지 바뀜·삭제", "열리지 않음", "검색 결과 페이지", "미시도", "확인함", "1차 자료 없음"}
ALT = {"", "일치", "일부 다름", "원문에 없음", "못 찾음"}


def check(path):
    err = []
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception as e:
        return [f"JSON 오류: {e}"], {}
    stem = os.path.splitext(os.path.basename(path))[0]
    if d.get("chunk") != stem:
        err.append(f"chunk 값({d.get('chunk')})이 파일 이름({stem})과 다름")
    inp = json.load(open(os.path.join(B, "in", stem + ".json"), encoding="utf-8"))
    want = [r["id"] for r in inp["rows"]]
    got = collections.Counter(r.get("id") for r in d.get("results", []))
    for i in want:
        if got[i] == 0:
            err.append(f"빠진 행: {i}")
    for i, n in got.items():
        if n > 1:
            err.append(f"중복 행: {i}")
        if i not in want:
            err.append(f"입력에 없는 행: {i}")
    for r in d.get("results", []):
        if r.get("result") not in RES:
            err.append(f"{r.get('id')} result={r.get('result')}")
        if str(r.get("alt_result", "")) not in ALT:
            err.append(f"{r.get('id')} alt_result={r.get('alt_result')}")
        if r.get("alt_result") in ("일치", "일부 다름", "원문에 없음") and not str(r.get("alt_url", "")).startswith("http"):
            err.append(f"{r.get('id')} alt_result가 있는데 alt_url 없음")
    n = collections.Counter(r.get("result") for r in d.get("results", []))
    n["(다른 원문 일치)"] = sum(1 for r in d.get("results", []) if r.get("alt_result") == "일치")
    n["(입력 행)"] = len(want)
    return err, dict(n)


if __name__ == "__main__":
    bad = 0
    for p in sys.argv[1:]:
        e, n = check(p)
        print(p, n)
        for x in e[:40]:
            print("  오류:", x)
        bad |= bool(e)
    sys.exit(1 if bad else 0)
