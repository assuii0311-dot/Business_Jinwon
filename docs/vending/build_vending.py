"""자판기 배출 방식 설명 페이지를 만든다.

python3 docs/vending/build_vending.py  ->  docs/html/vending-dispense/index.html
근거 ID 링크는 ev_links.json(근거 기록부에서 옮김), 오늘 검색한 출처는 search_links.json.
"""
import html
import json
import os
import re

B = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(B, "..", "html", "vending-dispense", "index.html")
EV = json.load(open(os.path.join(B, "ev_links.json"), encoding="utf-8"))
SL = json.load(open(os.path.join(B, "search_links.json"), encoding="utf-8"))
RAW = os.path.join(B, "..", "research", "supp", "raw")
SUPP = {}
USED = {}


def supp(k):
    """S1-12-e5 같은 키를 보충 수집 원자료(supp/raw/S1-12.json)의 근거 행으로 찾는다."""
    b, r = k.rsplit("-", 1)
    if b not in SUPP:
        SUPP[b] = {e["ref"]: e for e in json.load(open(os.path.join(RAW, b + ".json"), encoding="utf-8"))["evidence"]}
    return SUPP[b][r]


def esc(s):
    return html.escape(str(s), quote=True)


def link(m):
    k = m.group(1)
    if k.startswith("EV-"):
        e = EV[k]
        USED[k] = (e["src"], e["url"], "원문 확인" if e["check"] == "원문 확인" else "검색 요약")
        mark = "" if e["check"] == "원문 확인" else "*"
        return f'<a class="ev" href="{esc(e["url"])}" rel="noopener" target="_blank">{k}{mark}</a>'
    if re.fullmatch(r"S\d-\d+-e\d+", k):
        e = supp(k)
        ok = e["source_check"] == "원문 확인"
        USED[k] = (e["source_name"], e["url"], "원문 확인" if ok else "검색 요약")
        return f'<a class="ev" href="{esc(e["url"])}" rel="noopener" target="_blank">{k}{"" if ok else "*"}</a>'
    s = SL[k]
    USED[k] = (s["src"], s["url"], "검색 요약")
    return f'<a class="ev" href="{esc(s["url"])}" rel="noopener" target="_blank">{esc(k)}*</a>'


def refs(s):
    return re.sub(r"\{([A-Za-z0-9_\-]+)\}", link, s)


# ---------- 그림 ----------
def defs(n):
    mk = lambda i, c: (f'<marker id="{i}{n}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" '
                       f'orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" class="{c}"/></marker>')
    return "<defs>" + mk("g", "mg") + mk("p", "mp") + mk("k", "mk") + "</defs>"


def svg(n, label, body, w=340, h=230):
    body = body.replace("#G", f"#g{n}").replace("#P", f"#p{n}").replace("#K", f"#k{n}")
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">{defs(n)}{body}</svg>')


def T(x, y, s, cls="", a="middle"):
    return f'<text class="t {cls}" x="{x}" y="{y}" text-anchor="{a}">{esc(s)}</text>'


BIN = lambda x, y, w, h, s="배출구": f'<rect class="bin" x="{x}" y="{y}" width="{w}" height="{h}" rx="4"/>' + T(x + w / 2, y + h / 2 + 4, s)

# 1 나선
s1 = [BIN(14, 186, 92, 30), '<line class="s" x1="50" y1="120" x2="282" y2="120"/>', T(166, 138, "선반(한 줄 = 한 품목)", "tm")]
s1 += [f'<ellipse class="ln" cx="{x}" cy="96" rx="6" ry="22"/>' for x in range(70, 271, 30)]
s1 += [f'<rect class="it" x="{x + 7}" y="82" width="16" height="37"/>' for x in range(100, 241, 30)]
s1 += ['<rect class="on" x="34" y="82" width="16" height="37" transform="rotate(-38 50 120)"/>',
       '<circle class="s" cx="300" cy="96" r="12"/>', T(300, 128, "모터", "tm"),
       '<path class="mv" d="M286,74 A18,18 0 0 1 314,74" marker-end="url(#K)"/>',
       '<line class="mv" x1="252" y1="50" x2="84" y2="50" marker-end="url(#K)"/>', T(168, 42, "나선이 한 바퀴 돌면 줄 전체가 한 칸 앞으로"),
       '<path class="dr" d="M34,138 L46,180" marker-end="url(#P)"/>', T(116, 172, "맨 앞 1개가 떨어진다", "tp", "start")]
# 2 벨트
s2 = [BIN(14, 186, 92, 30), '<rect class="s" x="50" y="112" width="222" height="14" rx="7"/>',
      '<circle class="ln" cx="57" cy="119" r="5"/>', '<circle class="ln" cx="265" cy="119" r="5"/>']
s2 += [f'<rect class="it" x="{x}" y="76" width="22" height="36"/>' for x in (88, 124, 160, 196, 232)]
s2 += [f'<line class="ln" x1="{x}" y1="90" x2="{x}" y2="112"/>' for x in (117, 153, 189, 225)]
s2 += ['<rect class="on" x="34" y="76" width="22" height="36" transform="rotate(-32 56 112)"/>',
       '<line class="mv" x1="252" y1="146" x2="84" y2="146" marker-end="url(#K)"/>', T(168, 164, "벨트가 앞으로 움직인다(칸막이 간격 조절)"),
       '<path class="dr" d="M38,132 L46,180" marker-end="url(#P)"/>', T(116, 196, "단독이면 떨어진다", "tp", "start"),
       T(116, 214, "엘리베이터와 묶으면 받아 내린다", "tg", "start")]
