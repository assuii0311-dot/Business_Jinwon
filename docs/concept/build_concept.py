"""출고 장치 개념 설계 문서를 HTML 한 장으로 묶는다.

python3 docs/concept/build_concept.py  ->  docs/html/concept-design/index.html
원본은 docs/concept/*.md(마크다운이 기준, HTML은 결과물). 공통 스타일은 docs/onepager/look.py.
"""
import re
import sys
from html import escape
from pathlib import Path

B = Path(__file__).resolve().parent
sys.path.insert(0, str(B.parent / "onepager"))
from look import BASE_CSS, FONTS  # noqa: E402

OUT = B.parent / "html" / "concept-design" / "index.html"

# 섹션: id, 탭 이름, 원본, 상태 표시
DOCS = [
    ("status", "진행 현황", "STATUS.md", ""),
    ("a1", "A1 설계 입력서", "A1-design-inputs.md", "완료"),
    ("a2", "A2 로봇 형태 비교", "A2-robot-form-comparison.md", "완료"),
    ("plan", "작업 계획", "2026-12-25-concept-design-plan.md", ""),
    ("diag", "현황 진단", "2026-12-25-dispenser-concept-diagnosis.md", "완료"),
]

FIGS = [
    ("16실", "배송처", "일반 10 · VIP 1 · 관리 5", False),
    ("50회", "설비 목표 방 인도/시간", "150명 시나리오, 운영 39회", True),
    ("426", "아침 보유 목표(단위)", "품목군 9 · 외형 127 L", False),
    ("2대", "필요 로봇(추정)", "칸형 + 적재 스테이션", True),
]

DECIDE = [
    ("K-0", "설계 처리량", "150명·2차: 운영 39회, 처리능력 50회/시간"),
    ("K-1", "로봇 형태·대수", "칸형(잠금 칸 3~4개) + 적재 스테이션, 2대"),
    ("K-2", "방안 1·3 무인 인계 범위", "세 방안 인계 기준을 '스테이션 통에 배출'로 통일"),
]


def inline(s):
    s = escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return s


def md(text, drop_h1=True):
    """필요한 만큼만 다루는 마크다운 변환: 제목, 표, 들여쓴 목록, 번호 목록, 문단."""
    lines = text.splitlines()
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
            continue
        m = re.match(r"^(#{1,4}) (.*)", ln)
        if m:
            lv = len(m.group(1))
            if lv == 1:
                if not drop_h1:
                    out.append(f"<h3>{inline(m.group(2))}</h3>")
            else:
                tag = {2: "h3", 3: "h4", 4: "h5"}[lv]
                out.append(f"<{tag}>{inline(m.group(2))}</{tag}>")
            i += 1
            continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            head, body = rows[0], rows[1:]
            th = "".join(f"<th>{inline(h)}</th>" for h in head)
            tb = "".join("<tr>" + "".join(
                f'<td{" class=first" if k == 0 else ""} data-l="{escape(h)}">{inline(c)}</td>'
                for k, (h, c) in enumerate(zip(head, r))) + "</tr>" for r in body)
            out.append(f'<div class="tw"><table class="stack"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>')
            continue
        if re.match(r"^\s*(- |\d+\. )", ln):
            block = []
            while i < len(lines) and re.match(r"^\s*(- |\d+\. )", lines[i]):
                block.append(lines[i])
                i += 1
            out.append(lists(block))
            continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|\||\s*- |\s*\d+\. )", lines[i]):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)


def lists(block):
    html, stack = [], []
    for ln in block:
        ind = (len(ln) - len(ln.lstrip(" "))) // 2
        m = re.match(r"^\s*(- |(\d+)\. )(.*)", ln)
        tag = "ol" if m.group(2) else "ul"
        while len(stack) > ind + 1:
            html.append(f"</li></{stack.pop()}>")
        if len(stack) < ind + 1:
            html.append(f"<{tag}>")
            stack.append(tag)
        else:
            html.append("</li>")
        html.append(f"<li>{inline(m.group(3))}")
    while stack:
        html.append(f"</li></{stack.pop()}>")
    return "".join(html).replace("<ul></li>", "<ul>").replace("<ol></li>", "<ol>")


def meta_and_body(text):
    """H1 다음의 '- 기준일 …' 머리 목록을 따로 떼어 낸다."""
    lines = text.splitlines()
    title = lines[0].lstrip("# ").strip()
    j, meta = 1, []
    while j < len(lines) and (not lines[j].strip() or lines[j].startswith("- ")):
        if lines[j].startswith("- "):
            meta.append(lines[j][2:])
        j += 1
    return title, meta, "\n".join(lines[j:])


