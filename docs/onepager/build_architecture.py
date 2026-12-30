"""배송 자동화 시스템 아키텍처(초안, 내부 작업용). 총괄 측 손 스케치(구성 7개, 연결 6개)를 옮긴 그림.

python3 docs/onepager/build_architecture.py
→ docs/html/architecture/index.html
PDF: node docs/onepager/make_pdf.js architecture 0.8

그림은 손으로 쓴 SVG(행 = 상위 시스템·관제·현장 장비, 열 = 스케치 배치 그대로).
실선 = 신호·데이터(양방향), 점선 = 물건 인계(스케치에 없는 물리 흐름, 미정 표시).
"""
from datetime import date
from html import escape
from pathlib import Path

from look import BASE_CSS, FONTS, cell_rows

OUT = Path(__file__).resolve().parents[1] / "html" / "architecture" / "index.html"
AS_OF = date(2026, 12, 30)

# 배치: 열 중심 x, 행 중심 y, 상자 크기
X = {1: 160, 2: 500, 3: 840}
Y = {1: 125, 2: 315, 3: 505}
BW, BH = 224, 92
BANDS = [(1, "상위 시스템"), (2, "관제"), (3, "현장 장비")]

# 구성: 키, 이름, 하는 일, 열, 행, 강조
NODES = [
    ("os", "의원 운영 시스템(OS)", "예약·시술·처방 → 준비물 요청", 1, 1, False),
    ("ros", "ROS(가칭)", "배송 주문 조정·상태 관리", 2, 1, True),
    ("wms", "WMS", "품목·재고·칸 위치, 출고 지시", 3, 1, False),
    ("rcs", "RCS", "로봇 작업 배정·경로·충전", 2, 2, False),
    ("door", "자동문", "로봇 통과 시 개폐", 1, 3, False),
    ("robot", "로봇", "창고·로봇실 → 시술실 운반", 2, 3, False),
    ("box", "보관함", "품목 보관·배출(출고 장치)", 3, 3, False),
]
N = {k: (X[c], Y[r]) for k, _, _, c, r, _ in NODES}

# 연결: 그림 라벨(가는 것, 오는 것)과 표(연결, 보내는 것, 돌려받는 것)
LINKS = [
    ("OS → ROS(가칭)", "배송 요청: 방, 품목·수량, 시점", "완료·실패, 재고 차감"),
    ("ROS(가칭) → WMS", "출고 지시: 주문 번호, 품목·수량", "출고 완료·실패, 재고"),
    ("WMS → 보관함", "배출 명령: 칸, 개수", "배출 결과, 칸 상태(재고·고장)"),
    ("ROS(가칭) → RCS", "운반 작업: 출발지(보관함), 목적지(방)", "로봇 위치, 작업 상태"),
    ("RCS → 로봇", "이동·적재·하역 명령", "위치, 배터리, 오류"),
    ("RCS → 자동문", "열림·닫힘 요청", "문 상태"),
    ("보관함 → 로봇", "물건(물리 인계, 적재 방식 미정)", "-"),
]

STEPS = [("1", "OS 준비물 요청"), ("2", "ROS 출고 지시·운반 작업"), ("3", "보관함 배출"),
         ("4", "RCS 로봇 배정·이동(자동문 개폐)"), ("5", "로봇 적재·시술실 운반"), ("6", "완료 보고 → OS")]

OPEN = [
    ("ROS(가칭) 범위", "배송 주문 조정만 할지, 재고·칸 관리(WMS 기능)까지 한 프로그램에 둘지"),
    ("RCS", "로봇 공급사 관제 프로그램 사용 여부. 공급사의 외부 연동(API) 제공 조건과 연결"),
    ("보관함 → 로봇 인계", "로봇 형태(칸형·롤러형) 결정에 따라 적재 방식과 인계 신호 결정"),
    ("자동문 연동", "RCS가 직접 개폐할지, 문 제어기·출입 통제 장치를 거칠지"),
    ("이름", "ROS는 로봇 소프트웨어 플랫폼 ROS(Robot Operating System)와 같은 약칭, 정식 이름 정할 때 고려"),
]


def e(s):
    return escape(str(s), quote=True)