# 3 엘리베이터
s3 = ['<line class="ln" x1="72" y1="18" x2="72" y2="206"/>', '<line class="ln" x1="124" y1="18" x2="124" y2="206"/>']
for y in (62, 112, 162):
    s3.append(f'<line class="s" x1="132" y1="{y}" x2="318" y2="{y}"/>')
    s3 += [f'<rect class="it" x="{x}" y="{y - 30}" width="18" height="30"/>' for x in (162, 192, 222, 252, 282)]
s3 += ['<rect class="pl" x="76" y="112" width="44" height="6"/>', '<rect class="on" x="89" y="82" width="18" height="30"/>',
       '<line class="mv" x1="156" y1="96" x2="126" y2="96" marker-end="url(#K)"/>',
       '<rect class="gh" x="76" y="198" width="44" height="6"/>',
       '<line class="go" x1="98" y1="124" x2="98" y2="190" marker-end="url(#G)"/>',
       '<line class="go" x1="74" y1="196" x2="58" y2="196" marker-end="url(#G)"/>',
       BIN(8, 178, 46, 36), T(40, 104, "승강 판", "tb"), T(225, 200, "칸 높이로 올라와 받고", "tg"), T(225, 216, "배출구까지 내려 준다", "tg")]
# 4 XY 집기
s4 = ['<rect class="ln" x="130" y="30" width="196" height="150"/>']
s4 += [f'<line class="ln" x1="{x}" y1="30" x2="{x}" y2="180"/>' for x in (179, 228, 277)]
s4 += [f'<line class="ln" x1="130" y1="{y}" x2="326" y2="{y}"/>' for y in (80, 130)]
for r in range(3):
    for c in range(4):
        cls = "on" if (r, c) == (1, 1) else "it"
        s4.append(f'<rect class="{cls}" x="{142 + c * 49}" y="{48 + r * 50}" width="24" height="31"/>')
s4 += ['<line class="s" x1="30" y1="18" x2="330" y2="18"/>', T(318, 13, "X", "tb"),
       '<line class="s" x1="203" y1="18" x2="203" y2="206"/>', T(214, 214, "Y", "tb"),
       '<rect class="pl" x="192" y="86" width="22" height="14"/>',
       '<polyline class="go" points="190,93 72,93 72,170" marker-end="url(#G)"/>',
       T(100, 84, "집기 머리"), BIN(38, 176, 68, 34)]
# 5 칼럼
s5 = ['<path class="s" d="M130,18 V190 H150 M194,18 V158"/>']
s5 += [f'<rect class="it" x="137" y="{y}" width="50" height="28"/>' for y in (130, 100, 70, 40)]
s5 += ['<rect class="on" x="168" y="160" width="50" height="28"/>',
       '<rect class="pl" x="134" y="162" width="10" height="24"/>',
       '<line class="go" x1="96" y1="174" x2="128" y2="174" marker-end="url(#G)"/>', T(92, 160, "밀대", "tb"),
       '<line class="mv" x1="232" y1="36" x2="232" y2="128" marker-end="url(#K)"/>', T(242, 70, "중력으로", "", "start"), T(242, 86, "한 칸씩 내려옴", "", "start"),
       '<line class="s" x1="218" y1="190" x2="262" y2="210"/>',
       '<line class="mv" x1="226" y1="200" x2="252" y2="212" marker-end="url(#K)"/>', T(240, 182, "짧게 미끄러짐", "", "start"),
       BIN(264, 190, 66, 32)]
# 6 서랍
s6 = ['<rect class="s" x="70" y="14" width="200" height="200" rx="4"/>']
s6 += [f'<line class="ln" x1="70" y1="{y}" x2="270" y2="{y}"/>' for y in (54, 94, 134, 174)]
s6 += ['<rect class="bin" x="52" y="88" width="236" height="52" rx="3"/>']
s6 += [f'<line class="ln" x1="{x}" y1="88" x2="{x}" y2="140"/>' for x in (99, 146, 193, 240)]
s6 += ['<rect class="on" x="148" y="90" width="43" height="48"/>', T(169, 80, "이 칸만 열리고 불이 켜진다", "tg"),
       T(170, 226, "사람이 손을 넣어 꺼낸다", "tp")]
# 7 락커
s7 = []
for r in range(3):
    for c in range(3):
        x, y = 80 + c * 60, 20 + r * 60
        if (r, c) == (1, 1):
            s7 += [f'<rect class="bin" x="{x}" y="{y}" width="60" height="60"/>', f'<rect class="it" x="{x + 16}" y="{y + 22}" width="28" height="34"/>',
                   f'<polygon class="door" points="{x},{y} {x - 26},{y - 10} {x - 26},{y + 70} {x},{y + 60}"/>']
        else:
            s7 += [f'<rect class="ln" x="{x}" y="{y}" width="60" height="60"/>', f'<line class="ln" x1="{x + 50}" y1="{y + 26}" x2="{x + 50}" y2="{y + 36}"/>']
s7 += [T(170, 222, "칸 문이 열리면 사람이 꺼낸다", "tp")]
# 8 드럼(위에서 본 모습)
s8 = ['<circle class="s" cx="170" cy="110" r="86"/>', '<circle class="ln" cx="170" cy="110" r="20"/>']
for a in range(0, 360, 45):
    s8.append(f'<line class="ln" x1="170" y1="90" x2="170" y2="24" transform="rotate({a + 22.5} 170 110)"/>')
    s8.append(f'<rect class="{"on" if a == 180 else "it"}" x="160" y="38" width="20" height="26" transform="rotate({a} 170 110)"/>')
