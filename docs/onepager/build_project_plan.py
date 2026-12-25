"""배송 자동화 실행 계획(내부 작업용): 착수·개념 단계 계약 체결 가정, 총괄 측(총괄·개발자) + Claude 과업 단위 수행,
개념 설계 관문으로 추진 범위 확정(3/12), 구간 1(12/28~3/12) 상세 과업·일정, 구간 2(3/15~) 경로별 기준 일정.

python3 docs/onepager/build_project_plan.py
→ docs/html/project-plan/index.html
PDF: node docs/onepager/make_pdf.js project-plan

관문·구간 2 일정 기준: v5(build_brief_v5.py). 과업 수행 내용: 착수 계획(build_kickoff.py)과 같은 구분.
투입 시간·인력 부하는 다루지 않음(과업 단위 배분). 디자인: look.py 공통 스타일(첫 화면 결론·할 일·로드맵). 총괄·개발자는 '총괄 측' 하나로 표기, 내부 분담은 과업 보드에서 지정.
작성 기준: docs/writing-guide.md(개조식·명사형 종결, 메타 문장 없음, 변경 이력 없음). 의원·사람·공급사 이름 제외.
"""
from datetime import date, timedelta
from html import escape
from pathlib import Path

from look import BASE_CSS, FONTS, cell_rows

OUT = Path(__file__).resolve().parents[1] / "html" / "project-plan" / "index.html"
D = date
AS_OF = D(2026, 12, 25)
G0, G1 = D(2026, 12, 28), D(2027, 3, 21)  # 일정 도표 범위(G1 미포함)
GN = (G1 - G0).days

TRACKS = [
    ("C", "공통 기반·로봇"),
    (1, "방안 1 기존 제품 커스텀"),
    (2, "방안 2 독자 설계·제작"),
    (3, "방안 3 중국 제품 + 인증"),
    ("K", "비용·효과·계약"),
    ("O", "추진 관리"),
]

KINDS = {
    "C": ("Claude 주도", "Claude가 작성·계산·개발, 총괄 측은 검토·확정"),
    "J": ("공동", "Claude 초안·분석 + 총괄 측 판단·대면·발송"),
    "U": ("총괄 측 직접", "현장·실물 시험, Claude는 계획·시험 스크립트·분석"),
}