def svg():
    out = []
    for r, label in BANDS:
        top = Y[r] - BH / 2 - 36
        out.append(f'<rect class="bd" x="8" y="{top}" width="984" height="{BH + 56}" rx="10"/>'
                   f'<text class="bl" x="24" y="{top + 22}">{e(label)}</text>')

    def line(pts, cls="ln", both=True):
        d = " ".join(f"{x},{y}" for x, y in pts)
        ms = ' marker-start="url(#a0)"' if both else ""
        mk = "a1" if cls == "pl" else "a0"
        return f'<polyline class="{cls}" points="{d}"{ms} marker-end="url(#{mk})"/>'

    def lab(x, y, t, anchor="middle", cls="lb"):
        return f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}">{e(t)}</text>'

    hw, hh, g = BW / 2, BH / 2, 4
    (ox, oy), (rx, ry), (wx, wy) = N["os"], N["ros"], N["wms"]
    (cx, cy), (dx, dy), (bx, by), (kx, ky) = N["rcs"], N["door"], N["robot"], N["box"]
    # OS ↔ ROS, ROS ↔ WMS (가로)
    out += [line([(ox + hw + g, oy), (rx - hw - g, ry)]), lab((ox + rx) / 2, oy - 10, "배송 요청 →"), lab((ox + rx) / 2, oy + 22, "← 완료·실패"),
            line([(rx + hw + g, ry), (wx - hw - g, wy)]), lab((rx + wx) / 2, ry - 10, "출고 지시 →"), lab((rx + wx) / 2, ry + 22, "← 완료·재고")]
    # ROS ↔ RCS, RCS ↔ 로봇 (세로)
    out += [line([(rx, ry + hh + g), (cx, cy - hh - g)]), lab(rx + 12, (ry + cy) / 2 - 4, "↓ 운반 작업", "start"), lab(rx + 12, (ry + cy) / 2 + 16, "↑ 위치·상태", "start"),
            line([(cx, cy + hh + g), (bx, by - hh - g)]), lab(cx + 12, (cy + by) / 2 - 4, "↓ 이동·적재 명령", "start"), lab(cx + 12, (cy + by) / 2 + 16, "↑ 위치·배터리", "start")]
    # RCS ↔ 자동문 (꺾은선)
    out += [line([(cx - hw - g, cy), (dx, cy), (dx, dy - hh - g)]), lab((dx + cx - hw) / 2 + 10, cy - 10, "← 열림 요청"), lab((dx + cx - hw) / 2 + 10, cy + 22, "→ 문 상태")]
    # WMS ↔ 보관함 (세로, 라벨 왼쪽)
    out += [line([(wx, wy + hh + g), (kx, ky - hh - g)]), lab(wx - 12, (wy + ky) / 2 - 4, "배출 명령 ↓", "end"), lab(wx - 12, (wy + ky) / 2 + 16, "배출 결과·칸 상태 ↑", "end")]
    # 보관함 → 로봇 물건 인계 (점선)
    out += [line([(kx - hw - g, ky), (bx + hw + g, by)], "pl", both=False), lab((kx + bx) / 2, ky - 10, "물건 인계", cls="lp"), lab((kx + bx) / 2, ky + 22, "방식 미정", cls="lp")]
    for k, name, role, c, r, hot in NODES:
        x, y = X[c] - hw, Y[r] - hh
        out.append(f'<g class="{"nd hot" if hot else "nd"}"><rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="10"/>'
                   f'<text class="nm" x="{X[c]}" y="{Y[r] - 6}" text-anchor="middle">{e(name)}</text>'
                   f'<text class="rl" x="{X[c]}" y="{Y[r] + 20}" text-anchor="middle">{e(role)}</text></g>')
    defs = ('<defs><marker id="a0" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker>'
            '<marker id="a1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" class="ap"/></marker></defs>')
    claim = "의원 운영 시스템(OS)의 요청을 ROS(가칭)가 받아 WMS로 보관함 배출을, RCS로 로봇 운반과 자동문 개폐를 지시하는 구조"
    return (f'<svg viewBox="0 36 1000 544" role="img" aria-label="{e(claim)}">{defs}{"".join(out)}</svg>', claim)


def build():
    fig, claim = svg()
    steps = "<i>→</i>".join(f"<span><b>{n}</b>{e(t)}</span>" for n, t in STEPS)
    links = cell_rows(["연결", "보내는 것", "돌려받는 것"], [[e(a), e(b), e(c)] for a, b, c in LINKS])
    opens = "".join(f"<li><b>{e(k)}</b><span>{e(v)}</span></li>" for k, v in OPEN)
    html = TEMPLATE
    for k, v in {"{{FONTS}}": FONTS, "{{BASE}}": BASE_CSS, "{{PAGE}}": PAGE_CSS, "{{AS_OF}}": f"{AS_OF:%Y-%m-%d}",
                 "{{SVG}}": fig, "{{CLAIM}}": e(claim), "{{STEPS}}": steps, "{{LINKS}}": links, "{{OPEN}}": opens}.items():
        html = html.replace(k, v)
    assert "{{" not in html
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(OUT, len(html))