s8 += ['<line class="door2" x1="146" y1="195" x2="194" y2="195"/>', T(170, 220, "문(한 칸만 열림)", "tp"),
       '<path class="mv" d="M262,70 A100,100 0 0 1 268,140" marker-end="url(#K)"/>', T(276, 104, "돌아서", "", "start"), T(276, 120, "문 앞으로", "", "start")]
# 9 박스 피커(위에서 본 모습)
s9 = ['<rect class="ln" x="40" y="26" width="246" height="52"/>', '<rect class="ln" x="40" y="148" width="246" height="52"/>']
xs = 44
for w in (14, 22, 10, 18, 26, 12, 16, 20, 14, 24, 18, 12):
    if xs + w > 282:
        break
    s9.append(f'<rect class="it" x="{xs}" y="32" width="{w}" height="40"/>')
    s9.append(f'<rect class="it" x="{xs}" y="154" width="{w}" height="40"/>')
    xs += w + 4
s9 += ['<line class="s" x1="24" y1="113" x2="292" y2="113"/>',
       '<rect class="pl" x="150" y="98" width="26" height="30"/>', '<rect class="on" x="156" y="80" width="14" height="18"/>',
       '<line class="go" x1="180" y1="113" x2="290" y2="113" marker-end="url(#G)"/>',
       BIN(294, 96, 40, 34, "출고"), T(24, 104, "입고", "tm", "start"), T(163, 142, "집게가 상자를 집어 옮긴다", "tg")]

# 두 단계 그림
L = [("나선이 민다", 30), ("벨트가 보낸다", 80), ("쌓인 줄을 아래서 밀어낸다", 130), ("집게·흡착으로 집는다", 180), ("칸 문이 열린다", 236)]
R = [("떨어진다", 30, "dr"), ("엘리베이터가 받아 내린다", 80, "go"), ("짧은 경사로로 미끄러진다", 130, "mv"), ("집게가 들고 온다", 180, "go"), ("사람이 손을 넣는다", 236, "hm")]
ov = [T(130, 18, "① 칸에서 꺼낸다", "tb"), T(550, 18, "② 배출구까지 간다", "tb")]
for s, y in L:
    ov += [f'<rect class="box" x="20" y="{y}" width="220" height="36" rx="6"/>', T(130, y + 23, s)]
for s, y, c in R:
    ov += [f'<rect class="box {c}b" x="440" y="{y}" width="220" height="36" rx="6"/>', T(550, y + 23, s)]
E = [(48, 48, "dr", "P", "나선식·벨트식 단독"), (48, 98, "go", "G", ""), (98, 48, "dr", "P", ""), (98, 98, "go", "G", "나선·벨트 + 엘리베이터"),
     (148, 148, "mv", "K", "칼럼(적층)식"), (198, 198, "go", "G", "XY 집기식·박스 피커"), (254, 254, "hm", "P", "서랍·락커·드럼식")]
for a, b, c, m, lab in E:
    ov.append(f'<line class="{c}" x1="242" y1="{a}" x2="436" y2="{b}" marker-end="url(#{m})"/>')
for a, b, c, m, lab in E:
    if lab:
        ym = (a + b) / 2 - 6
        ov.append(f'<rect class="lbg" x="{339 - len(lab) * 6.2}" y="{ym - 13}" width="{len(lab) * 12.4}" height="18" rx="3"/>')
        ov.append(T(339, ym, lab, "tsm"))
OVERVIEW = svg(0, "자판기 배출은 칸에서 꺼내는 힘과 배출구까지 가는 길 두 단계의 조합이다", "".join(ov), 680, 284)


# ---------- 로봇에게 넘기는 방식 4가지 ----------
def robot(x, y, w=52, top=""):
    r = [f'<rect class="box" x="{x}" y="{y}" width="{w}" height="34" rx="5"/>',
         f'<circle class="s" cx="{x + 11}" cy="{y + 40}" r="5"/>', f'<circle class="s" cx="{x + w - 11}" cy="{y + 40}" r="5"/>',
         T(x + w / 2, y + 22, "로봇", "tsm")]
    if top == "roll":
        r.append(f'<rect class="s" x="{x}" y="{y - 8}" width="{w}" height="8" rx="4"/>')
        r += [f'<circle class="ln" cx="{cx}" cy="{y - 4}" r="2.5"/>' for cx in range(x + 8, x + w - 4, 12)]
    elif top == "open":
        r.append(f'<path class="s" d="M{x + 8},{y} V{y - 12} M{x + w - 8},{y} V{y - 12}"/>')
    else:
        r.append(f'<line class="s" x1="{x - 4}" y1="{y - 2}" x2="{x + w + 4}" y2="{y - 2}"/>')
    return "".join(r)


def disp(x, y, w, h, outlet=True):
    r = [f'<rect class="s" x="{x}" y="{y}" width="{w}" height="{h}" rx="3"/>']
    for yy in range(y + 30, y + h - 40, 30):
        r.append(f'<line class="ln" x1="{x + 4}" y1="{yy}" x2="{x + w - 4}" y2="{yy}"/>')
        r += [f'<rect class="it" x="{xx}" y="{yy - 16}" width="10" height="16"/>' for xx in range(x + 8, x + w - 12, 14)]
    if outlet:
        r.append(f'<rect class="bin" x="{x + 6}" y="{y + h - 30}" width="{w - 12}" height="22" rx="3"/>')
    return "".join(r)