# 과업: 줄, 업무(0 = 추진 관리), 이름, 도표 이름, 시작, 끝, 기간 표기, 구분, 산출물, Claude, 총괄 측, 발주자·외부, 관문(날짜, 표기)
TASKS = [
    ("C", 1, "마감 단계 반영 확인", "마감 단계 반영", D(2026, 12, 28), D(2026, 12, 30), "12/28~12/30(마감 공정 진행 중)", "J",
     "반영 요청 목록, 현장 확인 점검표, 확인 기록",
     "확정 도면 기준 요청 목록(출고 장치·로봇 충전 전원, 문턱 제거, 바닥 마감, 문 열림 고정), 사진 확인용 점검표",
     "발주자·시공 측 확인, 현장 사진 확보", "발주자: 시공 반영 지시", None),
    ("C", 1, "OS 연동 요구사항·협의", "OS 연동 요구사항·협의", D(2026, 12, 28), D(2027, 1, 15), "요구사항서 12/31, 협의 1/4~1/15", "C",
     "OS 연동 요구사항서, 협의 기록, OS 반영 범위 합의",
     "출고 주문·완료·실패, 방 정보 기반 로봇 목적지, 재고 차감, 월패드 물품 요청 화면 요구사항, 연동 API 초안",
     "OS 개발 측 협의, 반영 범위·일정 합의", "발주자: OS 개발 담당 지정·협의 참여", None),
    ("C", 1, "공통 인터페이스 규격", "공통 인터페이스 규격", D(2026, 12, 28), D(2027, 1, 8), "12/28~1/8", "C",
     "규격서, 치수 도면(DXF·PDF), 3D 기준 모델, 후보 사양 대조표",
     "트레이·통 치수, 도킹 높이·허용 오차, 출고 명령·완료·실패 신호, 1단계 로봇 적재 위치 규격, 후보 사양 대조",
     "규격 검토·확정", "발주자: 대표 품목 치수", (D(2027, 1, 8), "1/8")),
    ("C", 1, "제어·연동 구조 설계", "제어·연동 구조 설계", D(2027, 1, 4), D(2027, 1, 29), "1/4~1/29", "C",
     "구성도, 인계 순서·예외 시나리오, 상태 전이, 연동 API 초안",
     "OS–제어–출고 장치–로봇 구성·통신 방식, 상태 전이·예외 처리 설계, 연동 API 명세 초안(OpenAPI)",
     "구조 검토·확정(개발 방식·실행 환경)", "—", None),
    ("C", 2, "로봇 후보 조사·질의", "로봇 후보 조사·질의", D(2026, 12, 28), D(2027, 1, 29), "발송 12/30, 회신 1/15", "J",
     "후보 비교표, 로봇 질의서, 회신 비교표, 데모 일정안",
     "사양 비교(잠금 칸 3~4개·묶음 배송, 목적지 지정, 관제 API, 실내 대기·충전, 납기, 임대), 질의서, 회신 비교",
     "질의 발송, 통화·데모 섭외", "공급사: 회신·데모 일정", None),
    ("C", 2, "로봇 데모·현장 시운전", "로봇 데모·현장 시운전", D(2027, 2, 15), D(2027, 3, 12), "2/15~3/12", "U",
     "시운전 시나리오, 평가표, 후보 비교 보고서",
     "경로·문턱·적재 위치·대기 위치·혼잡 시나리오, 평가 기준, 관제 API 시험 스크립트, 결과 분석",
     "현장 시운전 진행·평가", "발주자: 장소·시간 허가 / 공급사: 데모 로봇", None),
    ("C", 4, "단계적 적용 안", "단계적 적용 안", D(2027, 1, 18), D(2027, 3, 5), "1/18~3/5", "C",
     "적용 안: 로봇 운반 범위, 방안별 적용 범위, 개시 순서, 전환 조건, 수동 복귀 절차",
     "실측·시운전 결과 반영 범위안, 한 방안 불가 시 대체 범위, 안별 비교표",
     "적용 안 권고", "발주자: 적용 안 결정", (D(2027, 3, 5), "3/5")),
    (1, 2, "국내 공급사 질의", "국내 공급사 질의", D(2026, 12, 28), D(2027, 1, 29), "발송 12/30, 회신 1/15, 보완 ~1/29", "J",
     "수신처 목록(3곳 이상), 질의서, 회신 비교표, 보완 질의",
     "후보 갱신, 질의서(개조 수용, 출고 장치 통신 규격, 로봇 관제 API), 회신 추적·비교, 보완 질의 초안",
     "질의 발송·통화", "공급사: 회신", None),
    (1, 1, "배출구·도킹 개조 개념 설계", "배출구·도킹 개조 개념", D(2026, 12, 28), D(2027, 1, 22), "12/28~1/22", "J",
     "개조안 2~3개(3D·치수), 개념 확정 판단서",
     "외형 기반 파라메트릭 모델, 배출구 위치·높이·트레이 수용 계산, 안별 장단점, 판단서",
     "개념 선택, 공급사 개조 협의, 계속 여부 권고", "발주자: 계속·축소·보류 결정", (D(2027, 1, 22), "1/22")),
    (1, 2, "데모 시험", "데모 시험", D(2027, 2, 15), D(2027, 2, 26), "2/15~2/26", "U",
     "시험 계획서·기록지, 통신 시험 스크립트, 결과 보고서",
     "배출·걸림·파손 시험 항목·합격 기준, 통신 규격 기반 시뮬레이터·시험 스크립트, 결과 분석",
     "데모 시험 진행", "공급사: 데모 장비·통신 규격 문서", None),
    (2, 1, "구조 개념 설계", "구조 개념 설계", D(2026, 12, 28), D(2027, 2, 5), "12/28~2/5", "J",
     "구조안 비교, 인계 방식 개념, 3D 개념 모델, 부품 후보·단가, 구조안 판단서",
     "사물함·자판기형 배출 방식 비교, 롤러·푸셔·리프트 인계 개념 모델, 액추에이터·센서 후보 조사, 판단서",
     "설계 판단, 계속 여부 권고", "발주자: 계속·축소·보류 결정", (D(2027, 2, 5), "2/5")),
    (2, 1, "기본 설계·제작사 탐색(2/5 계속 시)", "기본 설계·제작사(~4/2)", D(2027, 2, 10), D(2027, 4, 2), "2/10~4/2", "J",
     "3D 상세 모델, 부품표·단가, 제어 블록도, 제작사 후보·견적 요청서",
     "모델·도면·부품표, 펌웨어 구조 설계, 제작사·부품 공급처 조사, 견적 요청서(도면·소스 권리 포함)",
     "설계 검토, 제작사 접촉", "제작사: 견적", None),
    (3, 2, "해외 질의·샘플 주문", "해외 질의·샘플 주문", D(2026, 12, 28), D(2027, 1, 8), "발송 12/30, 회신 1/6, 주문 1/8", "J",
     "영·중문 질의서, 회신 비교표, 샘플 조건표",
     "질의서(배출 방식, 외부 연동, 인증용 기술 문서, 춘절 전 출하), 회신 번역·비교, 샘플 조건 정리",
     "질의 발송, 샘플 주문·결제 진행", "발주자: 샘플 예산 승인 / 공급사: 회신", (D(2027, 1, 8), "1/8")),
    (3, 1, "인증 경로·설치 요건", "인증 경로·설치 요건", D(2027, 1, 4), D(2027, 1, 29), "1/4~1/29", "J",
     "인증 경로 정리, 시험기관 비교·상담 질의서, 개념 확정 판단서",
     "전기안전·전파 적합성평가 대상·시험 항목·제출 서류 조사, 시험기관 비교, 중문 기술 문서 번역, 판단서",
     "시험기관 상담, 계속 여부 권고", "시험기관: 상담 / 발주자: 계속·축소·보류 결정", (D(2027, 1, 29), "1/29")),
    (3, 2, "샘플 시험", "샘플 시험", D(2027, 3, 2), D(2027, 3, 12), "3/2~3/12", "U",
     "시험 계획서, 매뉴얼 번역, 결과 보고서",
     "시험 항목·합격 기준, 중문 매뉴얼 번역, 통신 시험 스크립트, 결과 분석",
     "샘플 시험 진행", "공급사: 샘플 도착(2월 말)", None),
    ("K", 5, "효과 지표·비용 상한 1차안", "비용 상한 1차안", D(2027, 1, 4), D(2027, 1, 22), "1/4~1/22", "C",
     "효과·비용 상한 계산 엑셀(수식), 1차안",
     "운영 가정 시나리오, 사람 시간·오류 감소 효과, 비용 상한 = 연간 효과 × 3년과 예산 상한 중 낮은 값",
     "가정 검토·확정", "발주자: 인건비·물량·예산 상한", (D(2027, 1, 22), "1/22")),
    ("K", 5, "실측 도구 준비", "실측 도구 준비", D(2027, 1, 4), D(2027, 1, 22), "1/4~1/22", "C",
     "직원용 기록 도구, 관찰 기록지, 집계 스크립트",
     "키팅·운반·인수 시간과 오류 기록 페이지(환자 정보 입력 없는 구조), 관찰 기록지, 집계 스크립트",
     "도구 검토, 기록 방식 협의", "발주자: 기록 담당 지정", None),
    ("K", 5, "개원 운영 실측", "개원 운영 실측", D(2027, 1, 25), D(2027, 2, 26), "1/25~2/26(설 연휴 제외 4주)", "U",
     "주간 실측 요약, 4주 실측 보고서",
     "일별 집계·이상치 점검·주간 요약, 키팅 대 운반·인수 시간 비교(로봇 효과 판단 자료)",
     "현장 관찰(2일 이상), 기록 독려", "발주자: 원내 기록 협조", None),
    ("K", 2, "공급사 계약 조건 설계", "공급사 계약 조건", D(2027, 1, 18), D(2027, 3, 12), "1/18~3/12", "C",
     "공급사 계약 조건표, 계약서 점검표",
     "보증, 부품 공급 기간, 고장 대응 시간, 단종 통지, 개조·인증 책임, 관제 API 제공, 로봇 잠금·수취 조건",
     "조건 확정", "발주자: 표준 계약 양식·법률 검토", None),
    ("K", 5, "비용 상한 확정·배분·가격 모델", "상한 확정·배분·가격 모델", D(2027, 2, 1), D(2027, 3, 12), "2/1~3/12", "C",
     "5년 총비용 모델, 방안별 배분안, 가격 모델 권고, 범위 확정 판단서",
     "견적·실측 반영 5년 총비용 비교(일시 구매·리스·구독), 로봇·방안별·공통 연동 배분, 민감도",
     "범위·비용 권고", "발주자: 범위·비용 결정 / 공급사: 견적", (D(2027, 3, 12), "3/12")),
    ("O", 0, "작업 환경 구성", "작업 환경 구성", D(2026, 12, 28), D(2026, 12, 30), "12/28~12/30", "C",
     "프로젝트 상태 기록(CLAUDE.md), 과업 보드, 결정 기록, 연락 기록, 일정 캘린더",
     "저장소 기록 체계·과업 보드 작성, 결정일·마감일 캘린더 등록, 주간 점검 예약",
     "점검 주기 지정, 캘린더 등록 승인, 개발자 저장소 접근", "—", None),
    ("O", 0, "발주자 추가 확인·자료 요청", "발주자 확인·자료 요청", D(2026, 12, 28), D(2027, 1, 8), "전달 12/28, 회신 1/8", "J",
     "확인 질의 목록, 자료 요청서, 회신 정리",
     "질의·요청서(개원일, 대표 품목·치수, 예산 상한, 발신 명의, 샘플 예산, OS 개발 담당, 원내 PC·망), 회신 정리",
     "전달·협의", "발주자: 회신·자료 제공", None),
    ("O", 0, "주간 보고·리스크 관리", "주간 보고·리스크", D(2026, 12, 28), D(2027, 3, 12), "상시(주 1회)", "J",
     "주간 보고, 리스크 목록, 결정 요청 목록",
     "과업 보드 기준 진행 요약, 리스크·발주자 대기 항목 갱신, 보고 자료",
     "검토·발주자 보고", "발주자: 결정·회신", None),
    ("O", 0, "구간 2 상세 계획·1단계 계약 자료", "구간 2 상세 계획", D(2027, 3, 1), D(2027, 3, 12), "3/1~3/12", "C",
     "구간 2 상세 계획(확정 범위 기준), 1단계 범위·일정 자료",
     "확정 범위 반영 과업·일정·산출물, 계약 트랙용 1단계 범위·납품물 정리",
     "계획 확정, 1단계 계약 협의", "발주자: 1단계 계약 협의", None),
]

