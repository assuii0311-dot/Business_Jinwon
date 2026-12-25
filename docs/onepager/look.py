"""문서 공통 디자인(HTML + A4 가로 PDF). 빌더가 FONTS·BASE_CSS를 템플릿에 넣고, 페이지 전용 CSS만 덧붙인다.

원칙(docs/writing-guide.md 4장):
- 첫 화면 = 결론(제목) + 독자가 할 일 + 요약 도식 1개 + 핵심 수치
- 제목·소제목은 요점을 문장으로, 순서·비교는 단계·막대로(같은 내용을 표로 반복하지 않음)
- 내용 글자는 진한 잉크 15~17px, 흐린 색·13px은 이름표에만
- 색: 바탕 얼음색, 잉크, 강조 분홍 1개(관문·마감 등 중요한 것만). 담당 구분은 검증된 범주색 1~3(파랑·주황·청록)
"""

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700'
         '&family=Inter:wght@400;600;700&family=Noto+Sans+KR:wght@400;500;700&display=swap">')

BASE_CSS = """
:root{color-scheme:light dark;
--bg:light-dark(#dff1f7,#06222e);--paper:light-dark(#fff,#0b2d3b);--ink:light-dark(#06222e,#dff1f7);--ink2:light-dark(#3b5866,#a6c3cd);
--line:light-dark(#b4d2dc,#24505f);--line2:light-dark(#d5e7ed,#173c4a);
--pink:light-dark(#ff2e7e,#ff5c97);--pinkt:light-dark(#c4124f,#ff7aa9);
--c1:light-dark(#257de0,#338ced);--c2:light-dark(#f47230,#e76624);--c3:light-dark(#00b894,#00a888);
--hd:"Space Grotesk","Noto Sans KR",sans-serif;--tx:Inter,"Noto Sans KR",sans-serif}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:64px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 var(--tx);word-break:keep-all;overflow-wrap:anywhere;overflow-x:clip}
.band{padding-block:clamp(28px,4vw,60px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.paper{background:var(--paper)}
.dark{background:var(--ink);color:var(--bg)}
.in{max-width:1240px;margin:0 auto}
h1,h2,h3{font-family:var(--hd);font-weight:700;margin:0;letter-spacing:-.01em}
h1{font-size:clamp(32px,4.4vw,52px);line-height:1.12;max-width:22em;text-wrap:balance}
h2{font-size:clamp(24px,2.7vw,32px);line-height:1.2;margin-bottom:20px;max-width:34em;text-wrap:balance}
h3{font-size:20px;line-height:1.3}
ul,ol{margin:0;padding:0;list-style:none}
p{margin:0}
.kick{font-weight:600;font-size:14px;color:var(--ink2);margin-bottom:12px}
.lede{font-size:17px;line-height:1.6;max-width:62em;margin-top:16px}
.note{font-size:14px;color:var(--ink2);margin-top:12px}
.lab{font-size:13px;font-weight:700;color:var(--ink2)}
.figs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0 24px}
.figs li{border-top:3px solid var(--ink);padding-top:10px}
.figs b{display:block;font-family:var(--hd);font-size:clamp(30px,3.6vw,46px);line-height:1.05}
.figs .hot b{color:var(--pinkt)}
.figs span{display:block;font-weight:700;margin-top:6px}
.figs small{display:block;font-size:14px;color:var(--ink2);line-height:1.45;margin-top:2px}
.toc{position:sticky;top:0;z-index:5;background:var(--ink);padding-left:max(5vw,16px);padding-right:max(5vw,16px)}
.scroll{display:flex;gap:2px;overflow-x:auto;padding-block:6px;max-width:1240px;margin:0 auto}
.scroll a{flex:none;color:var(--bg);text-decoration:none;font-size:14px;font-weight:600;padding:8px 12px;border-radius:6px}
.scroll a:hover,.scroll a:focus-visible{background:color-mix(in srgb,var(--bg) 16%,transparent);outline:none}
@media(max-width:900px){.toc{position:static}}
.tw{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px}
th{text-align:left;font-size:13px;color:var(--ink2);font-weight:700;padding:8px 14px 8px 0;border-bottom:2px solid var(--ink)}
td{padding:12px 14px 12px 0;border-bottom:1px solid var(--line);vertical-align:top;line-height:1.5}
.sw{display:inline-block;flex:none;width:12px;height:12px;border-radius:3px;background:var(--c);margin-right:7px;vertical-align:-1px}
.kd{display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:700;white-space:nowrap}
.kd::before{content:"";width:12px;height:12px;border-radius:3px;background:var(--c)}
.gate{display:inline-block;font-size:13px;font-weight:700;color:var(--pinkt);border:1.5px solid var(--pink);border-radius:999px;padding:0 8px;white-space:nowrap}
.chain{display:flex;flex-wrap:wrap;align-items:center;gap:6px 4px}
.chain span{display:inline-block;border:1px solid var(--line);background:var(--bg);border-radius:999px;padding:2px 10px;font-size:14px;white-space:nowrap}
.chain span b{font-family:var(--hd);margin-right:5px}
.chain i{font-style:normal;color:var(--ink2);font-size:13px}
.split{display:grid;gap:3px;min-width:520px}
.split div{display:flex;flex-direction:column;justify-content:flex-end;gap:6px}
.split span{font-weight:700;font-size:15px;line-height:1.3}
.split span b{font-family:var(--hd);font-size:24px;margin-right:4px}
.split i{display:block;height:16px;background:var(--c)}
.split div:first-child i{border-radius:4px 0 0 4px}.split div:last-child i{border-radius:0 4px 4px 0}
@media screen and (max-width:900px){.figs{grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}}
@media screen and (max-width:600px){table{font-size:14px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:7em;text-align:start;width:auto!important;white-space:normal!important}.stack td::before{content:attr(data-l);float:inline-start;width:6.5em;margin-inline-start:-7em;color:var(--ink2);font-size:13px;font-weight:700}.stack td:empty{display:none}.stack td.first{padding-inline-start:0}.stack td.first::before{display:none}}
@page{size:A4 landscape;margin:9mm 10mm}
@media print{
:root{color-scheme:light;--bg:#fff;--paper:#fff}
body{-webkit-print-color-adjust:exact;print-color-adjust:exact}
.band{padding:0}.band.dark{padding:14px 18px;border-radius:8px}.toc{display:none}
tr,li,.figs,.split{break-inside:avoid}
h2,h3{break-after:avoid}
td{padding:6px 12px 6px 0}th{padding:6px 12px 5px 0}
}
"""


def cell_rows(head, rows, cls="stack"):
    """표: 첫 칸은 휴대폰 화면에서 이름표 없이 제목으로 쓴다."""
    from html import escape
    th = "".join(f"<th>{escape(h)}</th>" for h in head)
    body = "".join(
        "<tr>" + "".join(f'<td{" class=first" if i == 0 else ""} data-l="{escape(h)}">{c}</td>' for i, (h, c) in enumerate(zip(head, r))) + "</tr>"
        for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'