ho = [f'<line class="gh" x1="{x}" y1="34" x2="{x}" y2="246"/>' for x in (170, 340, 510)]
# 0 사람이 옮긴다
o = 0
ho += [T(o + 85, 20, "0 사람이 옮긴다", "tb"), disp(o + 10, 40, 58, 150), f'<rect class="on" x="{o + 31}" y="166" width="16" height="14"/>',
       f'<circle class="s" cx="{o + 98}" cy="96" r="9"/>',
       f'<path class="s" d="M{o + 98},105 V142 L{o + 90},174 M{o + 98},142 L{o + 106},174 M{o + 98},116 L{o + 80},140 M{o + 98},116 L{o + 116},130"/>',
       robot(o + 110, 156), f'<path class="hm" d="M{o + 52},162 C{o + 62},112 {o + 124},104 {o + 134},148" marker-end="url(#P)"/>',
       T(o + 85, 222, "사람 손이 한 번 더 든다", "tp"), T(o + 85, 240, "CES 2024 시연, 학생 과제", "tsm")]
# A 팔이 집어 올린다
o = 170
ho += [T(o + 85, 20, "A 팔이 집어 올린다", "tb"), disp(o + 8, 40, 54, 150), f'<rect class="gh" x="{o + 27}" y="166" width="16" height="14"/>',
       f'<rect class="pl" x="{o + 74}" y="186" width="22" height="10"/>',
       f'<path class="s" d="M{o + 85},186 V124 L{o + 118},104 M{o + 114},100 L{o + 112},114 M{o + 122},106 L{o + 124},118"/>',
       f'<rect class="on" x="{o + 110}" y="114" width="16" height="14"/>',
       robot(o + 108, 156), f'<path class="go" d="M{o + 40},162 C{o + 56},84 {o + 128},70 {o + 132},146" marker-end="url(#G)"/>',
       T(o + 85, 222, "장치가 끝낸다", "tg"), T(o + 85, 240, "대전 카페, 루이진병원 입찰", "tsm")]
# B 배출구를 로봇 위로
o = 340
ho += [T(o + 85, 20, "B 배출구를 로봇 위로", "tb"),
       f'<path class="s" d="M{o + 68},120 H{o + 30} V40 H{o + 140} V120 H{o + 102}"/>']
for yy in (70, 104):
    ho.append(f'<line class="ln" x1="{o + 34}" y1="{yy}" x2="{o + 136}" y2="{yy}"/>')
    ho += [f'<rect class="it" x="{xx}" y="{yy - 16}" width="10" height="16"/>' for xx in range(o + 40, o + 130, 14)]
ho += [f'<rect class="on" x="{o + 77}" y="128" width="16" height="14"/>', robot(o + 59, 164, 52, "open"),
       f'<line class="go" x1="{o + 108}" y1="124" x2="{o + 108}" y2="154" marker-end="url(#G)"/>',
       T(o + 85, 222, "로봇이 배출구 아래 선다", "tg"), T(o + 85, 240, "Piestro×Kiwibot, 3판 P2", "tsm")]
# C 컨베이어를 맞댄다
o = 510
ho += [T(o + 85, 20, "C 컨베이어를 맞댄다", "tb"),
       f'<rect class="s" x="{o + 8}" y="146" width="74" height="8" rx="4"/>',
       f'<path class="s" d="M{o + 16},154 V200 M{o + 74},154 V200"/>']
ho += [f'<circle class="ln" cx="{cx}" cy="150" r="2.5"/>' for cx in range(o + 16, o + 80, 12)]
ho += [f'<rect class="gh" x="{o + 16}" y="124" width="22" height="20"/>', f'<rect class="on" x="{o + 52}" y="124" width="22" height="20"/>',
       robot(o + 92, 154, 70, "roll"), f'<line class="go" x1="{o + 60}" y1="110" x2="{o + 130}" y2="110" marker-end="url(#G)"/>',
       T(o + 85, 222, "높이를 맞춰 굴려 보낸다", "tg"), T(o + 85, 240, "MiR 도킹 컨베이어, 3판 P1", "tsm")]
HANDOFF = svg(10, "출고 장치에서 로봇으로 넘기는 방식 네 가지: 사람이 옮김, 팔이 집어 올림, 배출구를 로봇 위로, 컨베이어를 맞댐", "".join(ho), 680, 252)

# ---------- 외부 주문으로 배출시키는 길 ----------
ap = []
BX = [("병원 시스템", "주문 1건"), ("결제 장치 자리", "대리 장치·API"), ("자판기 제어기", "VMC"), ("모터·칸", "1개 꺼냄"), ("낙하 센서", "나왔는지 확인")]
for i, (a, b) in enumerate(BX):
    x = 8 + i * 136
    ap += [f'<rect class="{"bin" if i == 1 else "box"}" x="{x}" y="62" width="120" height="56" rx="6"/>', T(x + 60, 86, a, "tb"), T(x + 60, 104, b, "tsm")]
    if i < 4:
        ap.append(f'<line class="go" x1="{x + 122}" y1="90" x2="{x + 134}" y2="90" marker-end="url(#G)"/>')
ap += ['<path class="mv" d="M620,120 V156 H68 V124" marker-end="url(#K)"/>',
       '<rect class="lbg" x="196" y="147" width="296" height="18" rx="3"/>',
       T(344, 160, "배출 결과(성공·실패·칸 번호)를 돌려준다", "tg"),
       T(204, 48, "외부 주문은 보통 여기로 들어온다", "tp"),
       T(552, 48, "실패하면 다시 돌리고, 안 되면 칸을 막는다", "tsm"),
       T(340, 190, "자판기 안에서는 제어기가 결제 장치·센서를 차례로 묻는 MDB 방식이 표준이다", "tsm")]
APIFIG = svg(11, "외부 주문이 결제 장치 자리로 들어가 제어기, 모터, 낙하 센서를 거쳐 결과가 돌아오는 흐름", "".join(ap), 680, 200)

