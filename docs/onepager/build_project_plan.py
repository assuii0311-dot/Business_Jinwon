"""배송 자동화 실행 계획(내부 작업용): 착수·개념 단계 계약 체결 가정, 총괄 측(총괄·개발자) + Claude 과업 단위 수행,
개념 설계 관문으로 추진 범위 확정(3/12), 구간 1(12/28~3/12) 상세 과업·일정, 구간 2(3/15~) 경로별 기준 일정.

python3 docs/onepager/build_project_plan.py
→ docs/html/project-plan/index.html
PDF: node docs/onepager/make_pdf.js project-plan

관문·구간 2 일정 기준: v5(build_brief_v5.py). 과업 수행 내용: 착수 계획(build_kickoff.py)과 같은 구분.
투입 시간·인력 부하는 다루지 않음(과업 단위 배분). 총괄·개발자는 '총괄 측' 하나로 표기, 내부 분담은 과업 보드에서 지정.
작성 기준: docs/writing-guide.md(개조식·명사형 종결, 메타 문장 없음, 변경 이력 없음). 의원·사람·공급사 이름 제외.
"""
from datetime import date, timedelta
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "html" / "project-plan" / "index.html"
D = date
AS_OF = D(2026, 12, 25)
G0, G1 = D(2026, 12, 28), D(2027, 3, 21)  # 일정 도표 범위(G1 미포함)
GN = (G1 - G0).days
STREAMS = ["추진 관리", "개념 설계", "협력사 선정", "제작", "단계적 적용", "비용 및 가격 모델 설계"]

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

SCOPE_CALL = ("3/12 확정 항목: 로봇 도입 여부·운반 범위, 자동 출고 방안 조합(방안 1·3 분담 또는 단독), 방안 2 계속 여부, "
              "비용 상한·방안별 배분·가격 모델. 총괄 측 권고 → 발주자 결정 → 구간 2 상세 계획·1단계 계약 범위")

# 구간 2: 경로, 업무 색, 계속 시 기준 일정(v5), 3/12 이후 상세화, 보류 시
NEXT = [
    ("로봇", 4, "3/15 선정 → 3/19 계약 → ~4/16 납품 → 4/19~4/30 지도·설정 → 5/6~5/21 시범 → 5/24 1단계 로봇 운반",
     "운영 절차·교육, 로봇 제어 연동, 원내 설정", "수동 운반 유지, 자동 출고만 진행"),
    ("방안 1", 2, "3/15 선정 → 3/26 개조 상세 설계·연동 명세 → 5/7 공장 인수시험 → 5/21 현장 인수시험 → 6/7 2단계 → 7/12 자동 호출 연동",
     "개조 상세 설계, 제작 관리, 인수시험", "방안 3 범위 확대 또는 키팅 수작업 유지"),
    ("방안 3", 2, "3/19 선정 → 3/31 계약 → 6/4 인증 → 6/25 현장 인수시험 → 7/12 2단계 → 8/17 자동 호출 연동",
     "인증 신청, 양산·통관 관리, 직접 설치", "방안 1 범위 확대"),
    ("방안 2", 3, "4/2 제작사 → 6/25 시제품 1호 → 7/23 판정 → 9/17 3단계 선정 → 11월~ 3단계",
     "시제품 제작·시험, 운영 중 로봇과 인계 시험", "3단계 제외, 9/17 재검토"),
    ("공통 연동", 3, "3/26 연동 명세 → 3/29~6/18 OS 연동·출고 장치·로봇 제어 개발 → 방안별 통합 시험",
     "실행 서버 위치, OS 측 개발 범위·일정", "선정 경로에 맞춰 범위 조정"),
]

FLOW = [
    ("구간 1", "착수·개념 설계", "12/28~3/12", "로봇·방안 1·2·3 개념 설계 병행, 개원 실측, 데모·샘플·시운전, 관문 8개 → 3/12 범위·비용 확정. 과업·산출물·담당 상세 계획"),
    ("구간 2", "선정·제작·적용", "3/15~", "확정 범위만 진행: 로봇 1단계(5/24), 자동 출고 방안별 2단계, 방안 2 3단계(조건부). 3/12에 상세 계획 수립"),
    ("계약", "별도 트랙", "체결 가정", "구간 1 = 착수·개념 단계 계약 범위 기준안. 발주자 제공 사항·기한은 계약 조건표와 연동, 1단계 계약은 3/12 확정 범위로 협의"),
]

