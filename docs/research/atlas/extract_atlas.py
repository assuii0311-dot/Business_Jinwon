"""기기 유형 도감 입력 만들기. 사용: python3 extract_atlas.py <research_dir> <out_dir>"""
import sys, os, re, collections
import openpyxl

RD, OUT = sys.argv[1:3]
GROUPS = {
    "G1": ["A"],
    "G2": ["B", "C", "O"],
    "G3": ["D", "E"],
    "G4": ["F", "G", "H"],
    "G5": ["I", "J", "K", "L"],
    "G6": ["M", "N", "P"],
}
CAT_TE = {"PC01": "A, B", "PC02": "A, B", "PC03": "B", "PC04": "C", "PC05": "E", "PC06": "E", "PC07": "E", "PC08": "E, N",
          "PC09": "F, N", "PC10": "F", "PC11": "D, F", "PC12": "F", "PC13": "I", "PC14": "G", "PC15": "D, H, J", "PC16": "-",
          "PC17": "L, M", "PC18": "-", "PC19": "-", "PC20": "M", "PC21": "N", "PC22": "F, N", "PC23": "A", "PC24": "-",
          "PC25": "I, L", "PC26": "M", "PC27": "P", "PC28": "O, D"}


def load(f, sheet):
    wb = openpyxl.load_workbook(os.path.join(RD, f), read_only=True)
    rows = list(wb[sheet].iter_rows(values_only=True))
    h = list(rows[0])
    return [dict(zip(h, r)) for r in rows[1:] if any(v is not None for v in r)]


def s(v):
    return "" if v is None else str(v).replace("\n", " ").replace("|", "/").strip()


ev = load("evidence-log.xlsx", "근거 기록부")
tc = load("tech-cards.xlsx", "기술 카드")
cs = load("case-log.xlsx", "사례")
pl = load("player-db.xlsx", "롱리스트")

for G, classes in GROUPS.items():
    d = os.path.join(OUT, "in", G)
    os.makedirs(d, exist_ok=True)
    cards = [c for c in tc if s(c["항목 ID"])[3:4] in classes]
    ids = {c["항목 ID"] for c in cards}
    my_ev = [e for e in ev if e["조사 항목 ID"] in ids]
    ev_ids = {e["근거 ID"] for e in my_ev}
    with open(os.path.join(d, "cards.md"), "w") as f:
        f.write(f"# {G} 기술 카드 {len(cards)}장 (분류 {', '.join(classes)})\n\n")
        for c in cards:
            f.write(f"## {s(c['항목 ID'])} {s(c.get('주제'))} ({s(c.get('세부 분류'))})\n")
            for k in list(c.keys())[3:]:
                v = s(c.get(k))
                if v and k != "상태":
                    f.write(f"- {k}: {v}\n")
            f.write("\n")
    with open(os.path.join(d, "evidence.md"), "w") as f:
        f.write(f"# {G} 근거 {len(my_ev)}건\n\n칸: 근거 ID | 항목 | 근거 유형 | 출처 유형 | 언어 | 자료 시점 | 원문 확인 | 원문 대조 결과 | 분야 구분 | 출처명 | URL | 수치 단위 | 내용 요약 | 원문 대조 메모\n\n")
        for e in my_ev:
            f.write(" | ".join([s(e["근거 ID"]), s(e["조사 항목 ID"]), s(e.get("근거 유형")), s(e.get("출처 유형")), s(e.get("언어")),
                                s(e.get("자료 시점")), s(e.get("원문 확인")), s(e.get("원문 대조 결과")) or "-", s(e.get("분야 구분")),
                                s(e.get("출처명")), s(e.get("URL·파일")), (s(e.get("수치")) + " " + s(e.get("단위"))).strip() or "-",
                                s(e.get("내용 요약")), s(e.get("원문 대조 메모")) or "-"]) + "\n")
    # cards also cite evidence recorded under other item IDs: write those as a supplement file
    ev_by_id = {e["근거 ID"]: e for e in ev}
    cited = sorted(set(re.findall(r"EV-\d{4}", " ".join(s(v) for c in cards for v in c.values()))) - ev_ids)
    with open(os.path.join(d, "evidence_cited.md"), "w") as f:
        f.write(f"# {G} 보충 근거 {len(cited)}건: 이 묶음의 기술 카드가 인용했지만 다른 조사 항목으로 기록돼 evidence.md에 빠졌던 근거\n\n칸: 근거 ID | 항목 | 근거 유형 | 출처 유형 | 언어 | 자료 시점 | 원문 확인 | 원문 대조 결과 | 분야 구분 | 출처명 | URL | 수치 단위 | 내용 요약 | 원문 대조 메모\n\n")
        for i in cited:
            e = ev_by_id[i]
            f.write(" | ".join([s(e["근거 ID"]), s(e["조사 항목 ID"]), s(e.get("근거 유형")), s(e.get("출처 유형")), s(e.get("언어")),
                                s(e.get("자료 시점")), s(e.get("원문 확인")), s(e.get("원문 대조 결과")) or "-", s(e.get("분야 구분")),
                                s(e.get("출처명")), s(e.get("URL·파일")), (s(e.get("수치")) + " " + s(e.get("단위"))).strip() or "-",
                                s(e.get("내용 요약")), s(e.get("원문 대조 메모")) or "-"]) + "\n")
    my_cs = [c for c in cs if c.get("조사 항목 ID") in ids or (set(re.findall(r"EV-\d{4}", s(c.get("근거 ID")))) & ev_ids)]
    with open(os.path.join(d, "cases.md"), "w") as f:
        f.write(f"# {G} 사례 {len(my_cs)}건\n\n칸: 사례 ID | 항목 | 도입처 | 무엇을 | 시점 | 현재 상태 | 상세 | 근거 ID\n\n")
        for c in my_cs:
            f.write(" | ".join(s(c.get(k)) for k in ["사례 ID", "조사 항목 ID", "도입처", "무엇을", "시점", "현재 상태", "상세", "근거 ID"]) + "\n")
    my_pl = []
    for p in pl:
        cats = re.findall(r"PC\d\d", s(p.get("카테고리")))
        if any(set(x.strip() for x in CAT_TE.get(c, "-").split(",")) & set(classes) for c in cats):
            my_pl.append(p)
    with open(os.path.join(d, "players.md"), "w") as f:
        f.write(f"# {G} 관련 카테고리 플레이어 {len(my_pl)}곳\n\n칸: ID | 이름 | 카테고리 | 국가 | 대표 제품 | 의료 레퍼런스 | 출처(첫 항목) | 수집 메모\n\n")
        for p in my_pl:
            src = s(p.get("출처")).split(";")[0].strip()
            f.write(" | ".join([s(p.get("ID")), s(p.get("이름")), s(p.get("카테고리")), s(p.get("국가")) or "-", s(p.get("대표 제품")) or "-",
                                s(p.get("의료 레퍼런스(현재 운영 여부)")) or "-", src or "-", s(p.get("수집 메모"))[:300] or "-"]) + "\n")
    print(G, classes, "cards", len(cards), "ev", len(my_ev), "cases", len(my_cs), "players", len(my_pl))
