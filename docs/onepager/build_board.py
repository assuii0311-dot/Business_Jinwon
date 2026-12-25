"""과업 보드: docs/project/board.csv(원본) → docs/project/BOARD.md(보기), WBS 엑셀(상태 반영).

python3 docs/onepager/build_board.py [--asof 12/28]

board.csv 열: WBS, 이름, 담당, 마감, 상태, 완료일, 메모
- WBS x.y = 작업 패키지(build_wbs.py의 29개, 기간·관문은 거기서), x.y.z = 할 일(마감 필수)
- 상태: 예정 · 진행 · 검토 · 회신 대기 · 완료 · 보류 · 제외. 완료면 완료일 필수
- 날짜는 M/D(12월 = 2026년, 1~11월 = 2027년)
오류가 있으면 아무 파일도 쓰지 않고 목록을 출력하고 끝남.
"""
import argparse
import csv
from datetime import date, timedelta
from pathlib import Path

from build_project_plan import GATES
from build_wbs import GROUPS, W
from build_wbs_xlsx import GATE_TASK, STATUS, d
from build_wbs_xlsx import build as build_xlsx

ROOT = Path(__file__).resolve().parents[1] / "project"
CSV, MD = ROOT / "board.csv", ROOT / "BOARD.md"
OPEN = ("예정", "진행", "검토", "회신 대기")
WIN, GWIN = 14, 42  # 마감 보기 2주, 관문 보기 6주
PKG = {w[0]: w for w in W}


def md(x):
    return f"{x.month}/{x.day}"


