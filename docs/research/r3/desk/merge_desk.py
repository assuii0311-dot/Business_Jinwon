"""R3 데스크 결과(out/D*.json)를 근거 기록부와 분석 기록에 합친다. 여러 번 돌려도 결과가 같다.

python3 merge_desk.py [xlsx 폴더]   (기본: docs/research)

- 근거 기록부(evidence-log.xlsx): 수집 차수 'R3 데스크' 행을 지우고 다시 붙인다. 근거 ID는 그 앞 마지막 번호 다음부터.
  관련 가설과 지지/반박 칸을 채운다. 묶음 근거 → 근거 ID는 desk_ev_map.json.
- 분석 기록(analysis-log.xlsx): 가설 로그에 '데스크 지지·반대·조건(2026-12-10)'과 '데스크 메모' 칸, R3 심화 대상에 '데스크 결과' 칸을
  덮어쓴다. 판정 칸은 고치지 않는다.
merge_supp.py가 근거 기록부를 다시 만들면 끝에 이 스크립트를 부른다.
"""
import glob
import json
import os
import re
import sys

from openpyxl import load_workbook
from openpyxl.styles import Alignment

HERE = os.path.dirname(os.path.abspath(__file__))
ROUND = "R3 데스크"
DATE = "2026-12-10"
MED = re.compile(r"병원|의원|치과|약국|의료|한의|클리닉|clinic|hospital", re.I)


def s(v):
    return "" if v is None else str(v)


