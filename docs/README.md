# 해사한의원 배송 자동화 파트 검토 자료

작성일 2026-12-04. 기준 문서는 Google Docs 「로봇 문서」(해사한의원 AI & Robotics System Blueprint, 2026-11-20).

## 읽는 순서

1. `2026-12-04-blueprint-review-and-approach.md` 블루프린트 분석(구조, 강점, 공백과 리스크)
2. `2026-12-04-engagement-decision.md` 내 쪽 판단: 과업 공수, 참여 조건, 범위 옵션, 보상 구조와 시장 단가
3. `2026-12-04-decision-guide.md` 결정 요소 안내: 발주자가 결정해야 할 12개 항목(선택지, 판단 기준, 권고)
4. `2026-12-04-execution-plan.md` 추진 계획: 운영 전환 단계, 프로젝트 단계, 과업 36개, 리스크 20개
5. `2026-12-04-proposal-outline-for-owner.md` 제안 자료 구성안(상태 진단 14항목, 시나리오 12개)
6. `2026-12-05-automation-build-plan.md` 자동화 구축 계획: 소규모 풀필먼트 구조(S0 기준, S1A 인프라, S1B 장비 Make/Buy/Adapt, S2 WMS, S3 WCS, S4 로봇, S5 통합), 과업별 투자(재무·인적)와 리스크 RB
7. `2026-12-04-service-success-requirements.md` (대체됨) 서비스 측면 성공 요건. 6번 문서로 대체
8. `2026-12-07-background-research-plan.md` 배경자료 조사 계획: 수집은 제약 없이, 분석은 중립적으로. 가설과 평가 기준은 수집 뒤(R2)에 자료에서 도출해 평가 전에 고정. 10개 영역 290개 항목(자동화 기술·장비 17개 분류 143개, 캐리어 순환과 소규모 풀필먼트 포함), 플레이어 28개 카테고리, 진행 단계 R0~R4
9. `2026-12-09-low-cost-design.md` 2억 미만 자동 배송안: 주문 제작 장치·WCS를 빼고 전자라벨 피킹 + 롤러 상부 로봇 1대 + 복도 쪽 무동력 수취대로 꾸린 묶음 3개(LC-1~3), 항목별 근거 가격, 로봇 후보 10개, 포기하는 것과 위험. 계산 엑셀 `2026-12-09-low-cost-design.xlsx`(수식), 만드는 스크립트와 자료 `lowcost/`

## 공유용 페이지(HTML)

- `html/proposal/index.html` 추진 제안(결정 안내 + 시나리오 + 계획 + 역할·조건을 한 자료로). 공유 링크: https://claude.ai/artifact/CcfXcnrm9phAnPYsCJPGe8
- `html/execution-plan/index.html` 추진 계획 전문. 공유 링크: https://claude.ai/artifact/AKEv4SpQa2TdHk1z2PgEpy
- `html/build-plan/index.html` 자동화 구축 계획 도식판(단계 의존도, 창고 기능 흐름, 장비 판정 트리, 커스텀 개발 게이트, 소프트웨어 계층도, 투자 범위, 리스크 격자). 공유 링크: https://claude.ai/artifact/R8DyHkCVhHGTmDcaz5VD4x
- `html/low-cost-design/index.html` 2억 미만 자동 배송안(결론, 계획 대비 막대, 계산표, 로봇 후보×묶음 합계). 공유 링크: https://claude.ai/artifact/6vQiWqeN4z65eWi8Q7mAUW
- `html/service-requirements/index.html` (대체됨) 2026-12-04 서비스 측면 요건 페이지. 위 링크는 이제 구축 계획을 보여준다

## 착수용 선작업 (`prework/`)