# 관문: 시점, 관문, 대상, 개념 설계로 답할 질문, 계속 조건, 축소·보류 시
GATES = [
    ("1/8", "공통 인터페이스", "공통", "로봇 1종과 출고 장치가 같은 트레이·도킹 규격을 쓸 수 있는가",
     "후보 사양 수용, 로봇 1종으로 방안 1·3 장치 도킹, 1단계 적재 위치 = 출고 장치 설치 위치", "미수용 후보는 선정 평가에서 감점·제외"),
    ("1/8", "샘플 주문", "방안 3", "춘절 전 출하 가능한 후보가 있는가",
     "배출 방식·외부 연동 기능·인증용 기술 문서 제공, 춘절 전 출하", "미확보 시 샘플 시험 순연, 개념 판단은 문서 기준"),
    ("1/22", "개념 확정", "방안 1", "국내 기성품을 배출구·도킹 개조만으로 쓸 수 있는가",
     "공급사 개조 수용, 설계 기준 충족, 비용 상한 1차안 이내", "축소 시 장치→로봇 사람 인계 유지, 보류 시 방안 3 범위 확대"),
    ("1/22", "비용 상한 1차안", "비용", "자동화에 쓸 수 있는 비용 한도는 얼마인가",
     "상한 = 연간 효과 × 3년과 예산 상한 중 낮은 값", "상한 초과 방안은 축소·보류 검토"),
    ("1/29", "개념 확정", "방안 3", "해외 제품을 국내 인증 후 7월에 쓸 수 있는가",
     "인증 기간 포함 7월 개시, 설치 요건 충족, 비용 상한 1차안 이내", "보류 시 방안 1 범위 확대"),
    ("2/5", "구조안 확정", "방안 2", "독자 설계로 무인 인계 구조를 만들 수 있는가",
     "무인 인계 구조 성립, 설계 기준 충족, 비용 상한 1차안 이내", "보류 시 3단계 제외, 9/17 재검토"),
    ("3/5", "적용 안", "공통·로봇", "로봇 운반과 자동 출고를 어디까지 적용하는가",
     "개원 실측(운반·인수 시간 대비 로봇 효과)과 정합, 방안별 개시 시점 반영", "로봇 효과 미흡 시 로봇 범위 축소, 자동 출고 우선"),
    ("3/12", "범위·비용 확정", "전체", "무엇을 어떤 비용으로 진행하는가",
     "로봇·방안별 5년 총비용 ≤ 배분 상한, 데모·샘플·시운전 결과, 공급·AS 조건", "확정 범위로 구간 2 상세화, 1단계 계약 협의"),
]


# 3/12 확정 항목: 대상, 내용
FIX = [
    ("로봇", "도입 여부·운반 범위(방·경로)"),
    ("자동 출고", "방안 조합(방안 1·3 분담 또는 단독)"),
    ("방안 2", "계속 여부(3단계 경로)"),
    ("비용", "상한·방안별 배분·가격 모델"),
]

# 요약 도식: 경로, 막대[(시작, 끝, 옅음)], 관문[(날짜, 표기, 이름)], 3/12 이후(계속 시)
R0, R1 = D(2026, 12, 28), D(2027, 3, 13)
RN = (R1 - R0).days
LANES = [
    ("공통·로봇", [(R0, D(2027, 3, 12), 0)], [(D(2027, 1, 8), "1/8", "공통 인터페이스"), (D(2027, 3, 5), "3/5", "적용 안")], "로봇 운반 1단계 5/24"),
    ("방안 1", [(R0, D(2027, 1, 22), 0), (D(2027, 1, 25), D(2027, 3, 12), 1)], [(D(2027, 1, 22), "1/22", "개념 확정")], "자동 출고 2단계 6/7"),
    ("방안 3", [(R0, D(2027, 1, 29), 0), (D(2027, 2, 1), D(2027, 3, 12), 1)], [(D(2027, 1, 8), "1/8", "샘플 주문"), (D(2027, 1, 29), "1/29", "개념 확정")], "자동 출고 2단계 7/12"),
    ("방안 2", [(R0, D(2027, 2, 5), 0), (D(2027, 2, 10), D(2027, 3, 12), 1)], [(D(2027, 2, 5), "2/5", "구조안")], "완전 자동 3단계 11월~"),
    ("비용", [(D(2027, 1, 4), D(2027, 3, 12), 0)], [(D(2027, 1, 22), "1/22", "상한 1차안")], "배분·가격 모델 확정"),
]

# 이번 주(첫 화면): 날짜, 할 일, 담당
WEEK = [
    ("12/28", "마감 단계 반영 확인", "총괄 측"),
    ("12/28", "작업 환경 구성: 상태 기록·과업 보드·캘린더", "Claude"),
    ("12/28", "발주자 추가 확인·자료 요청 전달", "총괄 측"),
    ("12/30", "질의 3종 발송: 국내·해외·로봇", "총괄 측"),
    ("12/31", "OS 연동 요구사항서", "Claude"),
]

# 구간 2: 경로, 계속 시 기준 일정[(시점, 내용)], 3/12 이후 상세화, 보류 시
NEXT = [
    ("로봇", [("3/15", "선정"), ("3/19", "계약"), ("~4/16", "납품"), ("4/19~4/30", "지도·설정"), ("5/6~5/21", "시범"), ("5/24", "1단계 로봇 운반")],
     "운영 절차·교육, 로봇 제어 연동, 원내 설정", "수동 운반 유지, 자동 출고만 진행"),
    ("방안 1", [("3/15", "선정"), ("3/26", "상세 설계·연동 명세"), ("5/7", "공장 인수시험"), ("5/21", "현장 인수시험"), ("6/7", "2단계"), ("7/12", "자동 호출 연동")],
     "개조 상세 설계, 제작 관리, 인수시험", "방안 3 범위 확대 또는 키팅 수작업 유지"),
    ("방안 3", [("3/19", "선정"), ("3/31", "계약"), ("6/4", "인증"), ("6/25", "현장 인수시험"), ("7/12", "2단계"), ("8/17", "자동 호출 연동")],
     "인증 신청, 양산·통관 관리, 직접 설치", "방안 1 범위 확대"),
    ("방안 2", [("4/2", "제작사"), ("6/25", "시제품 1호"), ("7/23", "판정"), ("9/17", "3단계 선정"), ("11월~", "3단계")],
     "시제품 제작·시험, 운영 중 로봇과 인계 시험", "3단계 제외, 9/17 재검토"),
    ("공통 연동", [("3/26", "연동 명세"), ("3/29~6/18", "OS 연동·출고 장치·로봇 제어 개발"), ("5/24~8/13", "방안별 통합 시험")],
     "실행 서버 위치, OS 측 개발 범위·일정", "선정 경로에 맞춰 범위 조정"),
]