def load():
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        rows = [{k: (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]
    errs, seen = [], set()
    for r in rows:
        i, st = r["WBS"], r["상태"]
        parts = i.split(".")
        if i in seen:
            errs.append(f"{i}: 중복")
        seen.add(i)
        if st not in STATUS:
            errs.append(f"{i}: 상태 '{st}'는 목록 밖({' · '.join(STATUS)})")
        if len(parts) == 2 and i not in PKG:
            errs.append(f"{i}: WBS에 없는 패키지")
        elif len(parts) == 3:
            if ".".join(parts[:2]) not in PKG:
                errs.append(f"{i}: 상위 패키지 없음")
            if not r["마감"]:
                errs.append(f"{i}: 할 일 마감 없음")
        elif len(parts) not in (2, 3):
            errs.append(f"{i}: WBS 번호 형식(x.y 또는 x.y.z)")
        for k in ("마감", "완료일"):
            if r[k]:
                try:
                    d(r[k])
                except ValueError:
                    errs.append(f"{i}: {k} '{r[k]}'는 M/D 형식 아님")
        if st == "완료" and not r["완료일"]:
            errs.append(f"{i}: 완료인데 완료일 없음")
    errs += [f"{i}: board.csv에 패키지 행 없음" for i in PKG if i not in seen]
    if errs:
        raise SystemExit("board.csv 오류:\n- " + "\n- ".join(errs))
    return rows


def render(rows, asof):
    todos = [r for r in rows if r["WBS"].count(".") == 2]
    pk = {r["WBS"]: r for r in rows if r["WBS"].count(".") == 1}
    kids = {i: [t for t in todos if t["WBS"].rsplit(".", 1)[0] == i] for i in PKG}
    lim, glim = asof + timedelta(days=WIN), asof + timedelta(days=GWIN)
    due = sorted((t for t in todos if t["상태"] in OPEN and d(t["마감"]) <= lim), key=lambda t: (d(t["마감"]), t["WBS"]))
    wait = [r for r in rows if r["상태"] == "회신 대기"]
    doing = [r for r in rows if r["상태"] in ("진행", "검토")]
    gates = [g for g in GATES if asof <= d(g[0]) <= glim]
    nxt = next((g for g in GATES if d(g[0]) >= asof), None)
    over = sum(1 for t in due if d(t["마감"]) < asof)
    out = ["# 과업 보드", "",
           f"기준 {asof:%Y-%m-%d} · 원본 `board.csv` · `python3 docs/onepager/build_board.py`로 생성(직접 고치지 않음)", "",
           f"**진행·검토 {len(doing)} · 회신 대기 {len(wait)} · 2주 안 마감 {len(due)}" + (f" (지남 {over})" if over else "")
           + (f" · 다음 관문 {nxt[0]} {nxt[1]}({nxt[2]})**" if nxt else "**"), ""]

    def name(i):
        r = pk.get(i) or next(t for t in todos if t["WBS"] == i)
        return r["이름"]

    out += [f"## 2주 안 마감 (~{md(lim)})", ""]
    if due:
        out += ["| 마감 | WBS | 할 일 | 담당 | 상태 | 메모 |", "|---|---|---|---|---|---|"]
        for t in due:
            m = d(t["마감"])
            dl = f"**{t['마감']} 지남**" if m < asof else (f"**{t['마감']}**" if m <= asof + timedelta(days=3) else t["마감"])
            out.append(f"| {dl} | {t['WBS']} | {t['이름']} | {t['담당']} | {t['상태']} | {t['메모']} |")
    else:
        out.append("없음")
    out += ["", "## 회신 대기 (발주자·외부)", ""]
    out += [f"- {r['WBS']} {r['이름']} · {r['담당']} · {r['메모']}".rstrip(" ·") for r in wait] or ["없음"]
    out += ["", "## 진행·검토", ""]
    out += [f"- {r['WBS']} {name(r['WBS'])} · {r['상태']}" + (f" · {r['담당']}" if r["담당"] else "") for r in doing] or ["없음"]
    out += ["", f"## 다가오는 관문 (~{md(glim)})", ""]
    if gates:
        out += ["| 날짜 | 관문 | 대상 | 관련 작업 | 작업 상태 | 할 일 완료 |", "|---|---|---|---|---|---|"]
        for dt, gname, tgt, *_ in gates:
            i = GATE_TASK[(dt, tgt)]
            ks = kids[i]
            done = sum(1 for k in ks if k["상태"] == "완료")
            out.append(f"| **{dt}** | {gname} | {tgt} | {i} {PKG[i][1]} | {pk[i]['상태']} | {done}/{len(ks)} |")
    else:
        out.append("없음")
    out += ["", "## 전체 (업무별)", "",
            "패키지: 기간 · 상태 · ◆ 관문. 할 일: [x] 완료 · 담당 · 마감. 설명·산출물·선행 작업은 WBS(`docs/html/wbs/`)", ""]
    for g, gname in GROUPS:
        ps = [w for w in W if w[0].startswith(f"{g}.")]
        nd = sum(1 for w in ps if pk[w[0]]["상태"] == "완료")
        out += [f"### {g} {gname} ({nd}/{len(ps)} 완료)", ""]
        for w in ps:
            i, r = w[0], pk[w[0]]
            bits = [w[3], r["상태"]] + ([f"◆ {w[4]}"] if w[4] else []) + ([r["담당"]] if r["담당"] else []) + ([r["메모"]] if r["메모"] else [])
            out.append(f"- **{i} {w[1]}** · " + " · ".join(bits))
            for t in kids[i]:
                box = "x" if t["상태"] == "완료" else " "
                tail = [t["담당"], (f"완료 {t['완료일']}" if t["상태"] == "완료" else f"마감 {t['마감']}")]
                if t["상태"] not in ("예정", "완료"):
                    tail.append(t["상태"])
                if t["메모"]:
                    tail.append(t["메모"])
                out.append(f"  - [{box}] {t['WBS']} {t['이름']} · " + " · ".join(x for x in tail if x))
        out.append("")
    return "\n".join(out).rstrip() + "\n", len(due), len(todos)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--asof", help="기준일 M/D(기본: 오늘)")
    a = ap.parse_args()
    asof = d(a.asof) if a.asof else date.today()
    rows = load()
    text, ndue, ntodo = render(rows, asof)
    MD.write_text(text, encoding="utf-8")
    build_xlsx()
    print(f"{MD} 기준 {asof} · 할 일 {ntodo} · 2주 안 마감 {ndue}")


if __name__ == "__main__":
    main()