- `requirements-decomposition.csv` / `.xlsx` 블루프린트 265단계 요구사항 분해표 1차(기성/개조/신규개발/수동/보류, 운영 단계, 관련 결정). xlsx에 집계·분류 기준 시트 포함
- `numeric-baseline-template.md` 수치 기준서 양식(운영 규모, 품목, 키트, 공간, 시간, KPI 기준선)
- `rfi-draft.md` 공급사 정보 요청서 초안(공통 12, 자판기 12, AMR 10, 선반 4)
- `vendor-candidates.md` 장비 후보사 1차 조사(AMR, ADC, 키트 피킹, 보조 장치, 출처)

## 식별자

과업 ID(A~H), 리스크 ID(R1~R20), 시나리오 ID(S1~S12), 결정 ID(D1~D12)는 문서 간에 서로 참조된다. 두 자리 숫자(예: 06.20)는 블루프린트의 작업번호다.

## 배경자료 조사(`research/`)

- `research-backlog.xlsx`·`.csv` 조사 항목 대장 290개(영역, 세부 분류, 질문, 찾을 자료, 방법, 수행, 산출물, 관련 기능·결정, 수집 순서, 상태). xlsx에 기술·장비 분류(17개), 기술 카드 속성(15개), 진행 단계 시트 포함
- `player-db.xlsx` 플레이어·공급사 DB 틀: 롱리스트(시드 95곳), 카테고리 28개(목표 337곳, 관련 기술·장비 분류 표시), 필드 정의, 빈 평가 기준 양식(R2에서 도출·R3 전 고정)과 작성 절차
- `evidence-log.xlsx` 근거 기록부(언어, 원문 확인 여부 포함), 공백·미수행 기록, 태그 정의(사실·주장·추정·의견, 출처 유형은 배제 기준이 아닌 분석용 기록). 가설 칸은 R2부터 채움
- `analysis-log.xlsx` R2부터 쓰는 분석 기록: 가설 로그(R2에서 40개 작성, 판정은 R3), 기존 문서의 전제 21개(R2에서 자료와 대조, 수집 방향에는 쓰지 않음), R3 심화 대상, 판정 기준, 작성 순서
- `tech-cards.xlsx` 기술 카드(TE 143개 항목, 공통 15개 속성). R1에서 초안을 채운다
- `case-log.xlsx` 사례 기록(도입처, 내용, 시점, 현재 상태, 근거 ID)
- `R1-progress.md` R1 개방 수집 진행 기록(모은 양, 항목 상태, 제약, 다음 수집)
- `R2-summary.md` R2 정리·도출 결과: 주제를 가로지르는 패턴, 가설 40개, 기존 전제 21개 대조, 평가 기준(가중치 고정), R3 심화 대상 27개
- `device-atlas.html`·`device-atlas.xlsx` 기기 유형 도감: 유형 155개, 변형 654개, 대표 제품 1,242개. 흐름 단계(입고~반송·회수)별 유형 지도, 분류·도입 사례·가격 자료·자료 두께 거르기, 유형마다 생김새·작동·크기·가격·쓰임·변형·제품 링크·이미지/영상 검색 링크, 원화 예상 비용(1개 구매가·월 렌탈가, 금액 근거 511건). 평가가 아니라 알아보기용. 만드는 방법은 `atlas/`
- `r2/` 주제별 정리 10개, 종합, 전제 대조 원문
- `evaluation-criteria.xlsx` 공급사·제품과 운영 방식 선택지 평가 기준(가중치 고정, 점수는 서비스 형상 결정 뒤 같은 유형 안에서만), 선택지 평가표(자료 현황)
- `price-benchmark.xlsx` 품목·장비별 가격 범위(근거 ID, 원문 대조 메모)
- `r3/` R3 준비 자료: 서비스 형상 후보 지도(후보 7개, 갈리는 지점 10개), 발주자 자료 요청 목록, 현장 관찰 안내와 기록지, 인터뷰 질문지, 규제 자문 질문지
- `verify/` R1 마감 원문 대조 원자료와 규칙
- `raw/` 수집 묶음별 원자료(JSON). 근거 기록부·기술 카드·롱리스트·사례 기록은 이 원자료에서 만든다
