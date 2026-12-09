# 보충 새 방식 → 도감 유형 나누기

보충 수집에서 수집자가 조사 항목을 `NEW`로 적은 근거(234건), 새 방식 카드(NC, 33장), 새 유형 묶음(G24)을 도감의 기존 유형·새 유형(NS-nn)·기타로 나눈 결과다.

- 규칙: `RECLASS_RULES.md`
- 입력 만들기: `python3 make_reclass_in.py [research_dir] [작업 폴더]` → types.md, items.md, cards.md, g24.md
- 결과: `reclass.json` (assign: 근거 → 유형, cards: 카드 → 유형, g24: 유형 묶음 판정, new_types: 새 유형 칸)
- 쓰는 곳: `cost/supp_points.py`(NEW 가격 근거의 유형), `supp_layer.py`(유형별 보충 근거·결정 칸), `build_atlas.py`(새 유형을 도감 카드로)

하위 에이전트 1명이 입력 파일만 보고 나눴다(웹 검색 없음). 기타는 기기 유형이 아닌 것(회사 소개·여러 제품 나열, 표준·시장, 부품만, 의료 기기 중 물류가 아닌 것)이다.