ROLES = [
    ("총괄 측", "총괄·개발자", "권고·결정 준비, 발주자·공급사·시험기관 대면과 발송, 현장 실측·시험·시운전, 실물 확인, 코드·도면·문서 최종 검토, 개발 방식 결정"),
    ("Claude", "작성·계산·개발", "조사, 질의서·판단서·보고서, 번역, 비용·효과 계산, 3D 모델·도면 초안, 연동 명세·시험 스크립트·코드, 과업 보드·결정 기록·일정 관리"),
    ("발주자", "결정·자료·OS", "관문 결정, 자료·회신(개원일, 대표 품목, 예산 상한), 마감 반영, OS 측 개발, 발신 명의·예산 승인, 원내 기록 협조"),
    ("외부", "공급·시험", "공급사(회신·데모·샘플·견적), 시험기관(인증 상담), 제작사(방안 2 견적), 법률 검토(계약서)"),
]

HOW = [
    ("과업 단위 관리", "과업마다 산출물·완료 기준·담당·마감 지정, 투입 시간 미배분. 총괄 측 내부 분담(총괄·개발자)은 과업 보드에서 과업별 지정"),
    ("과업 보드", "상태: 대기·진행·검토·완료·보류·발주자 대기. 마감 2주 이내 과업과 관문 준비 상태 우선 표시"),
    ("진행 순서", "Claude 초안 → 총괄 측 검토·수정 요청 → 확정·저장소 기록. 외부 발송·대면·결정은 총괄 측"),
    ("주간 점검", "주 1회: 관문 준비 상태, 마감 임박 과업, 발주자 대기 항목. 지연 시 순서 변경·범위 축소·외부 인력 투입 중 선택"),
    ("결정 기록", "관문 결정·발주자 회신·범위 변경을 일자·근거와 함께 기록, 다음 관문 입력으로 사용"),
    ("자료 관리", "저장소(docs/)는 계획·판독 결과·산출물 기준 기록. 도면 원본·견적·계약서는 저장소 밖 별도 보관"),
    ("세션 운영", "세션 시작 시 상태 기록·과업 보드 확인 → 작업 → 커밋·보드 갱신. 성격이 다른 논의는 별도 세션"),
    ("외부 공유", "발주자·공급사 공유 문서는 작성 기준 적용 후 PDF·공유 링크, 사람·의원·공급사 이름 제외 기준 유지"),
]

# 첫 2주: 날짜, 할 일, Claude, 총괄 측, 발주자·외부
NOW = [
    ("12/28", "작업 환경 구성: 상태 기록·과업 보드·결정 기록·캘린더", "작성·등록", "점검 주기, 등록 승인", "—"),
    ("12/28", "마감 단계 반영 확인", "요청 목록·점검표", "발주자·시공 측 확인", "반영 지시"),
    ("12/28", "발주자 추가 확인·자료 요청(회신 1/8)", "질의·요청서", "전달", "회신·자료"),
    ("12/28~12/30", "질의 3종 확정·발송: 국내(방안 1)·해외(방안 3)·로봇", "질의서·번역·발송 목록", "검토·발송", "회신: 해외 1/6, 국내·로봇 1/15"),
    ("12/28~12/31", "OS 연동 요구사항서(12/31)", "요구사항·API 초안", "검토·OS 개발 측 전달", "OS 개발 담당 지정"),
    ("12/28~1/8", "공통 인터페이스 규격(1/8 확정)", "규격서·치수 도면", "검토·확정", "대표 품목 치수"),
    ("12/28~1/8", "방안 1 개조·방안 2 구조 개념안 1차", "3D 개념 모델·비교표", "개념 방향 검토", "—"),
    ("1/4~1/8", "OS 개발 측 협의 착수", "협의 안건·기록", "협의 진행", "OS 개발 측 참여"),
    ("1/6~1/8", "해외 회신 비교·샘플 주문(1/8)", "비교표·샘플 조건표", "주문·결제 진행", "샘플 예산 승인"),
    ("1/4~1/8", "효과 계산 틀·실측 도구 초안, 제어·연동 구조 설계 착수", "엑셀·기록 페이지·구성도", "가정·구조 검토", "기록 담당 지정"),
]