TYPES = [
    dict(no=1, id="spiral", name="나선(스프링·코일)식", svg=s1, cap="옆에서 본 모습. 나선 사이에 하나씩 끼워 두고, 나선이 돌면 맨 앞 1개가 선반 끝에서 떨어진다.",
         chips=[("drop", "떨어짐"), ("auto", "배출구까지 자동")],
         how="칸마다 나선(코일)이 하나씩 있고 모터가 돌린다. 한 바퀴에 1개씩 밀려 나와 아래 배출구 칸으로 떨어진다. 가장 흔한 방식이다 {EV-0180}.",
         good="모양이 일정하고 단단한 포장(상자, 단단한 봉지). 산업용 공구·소모품 자판기의 기본형이다 {EV-0157}.",
         weak="떨어뜨리므로 유리병이 깨지거나 캔이 찌그러질 수 있다고 판매사가 적는다 {EV-0178}. 상품이 앞 끝에 걸리거나, 넓은 칸에서 얇은 포장이 나선 사이로 미끄러져 걸린다 {EV-0162}. 품목 두께에 맞는 나선 간격을 골라야 하고(상품 두께가 간격보다 2.5mm 이상 작아야 함) {EV-0155}, 크기가 바뀌면 나선을 바꾼다 {EV-0180}. 나선 간격(피치)별 품목 두께 한도는 부품표로 나와 있다 {S1-12-e40}.",
         num="기본형 신품 $3,000~6,000(약 396만~792만원) {EV-0206}. 결제 장치 없는 32선택 $6,099(423개) {S1-12-e20}, 보호구용 $4,989(496개) {S1-15-e31}. 산업용은 대당 평균 35·최대 70 품목 {EV-0157}. 국내 회사가 코일형·벨트형 산업용 무인지급기를 대학·공장에 납품한 사례가 있다 {S1-15-e17}.",
         see="{EV-0157} 산업용 데이터시트, {EV-0155} 나선 간격 표"),
    dict(no=2, id="belt", name="벨트(컨베이어·履带)식", svg=s2, cap="옆에서 본 모습. 칸 바닥이 벨트이고, 벨트가 움직이면 맨 앞 1개가 끝에서 나온다.",
         chips=[("drop", "단독이면 떨어짐"), ("auto", "배출구까지 자동")],
         how="칸 바닥이 벨트다. 벨트가 한 칸만큼 움직이면 맨 앞 품목이 끝으로 나온다. 칸막이 간격을 품목에 맞춰 바꾼다 {zhihu}.",
         good="뒤집히거나 눌리면 안 되는 품목(도시락, 빵, 유리병)에 쓴다고 중국 선택 안내가 적는다 {zhihu}. 모양이 제각각이어도 칸막이로 자리를 잡아 준다 {belt_patent}.",
         weak="모터·구동부가 나선보다 많아 비싸다 {zhihu}. 모양이 특이한 포장은 벨트가 미는 힘이 모자랄 수 있다는 특허가 있다 {belt_patent}. 상품이 너무 무거우면 벨트가 미끄러져 안 나온다는 자료도 있다(검증 불가) {S1-12-e54}. 단독이면 끝에서 떨어지므로 엘리베이터와 묶어 쓰는 제품이 많다 {winnsen}.",
         num="벨트+엘리베이터 아이스크림 자판기 중국 게시가 $1,514~1,978(수량별) {S1-12-e8}. 시장 보고서는 약 $3,100~3,600(확인 안 됨) {accio}.",
         see="{winnsen} 벨트+리프트 제품"),
    dict(no=3, id="elevator", name="엘리베이터(승강)식", svg=s3, cap="옆에서 본 모습. 칸은 나선이나 벨트 그대로이고, 앞에 승강 판이 있어 떨어뜨리지 않고 받아 내린다.",
         chips=[("soft", "떨어지지 않음"), ("auto", "배출구까지 자동")],
         how="칸에서 꺼내는 것은 나선이나 벨트와 같다. 다른 점은 앞쪽 승강 판이 그 칸 높이로 올라와 품목을 받고, 배출구까지 내려 준다는 것이다. 광전 센서로 배출을 확인한다 {EV-0178}.",
         good="깨지기 쉬운 품목. 특허 배경은 식품을 떨어뜨리지 말고 부드럽게 전달해야 깨지지 않는다고 적는다 {EV-0179}. 국내에도 냉장 엘리베이터식 제품이 있다 {EV-0797}. 일본 Fuji Electric {S1-12-e22}과 Sanden(2열을 같이 움직이는 엘리베이터로 큰 상품) {S1-12-e24}도 낸다.",
         weak="나선식보다 비싸다 {EV-0178}. 칸 쪽은 나선·벨트와 같아 걸림 문제는 남는다. 정밀 배출로 걸림이 거의 없다는 것은 제조사 주장이다 {EV-0186}. 승강 판 크기가 한 번에 받는 양의 한도라서, 한 주문의 여러 품목을 판 높이에 맞춰 나눠 내리는 특허가 있다 {S1-12-e7}.",
         num="$7,500~12,000(약 990만~1,584만원) {EV-0178}. 중국 게시가는 $1,699~3,275(파손 주의 상품용 포함) {S1-12-e46}. 60 셀렉션 제품 예 {EV-0182}.",
         see="{EV-0178} 작동 설명"),
    dict(no=4, id="xy", name="XY 집기(로봇팔·갠트리)식", svg=s4, cap="앞에서 본 모습. 집기 머리가 X·Y로 움직여 그 칸의 품목을 집거나 빨아들여 배출구로 가져온다.",
         chips=[("soft", "떨어지지 않음"), ("auto", "배출구까지 자동")],
         how="선반 앞을 가로·세로로 움직이는 집기 머리가 지정한 칸으로 가서 품목을 흡착하거나 집어, 엘리베이터나 배출구까지 들고 온다 {EV-0184}. 음료 자판기에도 X-Y 배출 장치가 있다 {EV-0181}.",
         good="약국·화장품용으로 팔린다 {EV-0185}. 소형 약국 배출 장치에 XYZ 갠트리를 쓴 사례가 있고 {EV-0183}, 같은 회사는 낱장 블리스터와 상자째 의약품을 내준다고 적는다 {igus}. 병원 약제부 로봇은 상자용과 유리 바이알용 흡착 그리퍼를 따로 쓴다 {abb}.",
         weak="한 번에 1개씩 왕복하므로 여러 개를 내줄 때 느릴 수 있다. 흡착은 표면이 평평한 포장에 맞고, 말랑한 봉지는 약할 수 있다(판단, 시험 전).",
         num="SNBC 게시가 $4,000~4,500(협상 전), 샘플 1대 $10,000 {EV-0185}. YUNYIN XY 승강식 $2,100~2,400, 승강 하중 5/7/10kg {S1-12-e48}. 로봇팔 약국 자판기 $8,000 게시 {S1-12-e18}. 음료용 X-Y는 8초 안에 배출 {EV-0181}.",
         see="{EV-0185} SNBC 제품, {igus} 약국 배출 장치"),
    dict(no=5, id="column", name="칼럼(적층)식", svg=s5, cap="옆에서 본 모습. 같은 품목을 위로 쌓아 두고, 맨 아래 1개를 밀어내면 나머지가 중력으로 내려온다.",
         chips=[("slide", "짧게 미끄러짐"), ("auto", "배출구까지 자동")],
         how="같은 품목을 세로 통에 쌓아 두고, 맨 아래 칸의 문이나 밀대가 1개만 내보낸다. 캔 자판기의 S자 통 {serp1}과 같은 원리이고, 약국용으로 상자를 쌓아 두고 아래 상자를 꺼내는 장치 특허도 있다 {boxstack}.",
         good="크기가 같은 상자를 많이 내줄 때. 먼저 넣은 것이 먼저 나간다(아래에서 꺼내므로). 캔·병은 S자 통으로 굴려 내린다 {serp2}.",
         weak="한 통에 한 크기만 맞는다. 말랑하거나 납작한 봉지는 쌓이면 눌리거나 겹칠 수 있다(판단). 현재 판매 제품·가격 자료는 찾지 못했다(특허만).",
         num="제품·가격 자료 없음.",
         see="{serp1} 특허 그림, {boxstack} 약국 상자 적층 특허"),
    dict(no=6, id="drawer", name="서랍(칸 잠금)식", svg=s6, cap="앞에서 본 모습. 요청한 칸의 뚜껑만 열리고 불빛으로 위치를 알려 준다. 꺼내는 것은 사람이다.",
         chips=[("hand", "사람이 꺼냄")],
         how="서랍 안을 작은 칸으로 나누고, 요청한 칸만 열어 준다. 한 칸에 1개만 넣는 '단일 품목' 서랍 {EV-1682}, 칸마다 뚜껑 잠금과 불빛 안내가 있는 서랍 {EV-1683}이 있다.",
         good="작고 비싼 품목을 1개 단위로 통제할 때. 모양 제약이 적다.",
         weak="배출구가 없다. 사람이 손을 넣어 꺼내야 하므로 '자동으로 골라 로봇에게 넘기기'에는 맞지 않는다.",
         num="서랍당 최대 12칸 {EV-1682}, 2~48칸 {EV-1683}. 가격 자료 없음.",
         see="{EV-1683} 데이터시트"),
    dict(no=7, id="locker", name="락커(격자 칸·格子柜)식", svg=s7, cap="앞에서 본 모습. 칸마다 문이 있어 요청한 칸의 문만 열린다. 꺼내는 것은 사람이다.",
         chips=[("hand", "사람이 꺼냄")],
         how="칸마다 문이 따로 있고, 요청한 칸의 문만 열린다. 떨어뜨리지 않아 크거나 모양이 일정하지 않은 품목에 쓴다 {zhihu}. 칸 바닥 저울로 꺼낸 개수를 세는 제품 {EV-0172}, 냉장 락커형 {EV-0175}도 있다.",
         good="큰 품목, 모양이 제각각인 품목, 빌려 가고 돌려주는 장비. 병원 수술복 배출기도 이 계열이다 {EV-1694}.",
         weak="사람이 꺼내야 한다. 칸 하나에 한 품목을 넣으면 칸 수가 빨리 찬다.",
         num="저울 칸 5/25/50lb, 분해능 1~10g {EV-0172}. 문 16개를 여닫는 제어 보드가 $43~65(RS485) {S1-12-e26}. 락커 본체 가격 자료 없음.",
         see="{EV-0172} 저울 락커, {EV-1694} 병원 사례"),
    dict(no=8, id="drum", name="드럼·회전(캐러셀)식", svg=s8, cap="위에서 본 모습. 둥근 선반이 돌아 요청한 칸이 문 앞에 오면 그 칸만 열린다. 꺼내는 것은 사람이다.",
         chips=[("hand", "사람이 꺼냄")],
         how="둥근 선반을 층으로 쌓고, 돌려서 원하는 칸을 문 앞으로 가져온다. 냉장 식품 자판기에 쓰인다 {necta}.",
         good="모양이 제각각인 식품·포장.",
         weak="사람이 꺼내야 한다. 층(온도 구역)이 보통 3개 이하라는 특허 설명이 있다 {drum}.",
         num="공장용 드럼은 최대 200kg, 최대 507칸, 문 13개를 하나씩 또는 이웃과 묶어 연다 {S1-12-e21}. 가격 자료 없음.",
         see="{necta} 실물 판매 페이지, {S1-12-e21} 공장용 데이터시트"),
    dict(no=9, id="picker", name="약국 박스 피커(참고)", svg=s9, cap="위에서 본 모습. 상자를 선반에 촘촘히 눕혀 두고, 집게 로봇이 골라 집어 출고구로 보낸다.",
         chips=[("soft", "떨어지지 않음"), ("auto", "배출구까지 자동")],
         how="자판기가 아니라 약국용 자동 보관·출고 장치다. 상자를 선반에 넣어 두면 집게가 요청한 상자를 집어 출고구로 보낸다. 출고구 뒤로 컨베이어, 리프트, 지름 400mm 나선 슈트, 기송관을 붙여 원하는 곳까지 보낸다 {S1-13-e2}. 출고 8~12초, 최대 9팩 동시 {S1-13-e1}. 국내 유통사가 있다 {EV-1690}.",
         good="상자로 포장된 품목. 3판 설계의 P3(참고)가 이 방식이다.",
         weak="상자 포장만 다룬다. 비싸다 {EV-1191}.",
         num="입문형 약 €70,000부터, 모듈형 €100,000 이상(약 1.0~1.43억원 이상), 유지보수 월 €400~500 {EV-1191}. 다른 기사는 유지보수 계약이 의무이고 월 €400~800이라 적는다 {S1-13-e5}. 중국 보건센터 전자동 발약기 입찰 최고가 170만 위안 {S1-13-e11}.",
         see="{EV-1690} 국내 유통사"),
]

