# 배송 자동화 프로젝트 작업 환경

의원 물품 배송 자동화(로봇 운반 → 자동 출고 → 완전 자동) 추진 작업 저장소. 총괄 측(총괄·개발자)과 Claude가 직접 수행.

## 세션 시작

1. `docs/project/STATUS.md` 현재 상태·리스크 확인
2. `docs/project/BOARD.md` 2주 안 마감·회신 대기·다가오는 관문 확인 (기준일이 오래됐으면 `python3 docs/onepager/build_board.py`로 다시 생성)
3. 그날 할 일을 사용자와 맞춘 뒤 작업

## 세션 종료(작업이 있었으면)

1. `docs/project/board.csv` 상태·완료일·메모 갱신, 새 할 일은 `x.y.z` 번호로 추가
2. `python3 docs/onepager/build_board.py` → BOARD.md와 WBS 엑셀 다시 생성. 엑셀 수식 값은 xlsx 스킬의 `recalc.py`로 채움
3. 결정이 있었으면 `docs/project/decisions.md`, 대외 연락이 있었으면 `docs/project/contacts.md`에 추가
4. `docs/project/STATUS.md` 기준일·한눈에·리스크 갱신
5. 커밋·푸시

## 기준 문서

| 문서 | 위치 | 용도 |
|---|---|---|
| 실행 계획 | `docs/html/project-plan/` (`onepager/build_project_plan.py`) | 과업 24개·관문 8개·일정의 기준 |
| WBS | `docs/html/wbs/` (`build_wbs.py`, 엑셀 `build_wbs_xlsx.py`) | 작업 패키지 29개: 설명·산출물·선행·방안 결정 의존도 |
| 과업 보드 | `docs/project/board.csv` → `BOARD.md` | 상태의 유일한 원본. 패키지(x.y)와 할 일(x.y.z) |
| 작업 계획 요약 v5 | `docs/html/work-plan-brief-v5/` | 외부 공유용 일정(실행 계획은 근시일 일정을 다시 잡음) |
| 작성 기준 | `docs/writing-guide.md` | 문체·디자인 기준(4장), 공통 스타일 `docs/onepager/look.py` |
| 문서 목록 | `docs/README.md` | 전체 문서 설명과 공유 링크 |

## 지켜야 할 것

- 업무는 과업 단위(산출물·담당·마감)로 배분. 투입 시간·인원 배분 금지
- 총괄·개발자는 '총괄 측' 하나로 표기, 내부 분담은 과업 보드 담당 칸
- 범위는 관문으로 결정, 3/12 범위·비용 확정. 계약은 체결 가정
- 사람·의원·공급사 이름은 문서에 넣지 않음. OS는 '의원 운영 시스템(OS)'. 연락 상대는 `contacts.md` 코드
- 도면 원본·견적·계약서·금액 자료는 저장소에 넣지 않음(저장소 밖 보관)
- 외부 공유 문서 일정이 바뀌면 새 버전 파일로 작성(이전 판 유지, 변경 이력은 문서에 적지 않음)
- HTML·PDF 문서는 `look.py` 기준, PDF는 `node docs/onepager/make_pdf.js <폴더 이름> [배율]`
- 성격이 다른 논의는 별도 세션
- 커밋은 세션 작업 브랜치에. main 반영은 총괄 측 승인 후
