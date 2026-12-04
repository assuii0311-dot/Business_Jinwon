# 해사한의원 배송 자동화 파트 검토 자료

작성일 2026-12-04. 기준 문서는 Google Docs 「로봇 문서」(해사한의원 AI & Robotics System Blueprint, 2026-11-20).

## 읽는 순서

1. `2026-12-04-blueprint-review-and-approach.md` 블루프린트 분석(구조, 강점, 공백과 리스크)
2. `2026-12-04-engagement-decision.md` 내 쪽 판단: 과업 공수, 참여 조건, 범위 옵션, 보상 구조와 시장 단가
3. `2026-12-04-decision-guide.md` 결정 요소 안내: 발주자가 결정해야 할 12개 항목(선택지, 판단 기준, 권고)
4. `2026-12-04-execution-plan.md` 추진 계획: 운영 전환 단계, 프로젝트 단계, 과업 36개, 리스크 20개
5. `2026-12-04-proposal-outline-for-owner.md` 제안 자료 구성안(상태 진단 14항목, 시나리오 12개)
6. `2026-12-04-service-success-requirements.md` 서비스 측면 성공 요건 15개, 서비스 리스크 12개, 성진원에게 반드시 들어야 할 질문 16개

## 공유용 페이지(HTML)

- `html/proposal/index.html` 추진 제안(결정 안내 + 시나리오 + 계획 + 역할·조건을 한 자료로). 공유 링크: https://claude.ai/artifact/CcfXcnrm9phAnPYsCJPGe8
- `html/execution-plan/index.html` 추진 계획 전문. 공유 링크: https://claude.ai/artifact/AKEv4SpQa2TdHk1z2PgEpy
- `html/service-requirements/index.html` 서비스 성공 요건 도식판(사분면, 경로, 리스크 계통도, 우회 악순환, 질문 관문, 리스크 매트릭스). 공유 링크: https://claude.ai/artifact/R8DyHkCVhHGTmDcaz5VD4x

## 착수용 선작업 (`prework/`)

- `requirements-decomposition.csv` / `.xlsx` 블루프린트 265단계 요구사항 분해표 1차(기성/개조/신규개발/수동/보류, 운영 단계, 관련 결정). xlsx에 집계·분류 기준 시트 포함
- `numeric-baseline-template.md` 수치 기준서 양식(운영 규모, 품목, 키트, 공간, 시간, KPI 기준선)
- `rfi-draft.md` 공급사 정보 요청서 초안(공통 12, 자판기 12, AMR 10, 선반 4)
- `vendor-candidates.md` 장비 후보사 1차 조사(AMR, ADC, 키트 피킹, 보조 장치, 출처)

## 식별자

과업 ID(A~H), 리스크 ID(R1~R20), 시나리오 ID(S1~S12), 결정 ID(D1~D12)는 문서 간에 서로 참조된다. 두 자리 숫자(예: 06.20)는 블루프린트의 작업번호다.