# 결정 사항: 항목(기한), 내용
DECIDE = [
    ("총괄 측 공동 작업 방식(12/28)", "개발자 저장소·과업 보드 접근, 산출물 검토 분담 방식"),
    ("민감 자료 보관(12/28)", "도면 원본·견적·계약서 보관 위치(저장소 밖 드라이브 등)"),
    ("점검 주기(12/28)", "주간 점검 요일, 캘린더 등록 범위"),
    ("발신 명의·계정(12/30)", "공급사 질의 발신 명의(총괄 측 또는 발주자)와 사용할 메일 계정"),
    ("샘플·데모 예산(1/8)", "방안 3 샘플 1~2대 구매·운송, 로봇 시운전 비용(무상 여부)"),
    ("원격 연결용 원내 PC(2/12)", "개원 후 원내 PC 1대와 원내망 사용 허가(시운전·통신 시험용)"),
    ("실행 서버 위치(3/26)", "제어 서버·모니터링을 원내 또는 클라우드에 둘지, 보안·백업 책임"),
]

BANDS = [(D(2027, 1, 15), D(2027, 1, 22), "개원(1/15 가정)·초기 안정화"), (D(2027, 2, 6), D(2027, 2, 9), "설 연휴")]


def e(s):
    return escape(str(s), quote=True)


def md(d):
    return f"{d.month}/{d.day}"


def sw(n):
    return f'<i class="sw" style="--c:var(--s{n})"></i>' if n else '<i class="sw" style="--c:var(--mute)"></i>'


def col(n):
    return f"var(--s{n})" if n else "var(--mute)"


def frac(d):
    return max(0.0, min(1.0, (d - G0).days / GN))


def at(f):
    return f"calc(var(--lw) + (100% - var(--lw)) * {f:.4f})"


def kind_badge(k):
    return f'<em class="kd k{k}">{e(KINDS[k][0])}</em>'


def gantt():
    ticks, d = [], G0
    while d < G1:
        ticks.append(d)
        d += timedelta(days=7)
    over = "".join(f'<i class="vl" style="left:{at(frac(t))}"></i>' for t in ticks[1:])
    over += "".join(f'<i class="bd" style="left:{at(frac(a))};width:calc((100% - var(--lw)) * {frac(b + timedelta(days=1)) - frac(a):.4f})"></i>' for a, b, _ in BANDS)
    cut = frac(D(2027, 3, 13))
    over += f'<i class="cut" style="left:{at(cut)}"></i>'
    head = "".join(f'<span class="tc" style="left:{frac(t) * 100:.2f}%">{md(t)}</span>' for t in ticks)
    head2 = "".join(f'<span class="bl" style="left:{frac(a) * 100:.2f}%">{e(n)}</span>' for a, _b, n in BANDS)
    head2 += f'<span class="bl r" style="right:{(1 - cut) * 100:.2f}%">범위 확정 3/12</span>'
    rows = [f'<div class="gr gh"><div class="gl"></div><div class="gx">{head}</div></div>',
            f'<div class="gr gh2"><div class="gl"></div><div class="gx">{head2}</div></div>']
    for key, tname in TRACKS:
        rows.append(f'<div class="gr gg"><div class="gl">{e(tname)}</div><div class="gx"></div></div>')
        for t in [t for t in TASKS if t[0] == key]:
            _k, s, name, short, a, b, per, kind, outp, *_r, gate = t
            l = frac(a)
            w = frac(min(b, G1 - timedelta(days=1)) + timedelta(days=1)) - l
            cls = "gb" + (" r" if l > 0.55 else "") + (" ex" if b >= G1 else "")
            tip = f"{name} · {per} · {KINDS[kind][0]} · {outp}"
            bar = (f'<span class="{cls}" tabindex="0" aria-label="{e(tip)}" style="left:{l * 100:.2f}%;width:{w * 100:.2f}%;--c:{col(s)}">'
                   f'<span class="tip">{e(tip)}</span></span>')
            if gate:
                g = frac(gate[0] + timedelta(days=1)) * 100
                bar += f'<i class="gm" style="left:{g:.2f}%"></i><b class="gd" style="left:{g:.2f}%">{e(gate[1])}</b>'
            rows.append(f'<div class="gr"><div class="gl">{sw(s)}{e(short)}</div><div class="gx">{bar}</div></div>')
    used = sorted({t[1] for t in TASKS})
    lg = "".join(f'<span><i class="b" style="background:{col(s)}"></i>{e(STREAMS[s])}</span>' for s in used)
    lg += '<span><i class="dm"></i>관문</span><span><i class="b bdk"></i>개원 초기·설 연휴</span>'
    return f'<div class="lg">{lg}</div><div class="tw"><div class="gc">{over}{"".join(rows)}</div></div>'