def main(folder):
    outs = sorted(glob.glob(os.path.join(HERE, "out", "D*.json")))
    data = [json.load(open(p, encoding="utf-8")) for p in outs]

    # ---------- 근거 기록부 ----------
    path = os.path.join(folder, "evidence-log.xlsx")
    wb = load_workbook(path)
    ws = wb["근거 기록부"]
    hdr = [c.value for c in ws[1]]
    ci = {h: i for i, h in enumerate(hdr)}
    # 'R3 데스크' 행은 늘 맨 뒤에 붙으므로 처음 나온 곳부터 끝까지 지운다(앞 행의 서식은 그대로 둔다)
    first = None
    nmax = 0
    for rr, r in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if s(r[ci["수집 차수"]]) == ROUND:
            if first is None:
                first = rr
        elif r[0] and first is None:
            nmax = max(nmax, int(str(r[0])[3:]))
    if first is not None:
        ws.delete_rows(first, ws.max_row - first + 1)
    refmap = {}
    n = nmax
    for d in data:
        b = d["batch"]
        for e in d.get("evidence", []):
            n += 1
            eid = f"EV-{n:04d}"
            refmap[f"{b}:{e['ref']}"] = eid
    hyp_ev = {}
    for d in data:
        b = d["batch"]
        for e in d.get("evidence", []):
            eid = refmap[f"{b}:{e['ref']}"]
            st = e.get("stance", {}) or {}
            for h, v in st.items():
                hyp_ev.setdefault(h, {}).setdefault(v, []).append(eid)
            field = s(e.get("field"))
            memo = []
            if s(e.get("existing_ev")).strip():
                memo.append(f"다시 읽음: {e['existing_ev']}")
            if s(e.get("scale")).strip():
                memo.append(f"규모: {e['scale']}")
            if s(e.get("note")).strip():
                memo.append(s(e["note"]))
            memo.append(f"[{ROUND} {b}:{e['ref']}]")
            row = [None] * len(hdr)
            vals = {
                "근거 ID": eid, "조사 항목 ID": ", ".join(e.get("targets") or []) or "R3 가설",
                "내용 요약": s(e.get("summary")), "수치": s(e.get("figure")) or None, "단위": s(e.get("unit")) or None,
                "근거 유형": e.get("evidence_type"), "출처명": s(e.get("source_name")), "출처 유형": s(e.get("source_type")),
                "언어": s(e.get("lang")), "URL·파일": s(e.get("url")), "원문 위치": s(e.get("location")),
                "자료 시점": s(e.get("source_date")) or None, "확인일": DATE,
                "관련 가설(R2 이후)": ", ".join(st.keys()) or None,
                "지지/반박(R2 이후)": "; ".join(f"{h} {v}" for h, v in st.items()) or None,
                "메모": " ".join(memo),
                "원문 확인": "원문 확인" if e.get("source_check") == "원문 확인" else "미확인(검색 결과 요약에서 옮김)",
                "적용 분야": field or None,
                "분야 구분": ("병원·의료" if MED.search(field) else "병원 밖") if field else None,
                "수집 차수": ROUND,
            }
            for k, v in vals.items():
                if k in ci:
                    row[ci[k]] = v
            ws.append(row)
    wb.save(path)
    json.dump(refmap, open(os.path.join(HERE, "desk_ev_map.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)

    def ids(b, refs):
        out = []
        for r in refs or []:
            r = str(r)
            out.append(r if r.startswith("EV-") else refmap.get(f"{b}:{r}", f"?{r}"))
        return out

    # ---------- 분석 기록 ----------
    apath = os.path.join(folder, "analysis-log.xlsx")
    awb = load_workbook(apath)
    hs = awb["가설 로그(R2에서 작성)"]
    hh = [c.value for c in hs[1]]
    cols = ["데스크 지지(2026-12-10)", "데스크 반대(2026-12-10)", "데스크 조건(2026-12-10)", "데스크 메모(2026-12-10)"]
    pv_path = os.path.join(HERE, "provisional.json")
    pv = json.load(open(pv_path, encoding="utf-8"))["verdicts"] if os.path.exists(pv_path) else {}
    PVC = "데스크 잠정 판정(2026-12-10)"
    if pv and PVC not in hh:
        hs.cell(row=1, column=len(hh) + 1, value=PVC)
        hh.append(PVC)
    for c in cols:
        if c not in hh:
            hs.cell(row=1, column=len(hh) + 1, value=c)
            hh.append(c)
    hci = {h: i + 1 for i, h in enumerate(hh)}
    hinfo = {}
    for d in data:
        b = d["batch"]
        for h in d.get("hypotheses", []):
            hinfo[h["id"]] = (b, h)
    for rr in range(2, hs.max_row + 1):
        hid = s(hs.cell(row=rr, column=1).value)
        if hid not in hinfo:
            continue
        b, h = hinfo[hid]
        sup = sorted(set(ids(b, h.get("support_refs")) + hyp_ev.get(hid, {}).get("지지", [])))
        opp = sorted(set(ids(b, h.get("oppose_refs")) + hyp_ev.get(hid, {}).get("반대", [])))
        con = sorted(set(ids(b, h.get("condition_refs")) + hyp_ev.get(hid, {}).get("조건", [])))
        memo = []
        def ev_ref(t, b=b):
            # 묶음 근거 번호(e12)를 근거 ID로 바꾼다
            return re.sub(r"(?<![A-Za-z0-9])e(\d+)(?![A-Za-z0-9])", lambda m: refmap.get(f"{b}:e{m.group(1)}", m.group(0)), t)
        if s(h.get("conditions")).strip():
            memo.append("조건: " + ev_ref(s(h["conditions"])))
        if s(h.get("gaps")).strip():
            memo.append("남은 것: " + ev_ref(s(h["gaps"])))
        q = h.get("queries", {}) or {}
        memo.append(f"검색어 지지 {len(q.get('support') or [])}개·반대 {len(q.get('oppose') or [])}개 ({b})")
        for c, v in zip(cols, [", ".join(sup), ", ".join(opp), ", ".join(con), "\n".join(memo)]):
            cell = hs.cell(row=rr, column=hci[c], value=v or "없음")
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        if hid in pv:
            cell = hs.cell(row=rr, column=hci[PVC], value=f"{pv[hid][0]}: {pv[hid][1]}")
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    ts = awb["R3 심화 대상(R2 도출)"]
    hdr_row = None
    for rr in range(1, ts.max_row + 1):
        if s(ts.cell(row=rr, column=1).value) == "ID":
            hdr_row = rr
            break
    th = [c.value for c in ts[hdr_row]]
    if "데스크 결과(2026-12-10)" not in th:
        ts.cell(row=hdr_row, column=len(th) + 1, value="데스크 결과(2026-12-10)")
        th.append("데스크 결과(2026-12-10)")
    tci = {h: i + 1 for i, h in enumerate(th)}
    tinfo = {}
    for d in data:
        b = d["batch"]
        for t in d.get("targets", []):
            tinfo[t["id"]] = (b, t)
    for rr in range(hdr_row + 1, ts.max_row + 1):
        tid = s(ts.cell(row=rr, column=1).value)
        if tid not in tinfo:
            continue
        b, t = tinfo[tid]
        lines = []
        for x in t.get("need", []):
            refs = ", ".join(ids(b, x.get("refs")))
            lines.append(f"[{x.get('status')}] {x.get('what')}" + (f" ({refs})" if refs else "") +
                         (f": {x['note']}" if s(x.get("note")).strip() else ""))
        cell = ts.cell(row=rr, column=tci["데스크 결과(2026-12-10)"], value="\n".join(lines) or "없음")
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        st = [x.get("status") for x in t.get("need", [])]
        ts.cell(row=rr, column=tci["상태"],
                value=f"데스크 끝({DATE}): 찾음 {st.count('찾음')}·일부 {st.count('일부')}·못 찾음 {st.count('못 찾음')}")
    awb.save(apath)
    print("데스크 근거", n - nmax, "건, 근거 ID", f"EV-{nmax + 1:04d}~EV-{n:04d}", "가설", len(hinfo), "대상", len(tinfo))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(HERE, "..", "..")))