CMP = [  # 방식, 칸에서, 배출구까지, 떨어짐, 사람 손, 칸 수 예, 1대 가격 예
    ("1 나선", "나선이 민다", "떨어진다", "있음", "없음", "평균 35·최대 70 품목 {EV-0157}", "$3,000~6,099 {EV-0206} {S1-12-e20}"),
    ("2 벨트", "벨트가 보낸다", "떨어진다(엘리베이터와 묶으면 받아 내림)", "단독이면 있음", "없음", "자료 없음", "벨트+엘리베이터 $1,514~1,978(중국 게시) {S1-12-e8}"),
    ("3 엘리베이터", "나선·벨트", "승강 판이 받아 내린다", "없음", "없음", "60 셀렉션 예 {EV-0182}", "$7,500~12,000 {EV-0178}, 중국 게시 $1,699~3,275 {S1-12-e46}"),
    ("4 XY 집기", "집기·흡착", "집기가 들고 온다", "없음", "없음", "35·45 셀렉션(음료) {EV-0181}", "$2,100~4,500(중국 게시) {S1-12-e48} {EV-0185}"),
    ("5 칼럼", "아래서 밀어낸다", "짧은 경사로", "짧은 미끄럼", "없음", "자료 없음", "자료 없음"),
    ("6 서랍", "칸 뚜껑이 열린다", "사람이 꺼낸다", "없음", "있음", "서랍당 2~48칸 {EV-1683}", "자료 없음"),
    ("7 락커", "칸 문이 열린다", "사람이 꺼낸다", "없음", "있음", "자료 없음", "자료 없음"),
    ("8 드럼", "돌아서 문 앞에", "사람이 꺼낸다", "없음", "있음", "층 3개 이하 {drum}, 공장용 최대 507칸 {S1-12-e21}", "자료 없음"),
    ("9 박스 피커", "집게가 집는다", "컨베이어·리프트·나선 슈트", "없음", "없음", "상자 수천 개급", "€70,000~ {EV-1191}"),
]