def table(head, rows, cls="stack"):
    th = "".join(f"<th>{e(h)}</th>" for h in head)
    body = "".join(
        "<tr>" + "".join(f'<td data-l="{e(h)}">{c}</td>' for h, c in zip(head, r)) + "</tr>" for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def task_blocks():
    out = []
    for key, tname in TRACKS:
        ts = [t for t in TASKS if t[0] == key]
        rows = []
        for _k, s, name, _sh, _a, _b, per, kind, outp, cl, own, ext, gate in ts:
            g = f'<em class="gt">관문 {e(gate[1])}</em>' if gate else ""
            rows.append((f'<b>{sw(s)}{e(name)}</b><small class="per">{e(per)}</small>{kind_badge(kind)}{g}<small class="op">{e(outp)}</small>',
                         e(cl), e(own), e(ext)))
        out.append(f'<div class="ph"><h3 class="pt">{e(tname)}<small>{len(ts)}건</small></h3>'
                   + table(["과업·기간·산출물", "Claude", "총괄 측", "발주자·외부"], rows, "stack tk") + "</div>")
    return "".join(out)


def build():
    n = len(TASKS)
    cnt = {k: sum(1 for t in TASKS if t[7] == k) for k in KINDS}
    facts = [
        ("추진 전제", "착수·개념 단계(~3/12) 계약 체결 가정, 계약 조건 협의는 별도 진행"),
        ("수행 체계", "총괄 측(총괄·개발자) + Claude. 과업 단위 배분(산출물·담당·마감), 투입 시간 미배분"),
        ("범위 확정 방식", "로봇·방안 1·2·3 개념 설계 병행 → 관문별 계속·축소·보류 → 3/12 범위·비용 확정. 총괄 측 권고, 발주자 결정"),
        ("구간 구분", "구간 1 착수·개념 설계(12/28~3/12) 상세 계획, 구간 2 선정·제작·적용(3/15~)은 3/12 확정 범위로 상세화"),
        ("구간 1 과업", f"{n}건: Claude 주도 {cnt['C']}, 공동 {cnt['J']}, 총괄 측 직접 {cnt['U']}. 관문 {len(GATES)}개"),
        ("미확정", "개원일(1/15 가정), 추진 범위, 예산 상한, 대표 품목·치수, 발신 명의"),
    ]
    figs = [
        ("12/28", "착수", "질의 3종 발송 12/30, OS 연동 요구사항 12/31"),
        ("1/8", "공통 인터페이스", "방안 3 샘플 주문, 발주자 회신"),
        ("1/22~2/5", "방안별 개념 확정", "방안 1 1/22, 방안 3 1/29, 방안 2 2/5"),
        ("3/12", "범위·비용 확정", "구간 2 상세 계획, 1단계 계약 협의"),
    ]
    gate_rows = [(f"<b>{e(d)} {e(g)}</b><small>{e(tg)}</small>", e(q), e(c), e(x)) for d, g, tg, q, c, x in GATES]
    next_rows = [(f"<b>{sw(s)}{e(p)}</b>", e(a), e(b), e(c)) for p, s, a, b, c in NEXT]
    html = TEMPLATE
    for k, v in {
        "{{AS_OF}}": f"{AS_OF.year}-{AS_OF.month:02d}-{AS_OF.day:02d}",
        "{{FACTS}}": "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in facts),
        "{{FIGS}}": "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span><small>{e(c)}</small></li>" for a, b, c in figs),
        "{{FLOW}}": "".join(f"<li><small>{e(a)}</small><b>{e(b)}</b><em>{e(c)}</em><span>{e(d)}</span></li>" for a, b, c, d in FLOW),
        "{{GANTT}}": gantt(),
        "{{GATES}}": table(["관문", "개념 설계로 답할 질문", "계속 조건", "축소·보류 시"], gate_rows, "stack gtb"),
        "{{SCALL}}": e(SCOPE_CALL),
        "{{ROLES}}": "".join(f"<li><b>{e(a)}</b><small>{e(b)}</small><span>{e(c)}</span></li>" for a, b, c in ROLES),
        "{{KINDS}}": "".join(f'<li>{kind_badge(k)}<span>{e(d)}</span><b>{cnt[k]}건</b></li>' for k, (nm, d) in KINDS.items()),
        "{{TASKS}}": task_blocks(),
        "{{NEXT}}": table(["경로", "계속 시 기준 일정", "3/12 이후 상세화", "보류 시"], next_rows, "stack nx"),
        "{{HOW}}": "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in HOW),
        "{{NOW}}": table(["날짜", "할 일", "Claude", "총괄 측", "발주자·외부"],
                         [(f"<b>{e(a)}</b>", e(b), e(c), e(d), e(x)) for a, b, c, d, x in NOW], "stack nw"),
        "{{DECIDE}}": "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in DECIDE),
        "{{NT}}": str(n),
        "{{NG}}": str(len(GATES)),
    }.items():
        html = html.replace(k, v)
    assert "{{" not in html
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(OUT, len(html), f"과업 {n}건", cnt, f"관문 {len(GATES)}")


TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>배송 자동화 실행 계획</title>
<meta name="claude:search" content="의원 물품 배송 자동화 실행 계획(내부 작업용). 착수·개념 단계 계약 체결 가정, 총괄 측(총괄·개발자)과 Claude의 과업 단위 수행, 개념 설계 관문 8개로 추진 범위 확정(3/12), 구간 1 일정 도표와 과업별 산출물·담당, 구간 2 경로별 기준 일정, 운영 방식, 첫 2주 실행, 결정 사항. 흰 바탕, 세리프 제목, 업무별 색, A4 가로 PDF.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Libre+Caslon+Text:wght@400;700&family=Noto+Serif+KR:wght@600;700&family=Inter:wght@400;600;700&family=Noto+Sans+KR:wght@400;500;700&display=swap">
<style>
:root{color-scheme:light dark;
--bg:light-dark(#fff,#0d1416);--ink:light-dark(#14161a,#e6ecec);--mute:light-dark(#596068,#9aa7a9);--rule:light-dark(#d9dde0,#29373a);--soft:light-dark(#f4f6f7,#132022);--teal:light-dark(#0b5d63,#5cb7bc);
--s1:light-dark(#257de0,#338ced);--s2:light-dark(#f47230,#e76624);--s3:light-dark(#00b894,#00a888);--s4:light-dark(#f2a600,#d28e05);--s5:light-dark(#ee7fac,#e24d8b);
--hd:"Libre Caslon Text","Noto Serif KR",serif}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:60px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,"Noto Sans KR",sans-serif;word-break:keep-all;overflow-wrap:anywhere;overflow-x:clip}
.band{padding-block:clamp(28px,4vw,56px);padding-inline:max(5vw,16px)}
.in{max-width:1240px;margin:0 auto}
h1,h2,h3{font-family:var(--hd);font-weight:700;line-height:1.2;margin:0}
h1{font-size:clamp(32px,4.6vw,48px);line-height:1.1}
h2{font-size:clamp(24px,3vw,32px);margin-bottom:18px}
h3{font-size:20px}
ul,ol{margin:0;padding:0;list-style:none}
small{font-size:13px;color:var(--mute)}
.sw{display:inline-block;flex:none;width:12px;height:12px;border-radius:3px;background:var(--c);margin-right:7px;vertical-align:0}
.top{border-top:6px solid var(--ink)}
.kick{font-weight:600;font-size:14px;color:var(--mute);margin:0 0 10px}
.facts{margin:22px 0 0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 36px;border-top:1px solid var(--rule)}
.facts li{display:grid;grid-template-columns:8rem minmax(0,1fr);gap:14px;font-size:16px;padding:9px 0;border-bottom:1px solid var(--rule)}
.figs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0 18px;margin:28px 0 0}
.figs li{padding:12px 0 0;border-top:2px solid var(--ink)}
.figs b{display:block;font-family:var(--hd);font-size:clamp(26px,3.2vw,38px);line-height:1.15}
.figs span{display:block;font-weight:700;margin-top:6px}
.figs small{display:block;font-size:14px}
.h2s{font-size:22px;margin:38px 0 12px}
.flow{display:grid;grid-template-columns:1.15fr 1fr 1fr;gap:14px}
.flow li{display:flex;flex-direction:column;gap:3px;padding:14px 18px;border:1px solid var(--rule);border-radius:8px}
.flow li:first-child{border:2px solid var(--ink)}
.flow small{font-weight:700;font-size:13px}
.flow b{font-family:var(--hd);font-size:22px;line-height:1.2}
.flow em{font-style:normal;font-weight:700;color:var(--teal);font-size:15px}
.flow span{font-size:15px}
.lg{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13.5px;color:var(--mute);margin:0 0 12px}
.lg span{display:inline-flex;align-items:center;gap:6px}
.lg i.b{display:inline-block;width:24px;height:12px;border-radius:3px}
.lg i.bdk{background:color-mix(in srgb,var(--mute) 22%,transparent)}
.lg i.dm{display:inline-block;width:11px;height:11px;background:var(--ink);transform:rotate(45deg);margin:0 4px}
.note{font-size:14px;color:var(--mute);margin:10px 0 0}
.call{margin:16px 0 0;padding:14px 18px;border:2px solid var(--ink);border-radius:8px;font-size:16px}
.toc{position:sticky;top:0;z-index:5;background:var(--bg);border-block:1px solid var(--rule);padding-inline:max(5vw,16px)}
.scroll{display:flex;gap:4px;overflow-x:auto;padding-block:6px;max-width:1240px;margin:0 auto}
.scroll a{flex:none;color:inherit;text-decoration:none;font-size:14px;font-weight:600;padding:8px 12px;border-radius:6px}
.scroll a:hover,.scroll a:focus-visible{background:var(--soft)}
@media(max-width:900px){.toc{position:static}}
.alt{background:var(--soft)}
.tw{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:14.5px}
th{text-align:left;font-size:13px;color:var(--mute);font-weight:700;padding:8px 12px 6px 0;border-bottom:2px solid var(--ink)}
td{padding:9px 12px 9px 0;border-bottom:1px solid var(--rule);vertical-align:top}
.gc{--lw:12.5rem;position:relative;min-width:900px;font-size:14px}
.gr{display:grid;grid-template-columns:var(--lw) minmax(0,1fr);align-items:center;border-bottom:1px solid var(--rule)}
.gl{padding-right:10px;line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.gx{position:relative;height:26px}
.gh{border-bottom:0}.gh .gx{height:22px}.gh2 .gx{height:22px}.gh2{border-bottom:2px solid var(--ink)}
.tc{position:absolute;top:1px;padding-left:4px;font-size:13px;color:var(--mute);font-variant-numeric:tabular-nums;white-space:nowrap}
.bl{position:absolute;top:1px;padding-left:4px;font-size:13px;font-weight:700;white-space:nowrap}
.bl.r{padding:0 6px 0 0}
.gg{border-bottom:0}.gg .gl{padding-top:10px;font-weight:700;font-size:13.5px;color:var(--mute)}.gg .gx{height:24px}
.vl{position:absolute;top:0;bottom:0;width:0;border-left:1px solid var(--rule);z-index:0}
.bd{position:absolute;top:0;bottom:0;background:color-mix(in srgb,var(--mute) 13%,transparent);z-index:0}
.cut{position:absolute;top:22px;bottom:0;width:0;border-left:2px dashed var(--ink);z-index:0}
.gb{position:absolute;top:7px;height:12px;border-radius:4px;background:var(--c);outline-offset:2px}
.gb.ex{border-radius:4px 0 0 4px}
.gb .tip{display:none;position:absolute;top:17px;left:0;z-index:6;width:max-content;max-width:340px;padding:7px 10px;border-radius:6px;background:var(--ink);color:var(--bg);font-size:13px;line-height:1.45;white-space:normal}
.gb.r .tip{left:auto;right:0}
.gb:hover .tip,.gb:focus-visible .tip{display:block}
.gb:hover,.gb:focus-visible{box-shadow:0 0 0 2px var(--bg),0 0 0 4px var(--c)}
.gm{position:absolute;top:6px;width:13px;height:13px;margin-left:-6.5px;background:var(--ink);transform:rotate(45deg);box-shadow:0 0 0 2px var(--bg)}
.gd{position:absolute;top:3px;margin-left:11px;font-size:13px;font-weight:700;white-space:nowrap;font-variant-numeric:tabular-nums}
.roles{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.roles li{display:flex;flex-direction:column;gap:4px;padding:14px 16px;background:var(--bg);border:1px solid var(--rule);border-radius:8px}
.roles li:first-child{border:2px solid var(--ink)}
.roles b{font-family:var(--hd);font-size:20px}
.roles small{font-weight:700;margin-top:-2px}
.roles span{font-size:15px}
.kinds{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:14px}
.kinds li{display:flex;flex-direction:column;gap:6px;padding:12px 14px;border:1px solid var(--rule);border-radius:8px;background:var(--bg);font-size:14px}
.kinds li b{font-family:var(--hd);font-size:22px}
.kd{display:inline-block;width:fit-content;font-style:normal;font-size:13px;font-weight:700;padding:1px 8px;border-radius:4px;white-space:nowrap}
.kC{background:var(--teal);color:var(--bg)}.kJ{box-shadow:inset 0 0 0 1.5px var(--teal);color:var(--teal)}.kU{background:var(--ink);color:var(--bg)}
.gt{display:inline-block;font-style:normal;font-size:13px;font-weight:700;margin-left:8px;padding:0 7px;border-radius:4px;border:1.5px solid var(--ink)}
.ph{margin-top:30px}.ph:first-of-type{margin-top:0}
.pt{display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 12px;font-size:21px;margin-bottom:6px}
.pt small{font-family:Inter,"Noto Sans KR",sans-serif;font-size:14px;font-weight:600}
.tk{table-layout:fixed}.tk th:first-child{width:31%}.tk th:nth-child(2){width:29%}.tk th:nth-child(3){width:20%}
.tk td:first-child b{display:block;font-size:15px}
.tk .per{display:block;margin:2px 0 4px}.tk .op{display:block;margin-top:4px}
.gtb{table-layout:fixed}.gtb th:first-child{width:17%}.gtb th:nth-child(2){width:27%}.gtb th:nth-child(3){width:31%}
.gtb td:first-child b,.nx td:first-child b{display:block;font-size:15px;white-space:nowrap}
.nx{table-layout:fixed}.nx th:first-child{width:11%}.nx th:nth-child(2){width:43%}.nx th:nth-child(3){width:25%}
.dl li{display:grid;grid-template-columns:9rem minmax(0,1fr);gap:14px;padding:9px 0;border-bottom:1px solid var(--rule);font-size:15px}
.nw td:first-child{white-space:nowrap}.nw th:first-child{width:7.5rem}
.dec li{display:grid;grid-template-columns:15rem minmax(0,1fr);gap:14px;padding:10px 0;border-bottom:1px solid var(--rule)}
@media screen and (max-width:900px){.facts{grid-template-columns:minmax(0,1fr);gap:0}.figs{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}.flow{grid-template-columns:minmax(0,1fr)}.roles{grid-template-columns:repeat(2,minmax(0,1fr))}.kinds{grid-template-columns:minmax(0,1fr)}}
@media screen and (max-width:600px){.roles{grid-template-columns:minmax(0,1fr)}.facts li,.dl li,.dec li{grid-template-columns:minmax(0,1fr);gap:0}table{font-size:14px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--rule)}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:7em;text-align:start;width:auto!important;white-space:normal!important}.stack td::before{content:attr(data-l);float:inline-start;width:6.5em;margin-inline-start:-7em;color:var(--mute);font-size:13px}.stack td:empty{display:none}.tk td:first-child,.gtb td:first-child,.nx td:first-child{padding-inline-start:0}.tk td:first-child::before,.gtb td:first-child::before,.nx td:first-child::before{display:none}}
@page{size:A4 landscape;margin:9mm 10mm}
@media print{
:root{color-scheme:light}
body{-webkit-print-color-adjust:exact;print-color-adjust:exact}
.band{padding:0}.alt{background:none}.toc{display:none}
#plan,#scope,#team,#next,#now{break-before:page}
#tasks{padding-top:26px}
.ph{break-inside:auto}
tr,.roles li,.kinds li,.figs,.flow li,.call,.dec li,.dl li,.gr{break-inside:avoid}
h2,h3,.pt{break-after:avoid}
.gc{min-width:0}.gx{height:22px}.gb{top:5px}.gm{top:4.5px}.gd{top:1px}.gg .gx{height:18px}.gg .gl{padding-top:4px}
.facts li{padding:6px 0;font-size:15px}.figs{margin-top:18px}.h2s{margin-top:22px}
td{padding:5px 10px 5px 0}th{padding:6px 10px 4px 0}
.roles li{padding:10px 14px}.kinds li{padding:8px 12px;gap:3px}.kinds li b{font-size:19px}
}
</style></head>
<body>
<main>
<header class="band top"><div class="in">
<p class="kick">실행 계획(내부 작업용) · {{AS_OF}} 기준</p>
<h1>배송 자동화 실행 계획: 개념 설계로 범위 확정, 과업 단위 수행</h1>
<ul class="facts">{{FACTS}}</ul>
<ul class="figs">{{FIGS}}</ul>
<h2 class="h2s">추진 구조: 구간 1 상세 계획, 구간 2는 3/12 확정 범위로 상세화</h2>
<ul class="flow">{{FLOW}}</ul>
</div></header>