ROLES = [
    ("총괄 측", "총괄·개발자", "권고·결정 준비, 발주자·공급사·시험기관 대면과 발송, 현장 실측·시험·시운전, 실물 확인, 코드·도면·문서 최종 검토, 개발 방식 결정", "var(--c3)"),
    ("Claude", "작성·계산·개발", "조사, 질의서·판단서·보고서, 번역, 비용·효과 계산, 3D 모델·도면 초안, 연동 명세·시험 스크립트·코드, 과업 보드·결정 기록·일정 관리", "var(--c1)"),
    ("발주자", "결정·자료·OS", "관문 결정, 자료·회신(개원일, 대표 품목, 예산 상한), 마감 반영, OS 측 개발, 발신 명의·예산 승인, 원내 기록 협조", None),
    ("외부", "공급·시험", "공급사(회신·데모·샘플·견적), 시험기관(인증 상담), 제작사(방안 2 견적), 법률 검토(계약서)", None),
]

HOW = [
    ("과업 단위 관리", "과업마다 산출물·완료 기준·담당·마감 지정, 투입 시간 미배분. 총괄 측 내부 분담(총괄·개발자)은 과업 보드에서 과업별 지정"),
    ("과업 보드", "상태: 예정·진행·검토·회신 대기·완료·보류·제외. 마감 2주 이내 할 일과 관문 준비 상태 우선 표시(docs/project/BOARD.md)"),
    ("진행 순서", "Claude 초안 → 총괄 측 검토·수정 요청 → 확정·저장소 기록. 외부 발송·대면·결정은 총괄 측"),
    ("주간 점검", "주 1회: 관문 준비 상태, 마감 임박 과업, 발주자 대기 항목. 지연 시 순서 변경·범위 축소·외부 인력 투입 중 선택"),
    ("결정 기록", "관문 결정·발주자 회신·범위 변경을 일자·근거와 함께 기록, 다음 관문 입력으로 사용"),
    ("자료 관리", "저장소(docs/)는 계획·판독 결과·산출물 기준 기록. 도면 원본·견적·계약서는 저장소 밖 별도 보관"),
    ("세션 운영", "세션 시작 시 상태 기록·과업 보드 확인 → 작업 → 커밋·보드 갱신. 성격이 다른 논의는 별도 세션"),
    ("외부 공유", "발주자·공급사 공유 문서는 작성 기준 적용 후 PDF·공유 링크, 사람·의원·공급사 이름 제외 기준 유지"),
]

# 첫 2주: 마감, [(할 일, Claude, 총괄 측, 발주자·외부)]
NOW = [
    ("12/28", [
        ("작업 환경 구성: 상태 기록·과업 보드·결정 기록·캘린더(~12/30)", "작성·등록", "점검 주기, 등록 승인", ""),
        ("마감 단계 반영 확인", "요청 목록·점검표", "발주자·시공 측 확인", "발주자: 반영 지시"),
        ("발주자 추가 확인·자료 요청 전달(회신 1/8)", "질의·요청서", "전달", "발주자: 회신·자료"),
    ]),
    ("12/30", [("질의 3종 확정·발송: 국내(방안 1)·해외(방안 3)·로봇", "질의서·번역·발송 목록", "검토·발송", "공급사 회신: 해외 1/6, 국내·로봇 1/15")]),
    ("12/31", [("OS 연동 요구사항서", "요구사항·API 초안", "검토·OS 개발 측 전달", "발주자: OS 개발 담당 지정")]),
    ("1/8", [
        ("공통 인터페이스 규격 확정", "규격서·치수 도면", "검토·확정", "발주자: 대표 품목 치수"),
        ("해외 회신 비교·방안 3 샘플 주문", "비교표·샘플 조건표", "주문·결제 진행", "발주자: 샘플 예산 승인"),
        ("OS 개발 측 협의 착수(1/4~)", "협의 안건·기록", "협의 진행", "OS 개발 측 참여"),
        ("방안 1 개조·방안 2 구조 개념안 1차", "3D 개념 모델·비교표", "개념 방향 검토", ""),
        ("효과 계산 틀·실측 도구 초안, 제어·연동 구조 설계 착수(1/4~)", "엑셀·기록 페이지·구성도", "가정·구조 검토", "발주자: 기록 담당 지정"),
    ]),
]
HOT = {"12/28", "12/30"}

# 결정 사항: 기한, 항목, 내용
DECIDE = [
    ("12/28", "총괄 측 공동 작업 방식", "개발자 저장소·과업 보드 접근, 산출물 검토 분담 방식"),
    ("12/28", "민감 자료 보관", "도면 원본·견적·계약서 보관 위치(저장소 밖 드라이브 등)"),
    ("12/28", "점검 주기", "주간 점검 요일, 캘린더 등록 범위"),
    ("12/30", "발신 명의·계정", "공급사 질의 발신 명의(총괄 측 또는 발주자)와 사용할 메일 계정"),
    ("1/8", "샘플·데모 예산", "방안 3 샘플 1~2대 구매·운송, 로봇 시운전 비용(무상 여부)"),
    ("2/12", "원격 연결용 원내 PC", "개원 후 원내 PC 1대와 원내망 사용 허가(시운전·통신 시험용)"),
    ("3/26", "실행 서버 위치", "제어 서버·모니터링을 원내 또는 클라우드에 둘지, 보안·백업 책임"),
]

BANDS = [(D(2027, 1, 15), D(2027, 1, 22), "개원(1/15 가정)"), (D(2027, 2, 6), D(2027, 2, 9), "설 연휴")]
KC = {"C": "var(--c1)", "J": "var(--c2)", "U": "var(--c3)"}
WHO = {"Claude": "var(--c1)", "총괄 측": "var(--c3)"}


def e(s):
    return escape(str(s), quote=True)


def md(d):
    return f"{d.month}/{d.day}"


def kd(k):
    return f'<span class="kd" style="--c:{KC[k]}">{e(KINDS[k][0])}</span>'


