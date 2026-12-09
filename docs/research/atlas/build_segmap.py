"""구간 지도 페이지: 넣어 둔 곳 → 로봇(1), 이동(2), 두고 돌아오기(3), 반복(4), 이어서 갖춘 사례(0)별로 도감 유형과 체인 사례를 보여 준다.
Usage: python3 build_segmap.py [repo_research_dir]
읽는 것: site/atlas.json(build_atlas.py 결과, 비용·보충 층 포함), supp.json, 저장소 supp/merge_summary.json·supp/recall/recall_scope.json(있으면)
쓰는 것: site/segment-map.html (repo_research_dir를 주면 거기에 segment-map.html로 복사)
"""
import json
import os
import re
import shutil
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
REPO = sys.argv[1] if len(sys.argv) > 1 else None
RES = REPO or os.path.normpath(os.path.join(BASE, ".."))
atlas = json.load(open(f"{BASE}/site/atlas.json", encoding="utf-8"))
SU = json.load(open(f"{BASE}/supp.json", encoding="utf-8"))
SUPP_DIR = os.path.join(RES, "supp") if os.path.isdir(os.path.join(RES, "supp")) else "/home/user/Business_Jinwon/docs/research/supp"
ms = os.path.join(SUPP_DIR, "merge_summary.json")
MS = json.load(open(ms, encoding="utf-8")) if os.path.exists(ms) else {}
rs = os.path.join(SUPP_DIR, "recall", "recall_scope.json")
RS = json.load(open(rs, encoding="utf-8"))["summary"] if os.path.exists(rs) else {}

types = []
for t in atlas:
    s, c = t.get("sup") or {}, t.get("cost") or {}
    types.append({"id": t["id"], "n": t["name"], "w": t.get("what", ""), "seg": s.get("seg", {}), "segm": s.get("segm", {}),
                  "fill": s.get("fill", {}), "buy": c.get("buy"), "rent": c.get("rent"), "b2b": c.get("b2b"),
                  "np": len(c.get("pts") or []), "hs": len(s.get("hs") or []), "cc": len(s.get("cc") or []), "ds": len(s.get("ds") or [])})

# 끝내는 기준(2026-12-09 계획 3.5) 점검
FIELDS = [("병원", r"병원|hospital|약제부|병동|수술|중앙공급"), ("의원·치과·약국", r"의원|치과|약국|클리닉|clinic|pharmacy|dental"),
          ("검사실", r"검사실|실험실|lab|검체"), ("호텔·식당·사무실", r"호텔|식당|레스토랑|사무|오피스|도서관|hotel|restaurant|office|library"),
          ("공장", r"공장|제조|전자|SMT|반도체|자동차|factory|manufactur"), ("리테일·물류", r"리테일|소매|매장|편의점|마트|MFC|풀필먼트|물류|소포|락커|이커머스|retail|store|parcel|warehouse")]
chain = SU.get("chain", [])
fc = {k: sum(1 for x in chain if re.search(p, x["fd"] + " " + x["w"], re.I)) for k, p in FIELDS}
seg13 = [t for t in types if (t["seg"].get("1", 0) + t["seg"].get("3", 0)) >= 3]
seg13_ok = [t for t in seg13 if t["np"] >= 3]
fill = SU["summary"]["fill_rate"]
rec = RS.get("전체|모두", {})
crit = [
    {"k": "구간 1·3 방식마다 가격 3건 이상", "v": f"{len(seg13_ok)}/{len(seg13)} 유형", "ok": len(seg13) > 0 and len(seg13_ok) == len(seg13),
     "note": "구간 1·3 보충 근거가 3건 이상인 도감 유형 중 금액 근거가 3건 이상인 것. 비공개 사유 기록은 따로 세지 않았다."},
    {"k": "체인 사례 분야별 3건 이상", "v": " · ".join(f"{k} {v}" for k, v in fc.items()), "ok": all(v >= 3 for v in fc.values()),
     "note": "체인 사례의 분야·도입처 글로 나눴다(한 사례가 두 분야에 들 수 있다)."},
    {"k": "도감 유형 결정 칸 채움률 80% 이상", "v": f"{fill * 100:.1f}% (4칸 모두 {SU['summary']['all4']}/{SU['summary']['types']} 유형)", "ok": fill >= 0.8,
     "note": "단가·사례·사양·국내 공급 4칸 × 유형 수 중 채워진 칸. 설계 방법·가이드 같은 유형은 단가 칸이 원래 비어 있다."},
    {"k": "S0 기준 목록 재현도 95% 이상", "v": (f"메우기 전 {rec.get('메우기 전')}% → 후 {rec.get('메우기 후')}% (확인 불가까지 분모에 넣으면 {rec.get('메우기 후(확인 불가 포함)')}%)"
                                         if rec else "측정 전"), "ok": bool(rec) and (rec.get("메우기 후(확인 불가 포함)") or 0) >= 95,
     "note": "회사·제품 기준. 분모는 이름이 맞은 것과 빠진 것 중 출처를 열어 범위 안으로 판정한 것. 출처를 찾지 못한 '확인 불가'(대부분 전시회 목록에 약칭·로고만 있는 회사)를 분모에 넣은 값으로 충족 여부를 본다."},
    {"k": "원문 미확인 비율 5% 미만", "v": (f"전체 {MS['unverified_ratio_all'] * 100:.1f}% · 보충분 {MS['unverified_ratio_new'] * 100:.1f}%" if MS else "측정 전"),
     "ok": bool(MS) and MS.get("unverified_ratio_all", 1) < 0.05, "note": "근거 기록부의 '원문 확인' 칸 기준(S6 대조 반영 뒤)."},
]
data = {"types": types, "un": SU.get("unassigned", {}), "chain": chain, "crit": crit, "fc": fc,
        "sum": {"types": len(types), "chain": len(chain), "fill": fill, "ev": SU["summary"]["supp_ev_on_types"]}}

page = open(f"{BASE}/segmap.tpl.html", encoding="utf-8").read()
emb = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
out = page.replace('<script type="application/json" id="embedded"></script>', '<script type="application/json" id="embedded">' + emb + "</script>")
assert out != page
# 저장소에서는 도감이 device-atlas.html, 게시본(아티팩트)에서는 index.html이다
open(f"{BASE}/site/segment-map.html", "w", encoding="utf-8").write(out.replace("%%ATLAS%%", "device-atlas.html"))
open(f"{BASE}/site/segment-map.artifact.html", "w", encoding="utf-8").write(out.replace("%%ATLAS%%", "index.html"))
if REPO:
    shutil.copy(f"{BASE}/site/segment-map.html", f"{REPO}/segment-map.html")
    shutil.copy(f"{BASE}/segmap.tpl.html", f"{REPO}/atlas/segmap.tpl.html")
print(json.dumps({"bytes": len(out.encode()), "crit": [(c["k"], c["v"], c["ok"]) for c in crit]}, ensure_ascii=False, indent=0))