PAGE_CSS = """
h1{font-size:clamp(28px,3.6vw,44px);word-break:keep-all}
.lede{word-break:keep-all}
figure{margin:26px 0 0;padding:clamp(10px,2vw,22px);background:var(--paper);border-radius:12px}
figure svg{display:block;width:100%;height:auto;color:var(--ink)}
figcaption{font-size:14px;color:var(--ink2);margin-top:10px}
.bd{fill:color-mix(in srgb,var(--ink) 4%,transparent)}
.bl{font:600 13px var(--tx);fill:var(--ink2)}
.nd rect{fill:var(--bg);stroke:var(--ink);stroke-width:1.6}
.nd .nm{font:700 16px var(--hd),var(--tx);fill:var(--ink)}
.nd .rl{font:500 13px var(--tx);fill:var(--ink2)}
.hot rect{fill:var(--ink);stroke:var(--ink)}
.hot .nm{fill:var(--bg);font-size:18px}.hot .rl{fill:color-mix(in srgb,var(--bg) 80%,var(--ink))}
.ln{fill:none;stroke:currentColor;stroke-width:1.6}
.pl{fill:none;stroke:var(--c2);stroke-width:2;stroke-dasharray:6 5}
.ap{fill:var(--c2)}
.lb{font:600 13px var(--tx);fill:var(--ink)}
.lp{font:700 13px var(--tx);fill:var(--ink)}
.flow{margin-top:22px}
.flow h3,.open h3{margin-bottom:10px}
.two{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:clamp(20px,3vw,40px)}
.open ul{margin:0;padding:0;list-style:none}
.open li{display:grid;grid-template-columns:9.5em minmax(0,1fr);gap:4px 14px;padding:10px 0;border-top:1px solid var(--line);font-size:15px}
.open li:first-child{border-top:2px solid var(--ink)}
.open b{font-weight:700}
@media screen and (max-width:900px){.two{grid-template-columns:minmax(0,1fr)}}
@media screen and (max-width:600px){.open li{grid-template-columns:minmax(0,1fr)}.fs{overflow-x:auto}.fs svg{min-width:680px}}
@media print{.band{padding:0}h1{font-size:28px}.lede{font-size:14.5px;margin-top:6px}figure{margin-top:12px;padding:8px 10px}
figure svg{max-height:132mm;width:auto;margin:0 auto}.flow{margin-top:10px}.two{grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:18px}
.sec{break-before:page}.open li{padding:6px 0;font-size:13.5px}}
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>배송 자동화 시스템 아키텍처</title>
<meta name="claude:search" content="의원 물품 배송 자동화의 시스템 아키텍처 초안. 의원 운영 시스템(OS), ROS(가칭), WMS, RCS, 자동문, 로봇, 보관함 7개 구성과 그 사이에 오가는 신호를 상위 시스템·관제·현장 장비 층으로 나눈 블록 다이어그램, 한 건이 흐르는 순서, 연결별 주고받는 내용 표, 정할 것 목록. 얼음색 바탕에 잉크색 상자, 중심 구성은 짙은 상자.">
{{FONTS}}
<style>{{BASE}}{{PAGE}}</style></head>
<body>
<main>
<section class="band"><div class="in">
<p class="kick">시스템 아키텍처 · 초안 · {{AS_OF}} 기준</p>
<h1>ROS(가칭)가 OS 요청을 받아 WMS 출고와 RCS 운반을 잇는 구조</h1>
<p class="lede">의원 운영 시스템(OS) 준비물 요청 → ROS(가칭) 주문 조정 → WMS가 보관함 배출 지시, RCS가 로봇 배정·운반과 자동문 개폐. 보관함에서 로봇으로 물건이 넘어가는 지점이 신호와 물건 흐름이 만나는 곳.</p>
<figure><div class="fs">{{SVG}}</div><figcaption>{{CLAIM}}. 실선 = 신호·데이터(양방향), 점선 = 물건 인계.</figcaption></figure>
<div class="flow"><h3>한 건이 흐르는 순서</h3><div class="chain">{{STEPS}}</div></div>
</div></section>
<section class="band paper sec"><div class="in two">
<div><h2>연결마다 오가는 것</h2>{{LINKS}}</div>
<div class="open"><h2>정할 것</h2><ul>{{OPEN}}</ul></div>
</div></section>
</main>
</body>
</html>
"""

if __name__ == "__main__":
    build()