ITEMS = ["유리 앰플·바이알(상자째)", "낱개 유리 앰플·바이알", "주사기·바늘(상자)", "거즈·드레싱(납작한 봉지)", "장갑(크고 가벼운 상자)", "한 번에 여러 개", "냉장 품목"]
COLS = ["1 나선", "2 벨트(단독)", "3 엘리베이터", "4 XY 집기", "5 칼럼", "9 박스 피커"]
FIT = [
    ["△", "△", "○", "○", "△", "○"],
    ["×", "×", "△", "△", "△", "×"],
    ["○", "○", "○", "○", "○", "○"],
    ["△", "○", "○", "△", "△", "×"],
    ["△", "○", "○", "△", "○", "○"],
    ["○", "○", "○", "△", "○", "○"],
    ["△", "?", "○", "?", "?", "?"],
]
FIT_NOTE = [
    "유리(상자째): 떨어뜨리는 방식은 파손 위험을 판매사·특허가 직접 적는다 {EV-0178} {EV-0179}. 다만 약국 출고 장치는 상자 약을 떨어뜨리되 아래에 완충을 두거나 {S1-13-e8} 나선 슈트로 미끄러뜨려 보낸다 {S1-13-e2}. 그래서 나선·벨트 단독도 배출구에 완충을 붙이는 조건으로 △로 고쳤다(처음 판단은 ×). 칼럼은 낙차가 작지만 미끄럼 충격이 남는다.",
    "낱개 유리: 원통이라 칸에서 구르거나 넘어진다. 엘리베이터도 칸 쪽 받침이 필요하다. 병원 약제부 로봇은 바이알용 흡착 그리퍼를 따로 둔다 {abb}. 박스 피커는 상자만 다룬다. 일본 병원 주사약 払出 장치는 스프링 없는 카세트로 앰플·바이알을 1개씩 트레이에 내고 {S1-13-e36} 파손을 5만 개에 1개 이하로 적지만 {S1-13-e10}, 국내 병원 도입 예는 대당 약 10억원급이다 {S1-13-e24}.",
    "거즈 봉지: 얇은 포장은 나선 사이로 미끄러져 걸린다 {EV-0162}. 흡착은 말랑한 봉지에 약할 수 있다(판단).",
    "장갑 상자: 나선은 큰 칸이 필요해 한 대의 칸 수가 줄어든다. 집기는 크기 한도 안에서만 된다(판단).",
    "여러 개: 나선·벨트·칼럼은 같은 칸을 여러 번 돌리면 된다. 집기는 1개씩 왕복한다. 엘리베이터 판 크기가 한 번에 받는 양의 한도다(판단).",
    "냉장: 냉장 엘리베이터식 국내 제품 {EV-0797}과 냉장 락커형 {EV-0175}이 있다. 냉장 나선식은 저가형으로 나온다 {EV-0797}.",
]