<nav class="toc"><div class="scroll"><a href="#plan">구간 1 일정</a><a href="#scope">범위 확정 관문</a><a href="#team">과업 배분</a><a href="#tasks">구간 1 과업</a><a href="#next">구간 2</a><a href="#how">운영 방식</a><a href="#now">첫 2주</a><a href="#decide">결정 사항</a></div></nav>

<section class="band" id="plan"><div class="in">
<h2>구간 1 일정(12/28~3/12): 과업 {{NT}}건, 관문 {{NG}}개</h2>
{{GANTT}}
<p class="note">막대에 마우스를 올리면 기간·구분·산출물 표시. 관문 = 계속·축소·보류 또는 확정 결정 시점. 방안 2 기본 설계·제작사 탐색은 4/2까지(2/5 계속 시).</p>
</div></section>

<section class="band alt" id="scope"><div class="in">
<h2>범위 확정: 관문 {{NG}}개에서 경로별 계속·축소·보류 결정</h2>
{{GATES}}
<p class="call"><b>{{SCALL}}</b></p>
</div></section>

<section class="band" id="team"><div class="in">
<h2>과업 배분: 시간 대신 과업·산출물·담당</h2>
<ul class="roles">{{ROLES}}</ul>
<ul class="kinds">{{KINDS}}</ul>
<p class="note">총괄 측 내부 분담(총괄·개발자)은 과업 보드에서 과업별 지정. 발송·대면·결정·현장 작업은 Claude 수행 불가 영역.</p>
</div></section>

<section class="band" id="tasks"><div class="in">
<h2>구간 1 과업 {{NT}}건: 산출물과 담당</h2>
{{TASKS}}
</div></section>

<section class="band alt" id="next"><div class="in">
<h2>구간 2(3/15~): 경로별 기준 일정, 3/12 확정 범위만 진행</h2>
{{NEXT}}
<p class="note">기준 일정은 작업 계획 요약 v5. 보류 경로의 과업은 구간 2 상세 계획에서 제외, 계속 경로는 과업·산출물·담당 단위로 상세화.</p>
<h2 class="h2s" id="how">운영 방식: 과업 보드, 주간 점검, 결정 기록</h2>
<ul class="dl">{{HOW}}</ul>
</div></section>

<section class="band" id="now"><div class="in">
<h2>첫 2주(12/28~1/8): 질의 발송 12/30, OS 요구사항 12/31, 공통 인터페이스·샘플 주문 1/8</h2>
{{NOW}}
<h2 class="h2s" id="decide">결정 사항: 기한 내 확정 필요</h2>
<ul class="dec">{{DECIDE}}</ul>
</div></section>
</main>
</body>
</html>
"""

if __name__ == "__main__":
    build()