def roadmap():
    f = lambda d: max(0.0, min(1.0, (d - R0).days / RN))
    at = lambda x: f"calc(var(--lc) + (100% - var(--lc) - var(--oc)) * {x:.4f})"
    marks = [(D(2027, 1, 1), "1월"), (D(2027, 2, 1), "2월"), (D(2027, 3, 1), "3월")]
    over = "".join(f'<i class="mv" style="left:{at(f(d))}"></i>' for d, _ in marks)
    over += "".join(f'<i class="mb" style="left:{at(f(a))};width:calc((100% - var(--lc) - var(--oc)) * {f(b + timedelta(days=1)) - f(a):.4f})"></i>' for a, b, _ in BANDS)
    over += '<i class="cv"></i>'
    head = "".join(f'<span class="tk2" style="left:{f(d) * 100:.2f}%">{e(t)}</span>' for d, t in marks)
    head += "".join(f'<span class="bl2" style="left:{f(a) * 100:.2f}%">{e(n)}</span>' for a, _b, n in BANDS)
    rows = [f'<div class="rr rh"><div class="nm"></div><div class="pl">{head}</div><div class="oc">3/12 범위·비용 확정<br>→ 계속 시</div></div>']
    for name, bars, gates, out in LANES:
        h = ""
        for a, b, lt in bars:
            l = f(a)
            h += f'<i class="rb{" lt" if lt else ""}" style="left:{l * 100:.2f}%;width:{(f(b + timedelta(days=1)) - l) * 100:.2f}%"></i>'
        for d, t, n in gates:
            x = f(d + timedelta(days=1)) * 100
            sh = -22 if x < 20 else (-78 if x > 82 else -50)
            h += f'<i class="rd" style="left:{x:.2f}%"></i><span class="rl" style="left:{x:.2f}%;transform:translateX({sh}%)"><b>{e(t)}</b>{e(n)}</span>'
        rows.append(f'<div class="rr"><div class="nm">{e(name)}</div><div class="pl">{h}</div><div class="oc">{e(out)}</div></div>')
    lg = ('<div class="rlg"><span><i class="i-solid"></i>개념 설계</span><span><i class="i-lt"></i>계속 시 시험·설계</span>'
          '<span><i class="i-dm"></i>관문: 계속·축소·보류</span><span><i class="i-cv"></i>3/12 범위·비용 확정</span></div>')
    return f'<div class="tw"><div class="rm">{over}{"".join(rows)}</div></div>{lg}'


def gantt():
    f = lambda d: max(0.0, min(1.0, (d - G0).days / GN))
    at = lambda x: f"calc(var(--lw) + (100% - var(--lw)) * {x:.4f})"
    ticks, d = [], G0
    while d < G1:
        ticks.append(d)
        d += timedelta(days=7)
    over = "".join(f'<i class="vl" style="left:{at(f(t))}"></i>' for t in ticks[1:])
    over += "".join(f'<i class="bd" style="left:{at(f(a))};width:calc((100% - var(--lw)) * {f(b + timedelta(days=1)) - f(a):.4f})"></i>' for a, b, _ in BANDS)
    cut = f(D(2027, 3, 13))
    over += f'<i class="cut" style="left:{at(cut)}"></i>'
    head = "".join(f'<span class="tc" style="left:{f(t) * 100:.2f}%">{md(t)}</span>' for t in ticks)
    head2 = "".join(f'<span class="bl" style="left:{f(a) * 100:.2f}%">{e(n)}</span>' for a, _b, n in BANDS)
    head2 += f'<span class="bl r" style="right:{(1 - cut) * 100:.2f}%">3/12 범위 확정</span>'
    rows = [f'<div class="gr gh"><div class="gl"></div><div class="gx">{head}</div></div>',
            f'<div class="gr gh2"><div class="gl"></div><div class="gx">{head2}</div></div>']
    for key, tname in TRACKS:
        rows.append(f'<div class="gr gg"><div class="gl">{e(tname)}</div><div class="gx"></div></div>')
        for t in [t for t in TASKS if t[0] == key]:
            _k, _s, name, short, a, b, per, kind, outp, *_r, gate = t
            l = f(a)
            w = f(min(b, G1 - timedelta(days=1)) + timedelta(days=1)) - l
            cls = "gb" + (" r" if l > 0.55 else "") + (" ex" if b >= G1 else "")
            tip = f"{name} · {per} · {KINDS[kind][0]} · {outp}"
            bar = (f'<span class="{cls}" tabindex="0" aria-label="{e(tip)}" style="left:{l * 100:.2f}%;width:{w * 100:.2f}%;--c:{KC[kind]}">'
                   f'<span class="tip">{e(tip)}</span></span>')
            if gate:
                g = f(gate[0] + timedelta(days=1)) * 100
                bar += f'<i class="gm" style="left:{g:.2f}%"></i><b class="gd" style="left:{g:.2f}%">{e(gate[1])}</b>'
            rows.append(f'<div class="gr"><div class="gl">{e(short)}</div><div class="gx">{bar}</div></div>')
    lg = "".join(f'<span>{kd(k)}</span>' for k in KINDS)
    lg += '<span><i class="i-dm"></i>관문</span><span><i class="i-bd"></i>개원 초기·설 연휴</span>'
    return f'<div class="rlg gl2">{lg}</div><div class="tw"><div class="gc">{over}{"".join(rows)}</div></div>'


def split(cnt):
    cols = " ".join(f"{cnt[k]}fr" for k in KINDS)
    cells = "".join(f'<div><span><b>{cnt[k]}</b>{e(KINDS[k][0])}</span><i style="--c:{KC[k]}"></i></div>' for k in KINDS)
    return f'<div class="tw"><div class="split" style="grid-template-columns:{cols}">{cells}</div></div>'


def task_blocks():
    out = []
    for key, tname in TRACKS:
        ts = [t for t in TASKS if t[0] == key]
        rows = []
        for _k, _s, name, _sh, _a, _b, per, kind, outp, cl, own, ext, gate in ts:
            g = f'<span class="gate">관문 {e(gate[1])}</span>' if gate else ""
            rows.append((f'<b>{e(name)}</b><span class="meta"><span>{e(per)}</span>{kd(kind)}{g}</span>'
                         f'<span class="out"><em>산출물</em>{e(outp)}</span>', e(cl), e(own), e(ext)))
        out.append(f'<div class="grp"><h3>{e(tname)} <small>{len(ts)}건</small></h3>'
                   + cell_rows(["과업", "Claude", "총괄 측", "발주자·외부"], rows, "stack tk") + "</div>")
    return "".join(out)


def who(cl, own, ext):
    parts = [("Claude", cl, WHO["Claude"]), ("총괄 측", own, WHO["총괄 측"]), ("", ext, "var(--ink2)")]
    return '<p class="who">' + "".join(f'<span style="--c:{c}">{f"<em>{e(n)}</em>" if n else ""}{e(v)}</span>' for n, v, c in parts if v) + "</p>"


