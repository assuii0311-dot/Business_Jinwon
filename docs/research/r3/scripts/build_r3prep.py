"""Build the form-candidate page and the field kit page. Usage: python3 build_r3prep.py [repo_research_dir]"""
import json, os, re, sys, shutil
import markdown, openpyxl
B = os.path.dirname(os.path.abspath(__file__))
REPO = sys.argv[1] if len(sys.argv) > 1 else None
RD = "/home/user/Business_Jinwon/docs/research"

# --- forms page
D = json.load(open(f"{B}/forms/forms.json", encoding="utf-8"))
D["plan_compare"] = json.load(open(f"{B}/forms/plan_compare.json", encoding="utf-8"))
wb = openpyxl.load_workbook(f"{RD}/analysis-log.xlsx", read_only=True)
rows = list(wb["가설 로그(R2에서 작성)"].iter_rows(values_only=True))
D["H"] = {r[0]: r[1] for r in rows[1:] if r and r[0]}
tpl = open(f"{B}/site/forms.tpl.html", encoding="utf-8").read()
out = tpl.replace("/*DATA*/", json.dumps(D, ensure_ascii=False).replace("</", "<\\/"))
assert out != tpl
os.makedirs(f"{B}/site/forms", exist_ok=True)
open(f"{B}/site/forms/index.html", "w", encoding="utf-8").write(out)

# --- kit page
DOCS = [("request", "발주자 자료 요청", f"{B}/field/owner-data-request.md"),
        ("observe", "현장 관찰 안내", f"{B}/field/observation-guide.md"),
        ("interview", "인터뷰 질문지", f"{B}/field/interview-guide.md"),
        ("regulatory", "규제 자문 질문지", f"{B}/reg/regulatory-questions.md")]
src, tabs, docs = {}, [], []
r3 = {}
for key, label, path in DOCS:
    md = open(path, encoding="utf-8").read()
    html = markdown.markdown(md, extensions=["tables", "sane_lists"])
    r3[key] = sorted(set(re.findall(r"R3-\d\d", md)))
    nq = len(re.findall(r"^\s*(?:\|\s*)?(?:Q-[가-힣]-\d+|\d+[.)])\s", md, re.M))
    src[key] = {"md": md, "meta": f"{label} · 약 {len(md):,}자 · 관련 R3 심화 대상 {len(r3[key])}개"}
    tabs.append(f'<a id="t-{key}" href="#{key}">{label}</a>')
    docs.append(f'<section class="doc" id="d-{key}" hidden>{html}</section>')
STOPS = [("request", "자료 요청", "발주자에게 품목, 발주·입고 기록, 시술별 소모품, 도면을 받는다", "방문 전에 먼저 받을 것 7가지"),
         ("observe", "1일차 관찰", "물품 흐름, 시술 준비 시간, 공간 실측, 업무 표본을 기록지에 적는다", "기록지 15개 시트"),
         ("interview", "인터뷰", "원장, 실장, 시술 준비 담당, 구매 담당에게 일과 시간과 문제를 묻는다", "장비 이름을 먼저 꺼내지 않는다"),
         ("observe", "2일차 보충", "빠진 측정을 채우고 표본을 늘린다", "1일차 기록을 보고 정한다"),
         ("regulatory", "규제 자문", "의료법, 마약류, 장비 인증, 소방, 보험, 세무 질문을 자문 상대별로 가져간다", "질문 초안, 법률 판단 아님")]
stops = "".join(f'<li><b>{t}</b><span>{d}</span><small>{n} · <a href="#{k}">문서 보기</a></small></li>' for k, t, d, n in STOPS)
tpl = open(f"{B}/site/kit.tpl.html", encoding="utf-8").read()
out = (tpl.replace("/*STOPS*/", stops).replace("/*TABS*/", "".join(tabs)).replace("/*DOCS*/", "".join(docs))
          .replace("/*SRC*/", json.dumps(src, ensure_ascii=False).replace("</", "<\\/")))
os.makedirs(f"{B}/site/kit", exist_ok=True)
open(f"{B}/site/kit/index.html", "w", encoding="utf-8").write(out)
print("forms page", len(open(f"{B}/site/forms/index.html").read()), "kit page", len(out), {k: len(v) for k, v in r3.items()})

if REPO:
    d = f"{REPO}/r3"
    os.makedirs(d, exist_ok=True)
    shutil.copy(f"{B}/site/forms/index.html", f"{d}/service-forms.html")
    shutil.copy(f"{B}/forms/forms.md", f"{d}/service-forms.md")
    shutil.copy(f"{B}/forms/forms.json", f"{d}/service-forms.json")
    shutil.copy(f"{B}/forms/plan_compare.json", f"{d}/service-forms-plan-compare.json")
    shutil.copy(f"{B}/site/kit/index.html", f"{d}/field-kit.html")
    for f in ("owner-data-request.md", "observation-guide.md", "observation-sheets.xlsx", "interview-guide.md"):
        shutil.copy(f"{B}/field/{f}", f"{d}/{f}")
    shutil.copy(f"{B}/reg/regulatory-questions.md", f"{d}/regulatory-questions.md")
    os.makedirs(f"{d}/scripts", exist_ok=True)
    shutil.copy(f"{B}/forms/work/verify.py", f"{d}/scripts/forms_verify.py")
    shutil.copy(f"{B}/field/work/build.py", f"{d}/scripts/field_build.py")
    shutil.copy(f"{B}/field/work/check.py", f"{d}/scripts/field_check.py")
    shutil.copy(__file__, f"{d}/scripts/build_r3prep.py")