RFI = [
    "배출 방식: 칸에서 꺼내는 방식(나선·벨트·집기)과 배출구까지 가는 방식(낙하·엘리베이터), 낙하 높이.",
    "품목 맞춤: 우리 품목 샘플(앰플 상자, 주사기 상자, 거즈 봉지, 장갑 상자)로 칸 간격을 맞추고 품목마다 50회 이상 배출 시험을 해 줄 수 있는가. 걸림·파손 수.",
    "여러 개 배출: 한 번 주문에 같은 품목 n개, 여러 품목을 연속 배출할 수 있는가. 개당 배출 시간.",
    "배출 확인: 광전·무게 센서, 실패하면 어떤 신호를 주는가.",
    "외부 주문: 결제 없이 외부 시스템 주문으로 배출하고 완료·오류를 돌려주는 API·SDK·통신 규격이 있는가(구축 계획 RB3.2: 없으면 탈락). 결제 장치 자리(MDB)로 연동하는가, 클라우드 API인가. 배출 결과(성공·실패·칸 번호)를 몇 초 안에 돌려주는가.",
    "배출구 개조: 배출구 위치·높이를 바꿔 트레이나 로봇 위로 바로 내려 줄 수 있는가. 개조비.",
    "로봇에 맞춘 배출 시점: 로봇이 배출구 아래 도착했다는 신호를 받아 그때 배출을 시작할 수 있는가(입력 신호 규격).",
    "냉장, 잠금·접근 기록, 칸별 유효기간 관리.",
    "국내 인도·설치·전자파 적합성평가 포함가, AS.",
]


def card(t):
    chips = "".join(f'<span class="ch {c}">{esc(s)}</span>' for c, s in t["chips"])
    return f'''<article class="card" id="{t["id"]}">
<div class="hd"><span class="no">{t["no"]}</span><h3>{esc(t["name"])}</h3></div>
<figure>{svg(t["no"], t["cap"], "".join(t["svg"]))}<figcaption>{esc(t["cap"])}</figcaption></figure>
<div class="chips">{chips}</div>
<dl><dt>원리</dt><dd>{refs(esc(t["how"]))}</dd><dt>맞는 것</dt><dd>{refs(esc(t["good"]))}</dd><dt>약한 점</dt><dd>{refs(esc(t["weak"]))}</dd><dt>숫자</dt><dd>{refs(esc(t["num"]))}</dd><dt>실물</dt><dd>{refs(esc(t["see"]))}</dd></dl>
</article>'''


def fitcell(v):
    cls = {"○": "f-ok", "△": "f-mid", "×": "f-no", "?": "f-unk"}[v]
    return f'<td class="{cls}">{v}</td>'


def page():
    cards = "\n".join(card(t) for t in TYPES)
    cmp_rows = "".join(
        f'<tr><td data-l="방식"><b>{esc(a)}</b></td><td data-l="칸에서">{esc(b)}</td><td data-l="배출구까지">{esc(c)}</td>'
        f'<td data-l="떨어짐" class="{"no1" if d.startswith(("있음", "단독")) else ""}">{esc(d)}</td>'
        f'<td data-l="사람 손" class="{"no1" if e == "있음" else "ok1"}">{esc(e)}</td><td data-l="칸 수 예">{refs(esc(f))}</td><td data-l="1대 가격 예">{refs(esc(g))}</td></tr>'
        for a, b, c, d, e, f, g in CMP)
    fit_head = "<tr><th>품목</th>" + "".join(f"<th>{esc(c)}</th>" for c in COLS) + "</tr>"
    fit_rows = "".join(f"<tr><td><b>{esc(i)}</b></td>" + "".join(fitcell(v) for v in row) + "</tr>" for i, row in zip(ITEMS, FIT))
    fit_note = "".join(f"<li>{refs(esc(x))}</li>" for x in FIT_NOTE)
    rfi = "".join(f"<li>{esc(x)}</li>" for x in RFI)
    tpl = open(os.path.join(B, "vending.tpl.html"), encoding="utf-8").read()
    out = (tpl.replace("%%OVERVIEW%%", OVERVIEW).replace("%%CARDS%%", cards).replace("%%CMP%%", cmp_rows)
           .replace("%%FITHEAD%%", fit_head).replace("%%FITROWS%%", fit_rows).replace("%%FITNOTE%%", fit_note).replace("%%RFI%%", rfi)
           .replace("%%HANDOFF%%", HANDOFF).replace("%%APIFIG%%", APIFIG))
    out = refs(out)
    src = "".join(
        f'<li><a href="{esc(u)}" rel="noopener" target="_blank">{esc(k)}</a> {esc(s)} <span class="note">({esc(c)})</span></li>'
        for k, (s, u, c) in sorted(USED.items()))
    out = out.replace("%%SOURCES%%", src)
    assert "%%" not in out
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write(out)
    print("wrote", os.path.normpath(OUT), len(USED), "sources")


if __name__ == "__main__":
    page()