def build():
    n = len(TASKS)
    cnt = {k: sum(1 for t in TASKS if t[7] == k) for k in KINDS}
    figs = [
        ("12/28", "착수", "질의 3종 발송 12/30, OS 연동 요구사항 12/31", ""),
        ("1/8", "공통 인터페이스", "방안 3 샘플 주문, 발주자 회신", ""),
        ("1/22~2/5", "방안별 개념 확정", "방안 1 1/22, 방안 3 1/29, 방안 2 2/5", ""),
        ("3/12", "범위·비용 확정", "구간 2 상세 계획, 1단계 계약 협의", "hot"),
    ]
    gates = ('<li class="hd"><span class="lab">관문</span><span class="lab">개념 설계로 답할 질문</span><span class="lab">계속 조건</span><span class="lab">축소·보류 시</span></li>'
             + "".join(f'<li{" class=last" if i == len(GATES) - 1 else ""}><span class="dt">{e(d)}<small>{e(tg)}</small></span>'
                       f'<div><h3>{e(g)}</h3><p class="q">{e(q)}</p></div><p class="c" data-l="계속 조건">{e(c)}</p><p class="c" data-l="축소·보류 시">{e(x)}</p></li>'
                       for i, (d, g, tg, q, c, x) in enumerate(GATES)))
    now = "".join(f'<li{" class=hot" if d in HOT else ""}><span class="dt">{e(d)}<small>까지</small></span><ol>'
                  + "".join(f"<li><h3>{e(t)}</h3>{who(c, o, x)}</li>" for t, c, o, x in items) + "</ol></li>"
                  for d, items in NOW)
    nxt = ('<li class="hd"><span class="lab">경로</span><span class="lab">계속 시 기준 일정</span><span class="lab">3/12 이후 상세화</span><span class="lab">보류 시</span></li>'
           + "".join(f'<li><span class="nm">{e(p)}</span><div class="chain">'
                     + "<i>→</i>".join(f"<span><b>{e(a)}</b>{e(b)}</span>" for a, b in steps)
                     + f'</div><p class="c" data-l="3/12 이후 상세화">{e(dt)}</p><p class="c" data-l="보류 시">{e(hold)}</p></li>'
                     for p, steps, dt, hold in NEXT))
    html = TEMPLATE
    for k, v in {
        "{{FONTS}}": FONTS,
        "{{BASE}}": BASE_CSS,
        "{{PAGE}}": PAGE_CSS,
        "{{AS_OF}}": f"{AS_OF.year}-{AS_OF.month:02d}-{AS_OF.day:02d}",
        "{{ROAD}}": roadmap(),
        "{{WEEK}}": "".join(f'<li><b>{e(d)}</b><span>{e(t)}<span class="kd" style="--c:{WHO[w]}">{e(w)}</span></span></li>' for d, t, w in WEEK),
        "{{FIGS}}": "".join(f'<li class="{h}"><b>{e(a)}</b><span>{e(b)}</span><small>{e(c)}</small></li>' for a, b, c, h in figs),
        "{{GATES}}": gates,
        "{{FIX}}": "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in FIX),
        "{{SPLIT}}": split(cnt),
        "{{ROLES}}": "".join(f'<li><b>{f"<i class=sw style=--c:{c}></i>" if c else ""}{e(a)}</b><small>{e(b)}</small><span>{e(t)}</span></li>' for a, b, t, c in ROLES),
        "{{GANTT}}": gantt(),
        "{{NOW}}": now,
        "{{DECIDE}}": "".join(f'<li{" class=hot" if d in HOT else ""}><span class="dt">{e(d)}</span><b>{e(a)}</b><span>{e(b)}</span></li>' for d, a, b in DECIDE),
        "{{TASKS}}": task_blocks(),
        "{{NEXT}}": nxt,
        "{{HOW}}": "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in HOW),
        "{{NT}}": str(n),
        "{{NG}}": str(len(GATES)),
        "{{KC}}": f"Claude 주도 {cnt['C']} · 공동 {cnt['J']} · 총괄 측 직접 {cnt['U']}",
    }.items():
        html = html.replace(k, v)
    assert "{{" not in html
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(OUT, len(html), f"과업 {n}건", cnt, f"관문 {len(GATES)}")


