"""R2 주제별 입력 파일 만들기. 사용: python3 extract.py <research_dir> <out_dir>
주제마다 out_dir/<T>/ 에 evidence.md, techcards.md, cases.md, notes.md, notfound.md, players.md(해당 시)를 쓴다.
"""
import sys, os, re, json, collections
import openpyxl

RD, OUT = sys.argv[1:3]

THEMES = {
    "T01": ("사업 맥락과 경제성", ["MK", "EC", "TE-Z"], []),
    "T02": ("원내 물류·공급망과 소프트웨어·연동", ["LG", "SW"], ["PC16", "PC17", "PC18", "PC19"]),
    "T03": ("제도·규제·표준·지원", ["RG"], ["PC24"]),
    "T04": ("사례·벤치마크", ["CS"], ["PC26"]),
    "T05": ("이동·운반, 인계·도킹, 문·층간, 캐리어 순환", ["TE-A", "TE-B", "TE-C", "TE-O"], ["PC01", "PC02", "PC03", "PC04", "PC23", "PC28"]),
    "T06": ("보관, 출고 통제·디스펜싱", ["TE-D", "TE-E"], ["PC05", "PC06", "PC07", "PC08", "PC11"]),
    "T07": ("피킹·키팅, 반송·트레이, 수취·전달, 통합 시스템", ["TE-F", "TE-G", "TE-H", "TE-M"], ["PC09", "PC10", "PC12", "PC14", "PC15", "PC20"]),
    "T08": ("식별·용기·위생·제어·요소기술, 소규모 풀필먼트", ["TE-I", "TE-J", "TE-K", "TE-L", "TE-N", "TE-P"], ["PC13", "PC21", "PC25", "PC27"]),
    "T09": ("플레이어·공급사와 시장", ["PL"], "ALL"),
    "T10": ("연구·기술 동향, 1차 조사 항목", ["RS", "FD"], ["PC22"]),
}


def area(item):
    item = item or ""
    if item.startswith("TE-"):
        return item[:4]
    return item[:2]


def load(f, sheet):
    wb = openpyxl.load_workbook(os.path.join(RD, f), read_only=True)
    rows = list(wb[sheet].iter_rows(values_only=True))
    h = list(rows[0])
    return [dict(zip(h, r)) for r in rows[1:] if any(v is not None for v in r)]


def s(v):
    if v is None:
        return ""
    return str(v).replace("\n", " ").replace("|", "/").strip()


ev = load("evidence-log.xlsx", "근거 기록부")
nf = load("evidence-log.xlsx", "공백·미수행 기록")
tc = load("tech-cards.xlsx", "기술 카드")
cs = load("case-log.xlsx", "사례")
pl = load("player-db.xlsx", "롱리스트")
items = load("research-backlog.xlsx", "조사 항목")
notes = load("research-backlog.xlsx", "R1 수집 메모")
note_key = [k for k in notes[0].keys() if k and k.startswith("메모")][0]

ID_RE = re.compile(r"(?<![A-Za-z0-9])(?:TE-[A-Z]\d{2}|(?:MK|LG|SW|PL|RG|CS|EC|RS|FD)-\d{2})(?![0-9])")
item_area = {it["ID"]: area(it["ID"]) for it in items}
ev_item = {e["근거 ID"]: e["조사 항목 ID"] for e in ev}
# 묶음별로 근거가 걸린 영역 비율(항목 ID를 언급하지 않은 메모를 묶음 기준으로 배정)
EVMAP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ev_map.json")))
batch_area = collections.defaultdict(collections.Counter)
for k, evid in EVMAP.items():
    b = k.split(":")[0]
    if evid in ev_item:
        batch_area[b][area(ev_item[evid])] += 1