def build():
    secs, tabs = [], []
    asof = ""
    for k, (sid, tab, f, st) in enumerate(DOCS):
        title, meta, body = meta_and_body((B / f).read_text(encoding="utf-8"))
        if sid == "status":
            asof = next((m.split(":", 1)[1].strip() for m in meta if m.startswith("기준일")), "")
        badge = f' <span class="done">{st}</span>' if st else ""
        mh = "".join(f"<li>{inline(m)}</li>" for m in meta)
        secs.append(
            f'<section class="band{" paper" if k % 2 == 0 else ""}" id="{sid}"><div class="in">'
            f'<p class="kick">{escape(tab)}{badge} · 원본 <code>docs/concept/{escape(f)}</code></p>'
            f"<h2>{inline(title)}</h2><ul class=\"meta\">{mh}</ul><div class=\"md\">{md(body)}</div></div></section>")
        tabs.append(f'<a href="#{sid}">{escape(tab)}</a>')
    figs = "".join(f'<li{" class=hot" if h else ""}><b>{escape(n)}</b><span>{escape(a)}</span><small>{escape(b)}</small></li>'
                   for n, a, b, h in FIGS)
    dec = "".join(f"<li><b>{k}</b><span>{escape(a)}</span><small>{escape(b)}</small></li>" for k, a, b in DECIDE)
    html = TPL
    for a, b in {"{{FONTS}}": FONTS, "{{BASE}}": BASE_CSS, "{{AS_OF}}": asof, "{{FIGS}}": figs,
                 "{{DECIDE}}": dec, "{{TABS}}": "".join(tabs), "{{SECS}}": "\n".join(secs)}.items():
        html = html.replace(a, b)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(OUT, len(html))


TPL = """<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>출고 장치 개념 설계</title>
<meta name="claude:search" content="의원 물품 배송 자동화 출고 장치 방안 1~3 개념 설계 묶음: 진행 현황, 설계 입력서(공간·운영 시나리오·품목군·제약), 로봇 형태 비교(칸형·롤러형·선반 견인형, 처리량 모의 계산), 작업 계획, 현황 진단. 얼음색 바탕, 잉크색 표, 분홍 강조.">
{{FONTS}}
<style>{{BASE}}
.hero{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:32px;margin:28px 0 32px;align-items:start}
.dec{background:var(--ink);color:var(--bg);border-radius:10px;padding:22px 24px}
.dec h2{font-size:22px;margin-bottom:12px}
.dec li{display:grid;grid-template-columns:3.2em 1fr;gap:2px 10px;padding:10px 0;border-top:1px solid color-mix(in srgb,var(--bg) 25%,transparent)}
.dec li b{font-family:var(--hd);grid-row:span 2;color:var(--pink)}
.dec li span{font-weight:700}.dec li small{font-size:14px;opacity:.85;line-height:1.45}
.done-l li{padding:8px 0;border-top:1px solid var(--line);font-size:16px}
.done-l li b{font-family:var(--hd);margin-right:8px}
.done{display:inline-block;font-size:12px;font-weight:700;color:var(--paper);background:var(--c3);border-radius:999px;padding:0 8px;margin-left:4px}
.meta{margin:-6px 0 22px;display:flex;flex-wrap:wrap;gap:4px 18px}
.meta li{font-size:13px;color:var(--ink2)}
.md h3{font-size:22px;margin:40px 0 14px;padding-top:14px;border-top:3px solid var(--ink)}
.md h4{font-size:18px;margin:26px 0 10px}
.md h5{font-size:16px;margin:18px 0 8px}
.md p{margin:10px 0;max-width:62em}
.md ul,.md ol{margin:8px 0 12px;padding-left:1.3em;max-width:62em}
.md ul{list-style:disc}.md ol{list-style:decimal}.md ul ul{list-style:circle;margin:4px 0}
.md li{margin:3px 0;line-height:1.55}
.md .tw{margin:12px 0 18px}
.md b{font-weight:700}
code{font-size:.88em;background:color-mix(in srgb,var(--ink) 8%,transparent);padding:1px 5px;border-radius:4px}
@media screen and (max-width:900px){.hero{grid-template-columns:1fr}}
</style></head>
<body><main>
<header class="band"><div class="in">
<p class="kick">출고 장치 방안 1~3 개념 설계 · 내부 작업용 · {{AS_OF}} 기준</p>
<h1>공통 바탕 2개 완료, 설계 처리량과 로봇 대수 결정 대기</h1>
<p class="lede">품목 규격·피크 물류 자료를 반영해 설계 입력을 정리하고 로봇 형태를 비교함. 150명 시나리오면 칸형 로봇 2대 + 적재 스테이션이 필요(추정). 결정 3건 뒤 배치 개념도와 공통 인터페이스로 진행.</p>
<div class="hero">
<div><h2 style="font-size:22px">완료한 것</h2><ul class="done-l">
<li><b>진단</b>방안 1~3 현황, 서로 어긋나는 가정 10개, 필요한 작업</li>
<li><b>A1</b>설계 입력서: 공간·운영 시나리오·품목군 9개·제약을 값마다 근거·확정도와 함께 정리</li>
<li><b>A2</b>로봇 형태 비교: 칸형·롤러형·선반 견인형 기준 8개 비교, 처리량 모의 계산, 복도 폭 검토</li>
</ul></div>
<aside class="dec"><h2>결정 필요 3건</h2><ul>{{DECIDE}}</ul></aside>
</div>
<ul class="figs">{{FIGS}}</ul>
</div></header>
<nav class="toc"><div class="scroll">{{TABS}}</div></nav>
{{SECS}}
</main></body></html>
"""

if __name__ == "__main__":
    build()