PAGE_CSS = """
.hero-g{display:grid;grid-template-columns:minmax(0,1fr) 20rem;gap:28px;margin:30px 0 36px;align-items:start}
.road{margin:0}
.rm{--lc:6.5rem;--oc:9.5rem;position:relative;min-width:640px}
.rr{display:grid;grid-template-columns:var(--lc) minmax(0,1fr) var(--oc);align-items:end;border-bottom:1px solid var(--line2)}
.rr .nm{font-weight:700;font-size:15px;padding:0 8px 8px 0;line-height:1.25}
.rr .pl{position:relative;height:62px}
.rr .oc{padding:0 0 7px 14px;font-weight:700;font-size:14.5px;line-height:1.3}
.rh{border-bottom:2px solid var(--ink)}.rh .pl{height:46px}.rh .oc{color:var(--pinkt);font-size:13.5px}
.tk2{position:absolute;top:2px;padding-left:4px;font-size:13px;font-weight:600;color:var(--ink2);white-space:nowrap}
.bl2{position:absolute;top:23px;padding-left:4px;font-size:13px;font-weight:700;white-space:nowrap}
.mv{position:absolute;top:0;bottom:0;border-left:1px solid var(--line)}
.mb{position:absolute;top:0;bottom:0;background:color-mix(in srgb,var(--ink) 8%,transparent)}
.cv{position:absolute;top:0;bottom:0;right:var(--oc);width:3px;margin-right:-1.5px;background:var(--pink)}
.rb{position:absolute;bottom:13px;height:12px;border-radius:6px;background:var(--ink)}
.rb.lt{background:color-mix(in srgb,var(--ink) 24%,transparent)}
.rd{position:absolute;bottom:10.5px;width:17px;height:17px;margin-left:-8.5px;background:var(--pink);transform:rotate(45deg);box-shadow:0 0 0 3px var(--bg)}
.rl{position:absolute;bottom:34px;font-size:13.5px;font-weight:600;white-space:nowrap;line-height:1.2}
.rl b{font-family:var(--hd);font-size:15px;color:var(--pinkt);margin-right:4px}
.rlg{display:flex;flex-wrap:wrap;gap:4px 18px;font-size:13.5px;color:var(--ink2);margin-top:10px}
.rlg span{display:inline-flex;align-items:center;gap:7px}
.rlg.gl2{margin:0 0 12px;color:var(--ink)}
.rlg i{display:inline-block;flex:none}
.i-solid,.i-lt{width:26px;height:10px;border-radius:5px;background:var(--ink)}.i-lt{background:color-mix(in srgb,var(--ink) 24%,transparent)}
.i-dm{width:11px;height:11px;background:var(--pink);transform:rotate(45deg);margin:0 3px}
.i-cv{width:3px;height:16px;background:var(--pink)}
.i-bd{width:24px;height:12px;background:color-mix(in srgb,var(--ink) 10%,transparent)}
.week{--pw:light-dark(#ff5c97,#c4124f);background:var(--ink);color:var(--bg);border-radius:10px;padding:18px 20px}
.week h2{font-size:21px;margin:0 0 2px}
.week p{font-size:14px;color:color-mix(in srgb,var(--bg) 78%,var(--ink))}
.week ul{margin-top:8px}
.week li{display:grid;grid-template-columns:3.3rem minmax(0,1fr);gap:10px;padding:9px 0;border-top:1px solid color-mix(in srgb,var(--bg) 22%,transparent);font-size:15px;line-height:1.4}
.week li>b{font-family:var(--hd);font-size:17px;color:var(--pw)}
.week .kd{display:flex;margin-top:3px}
.miss{font-size:14px;color:var(--ink2);margin-top:16px}
.gq{border-top:2px solid var(--ink)}
.gq li{display:grid;grid-template-columns:6.5rem minmax(0,1.2fr) minmax(0,1fr) minmax(0,1fr);gap:6px 24px;padding:15px 0;border-bottom:1px solid var(--line)}
.gq li.hd{padding:9px 0}
.dt{font-family:var(--hd);font-size:30px;font-weight:700;line-height:1}
.dt small{display:block;font:700 13px/1.3 var(--tx);color:var(--ink2);margin-top:7px}
.gq h3{font-size:18px}
.gq .q{font-size:16px;margin-top:3px}
.gq .c,.nx .c{font-size:15px;line-height:1.5}
.gq li.last .dt{color:var(--pinkt)}
.fix{display:grid;grid-template-columns:13rem minmax(0,1fr);gap:16px 28px;margin-top:28px;padding:22px 24px;border-radius:10px;background:var(--ink);color:var(--bg)}
.fix h3{font-size:24px;line-height:1.2}
.fix h3 b{display:block;font-size:44px;color:light-dark(#ff5c97,#c4124f)}
.fix ul{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px 22px}
.fix li b{display:block;font-size:13px;color:color-mix(in srgb,var(--bg) 75%,var(--ink))}
.fix li span{font-size:16px;font-weight:600;line-height:1.4}
.fix p{grid-column:2;font-size:15px;padding-top:12px;border-top:1px solid color-mix(in srgb,var(--bg) 25%,transparent)}
.roles{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));margin:26px 0 36px}
.roles li{padding:2px 18px;border-left:2px solid var(--line)}
.roles b{display:flex;align-items:center;font-family:var(--hd);font-size:20px}
.roles small{display:block;font-weight:700;font-size:13.5px;color:var(--ink2);margin:2px 0 6px}
.roles span{font-size:15px;line-height:1.55}
.gc{--lw:12rem;position:relative;min-width:900px;font-size:14.5px}
.gr{display:grid;grid-template-columns:var(--lw) minmax(0,1fr);align-items:center;border-bottom:1px solid var(--line2)}
.gl{padding-right:10px;line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.gx{position:relative;height:28px}
.gh{border-bottom:0}.gh .gx,.gh2 .gx{height:22px}.gh2{border-bottom:2px solid var(--ink)}
.tc{position:absolute;top:1px;padding-left:4px;font-size:13px;color:var(--ink2);font-variant-numeric:tabular-nums;white-space:nowrap}
.bl{position:absolute;top:1px;padding-left:4px;font-size:13px;font-weight:700;white-space:nowrap}
.bl.r{padding:0 6px 0 0;color:var(--pinkt)}
.gg{border-bottom:0}.gg .gl{padding-top:12px;font-weight:700;font-size:13.5px;color:var(--ink2)}.gg .gx{height:26px}
.vl{position:absolute;top:0;bottom:0;border-left:1px solid var(--line2)}
.bd{position:absolute;top:0;bottom:0;background:color-mix(in srgb,var(--ink) 8%,transparent)}
.cut{position:absolute;top:22px;bottom:0;border-left:2px dashed var(--pink)}
.gb{position:absolute;top:7px;height:14px;border-radius:4px;background:var(--c);outline-offset:2px}
.gb.ex{border-radius:4px 0 0 4px}
.gb .tip{display:none;position:absolute;top:19px;left:0;z-index:6;width:max-content;max-width:340px;padding:7px 10px;border-radius:6px;background:var(--ink);color:var(--bg);font-size:13px;line-height:1.45;white-space:normal}
.gb.r .tip{left:auto;right:0}
.gb:hover .tip,.gb:focus-visible .tip{display:block}
.gb:hover,.gb:focus-visible{box-shadow:0 0 0 2px var(--bg),0 0 0 4px var(--c)}
.gm{position:absolute;top:7px;width:14px;height:14px;margin-left:-7px;background:var(--pink);transform:rotate(45deg);box-shadow:0 0 0 2px var(--bg)}
.gd{position:absolute;top:4px;margin-left:12px;font-family:var(--hd);font-size:14px;font-weight:700;color:var(--pinkt);white-space:nowrap}
.tt>li{display:grid;grid-template-columns:6.5rem minmax(0,1fr);gap:20px;padding:16px 0;border-top:1px solid var(--line)}
.tt>li:first-child{border-top:2px solid var(--ink)}
.tt>li.hot .dt{color:var(--pinkt)}
.tt ol li{padding:0 0 12px}.tt ol li+li{border-top:1px dashed var(--line);padding-top:12px}
.tt h3{font:700 17px/1.4 var(--tx)}
.who{display:flex;flex-wrap:wrap;gap:4px 20px;margin-top:5px;font-size:15px}
.who span{display:inline-flex;align-items:baseline;gap:6px}
.who span::before{content:"";flex:none;align-self:center;width:10px;height:10px;border-radius:3px;background:var(--c)}
.who em{font-style:normal;font-weight:700;font-size:13px;color:var(--ink2)}
.dec{border-top:2px solid var(--ink)}
.dec li{display:grid;grid-template-columns:5rem 13rem minmax(0,1fr);gap:18px;align-items:baseline;padding:12px 0;border-bottom:1px solid var(--line)}
.dec .dt{font-size:22px}.dec li.hot .dt{color:var(--pinkt)}
.dec b{font-size:16px}.dec li>span:last-child{font-size:15px}
.grp{margin-top:34px}.grp:first-of-type{margin-top:0}
.grp h3{font-size:22px;margin-bottom:8px}.grp h3 small{font:600 14px var(--tx);color:var(--ink2);margin-left:6px}
.tk{table-layout:fixed}.tk th:first-child{width:30%}.tk th:nth-child(2){width:28%}.tk th:nth-child(3){width:21%}
.tk td.first>b{display:block;font-size:16px;line-height:1.35}
.tk .meta{display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;margin:5px 0 6px;font-size:14px;font-weight:600}
.tk .out{display:block;font-size:14.5px}
.tk .out em{font-style:normal;font-weight:700;font-size:13px;color:var(--ink2);margin-right:6px}
.nx{border-top:2px solid var(--ink)}
.nx li{display:grid;grid-template-columns:7rem minmax(0,2.2fr) minmax(0,1fr) minmax(0,1fr);gap:8px 22px;align-items:start;padding:16px 0;border-bottom:1px solid var(--line)}
.nx li.hd{padding:9px 0}
.nx .nm{font-family:var(--hd);font-size:20px;font-weight:700;line-height:1.2}
.how{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 40px}
.how li{padding:12px 0;border-top:1px solid var(--line)}
.how b{display:block;font-size:16px}.how span{font-size:15px}
.gh3{font-size:19px;margin-bottom:12px}
@media screen and (max-width:1000px){.hero-g{grid-template-columns:minmax(0,1fr)}.fix{grid-template-columns:minmax(0,1fr)}.fix p{grid-column:auto}.fix ul{grid-template-columns:repeat(2,minmax(0,1fr))}.roles{grid-template-columns:repeat(2,minmax(0,1fr));gap:22px 0}}
@media screen and (max-width:760px){.gq li,.nx li{grid-template-columns:minmax(0,1fr);gap:6px}.gq li.hd,.nx li.hd{display:none}.gq .c::before,.nx .c::before{content:attr(data-l);display:block;font-size:13px;font-weight:700;color:var(--ink2)}.gq .dt{display:flex;align-items:baseline;gap:10px}.gq .dt small{margin:0}.tt>li{grid-template-columns:minmax(0,1fr);gap:10px}.dec li{grid-template-columns:4.5rem minmax(0,1fr)}.dec li>span:last-child{grid-column:2}.how{grid-template-columns:minmax(0,1fr)}}
@media screen and (max-width:600px){.rm{min-width:0;--lc:0px;--oc:0px}.rr{grid-template-columns:minmax(0,1fr) auto;grid-template-areas:"nm oc" "pl pl";align-items:baseline}.rr .nm{grid-area:nm;padding:10px 0 0}.rr .oc{grid-area:oc;padding:10px 0 0 8px;text-align:right;font-size:13.5px;color:var(--ink2)}.rr .pl{grid-area:pl;height:54px}.rh{grid-template-areas:"pl pl"}.rh .nm,.rh .oc{display:none}.rh .pl{height:44px}.cv{margin-right:0}}
@media screen and (max-width:520px){.roles{grid-template-columns:minmax(0,1fr)}.fix ul{grid-template-columns:minmax(0,1fr)}}
@media print{
#scope,#plan,#gantt,#now,#tasks,#next,#how{break-before:page}
h1{font-size:34px}.lede{font-size:15px;margin-top:10px}.hero-g{margin:16px 0 18px;grid-template-columns:minmax(0,1fr) 17rem}
.rr .pl{height:52px}.rh .pl{height:42px}.figs b{font-size:32px}
.gc,.rm{min-width:0}.gx{height:20px}.gb{top:4px;height:12px}.gm{top:4px;width:12px;height:12px;margin-left:-6px}.gd{top:1px;font-size:13px}.gg .gx{height:18px}.gg .gl{padding-top:3px}
.gq li{padding:9px 0}.dt{font-size:24px}.tt>li{padding:10px 0}.tt ol li{padding-bottom:7px}.tt ol li+li{padding-top:7px}
.dec li{padding:7px 0}.grp{margin-top:20px}.nx li{padding:8px 0}.how li{padding:6px 0}.fix{margin-top:16px;padding:16px 20px}
.roles{margin:16px 0 20px}
}
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>배송 자동화 실행 계획</title>
<meta name="claude:search" content="의원 물품 배송 자동화 실행 계획(내부 작업용). 로봇과 출고 장치 방안 3개를 개념 설계 관문 8개로 좁혀 3/12에 범위·비용을 확정하는 로드맵, 이번 주 할 일, 관문별 질문·계속 조건, 담당별 색 일정표, 과업별 산출물·담당, 첫 2주, 결정 사항, 구간 2 경로별 일정. 얼음색 바탕, 잉크색 글자, 분홍 강조, A4 가로 PDF.">
{{FONTS}}
<style>{{BASE}}{{PAGE}}</style></head>
<body>
<main>
<header class="band"><div class="in">
<p class="kick">배송 자동화 실행 계획 · 내부 작업용 · {{AS_OF}} 기준</p>
<h1>로봇과 방안 3개를 개념 설계로 좁혀 3/12에 범위·비용 확정</h1>
<p class="lede">착수·개념 단계 계약 체결 가정(계약 협의는 별도). 총괄 측(총괄·개발자)과 Claude가 과업 단위로 수행하고, 관문마다 경로별 계속·축소·보류 결정. 구간 1(12/28~3/12)은 과업까지 상세 계획, 구간 2(3/15~)는 3/12 확정 경로만 상세화·진행. 1단계 계약은 3/12 확정 범위로 협의.</p>
<div class="hero-g">
<figure class="road">{{ROAD}}</figure>
<aside class="week"><h2>이번 주 할 일</h2><p>12/28~12/31 · 마감 단계 확인이 가장 급함</p><ul>{{WEEK}}</ul></aside>
</div>
<ul class="figs">{{FIGS}}</ul>
<p class="miss">미확정: 개원일(1/15 가정), 추진 범위, 예산 상한, 대표 품목·치수, 발신 명의</p>
</div></header>

<nav class="toc"><div class="scroll"><a href="#scope">관문 8개</a><a href="#plan">구간 1 일정</a><a href="#now">첫 2주·결정</a><a href="#tasks">과업 상세</a><a href="#next">구간 2</a><a href="#how">운영 방식</a></div></nav>

<section class="band paper" id="scope"><div class="in">
<h2>관문 {{NG}}개: 개념 설계로 질문에 답하면 계속, 답하지 못하면 축소·보류</h2>
<ul class="gq">{{GATES}}</ul>
<div class="fix"><h3><b>3/12</b>확정하는 것</h3><ul>{{FIX}}</ul><p>총괄 측 권고 → 발주자 결정 → 구간 2 상세 계획·1단계 계약 범위</p></div>
</div></section>

<section class="band" id="plan"><div class="in">
<h2>구간 1 일정: 과업 {{NT}}건, {{KC}}</h2>
{{SPLIT}}
<ul class="roles">{{ROLES}}</ul>
<div id="gantt"><h3 class="gh3">일정표: 막대 색 = 과업을 이끄는 쪽, ◆ = 관문</h3>
{{GANTT}}
<p class="note"> 막대에 마우스를 올리면 기간·산출물 표시. 방안 2 기본 설계·제작사 탐색은 4/2까지(2/5 계속 시). 총괄 측 내부 분담은 과업 보드에서 지정.</p></div>
</div></section>

<section class="band paper" id="now"><div class="in">
<h2>첫 2주: 12/30 질의 발송, 12/31 OS 요구사항, 1/8 공통 인터페이스·샘플 주문</h2>
<ol class="tt">{{NOW}}</ol>
<h2 style="margin-top:44px">결정 사항: 기한 안에 정할 것 7건</h2>
<ul class="dec">{{DECIDE}}</ul>
</div></section>

<section class="band" id="tasks"><div class="in">
<h2>구간 1 과업 {{NT}}건: 경로별 산출물과 담당</h2>
{{TASKS}}
</div></section>

<section class="band paper" id="next"><div class="in">
<h2>구간 2(3/15~): 3/12에 확정된 경로만 진행</h2>
<ul class="nx">{{NEXT}}</ul>
<p class="note">기준 일정은 작업 계획 요약 v5. 보류 경로의 과업은 구간 2 상세 계획에서 제외.</p>
</div></section>

<section class="band" id="how"><div class="in">
<h2>운영 방식: 과업 보드, 주간 점검, 결정 기록</h2>
<ul class="how">{{HOW}}</ul>
</div></section>
</main>
</body>
</html>
"""

if __name__ == "__main__":
    build()