stats = {}
for T, (name, areas, pcs) in THEMES.items():
    d = os.path.join(OUT, T)
    os.makedirs(d, exist_ok=True)
    A = set(areas)
    my_items = [it for it in items if area(it["ID"]) in A]
    my_ids = {it["ID"] for it in my_items}
    my_ev = [e for e in ev if area(e["조사 항목 ID"]) in A]
    my_ev_ids = {e["근거 ID"] for e in my_ev}

    # 조사 항목
    with open(os.path.join(d, "items.md"), "w") as f:
        f.write(f"# {T} {name}: 조사 항목 {len(my_items)}개\n\n")
        f.write("ID | 세부 분류 | 주제 | 조사 질문 | 상태\n")
        for it in my_items:
            f.write(" | ".join(s(it.get(k)) for k in ["ID", "세부 분류", "주제", "조사 질문", "상태"]) + "\n")

    # 근거
    with open(os.path.join(d, "evidence.md"), "w") as f:
        f.write(f"# {T} {name}: 근거 {len(my_ev)}건\n\n")
        f.write("칸: 근거 ID | 항목 | 근거 유형 | 출처 유형 | 언어 | 자료 시점 | 원문 확인 | 분야 구분 | 원문 대조 결과 | 출처명 | 수치 단위 | 내용 요약 | 원문 대조 메모\n\n")
        for e in my_ev:
            num = (s(e.get("수치")) + " " + s(e.get("단위"))).strip()
            f.write(" | ".join([
                s(e["근거 ID"]), s(e["조사 항목 ID"]), s(e.get("근거 유형")), s(e.get("출처 유형")), s(e.get("언어")),
                s(e.get("자료 시점")), s(e.get("원문 확인")), s(e.get("분야 구분")), s(e.get("원문 대조 결과")) or "-",
                s(e.get("출처명")), num or "-", s(e.get("내용 요약")), s(e.get("원문 대조 메모")) or "-",
            ]) + "\n")

    # 기술 카드
    my_tc = [c for c in tc if c["항목 ID"] in my_ids]
    if my_tc:
        with open(os.path.join(d, "techcards.md"), "w") as f:
            f.write(f"# {T} {name}: 기술 카드 {len(my_tc)}장\n\n")
            for c in my_tc:
                f.write(f"## {s(c['항목 ID'])} {s(c.get('주제'))} ({s(c.get('세부 분류'))}, 상태 {s(c.get('상태'))})\n")
                for k in list(c.keys())[3:]:
                    if k in ("상태",):
                        continue
                    v = s(c.get(k))
                    if v:
                        f.write(f"- {k}: {v}\n")
                f.write("\n")

    # 사례: 이 주제 항목에 걸린 사례, 또는 근거 ID가 이 주제 근거인 사례. T04는 전부.
    if T == "T04":
        my_cs = cs
    else:
        my_cs = []
        for c in cs:
            evs = set(re.findall(r"EV-\d{4}", s(c.get("근거 ID"))))
            if c.get("조사 항목 ID") in my_ids or (evs & my_ev_ids):
                my_cs.append(c)
    with open(os.path.join(d, "cases.md"), "w") as f:
        f.write(f"# {T} {name}: 사례 {len(my_cs)}건\n\n")
        f.write("칸: 사례 ID | 항목 | 도입처 | 무엇을 | 시점 | 현재 상태 | 상세 | 근거 ID\n\n")
        for c in my_cs:
            f.write(" | ".join(s(c.get(k)) for k in ["사례 ID", "조사 항목 ID", "도입처", "무엇을", "시점", "현재 상태", "상세", "근거 ID"]) + "\n")

    # 수집 메모: 이 주제 항목 ID를 언급하거나, 이 주제 근거 ID를 언급한 메모
    my_notes = []
    for n in notes:
        t = s(n.get(note_key))
        ids = set(ID_RE.findall(t))
        evs = set(re.findall(r"EV-\d{4}", t))
        if (ids & my_ids) or (evs & my_ev_ids) or any(item_area.get(i) in A for i in ids):
            my_notes.append(n)
        elif not ids and not evs:
            bc = batch_area.get(s(n.get("수집 묶음")), collections.Counter())
            tot = sum(bc.values())
            if tot and sum(v for k2, v in bc.items() if k2 in A) / tot >= 0.3:
                my_notes.append(n)
    with open(os.path.join(d, "notes.md"), "w") as f:
        f.write(f"# {T} {name}: R1 수집 메모 {len(my_notes)}건 (이 주제 항목·근거 ID를 언급한 메모, 또는 ID 언급 없이 이 주제 근거가 30% 이상인 묶음의 메모)\n\n")
        for n in my_notes:
            f.write(f"- [{s(n.get('수집 묶음'))}] {s(n.get(note_key))}\n")

    # 공백 기록
    my_nf = [r for r in nf if r.get("조사 항목 ID") in my_ids]
    with open(os.path.join(d, "notfound.md"), "w") as f:
        f.write(f"# {T} {name}: 공백·미수행 기록 {len(my_nf)}건\n\n")
        f.write("칸: 항목 | 회차 | 구분 | 검색어 | 남은 공백·사유\n\n")
        for r in my_nf:
            f.write(" | ".join(s(r.get(k)) for k in ["조사 항목 ID", "회차", "구분", "검색어(실행됐거나 계획한 것)", "남은 공백·사유"]) + "\n")

    # 플레이어
    my_pl = []
    if pcs:
        my_pl = [p for p in pl if pcs == "ALL" or s(p.get("카테고리"))[:4] in pcs]
        cols = ["ID", "이름", "카테고리", "국가", "대표 제품", "국내 유통·지원", "의료 레퍼런스(현재 운영 여부)", "규모(인원·매출)",
                "투자·재무", "인증", "API·연동", "커스텀 수용", "가격 정보", "특허", "조달 실적", "리스크 신호", "실증사업 이력", "출처", "출처 유형", "상태", "수집 메모"]
        with open(os.path.join(d, "players.md"), "w") as f:
            f.write(f"# {T} {name}: 플레이어 {len(my_pl)}곳 (카테고리 {pcs if pcs != 'ALL' else '전체'})\n\n")
            f.write("칸: " + " | ".join(cols) + "\n(빈 칸은 '-')\n\n")
            for p in my_pl:
                f.write(" | ".join(s(p.get(k)) or "-" for k in cols) + "\n")

    chk = sum(1 for e in my_ev if s(e.get("원문 확인")) == "원문 확인")
    fg = collections.Counter(s(e.get("분야 구분")) for e in my_ev)
    vr = collections.Counter(s(e.get("원문 대조 결과")).replace(" (보관본)", "") for e in my_ev if s(e.get("원문 대조 결과")))
    stats[T] = {"name": name, "items": len(my_items), "ev": len(my_ev), "checked": chk, "field": dict(fg), "verify": dict(vr),
                "techcards": len(my_tc), "cases": len(my_cs), "notes": len(my_notes), "notfound": len(my_nf), "players": len(my_pl)}

with open(os.path.join(OUT, "stats.json"), "w") as f:
    json.dump(stats, f, ensure_ascii=False, indent=1)
for T, v in stats.items():
    print(T, v["name"], {k: v[k] for k in ["items", "ev", "checked", "techcards", "cases", "notes", "notfound", "players"]})
    print("   ", v["field"], v["verify"])
