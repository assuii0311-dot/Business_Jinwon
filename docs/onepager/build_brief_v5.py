"""배송 자동화 작업 계획 요약 v5(외부 공유용)를 만든다. v1~v4(build_brief.py, build_brief_v2.py~v4.py)는 그대로 둔다.

v5: 로봇 먼저. 1단계 로봇 운반(전 범위 5/24, 사람이 키팅·적재·목적지 지정, OS 연동 없음),
2단계 자동 출고(방안 1 범위 6/7, 방안 3 범위 7/12, 장치→로봇 트레이 이동 사람 1회),
자동 호출 연동(OS–출고 장치–로봇, 2단계 개시 + 5주: 7/12, 8/17), 3단계 완전 자동(방안 2, 11월~).
3개 방안 독립 진행(방안 1·3 2단계 적용 범위 분담), 선정 기준 3/12 공통 확정 후 로봇·방안 1 3/15, 방안 3 3/19 선정.
의사결정 지도·진행 계획은 공통·비용·방안 1·2·3 줄로 묶고, 표시 색은 업무(5개) 색. 인력은 부하만큼 투입 전제.

python3 docs/onepager/build_brief_v5.py
→ docs/html/work-plan-brief-v5/index.html
PDF: node docs/onepager/make_pdf.js work-plan-brief-v5

외부 공유용: 사람·의원 이름, 비용 숫자, 공급사·제품 이름 제외.
작성 기준: docs/writing-guide.md(개조식·명사형 종결, 메타 문장·작성자 관점 없음, 변경 이력 없음).
업무 색은 dataviz 범주 순서 1~5(validate_palette.js 밝은·어두운 모드 통과, 밝은 모드 대비 경고 → 모든 표시에 이름표).
"""
from datetime import date
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "html" / "work-plan-brief-v5" / "index.html"
AS_OF = date(2026, 12, 15)
T0, T1 = date(2026, 12, 15), date(2027, 11, 30)
TOTAL = (T1 - T0).days + 1
D = date
SEL = D(2027, 3, 12)  # 선정 기준 확정(비용 상한·방안별 배분, 적용 안). 이후 로봇·방안별 독립 선정
PPL = "5~7명(12~9월)"  # 총괄 측 월별 투입 인원 범위(build_effort.py 출력과 맞춤)
PEAKROLE = "3월 기구 설계 2명, 4~6월 제어·연동 SW 2명"  # build_effort.py 1.0명분 초과 역할과 맞춤


def e(s):
    return escape(s, quote=True)


def pct(d):
    return (d - T0).days / TOTAL * 100


def md(d):
    return f"{d.month}/{d.day}"


STREAMS = ["개념 설계", "협력사 선정", "제작", "단계적 적용", "비용 및 가격 모델 설계"]


def sw(n):
    return f'<i class="sw" style="--c:var(--s{n})"></i>'


FACTS = [
    ("현재 단계", "개념 설계(요구 정의 대부분 완료). 핵심 과제: 비용 상한 안 개념 설계, 출고 장치→로봇 무인 인계"),
    ("진행 방식", "1단계 로봇 운반(전 범위) → 2단계 자동 출고(방안 1·3 범위 분담, 방안별 선정·제작). 방안 2는 3단계용"),
    ("선정 기준(3/12까지)", "방안별 개념 확정(1/22·1/29·2/5), 적용 범위(3/5), 비용 상한·방안별 배분·가격 모델(3/12) → 로봇·방안 1 선정 3/15, 방안 3 3/19"),
    ("일정 고려 요소", "연말연시·설·춘절, 개원 초기 안정화, 로봇 현장 시운전·납품, 방안별 개념 설계·계약·개조 설계·인증·통관, 시범 운영 2주, 시제품 제작"),
    ("수동 운영 기간", "전 범위 1/15~5/21, 이후 로봇 운반. 키팅 수작업은 방안 1 범위 ~6/4, 방안 3 범위 ~7/9"),
    ("운영 기준", "시간당 최대 20건·하루 최대 100건(평균 미확정), 시술당 배송 품목 2~3개(최대 5개 미만), 11층 단일 층, 출발 = 창고·로봇실"),
    ("미확정", "개원일, 로봇·출고 장치 기종, 로봇 운반·방안별 적용 범위, 비용"),
]

FIGS = [
    ("1월 중순", "개원", "날짜 미확정(1/15 가정). 수동 운영 시작"),
    ("5/24", "1단계 로봇 운반", "전 범위, 로봇 시범 운영 2주 후. 키팅·적재는 사람"),
    ("6/7·7/12", "2단계 자동 출고", "방안 1 범위 6/7, 방안 3 범위 7/12. 자동 호출 연동 7/12·8/17"),
    ("11월~", "3단계 완전 자동", "방안 2 시제품 판정(7/23) 통과 시"),
]

GOAL = [
    ("보충", "사람", "물품 대량 보충만 수행"),
    ("선별·인계", "출고 장치", "시술별 물품 자동 선별 후 로봇 인계"),
    ("배송·복귀", "로봇", "시술실 하차 후 복귀, 반복"),
]

# 업무 개요: 번호, 기간, 핵심 결정, 표시(빈 값이면 "방안별 선정 후")
OVER = [
    (1, "12/16~2/5(방안 2 기본 설계 ~4/2)", "방안별 개념 확정(1/22·1/29·2/5)", "선정 기준 · 2/5 확정"),
    (2, "12/16~3/31(방안 2 제작사 ~4/2)", "로봇·방안별 선정: 로봇·방안 1 3/15, 방안 3 3/19", "방안별 선정 · 3/15·3/19"),
    (3, "3/15~10/15", "방안별 인수시험 합격, 7/23 방안 2 시제품 판정", ""),
    (4, "안 수립 1/18~3/5, 적용 5/24~", "3/5 로봇 운반 범위·방안별 자동 출고 범위·개시 순서", "선정 기준 · 3/5 확정"),
    (5, "1/4~3/12", "3/12 비용 상한·방안별 배분·가격 모델", "선정 기준 · 3/12 확정"),
]

# 지도·의사결정 표의 줄: 키, 이름, 보조 표기
TRACKS = [
    ("C", "공통 기반·로봇", "1단계 로봇 운반 5/24"),
    ("K", "비용 및 가격 모델", "3개 방안 공통"),
    (1, "방안 1 기존 제품 커스텀", "2단계 6/7"),
    (2, "방안 2 독자 설계·제작", "3단계 11월~"),
    (3, "방안 3 중국 제품 + 인증", "2단계 7/12"),
]

# 의사결정: 업무, 시점(날짜 또는 (시작, 끝)), 시점 표기, 지도 이름, 결정 사항, 판단 기준, 필요 입력, 지도 이름표 위치(u 위, d 아래), 줄
DEC = [
    (1, D(2026, 12, 20), "12/20", "마감 반영", "확정 도면 대조, 마감 단계 반영 항목(출고 장치·로봇 충전 전원, 문턱 제거, 바닥 마감, 문 열림 고정)", "출고 장치 2곳·로봇 대기·충전 자리 전원 확보, 로봇 주행 경로 문턱 없음", "확정 평면·설비 도면, 마감 사양", "d", "C"),
    (1, D(2027, 1, 8), "1/8", "공통 인터페이스", "공통 인터페이스 규격(트레이·통 치수, 도킹 높이·허용 오차, 출고 명령·완료·실패 신호, 1단계 로봇 적재 위치)", "3개 방안 모두 수용 가능, 로봇 1종으로 방안 1·3 장치 도킹, 1단계 적재 위치 = 출고 장치 설치 위치", "방안별 후보 사양", "u", "C"),
    (4, D(2027, 3, 5), "3/5", "적용 안 확정", "단계적 적용 안: 1단계 로봇 운반 범위(방·경로), 2단계 방안별 적용 범위(방·품목) 배분, 개시 순서, 전환 조건, 수동 복귀 절차, 한 방안 불가 시 대체 범위", "개원 운영 실측과 정합(운반·인수 시간 대비 로봇 효과 확인), 방안별 개시 시점 반영", "개원 운영 기록, 로봇 현장 시운전 결과, 방안별 개념안", "d", "C"),
    (2, D(2027, 3, 15), "3/15", "로봇 선정", "로봇 기종·공급사, 납품 시점(4월 중순), 잠금 칸·수취 확인, 관제 API 제공·연동 지원, 계약 3/19", "현장 시운전(경로·문턱·적재 위치) 통과, 칸 3~4개 묶음 배송으로 시간당 20건 대응, 창고·로봇실 실내 대기·충전, 공통 인터페이스 도킹 높이·인계 방식 수용, 관제 API 제공, 5년 총비용 ≤ 로봇 배분 상한", "공통 인터페이스 규격, 로봇 데모·현장 시운전 결과, 선정 기준(3/12)", "u", "C"),
    (4, D(2027, 5, 24), "5/24", "1단계 개시", "1단계(로봇 운반) 전 범위 개시: 사람이 키팅·로봇 적재·목적지 지정, 로봇이 운반·복귀(OS 연동 없음)", "로봇 시범 운영 2주(5/6~5/21) 통과: 운반 성공률, 잠금·수취 확인, 운반·인수 시간 수동 이하, 운영 절차·교육 완료", "로봇 시범 운영 기록", "d", "C"),
    (5, D(2027, 1, 22), "1/22", "상한 1차안", "효과 지표, 비용 상한 1차안", "비용 상한 = 연간 효과 × 회수 기간 3년과 예산 상한 중 낮은 값", "운영 가정, 예산 상한", "u", "K"),
    (5, D(2027, 3, 12), "3/12", "상한 확정·배분·가격 모델", "비용 상한 확정, 방안별 배분(로봇·방안 1·방안 3·공통 연동, 합계 ≤ 비용 상한), 가격 모델 결정(일시 구매·리스·구독 등)", "개원 4주 실측 효과(1/25~2/26, 설 연휴 제외), 방안별 적용 범위(3/5), 5년 총비용 환산 비교", "실측 기록, 공급사 견적", "d", "K"),
    (5, D(2027, 9, 17), "9/17", "3단계 비용 재확인", "3단계 제품 5년 총비용 재확인", "1·2단계 비용·효과 실적", "운영 비용 실적", "u", "K"),
    (2, D(2026, 12, 22), "12/22", "국내 질의", "방안 1 국내 공급사 질의 수신처·범위, 회신 마감 1/15", "3곳 이상, 배출구·도킹 개조 수용, 출고 장치 통신 규격·로봇 관제 API 포함", "대표 품목, 예상 물량, 공간 요건", "d", 1),
    (1, D(2027, 1, 22), "1/22", "개념 확정", "방안 1 배출구·도킹 개조 범위, 계속·축소·보류, 데모 시험 항목", "공급사 개조 수용, 설계 기준 충족, 비용 상한 1차안 이내", "공급사 회신(1/15), 개조 개념안, 비용 상한 1차안", "u", 1),
    (2, D(2027, 3, 15), "3/15", "협력사 선정", "방안 1 협력사·제품, 계약 조건(보증, 부품 공급 기간, 고장 대응 시간, 개조 범위), 국내 계약 3/19", "5년 총비용 ≤ 방안 1 배분 상한, 데모 시험 결과, 공급·AS 조건, 공통 인터페이스 도킹 규격 수용(방안 3 결과와 무관)", "데모 결과, 견적, 선정 기준(3/12)", "d", 1),
    (3, D(2027, 3, 26), "3/26", "연동 명세", "방안 1 출고 장치·OS·로봇 연동 명세(주문·완료·상태·오류 신호, 인계 순서, 예외 처리, 통합 시험 시나리오), 공통 모듈 범위", "데모 통신 연동 시험 결과 반영, 선정 로봇 관제 API 수용, OS 측 개발 범위 합의(발주자)", "공급사 통신 규격 문서, 로봇 관제 API 문서, 공통 인터페이스 규격", "u", 1),
    (3, (D(2027, 5, 7), D(2027, 5, 21)), "5/7·5/21", "인수시험", "방안 1 공장 인수시험(5/7)·현장 인수시험(5/21) 합격, 출하·가동 가부", "대표 품목 배출, 개조부 동작, 출고 장치·OS 연동", "인수시험 기준", "d", 1),
    (4, D(2027, 6, 7), "6/7", "2단계 개시", "방안 1 범위 2단계(자동 출고) 개시: 장치 선별·트레이 적재, 장치→로봇 트레이 이동 사람 1회", "현장 인수시험 합격, 장치 시범 운영 2주(5/24~6/4) 통과, 운영 절차·교육·예비 부품 준비 완료", "인수시험·시범 운영 결과", "u", 1),
    (4, D(2027, 7, 12), "7/12", "연동 전환", "방안 1 범위 자동 호출 연동 전환: OS 주문 → 출고 → 로봇 호출·목적지 지정 자동(2단계 개시 + 5주)", "출고·재고 대조 합격, 물품 오류율 수동 이하, 로봇 도킹 연동·통합 시험 통과", "2단계 운영 기록", "d", 1),
    (1, D(2027, 2, 5), "2/5", "구조안 확정", "방안 2 사물함·자판기형 구조안, 장치→로봇 인계 방식, 계속·축소·보류", "무인 인계 구조 성립, 설계 기준 충족, 비용 상한 1차안 이내", "구조 개념안, 공통 인터페이스 규격", "d", 2),
    (2, D(2027, 4, 2), "4/2", "제작사", "방안 2 기구·제어 제작사·부품 공급처", "견적·일정, 도면·소스 권리, 방안 2 배분 상한 이내", "방안 2 기본 설계", "u", 2),
    (3, D(2027, 7, 23), "7/23", "시제품 판정", "방안 2 현장 투입 여부, 3단계 경로", "시제품 배출·운영 중 로봇과 인계 시험", "시제품 1호", "d", 2),
    (4, D(2027, 9, 17), "9/17", "3단계 선정", "3단계(완전 자동) 제품·전환 시점", "100회 연속 사람 개입 2회 이하, 5년 총비용 재확인", "1·2단계 운영 기록, 시제품 판정", "u", 2),
    (2, D(2027, 1, 5), "1/5", "샘플 주문", "방안 3 해외 후보 모델·샘플 주문(춘절 전 출하 조건)", "배출 방식, 외부 연동 기능, 인증용 기술 문서 제공, 춘절 전 출하 가능 여부", "해외 공급사 회신(12/16 질의)", "u", 3),
    (1, D(2027, 1, 29), "1/29", "개념 확정", "방안 3 국내 인증 경로(전기안전·전파)·설치 요건, 계속·축소·보류, 샘플 시험 항목", "인증 기간 포함 7월 개시 가능, 설치 요건 충족, 비용 상한 1차안 이내", "시험기관 상담·견적, 공급사 기술 문서, 비용 상한 1차안", "d", 3),
    (2, D(2027, 3, 19), "3/19", "협력사 선정", "방안 3 협력사·제품, 계약 조건(보증, 부품 공급 기간, 고장 대응 시간, 인증 책임), 해외 계약 3/31", "5년 총비용 ≤ 방안 3 배분 상한, 샘플 시험 결과, 국내 AS 조건, 선정 로봇 도킹 수용(방안 1 결과와 무관)", "샘플 시험 결과(3/12), 견적, 선정 기준(3/12)", "u", 3),
    (3, D(2027, 4, 16), "4/16", "연동 명세", "방안 3 출고 장치 연동 명세(주문·완료·상태·오류 신호, 인계 순서, 예외 처리), 공통 모듈 재사용 범위", "계약 후 통신 규격·API 문서 수령, 공통 OS 연동·로봇 제어 재사용, OS 측 추가 범위 합의(발주자)", "공급사 통신 규격·API 문서, 방안 1 연동 명세", "d", 3),
    (3, D(2027, 6, 4), "6/4", "인증", "방안 3 인증 완료 확인(통관·설치 전제)", "전기안전·전파 적합성평가 완료", "샘플 기준 시험 결과", "u", 3),
    (3, D(2027, 6, 25), "6/25", "인수시험", "방안 3 현장 인수시험 합격, 가동 가부", "대표 품목 배출, 출고 장치·OS 연동, 인증 표시", "인수시험 기준", "d", 3),
    (4, D(2027, 7, 12), "7/12", "2단계 개시", "방안 3 범위 2단계(자동 출고) 개시: 장치 선별·트레이 적재, 장치→로봇 트레이 이동 사람 1회", "현장 인수시험 합격, 장치 시범 운영 2주(6/28~7/9) 통과, 운영 절차·교육·예비 부품 준비 완료", "인수시험·시범 운영 결과", "u", 3),
    (4, D(2027, 8, 17), "8/17", "연동 전환", "방안 3 범위 자동 호출 연동 전환: OS 주문 → 출고 → 로봇 호출·목적지 지정 자동(2단계 개시 + 5주)", "출고·재고 대조 합격, 물품 오류율 수동 이하, 로봇 도킹 연동·통합 시험 통과", "2단계 운영 기록", "d", 3),
]

# 업무 범위: 기간, 핵심 결정, 항목
WORK = {
    1: ("12/16~2/5(방안 2 기본 설계 ~4/2)", "방안별 개념 확정: 방안 1 1/22, 방안 3 1/29, 방안 2 2/5", [
        "3개 방안 독립 진행(방안별 개념 확정·선정·제작 일정), 공통 인터페이스·공통 비용 항목 기준 설계. 개념 확정 시점은 방안별 선행 조건(공급사 회신, 인증 경로 검토, 독자 구조 설계)에 따라 상이",
        "공통 기반: 확정 도면 대조·마감 단계 반영(12/20, 출고 장치 자리 2곳·로봇 대기 = 창고·로봇실), 공통 인터페이스 규격(1/8, 로봇 1종으로 방안 1·3 장치 도킹, 1단계 로봇 적재 위치 = 출고 장치 설치 위치), 의원 운영 시스템(OS) 연동 요구사항(12/31, 개발 중인 OS 범위에 반영)·주문·완료 연동 구조",
        "제어·연동 구조 설계(1/4~1/29): OS–제어–출고 장치(방안 1·3)–로봇 구성, 통신 방식, 인계 순서·예외 시나리오. 1단계는 로봇 단독 운영(로봇 화면에서 목적지 지정)",
        "방안 1: 배출구·도킹 개조 개념 설계(12/21~1/22, 국내 공급사 회신 1/15 반영): 배출구 위치·높이, 트레이 수용, 개조 범위 → 개념 확정 1/22",
        "방안 3: 해외 후보 모델 선정(~1/5) → 국내 인증 경로(전기안전·전파)·시험기관 상담·설치 요건 검토(1/4~1/29) → 개념 확정 1/29",
        "방안 2: 사물함·자판기형 구조 개념 설계(12/16~2/5, 장치→로봇 인계 방식 포함) → 구조안 확정 2/5 → 기본 설계(2/10~4/2)",
    ]),
    2: ("12/16~3/31(방안 2 제작사 ~4/2)", "로봇·방안별 선정: 로봇·방안 1 3/15, 방안 3 3/19, 방안 2 제작사 4/2", [
        "선정 기준: 5년 총비용 ≤ 로봇·방안별 배분 상한(3/12), 데모·샘플·현장 시운전 결과, 공급·AS 조건. 다른 방안 결과와 무관하게 판단",
        "로봇(공통 1종, 1단계 먼저 도입): 기종 비교·데모 2/15~3/12(설 연휴 후 현장 시운전: 경로·문턱·적재 위치) → 선정 3/15 → 국내 계약 3/15~3/19 → 납품 ~4/16",
        "방안 1(국내): 공급사 질의 12/22(3곳 이상, 개조 수용·출고 장치 통신 규격·로봇 관제 API), 회신 마감 1/15, 보완 ~1/29 → 데모 배출·통신 연동 시험 2/15~2/26(설 연휴 후) → 선정 3/15 → 국내 계약 3/15~3/19",
        "방안 3(해외): 공급사 질의 12/16(3곳 이상) → 샘플 주문 1/5(춘절 전 출하 조건, 춘절 공식 2/5~2/13·공장 휴무 1월 말~2월 말) → 샘플 배출·통신 연동 시험 3/2~3/12 → 선정 3/19(선정 로봇 도킹 수용) → 해외 계약 3/22~3/31(무역 조건·인증 책임 협상)",
        "계약 조건 설계(1/18~3/12): 보증 기간, 부품 공급 기간, 고장 대응 시간, 단종·철수 통지, 개조 범위·인증 책임, 로봇 관제 API 제공·연동 지원, 로봇 잠금 칸·수취 확인",
        "방안 2 제작사·부품 공급처 선정(2/15~4/2): 기본 설계 기준 견적, 도면·소스 권리 포함",
    ]),
    3: ("3/15~10/15", "방안별 인수시험 합격, 7/23 방안 2 시제품 판정", [
        "방안 1·3 독립 제작·설치, 방안별 공장·현장 인수시험 후 장치 시범 운영 2주",
        "방안 1: 개조 상세 설계(3/15~3/26, 직접 설계, 선정 직후 착수) → 공급사 제작·공장 인수시험(3/29~5/7) → 운송·설치·현장 인수시험(5/10~5/21)",
        "방안 3: 국내 인증 취득(3/22~6/4, 직접 신청·시료·기술 문서·보완) → 양산(4/5~5/21) → 운송·통관(5/24~6/11, 인증 후 통관) → 직접 설치·현장 인수시험(6/14~6/25)",
        "방안 2: 시제품 1호(4/5~6/25) → 시험·판정(6/28~7/23, 운영 중 로봇과 인계 시험) → 2호·인증·현장 설치(7/26~10/15)",
        "제어·연동 공통(OS 연동·모니터링·로봇 제어, 방안 1 기준 선개발): 상세 설계(3/15~3/26, 방안 1 명세 확정 3/26) → OS 연동·방안 1 출고 장치 연동 개발(3/29~5/7), 로봇 제어 연동 개발(3/29~6/18, 4월 납품 로봇으로 시험) → 방안 1 통합 시험(5/24~7/9)",
        "제어·연동 방안 3 추가(공통 모듈 재사용): 출고 장치 연동 명세(3/22~4/16, 확정 4/16) → 출고 장치 연동 개발(4/19~6/11) → 통합 시험(6/28~8/13)",
    ]),
    4: ("안 수립 1/18~3/5, 적용 5/24~", "3/5 로봇 운반 범위·방안별 자동 출고 범위, 5/24 1단계, 방안별 2단계 개시·연동 전환", [
        "단계적 적용 안 수립(1/18~3/5): 1단계 로봇 운반 범위(방·경로), 2단계 방안별 적용 범위(방·품목) 배분, 단계별 개시 순서, 전환 조건, 수동 복귀 절차, 한 방안 불가 시 대체 범위. 개원 운영 실측(운반·인수 시간, 키팅 시간·오류) 반영",
        "1단계 로봇 운반: 납품(~4/16) → 지도 작성·경로·호출 설정(4/19~4/30) → 시범 운영 2주(5/6~5/21) → 전 범위 개시 5/24. 사람이 키팅·로봇 적재·목적지 지정, 적재 위치는 출고 장치 설치 위치",
        "운영 구조 수립(3/29~5/21, 방안 3 범위 추가 6/1~6/25): 로봇 적재·목적지 지정·수취 확인·잠금 절차, 보충·재고 대조, 장애 1차(원내)·2차(공급사) 대응, 방안별 예비 부품, 교육·절차서",
        "2단계 자동 출고: 현장 인수시험 → 장치 시범 운영 2주 → 방안별 범위 개시(방안 1 6/7, 방안 3 7/12), 장치→로봇 트레이 이동 사람 1회. 로봇 도킹 연동·통합 시험 후 자동 호출 연동(OS 주문 → 출고 → 로봇 호출·목적지 지정 자동, 7/12·8/17)",
        "한 방안 불가 시 다른 방안이 해당 범위 인수, 방안 1·3 모두 불가 시 로봇 운반 유지·키팅 수작업, 방안 2 현장 투입(11월)",
        "3단계: 방안 2 시제품 판정(7/23)·3단계 선정(9/17) → 시범 운영(10/18~10/29) → 11월~",
    ]),
    5: ("1/4~3/12", "1/22 비용 상한 1차안, 3/12 상한 확정·방안별 배분·가격 모델 결정", [
        "효과 지표: 사람 시간 감소(1단계 운반·인수, 2단계 키팅), 물품 오류·누락 감소, 시술 정시 시작, 재고 정확도",
        "개원 운영 실측: 초기 안정화 기간(1/15~1/22) 제외, 1/25~2/26 중 설 연휴 제외 4주",
        "공통 비용 항목: 설계·개발, 출고 장치, 로봇, 수취·도킹, 인증·운송, 설치·인프라, 연동·시험·교육, 연간 운영비(로봇은 5월부터). 3개 방안 동일 기준 산정",
        "방안별 배분: 로봇·방안 1·방안 3·공통 연동 배분 합계 ≤ 비용 상한, 적용 범위(3/5) 비례",
        "선정 기준: 로봇·방안별 5년 총비용 ≤ 배분 상한, 효과 시험 입증, 공급·AS 구조 성립",
    ]),
}

OPTS = [
    ("방안 1", "기존 제품 소폭 커스텀", "기성 출고 장치 구매, 배출구·주문 연동·도킹만 개조", "일정 유리, 검증된 기구", "공급사 개조 수용 여부", "1/22 · 선정 3/15", "2단계 6/7"),
    ("방안 2", "독자 설계·제작", "사물함·자판기형 출고 장치 설계·제작, 로봇 도킹 일체 설계", "무인 인계에 가장 근접, 사양·원가 통제", "최장 기간, 품질·AS 책임", "2/5 · 제작사 4/2", "3단계 11월~"),
    ("방안 3", "중국 제품 + 인증", "해외 기성품 도입, 국내 인증 취득·설치", "제품 선택 폭 넓음", "춘절·인증 기간, 국내 AS", "1/29 · 선정 3/19", "2단계 7/12"),
]

PHASES = [
    ("0", "수동 운영", "없음(운영 기록)", "키팅·운반·인수 전부", "1/15", "4주 운영 기록 확보(1/25~2/26)"),
    ("1", "로봇 운반", "로봇 운반·복귀(목적지는 로봇 화면 지정)", "키팅·로봇 적재·목적지 지정·수취", "5/24 전 범위(로봇 시범 2주 후)", "운반 성공률·수취 확인 합격, 운반·인수 시간 수동 이하"),
    ("2", "자동 출고", "장치 선별·적재, 로봇 운반(연동 후 호출 자동)", "장치→로봇 트레이 이동(건당 1회)", "방안 1 범위 6/7, 방안 3 범위 7/12(연동 7/12·8/17)", "출고·재고 대조 합격, 오류율 수동 이하, 연동 통합 시험 통과"),
    ("3", "완전 자동", "인계까지 무인", "보충만", "11월~(방안 2, 조건부)", "100회 연속 사람 개입 2회 이하"),
]

# 1단계 로봇 운반(공통): 시점, 내용
ROBOT = [
    ("2/15~3/12", "비교·데모, 현장 시운전(경로·문턱·적재 위치)"),
    ("3/15", "선정(선정 기준 3/12 확정 후)"),
    ("3/19", "국내 계약"),
    ("~4/16", "납품"),
    ("4/19~4/30", "지도 작성·경로·호출 설정"),
    ("5/6~5/21", "시범 운영 2주"),
    ("5/24", "1단계 전 범위 개시"),
]

# 방안별 주요 일정: 구분, 방안 1, 방안 2, 방안 3
SCHED = [
    ("개념 확정", "1/22 개조 범위(국내 공급사 회신 1/15 반영)", "2/5 구조안·인계 방식", "1/29 인증 경로·설치 요건(샘플 주문 1/5)"),
    ("실물 시험", "데모 2/15~2/26", "시제품 시험 6/28~7/23", "샘플 3/2~3/12"),
    ("선정·계약", "3/15 선정 → 국내 계약 3/19", "제작사 4/2", "3/19 선정 → 해외 계약 3/31"),
    ("설계·인증", "개조 상세 설계 3/15~3/26(직접)", "기본 설계 2/10~4/2", "국내 인증 3/22~6/4(직접 신청)"),
    ("제작·운송", "공급사 제작·공장 인수시험 3/29~5/7", "시제품 1호 4/5~6/25, 2호·인증 7/26~", "양산 4/5~5/21, 운송·통관 5/24~6/11"),
    ("설치·현장 인수시험", "5/10~5/21(공급사 설치)", "~10/15(판정 통과 시)", "6/14~6/25(직접 설치)"),
    ("연동 명세 확정", "3/26(데모 시 통신 규격 확인, 공통 모듈 포함)", "기본 설계에 포함", "4/16(계약 후 API 문서 수령, 공통 모듈 재사용)"),
    ("로봇 도킹 연동", "5/24~7/9(운영 중 로봇 사용)", "시제품에 일체 설계", "6/28~8/13(운영 중 로봇 사용)"),
    ("장치 시범 운영 2주", "5/24~6/4", "10/18~10/29", "6/28~7/9"),
    ("단계 개시", "2단계 6/7, 자동 호출 연동 7/12", "3단계 11/1~", "2단계 7/12, 자동 호출 연동 8/17"),
    ("적용 범위", "3/5 적용 안에서 배분(먼저 개시)", "3단계 전환 범위", "3/5 적용 안에서 배분(뒤이어 개시)"),
    ("키팅 수작업", "방안 1 범위 1/15~6/4(운반은 5/24부터 로봇)", "2단계 자동 출고는 방안 1·3", "방안 3 범위 1/15~7/9(운반은 5/24부터 로봇)"),
    ("불가 시 대체", "방안 3이 해당 범위 인수(7/12~)", "방안 1·3 인계 개조로 3단계 별도 검토", "방안 1이 해당 범위 인수(6/7~ 확대)"),
]

CEIL = [
    ("연간 효과", "사람 시간 감소 × 인건비 + 오류·지연 감소분"),
    ("효과 기준 상한", "연간 효과 × 회수 기간 3년"),
    ("예산 상한", "발주처 지출 한도"),
    ("비용 상한", "효과 기준 상한과 예산 상한 중 낮은 값, 방안별 배분"),
]

PRICE = [
    ("일시 구매 + 유지보수", "초기 일시 지출, 연간 유지보수", "5년 총비용 대체로 낮음, 자산 보유", "유지보수 요율, 보증·부품 공급 기간"),
    ("리스·렌탈", "월 납입, 만기 반납·인수", "초기 부담 작음, 교체 용이", "금리·중도 해지 조건, 인수 가격"),
    ("구독(장비 + SW + AS)", "월 요금, 약정 기간", "가동률 보장·정지 기간 감액 계약 가능", "가동률 보장, 해지·철수 조건"),
    ("건당 과금", "배송 건수 비례", "효과와 지출 연동", "제공 여부, 최저 요금"),
]

HARD = [
    ("기술", "장치→로봇 무인 인계 사례 부재", "출고 장치에서 로봇으로 사람 없이 넘기는 상용 사례 미확인(전 방안). 완전 자동의 핵심", "1단계 사람 적재, 2단계 건당 1회 수작업 허용, 인계는 방안 2 설계·운영 중 로봇과 시험으로 별도 해결"),
    ("기술", "의료 키팅용 기성품 부재", "기성 자판기·불출기는 결제 후 단품 배출 구조, 품목 형상·크기 상이", "개조 범위 명세, 실물 배출 시험, 부적합 품목은 수동 유지"),
    ("기술", "창고·로봇실 공간 제약", "도면 확정·벽체 공사 완료, 창고·로봇실 약 5.7 m²에 출고 장치 2대·로봇 대기·서버 랙, 별도 창고 없음", "출고 장치 대당 약 1.25 × 0.9 m 이내, 로봇 1대 + 묶음 배송, 보충 재고 보관 위치 확보, 시술실 인계는 문 앞"),
    ("일정", "개원 시점 자동화 불가", "설계·제작·인증 기간상 개원은 수동 운영", "기성 로봇으로 1단계 운반 5/24 선개시, 2단계 자동 출고 방안 1 범위 6/7·방안 3 범위 7/12"),
    ("일정", "연휴·춘절로 2월 작업 감소", "설 연휴 2/6~2/9, 중국 춘절 공식 2/5~2/13·공장 휴무 1월 말~2월 말", "방안 3 해외 질의 12/16 착수·샘플 춘절 전 출하 조건, 방안 1 데모·로봇 현장 시운전 설 연휴 후 배치"),
    ("일정", "3개 방안 동시 진행", "개원 대응과 3개 방안 개념 설계·선정·제작, 로봇 도입 동시 진행", "방안별 설계 인력 배치, 개념 확정·선정 시점 분산, 공통 인터페이스·공통 비용 항목으로 통합 관리"),
    ("비용·운영", "현 시점 비용 산정 불가", "설계 미완료, 적용 범위·예산 상한·효과 실측 부재", "공통 비용 항목 선확정, 비용 상한 1차안(1/22) → 확정·방안별 배분(3/12)"),
    ("비용·운영", "로봇 선도입 효과 불확실", "1단계는 키팅·적재가 사람 몫, 운반 거리(시술실 편도 평균 약 13 m, 최대 약 24 m)가 짧아 적재·호출 단계 추가로 효과 작을 수 있음, 로봇 임대·유지비 5월부터 발생", "개원 실측(운반·인수 시간, 키팅 시간·오류)·현장 시운전으로 3/5 적용 안에서 로봇 운반 범위 결정, 효과 미달 시 2단계 개시까지 범위 축소"),
    ("비용·운영", "방안 1·3 동시 도입", "출고 장치 2종 구매·설치·연동, 운영·예비 부품 이원화", "비용 상한 방안별 배분, 방안별 적용 범위 분담, OS 연동·로봇 제어 공통 개발 후 재사용, 로봇 1종"),
    ("비용·운영", "로봇 운영 초기와 장치 시범 겹침", "1단계 개시(5/24) 직후 2주가 방안 1 장치 시범(5/24~6/4)과 겹침, 원내 인력 적응 부담", "로봇 시범 5/6~5/21로 선안정화, 장치 시범은 방안 1 범위 한정·지원 인력 상주, 문제 시 장치 시범 1~2주 연장"),
    ("규제·공급", "인증·규제 미확인", "수입품 전기안전·전파 인증 기간(통관 전제), 의료기기 해당 여부, 전문의약품·마약류 보관·운반 기준", "샘플로 인증 선착수(3/22), 시험기관 견적 선확보, 해당 품목 자동 출고·로봇 운반 제외, 로봇 잠금 칸·수취 확인, 규제 자문"),
    ("규제·공급", "공급·AS 중단 위험", "단종, 해외 AS 지연, 제작사 의존", "계약에 부품 공급 기간·고장 대응 시간·철수 통지 명시, 원내 예비 부품, 한 방안 중단 시 다른 방안이 범위 인수"),
]

# 진행 계획: (묶음 이름, 묶음 보조 표기, [(업무, 이름, [(시작, 끝, 종류, 글)])]). 막대 색은 업무 색
# 종류: "" 진행, run 자동화 가동, man 수동 운영, cond 조건부
GANTT = [
    ("공통: 설계 기반·적용 안·로봇·연동", "1단계 로봇 운반 5/24(전 범위)", [
        (1, "확정 도면 대조·마감 반영", [(D(2026, 12, 16), D(2026, 12, 20), "", "")]),
        (1, "공통 인터페이스·공통 비용 항목", [(D(2026, 12, 16), D(2027, 1, 8), "", "")]),
        (1, "제어·연동 구조 설계", [(D(2027, 1, 4), D(2027, 1, 29), "", "")]),
        (4, "단계적 적용 안·로봇 운반 범위", [(D(2027, 1, 18), D(2027, 3, 5), "", "")]),
        (2, "계약 조건 설계", [(D(2027, 1, 18), D(2027, 3, 12), "", "")]),
        (2, "로봇 비교·시운전·선정·계약", [(D(2027, 2, 15), D(2027, 3, 12), "", "시운전"), (D(2027, 3, 15), D(2027, 3, 19), "", "계약")]),
        (3, "OS 연동·로봇 제어 공통 개발", [(D(2027, 3, 15), D(2027, 3, 26), "", "설계"), (D(2027, 3, 29), D(2027, 6, 18), "", "개발")]),
        (4, "로봇 납품·설정 → 시범 → 1단계", [(D(2027, 4, 5), D(2027, 4, 16), "", "납품"), (D(2027, 4, 19), D(2027, 4, 30), "", "설정"), (D(2027, 5, 6), D(2027, 5, 21), "cond", "시범"), (D(2027, 5, 24), T1, "run", "1단계 로봇 운반(전 범위)")]),
    ]),
    ("공통: 비용 및 가격 모델", "", [
        (5, "효과 지표·비용 상한 1차안", [(D(2027, 1, 4), D(2027, 1, 22), "", "")]),
        (5, "개원 운영 실측(안정화 기간 제외)", [(D(2027, 1, 25), D(2027, 2, 26), "", "")]),
        (5, "가격 모델·상한 확정·방안별 배분", [(D(2027, 2, 1), D(2027, 3, 12), "", "")]),
        (5, "3단계 비용 재확인", [(D(2027, 8, 17), D(2027, 9, 17), "", "")]),
    ]),
    ("방안 1 기존 제품 소폭 커스텀", "선정 3/15, 2단계 6/7, 자동 호출 연동 7/12", [
        (2, "국내 질의·데모 시험·선정·계약", [(D(2026, 12, 22), D(2027, 1, 15), "", "질의"), (D(2027, 2, 15), D(2027, 2, 26), "", "데모"), (D(2027, 3, 15), D(2027, 3, 19), "", "계약")]),
        (1, "배출구·도킹 개조 개념 설계", [(D(2026, 12, 21), D(2027, 1, 22), "", "")]),
        (3, "개조 상세 설계·제작·설치", [(D(2027, 3, 15), D(2027, 3, 26), "", "설계"), (D(2027, 3, 29), D(2027, 5, 7), "", "제작·공장 인수"), (D(2027, 5, 10), D(2027, 5, 21), "", "설치")]),
        (3, "출고 장치 연동 개발", [(D(2027, 3, 29), D(2027, 5, 7), "", "")]),
        (4, "운영 구조·교육(로봇·방안 1 범위)", [(D(2027, 3, 29), D(2027, 5, 21), "", "")]),
        (4, "로봇 도킹 연동·통합 시험", [(D(2027, 5, 24), D(2027, 7, 9), "", "")]),
        (4, "키팅 수작업 → 장치 시범 → 2단계", [(D(2027, 1, 15), D(2027, 5, 21), "man", "키팅 수작업"), (D(2027, 5, 24), D(2027, 6, 4), "cond", "시범"), (D(2027, 6, 7), D(2027, 7, 9), "run", "2단계"), (D(2027, 7, 12), T1, "run", "자동 호출 연동")]),
    ]),
    ("방안 2 독자 설계·제작", "3단계 11월~(시제품 판정 통과 시)", [
        (1, "구조 개념 설계(사물함·자판기형)", [(D(2026, 12, 16), D(2027, 2, 5), "", "")]),
        (1, "기본 설계", [(D(2027, 2, 10), D(2027, 4, 2), "", "")]),
        (2, "제작사·부품 공급처 선정", [(D(2027, 2, 15), D(2027, 4, 2), "", "")]),
        (3, "시제품 1호·시험·판정", [(D(2027, 4, 5), D(2027, 6, 25), "", "시제품 1호"), (D(2027, 6, 28), D(2027, 7, 23), "", "시험")]),
        (3, "2호·인증·현장 설치", [(D(2027, 7, 26), D(2027, 10, 15), "cond", "판정 통과 시")]),
        (4, "3단계 시범·개시", [(D(2027, 10, 18), D(2027, 10, 29), "cond", "시범"), (D(2027, 11, 1), T1, "cond", "3단계")]),
    ]),
    ("방안 3 중국 제품 + 인증", "선정 3/19, 2단계 7/12, 자동 호출 연동 8/17", [
        (2, "해외 질의·샘플 주문·출하", [(D(2026, 12, 16), D(2027, 1, 5), "", "질의"), (D(2027, 1, 6), D(2027, 1, 29), "", "출하"), (D(2027, 2, 1), D(2027, 2, 26), "cond", "춘절 지연 시")]),
        (1, "인증 경로·시험기관 상담·설치 요건", [(D(2027, 1, 4), D(2027, 1, 29), "", "")]),
        (2, "샘플 시험·선정·해외 계약", [(D(2027, 3, 2), D(2027, 3, 12), "", "시험"), (D(2027, 3, 22), D(2027, 3, 31), "", "계약")]),
        (3, "국내 인증 취득", [(D(2027, 3, 22), D(2027, 6, 4), "", "")]),
        (3, "양산·운송·통관·직접 설치", [(D(2027, 4, 5), D(2027, 5, 21), "", "양산"), (D(2027, 5, 24), D(2027, 6, 11), "", "통관"), (D(2027, 6, 14), D(2027, 6, 25), "", "설치")]),
        (3, "출고 장치 연동(공통 모듈 재사용)", [(D(2027, 3, 22), D(2027, 4, 16), "", "명세"), (D(2027, 4, 19), D(2027, 6, 11), "", "개발")]),
        (4, "운영 절차·교육(방안 3 범위)", [(D(2027, 6, 1), D(2027, 6, 25), "", "")]),
        (4, "로봇 도킹 연동·통합 시험", [(D(2027, 6, 28), D(2027, 8, 13), "", "")]),
        (4, "키팅 수작업 → 장치 시범 → 2단계", [(D(2027, 1, 15), D(2027, 6, 25), "man", "키팅 수작업"), (D(2027, 6, 28), D(2027, 7, 9), "cond", "시범"), (D(2027, 7, 12), D(2027, 8, 13), "run", "2단계"), (D(2027, 8, 17), T1, "run", "자동 호출 연동")]),
    ]),
]

# 일정 고려 요소: 요소, 영향, 일정 반영
REVIEW = [
    ("연말연시(12/25, 1/1)", "국내 공급사 회신 지연", "방안 1 국내 질의 12/22, 회신 마감 1/15, 보완 ~1/29"),
    ("개원(1월 중순 목표, 1/15 가정) 준비·초기 안정화", "원내 인력 개원 대응 집중, 개원 첫 주 운영 기록 비대표", "개원 주간 결정 미배치, 실측 1/25 착수(개원일 확정 시 이동)"),
    ("설 연휴(2/6~2/9)", "2월 근무일 2일 감소, 휴진 시 실측 공백", "실측 기간 2/26까지, 방안 1 데모·로봇 현장 시운전 2/15 이후, 방안 2 기본 설계 2/10 착수"),
    ("중국 춘절(공식 2/5~2/13, 공장 휴무 1월 말~2월 말)", "방안 3 샘플 출하·제작 지연", "해외 질의 12/16 착수, 샘플 주문 1/5(춘절 전 출하 조건), 미출하 시 3월 초 도착 → 샘플 시험 3/2~3/12"),
    ("방안별 개념 설계 선행 조건", "방안 1 공급사 개조 수용 회신, 방안 3 인증 경로·시험기관 상담, 방안 2 독자 구조·인계 방식 설계", "개념 확정 방안 1 1/22, 방안 3 1/29, 방안 2 2/5"),
    ("로봇·방안별 독립 선정·계약", "선정 기준은 공통, 시험 자료 확보 시점 상이(데모 2/26, 로봇 시운전·샘플 3/12), 해외 계약은 무역 조건·인증 책임 협상", "선정 기준 확정 3/12 → 로봇·방안 1 선정 3/15·계약 3/19, 방안 3 선정 3/19·계약 3/31"),
    ("로봇 먼저 도입", "상용 로봇은 국내 단기 납품(약 4주), 출고 장치 설계·인증과 무관하게 운반 가능, 지도 작성·경로 설정·시범 운영 필요", "계약 3/19 → 납품 ~4/16 → 지도 작성·경로·호출 설정 4/19~4/30 → 시범 5/6~5/21 → 1단계 5/24"),
    ("개조 설계(방안 1)", "개조 상세 설계·공급사 승인 전 제작 불가", "개념 확정·데모 결과 기반 선정 직후 상세 설계 3/15~3/26(직접) → 제작 3/29"),
    ("인증·통관(방안 3)", "전기안전·전파 인증 완료 후 통관, 시험 처리 기간(시험기관 안내 접수 후 45일 이내), 공장심사 시 추가", "샘플로 3/22 인증 착수, 6/4 완료 목표, 통관 6/11"),
    ("시범 운영 2주", "현장 시험만으로는 운영 절차·교육 검증 부족", "단계 개시 = 시범 2주 후(로봇 5/6~5/21 → 5/24, 장치 방안 1 5/24~6/4 → 6/7, 방안 3 6/28~7/9 → 7/12)"),
    ("제어·연동(OS·출고 장치·로봇)", "공급사 통신 규격·API 확정 후 상세 설계 가능, OS 측 개발 병행 필요, 출고 장치 2종 연동", "1단계는 로봇 단독 운영(연동 불필요), 방안 1 기준 공통 모듈 선개발(명세 확정 3/26), 방안 3은 출고 장치 부분만 추가(명세 확정 4/16)"),
    ("로봇 도킹·자동 호출 연동", "도킹 연동·통합 시험은 출고 장치 설치 후 가능", "운영 중 로봇으로 도킹 연동 방안 1 5/24~7/9·방안 3 6/28~8/13, 자동 호출 연동 = 2단계 개시 + 5주(7/12, 8/17)"),
    ("방안 2 시제품 제작 기간", "1대 맞춤 제작: 상세 설계·부품 조달·조립·펌웨어(추정 12주)", "기본 설계 2/10~4/2, 시제품 1호 4/5~6/25, 판정 7/23, 3단계 11월~"),
    ("투입 인력", "12~3월 3개 방안 개념 설계·선정 동시 진행, 4~8월 로봇 설정·시범과 방안 1·3 제작·연동 동시 진행", "역할별 월 부하 1.0명분 이내로 인력 투입(총괄 측 {{PPL}}, {{PEAKROLE}})"),
    ("공휴일(3/1, 5/3, 5/5, 5/13, 7/19, 8/16, 9/14~16 등)", "근무일 감소", "착수일·결정일 근무일 배치"),
]


def months():
    out, m = [], D(2027, 1, 1)
    while m <= T1:
        out.append(m)
        m = D(m.year + (m.month == 12), m.month % 12 + 1, 1)
    return out


DAY = 100 / TOTAL
SELX = pct(SEL) + DAY  # 선정일 끝


def axis():
    ms = months()
    grid = "".join(f'<i class="vl" style="left:{pct(d):.2f}%"></i>' for d in ms)
    band = f'<i class="pre" style="width:{SELX:.2f}%"></i><i class="sel" style="left:{SELX:.2f}%"></i>'
    head = '<span class="mo" style="left:0">12월</span>' + "".join(
        f'<span class="mo" style="left:{pct(d):.2f}%">{d.month}월</span>' for d in ms)
    head += f'<span class="selab" style="left:{SELX:.2f}%">{md(SEL)} 선정 기준 확정</span>'
    return grid, band, head


def last_day(when):
    return when[1] if isinstance(when, tuple) else when


def decision_map():
    grid, band, head = axis()
    rows = [f'<div class="mr mh"><div class="ml"></div><div class="mt">{head}</div></div>']
    for key, name, sub in TRACKS:
        marks = ""
        items = [d for d in DEC if d[8] == key]
        # 범위 먼저, 점은 위에. 표시 색은 업무 색
        for n, when, lab, short, *_r, pos, _k in items:
            if isinstance(when, tuple):
                a, b = pct(when[0]), pct(when[1]) + DAY
                marks += f'<i class="rng" style="--c:var(--s{n});left:{a:.2f}%;width:{b - a:.2f}%"></i>'
        for n, when, lab, short, *_r, pos, _k in items:
            if isinstance(when, tuple):
                c = (pct(when[0]) + pct(when[1]) + DAY) / 2
            else:
                c = pct(when) + DAY / 2
                marks += f'<i class="dm{" f" if when <= SEL else ""}" style="--c:var(--s{n});left:{c:.2f}%"></i>'
            al = " l" if c < 7 else (" r" if c > 93 else "")
            marks += f'<span class="lab {pos}{al}" style="left:{c:.2f}%"><b>{e(lab)}</b>{e(short)}</span>'
        rows.append(f'<div class="mr"><div class="ml"><span>{e(name)}<small>{e(sub)}</small></span></div>'
                    f'<div class="mt">{grid}{band}<i class="axl"></i>{marks}</div></div>')
    return "".join(rows)


def text_px(txt):
    return sum(13 if ord(ch) > 0x2000 else (4 if ch in " ·" else 7.5) for ch in txt)


PXPCT = 7.7  # 진행 계획 막대 영역 최소 폭(약 770px)의 1%


def gantt():
    grid, band, head = axis()
    rows = [f'<div class="gr gh"><div class="gl"></div><div class="gt">{head}</div></div>']
    for title, note, items in GANTT:
        gn = f'<span class="gn" style="left:{SELX:.2f}%">{e(note)}</span>' if note else ""
        rows.append(f'<div class="gr gg"><div class="gl">{e(title)}</div><div class="gt">{grid}{band}{gn}</div></div>')
        for n, name, bars in items:
            s0, t9 = bars[0][0], bars[-1][1]
            when = f"{md(s0)}~" if t9 == T1 else f"{md(s0)}~{md(t9)}"
            bs = ""
            for s, t, kind, txt in bars:
                left, width = pct(s), pct(t) - pct(s) + DAY - 0.2
                room, need = width * PXPCT, text_px(txt)
                if not txt or room >= need + 12:
                    bs += f'<b class="bar {kind}" style="left:{left:.2f}%;width:{width:.2f}%">{e(txt)}</b>'
                elif room >= need - 4:  # 좁은 막대: 여백 없이 가운데
                    bs += f'<b class="bar t {kind}" style="left:{left:.2f}%;width:{width:.2f}%">{e(txt)}</b>'
                else:  # 매우 좁은 막대: 이름표를 막대 오른쪽에
                    bs += (f'<b class="bar {kind}" style="left:{left:.2f}%;width:{width:.2f}%"></b>'
                           f'<span class="bt" style="left:{left + width + 0.3:.2f}%">{e(txt)}</span>')
            rows.append(f'<div class="gr" style="--c:var(--s{n})"><div class="gl"><span>{e(name)}</span><small>{when}</small></div>'
                        f'<div class="gt">{grid}{band}{bs}</div></div>')
    return "".join(rows)


def table(head, rows, cls="stack"):
    th = "".join(f"<th>{e(h)}</th>" for h in head)
    body = "".join(
        "<tr>" + "".join(f'<td data-l="{e(h)}">{c}</td>' for h, c in zip(head, r)) + "</tr>" for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def overview():
    out = []
    for n, period, decide, tag in OVER:
        t = f'<p class="tag">{e(tag)}</p>' if tag else '<p class="tag no">방안별 선정 후</p>'
        out.append(f'<li style="--c:var(--s{n})"><h3>{sw(n)}{e(STREAMS[n - 1])}</h3>{t}'
                   f'<dl><dt>기간</dt><dd>{e(period)}</dd><dt>핵심 결정</dt><dd>{e(decide)}</dd></dl></li>')
    return "".join(out)


def work_blocks():
    out = []
    for n, name in enumerate(STREAMS, 1):
        period, decide, items = WORK[n]
        lis = "".join(f"<li>{e(x)}</li>" for x in items)
        extra = ""
        if n == 1:
            extra = "<h4>3개 방안</h4>" + table(
                ["방안", "구성", "장점", "관건", "개념 확정·선정", "단계 개시(추정)"],
                [(f"<b>{e(a)}</b><br>{e(b)}", e(c), e(d), e(f), e(g), e(h)) for a, b, c, d, f, g, h in OPTS])
        if n == 4:
            extra = "<h4>단계 구성</h4>" + table(
                ["단계", "자동 범위", "사람 몫", "개시(추정)", "완료·전환 조건"],
                [(f"<b>{a}단계 {e(b)}</b>", e(c), e(d), e(f), e(g)) for a, b, c, d, f, g in PHASES])
        if n == 5:
            ceil = "".join(f'<li><b>{e(a)}</b><span>{e(b)}</span></li>' for a, b in CEIL)
            extra = (f'<h4>비용 상한 산정</h4><ol class="ceil">{ceil}</ol>'
                     '<p class="when"><b>1/22</b>1차안(운영 가정 기준) → 방안별 개념 확정 입력'
                     '<b>3/12</b>확정(개원 4주 실측 반영) → 협력사 선정 기준</p>'
                     "<h4>가격 모델(지불 방식) 비교: 5년 총비용 환산</h4>"
                     + table(["가격 모델", "지출 형태", "장점", "확인 사항"],
                             [(f"<b>{e(a)}</b>", e(b), e(c), e(d)) for a, b, c, d in PRICE]))
        tag = next(t for m, _p, _d, t in OVER if m == n)
        flag = f'<p class="tag">{e(tag)}</p>' if tag else ""
        out.append(
            f'<article class="ws" id="w{n}" style="--c:var(--s{n})"><header><h3>{sw(n)}{e(name)}</h3>{flag}'
            f'<dl><dt>기간</dt><dd>{e(period)}</dd><dt>핵심 결정</dt><dd>{e(decide)}</dd></dl></header>'
            f'<div class="wb"><ul class="bl">{lis}</ul>{extra}</div></article>')
    return "".join(out)


def decision_tables():
    out = []
    for key, name, sub in TRACKS:
        rows = []
        for n, when, lab, short, what, crit, inp, pos, k in DEC:
            if k != key:
                continue
            f = " f" if last_day(when) <= SEL else ""
            rows.append((f'<i class="dm{f}" style="--c:var(--s{n})"></i><b>{e(lab)}</b><small class="ds">{e(STREAMS[n - 1])}</small>',
                         e(what), e(crit), e(inp)))
        out.append(f'<div class="dblk"><h3 class="dt">{e(name)}<small>{e(sub)}</small></h3>'
                   + table(["시점·업무", "결정 사항", "판단 기준", "필요 입력"], rows, "stack dec") + "</div>")
    return "".join(out)


def sched_table():
    head = ["구분", "방안 1 기존 제품 소폭 커스텀", "방안 2 독자 설계·제작", "방안 3 중국 제품 + 인증"]
    return table(head, [(f"<b>{e(a)}</b>", e(b), e(c), e(d)) for a, b, c, d in SCHED], "stack sch")


def robot_steps():
    return "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in ROBOT)


def hard_cards():
    groups = []
    for g in ["기술", "일정", "비용·운영", "규제·공급"]:
        cards = "".join(
            f'<li><h4>{e(t)}</h4><p><b>현황</b><span>{e(a)}</span></p><p><b>대응</b><span>{e(b)}</span></p></li>'
            for gg, t, a, b in HARD if gg == g)
        groups.append(f'<div class="hg"><h3>{e(g)}</h3><ul>{cards}</ul></div>')
    return "".join(groups)


def review_tables():
    a = table(["고려 요소", "영향", "일정 반영"], [(f"<b>{e(x)}</b>", e(y), e(z)) for x, y, z in REVIEW], "stack rv")
    return a


def stream_legend():
    return "".join(f"<span>{sw(n)}{e(s)}</span>" for n, s in enumerate(STREAMS, 1))


def build():
    npre = sum(1 for d in DEC if last_day(d[1]) <= SEL)
    html = TEMPLATE
    for k, v in {
        "{{AS_OF}}": f"{AS_OF.year}-{AS_OF.month:02d}-{AS_OF.day:02d}",
        "{{FACTS}}": "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in FACTS),
        "{{FIGS}}": "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span><small>{e(c)}</small></li>" for a, b, c in FIGS),
        "{{MAP}}": decision_map(),
        "{{NDEC}}": str(len(DEC)),
        "{{NPRE}}": str(npre),
        "{{GOAL}}": "".join(f"<li><b>{e(a)}</b><span>{e(w)}</span><small>{e(t)}</small></li>" for a, w, t in GOAL),
        "{{OVER}}": overview(),
        "{{WORK}}": work_blocks(),
        "{{HARD}}": hard_cards(),
        "{{DECT}}": decision_tables(),
        "{{GANTT}}": gantt(),
        "{{SCHED}}": sched_table(),
        "{{ROBOT}}": robot_steps(),
        "{{SLEG}}": stream_legend(),
        "{{REVIEW}}": review_tables(),
        "{{NHARD}}": str(len(HARD)),
        "{{SELD}}": md(SEL),
        "{{PPL}}": PPL,
        "{{PEAKROLE}}": PEAKROLE,
    }.items():
        html = html.replace(k, v)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(OUT, len(html), f"결정 {len(DEC)}건, {md(SEL)} 전 {npre}건")


TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>배송 자동화 작업 계획 요약 v5</title>
<meta name="claude:search" content="의원 물품 배송 자동화 작업 계획 요약 v5(개조식, 외부 공유용). 1단계 로봇 운반 5/24 전 범위(사람이 키팅·적재·목적지 지정), 2단계 자동 출고 방안 1 범위 6/7·방안 3 범위 7/12, 자동 호출 연동 7/12·8/17, 3단계 완전 자동 방안 2 11월~. 선정 기준 3/12 확정 후 로봇·방안 1 3/15, 방안 3 3/19 선정. 공통·비용·방안별 의사결정 지도, 1단계 로봇 운반 일정, 방안별 주요 일정 표, 방안별로 묶은 진행 계획표(업무 색), 일정 고려 요소, 5개 업무. 흰 바탕, 세리프 제목, A4 가로 PDF.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Libre+Caslon+Text:wght@400;700&family=Noto+Serif+KR:wght@600;700&family=Inter:wght@400;600;700&family=Noto+Sans+KR:wght@400;500;700&display=swap">
<style>
:root{color-scheme:light dark;
--bg:light-dark(#fff,#0d1416);--ink:light-dark(#14161a,#e6ecec);--mute:light-dark(#596068,#9aa7a9);--rule:light-dark(#d9dde0,#29373a);--soft:light-dark(#f4f6f7,#132022);--band:light-dark(#e8ecef,#1a2b2e);--teal:light-dark(#0b5d63,#5cb7bc);
--s1:light-dark(#257de0,#338ced);--s2:light-dark(#f47230,#e76624);--s3:light-dark(#00b894,#00a888);--s4:light-dark(#f2a600,#d28e05);--s5:light-dark(#ee7fac,#e24d8b);
--hd:"Libre Caslon Text","Noto Serif KR",serif}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:60px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,"Noto Sans KR",sans-serif;word-break:keep-all;overflow-wrap:anywhere;overflow-x:clip}
.band{padding-block:clamp(28px,4vw,56px);padding-inline:max(5vw,16px)}
.in{max-width:1240px;margin:0 auto}
h1,h2,h3{font-family:var(--hd);font-weight:700;line-height:1.2;margin:0}
h1{font-size:clamp(32px,4.6vw,50px);line-height:1.1}
h2{font-size:clamp(24px,3vw,32px);margin-bottom:18px}
h3{font-size:20px}
h4{font-size:15.5px;margin:22px 0 8px}
ul,ol{margin:0;padding:0;list-style:none}
.sw{display:inline-block;flex:none;width:14px;height:14px;border-radius:3px;background:var(--c);margin-right:8px;vertical-align:-1px}
.top{border-top:6px solid var(--ink)}
.kick{font-weight:600;font-size:14px;color:var(--mute);margin:0 0 10px}
.facts{margin:22px 0 0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 36px;border-top:1px solid var(--rule)}
.facts li{display:grid;grid-template-columns:10.5rem minmax(0,1fr);gap:14px;font-size:17px;padding:9px 0;border-bottom:1px solid var(--rule)}
.facts b{font-weight:700}
.figs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0 18px;margin:28px 0 0}
.figs li{padding:12px 0 0;border-top:2px solid var(--ink)}
.figs b{display:block;font-family:var(--hd);font-size:clamp(28px,3.4vw,40px);line-height:1.1}
.figs span{display:block;font-weight:700;margin-top:6px}
.figs small{display:block;color:var(--mute);font-size:14px}
.maph{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:6px 20px;margin:38px 0 10px}
.maph h2{font-size:22px;margin:0}
.lg{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13.5px;color:var(--mute)}
.lg span{display:inline-flex;align-items:center;gap:6px}
.lg .sw{margin-right:0}
.lg .dm{position:static;transform:rotate(45deg);margin:0 3px;--c:var(--ink)}
.lg i.b{display:inline-block;width:24px;height:12px;border-radius:3px;--c:var(--mute)}
.tw,.mw,.gw{overflow-x:auto}
.mapin,.gin{min-width:1040px}
.mr{display:grid;grid-template-columns:11.5rem minmax(0,1fr)}
.ml{display:flex;align-items:center;font-weight:700;font-size:15px;line-height:1.25;padding-right:10px;border-bottom:1px solid var(--rule)}
.mt{position:relative;height:76px;border-bottom:1px solid var(--rule)}
.mh .mt{height:46px;border-bottom:2px solid var(--ink)}.mh .ml{border-bottom:2px solid var(--ink)}
.mo{position:absolute;bottom:5px;font-size:13px;font-weight:700;padding-left:5px}
.selab{position:absolute;top:0;font-size:13px;font-weight:700;padding-left:6px;white-space:nowrap}
.vl{position:absolute;top:0;bottom:0;width:1px;background:var(--rule)}
.pre{position:absolute;top:0;bottom:0;left:0;background:var(--band)}
.sel{position:absolute;top:0;bottom:0;width:0;border-left:2px solid var(--ink)}
.axl{position:absolute;left:0;right:0;top:50%;height:1px;background:color-mix(in srgb,var(--c) 45%,transparent)}
.dm{position:absolute;top:50%;width:14px;height:14px;border:2.5px solid var(--c);background:var(--bg);transform:translate(-50%,-50%) rotate(45deg);z-index:2}
.dm.f{background:var(--c)}
.rng{position:absolute;top:50%;height:10px;transform:translateY(-50%);border:2.5px solid var(--c);background:var(--bg);border-radius:5px;z-index:1}
.ml small{display:block;font-weight:400;font-size:13px;color:var(--mute);margin-top:2px}
.lab{position:absolute;transform:translateX(-50%);font-size:13px;line-height:1.25;text-align:center;white-space:nowrap;z-index:3}
.lab b{margin-right:5px}
.lab.u{bottom:calc(50% + 11px)}.lab.d{top:calc(50% + 11px)}
.lab.l{transform:translateX(-8px);text-align:left}.lab.r{transform:translateX(calc(-100% + 8px));text-align:right}
.toc{position:sticky;top:0;z-index:5;background:var(--bg);border-block:1px solid var(--rule);padding-inline:max(5vw,16px)}
.scroll{display:flex;gap:4px;overflow-x:auto;padding-block:6px;max-width:1240px;margin:0 auto}
.scroll a{flex:none;color:inherit;text-decoration:none;font-size:14px;font-weight:600;padding:8px 12px;border-radius:6px}
.scroll a:hover,.scroll a:focus-visible{background:var(--soft)}
.alt{background:var(--soft)}
.goal{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.goal li{position:relative;padding:18px 20px;background:var(--bg);border:1px solid var(--rule);border-radius:8px}
.goal li:not(:last-child)::after{content:"→";position:absolute;right:-16px;top:50%;transform:translateY(-50%);font-size:20px;font-weight:700;z-index:1}
.goal b{display:block;font-family:var(--hd);font-size:22px}
.goal span{display:block;font-size:14px;font-weight:700;color:var(--mute);margin-top:2px}
.goal small{display:block;font-size:15.5px;margin-top:6px}
.h3s{font-size:21px;margin:34px 0 12px}
.over{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px}
.over li{padding:16px;background:var(--bg);border:1px solid var(--rule);border-radius:8px}
.over h3{display:flex;align-items:center;font-size:17.5px;line-height:1.3;min-height:2.6em}
.over dl{margin:8px 0 0;font-size:14.5px}
.over dt,.ws dt{font-weight:700;color:var(--mute);font-size:13px;margin-top:8px}
.over dd,.ws dd{margin:0}
.tag{display:inline-block;margin:6px 0 0;padding:3px 9px;border-radius:4px;background:var(--ink);color:var(--bg);font-size:13px;font-weight:700}
.tag.no{background:transparent;color:var(--mute);box-shadow:inset 0 0 0 1px var(--rule)}
.call{margin:16px 0 0;padding:14px 18px;border:2px solid var(--ink);border-radius:8px;font-size:16px}
.call b{font-weight:700}
.ws{display:grid;grid-template-columns:minmax(0,17rem) minmax(0,1fr);gap:28px;padding:28px 0;border-top:1px solid var(--rule)}
.ws:first-of-type{border-top:0;padding-top:0}
.ws h3{display:flex;align-items:center;font-size:23px;margin:0}
.ws h3 .sw{width:18px;height:18px}
.ws dl{margin:6px 0 0;font-size:14.5px}
.bl li{position:relative;padding:7px 0 7px 20px;border-bottom:1px solid var(--rule)}
.bl li:first-child{padding-top:0}
.bl li::before{content:"";position:absolute;left:2px;top:16px;width:8px;height:8px;background:var(--c);border-radius:2px}
.bl li:first-child::before{top:9px}
table{border-collapse:collapse;width:100%;font-size:14.5px}
th{text-align:left;font-size:13px;color:var(--mute);font-weight:700;padding:8px 12px 6px 0;border-bottom:2px solid var(--ink)}
td{padding:9px 12px 9px 0;border-bottom:1px solid var(--rule);vertical-align:top}
.ceil{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.ceil li{position:relative;padding:12px 14px;border:1px solid var(--rule);border-radius:8px}
.ceil li:last-child{border:2.5px solid var(--c)}
.ceil b{display:block;font-size:15px}.ceil span{font-size:14px;color:var(--mute)}
.when{margin:12px 0 0;font-size:14.5px}.when b{margin:0 6px 0 14px;padding:1px 7px;border-radius:4px;background:var(--ink);color:var(--bg);font-size:13px}.when b:first-child{margin-left:0}
.hgs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:26px 36px}
.hg h3{font-size:19px;padding-bottom:6px;border-bottom:2px solid var(--ink)}
.hg li{padding:12px 0;border-bottom:1px solid var(--rule)}
.hg h4{margin:0 0 6px;font-size:16.5px}
.hg p{margin:3px 0;font-size:14.5px;display:grid;grid-template-columns:3em minmax(0,1fr);gap:8px}
.hg p b{color:var(--mute);font-size:13px;padding-top:1px}
.dblk{margin-top:26px}.dblk:first-of-type{margin-top:0}
.dt{display:flex;align-items:baseline;flex-wrap:wrap;gap:2px 12px;font-size:19px;margin:0 0 6px}.dt small{font-family:Inter,"Noto Sans KR",sans-serif;font-size:14px;font-weight:600;color:var(--mute)}
.ds{display:block;font-size:13px;color:var(--mute);padding-left:25px}
.rst{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:0;margin:0 0 6px;counter-reset:r}
.rst li{position:relative;padding:10px 14px 10px 0;border-top:3px solid var(--s4)}
.rst li:not(:last-child)::after{content:"";position:absolute;top:-8px;right:10px;width:9px;height:9px;border-top:3px solid var(--s4);border-right:3px solid var(--s4);transform:rotate(45deg);background:transparent}
.rst b{display:block;font-size:15.5px}.rst span{display:block;font-size:14px;color:var(--mute);line-height:1.4}
.rst li:last-child b{font-family:var(--hd);font-size:18px}
.sch th:first-child{width:10rem}.sch td:not(:first-child){width:30%}
.dec{table-layout:fixed}.dec th:first-child{width:11rem}.dec th:nth-child(2){width:36%}.dec th:nth-child(3){width:30%}
.dec td:first-child{white-space:nowrap}
.dec td:first-child .dm{position:relative;display:inline-block;top:auto;transform:rotate(45deg);margin:0 10px 0 3px;width:12px;height:12px;vertical-align:-1px}
.gr{display:grid;grid-template-columns:17rem minmax(0,1fr)}
.gl{font-size:14px;line-height:1.25;padding:5px 10px 5px 0;border-bottom:1px solid var(--rule);display:flex;align-items:center;justify-content:space-between;gap:2px 8px;flex-wrap:wrap}
.gl small{color:var(--mute);font-size:13px;white-space:nowrap}
.gt{position:relative;border-bottom:1px solid var(--rule);min-height:34px}
.gh .gt{height:46px;border-bottom:2px solid var(--ink)}.gh .gl{border-bottom:2px solid var(--ink)}
.gg .gl{font-weight:700;font-size:16px;justify-content:flex-start;padding-top:16px;font-family:var(--hd)}.gg .gt{min-height:46px}
.bar{position:absolute;top:50%;transform:translateY(-50%);height:20px;border-radius:4px;font-size:13px;font-weight:600;line-height:20px;padding:0 6px;white-space:nowrap;overflow:hidden;color:var(--ink);background:var(--c)}
.bar.t{padding:0;text-align:center;overflow:visible}
.gn{position:absolute;bottom:5px;padding-left:8px;font-size:13px;font-weight:700;color:var(--mute);white-space:nowrap}
.bt{position:absolute;top:50%;transform:translateY(-50%);font-size:13px;font-weight:600;white-space:nowrap;line-height:1}
.bar.run{background:color-mix(in srgb,var(--c) 32%,var(--bg));box-shadow:inset 0 0 0 2px var(--c)}
.bar.man{background:var(--bg);box-shadow:inset 0 0 0 2px var(--c)}
.bar.cond{background:var(--bg);border:2px dashed var(--c);line-height:16px}
.lg .b.go{background:var(--c)}.lg .b.run{background:color-mix(in srgb,var(--c) 32%,var(--bg));box-shadow:inset 0 0 0 2px var(--c)}.lg .b.man{box-shadow:inset 0 0 0 2px var(--c)}.lg .b.cond{border:2px dashed var(--c)}.lg .b.pre{background:var(--band);box-shadow:inset 0 0 0 1px var(--mute)}
.note{font-size:14.5px;margin:14px 0 0}
@media screen and (max-width:900px){.rst{grid-template-columns:repeat(4,minmax(0,1fr));row-gap:10px}.facts{grid-template-columns:minmax(0,1fr);gap:0}.over{grid-template-columns:repeat(2,minmax(0,1fr))}.over h3{min-height:0}.ws{grid-template-columns:minmax(0,1fr);gap:14px}.hgs{grid-template-columns:minmax(0,1fr)}.ceil{grid-template-columns:repeat(2,minmax(0,1fr))}.figs{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}}
@media screen and (max-width:600px){.rst{grid-template-columns:repeat(2,minmax(0,1fr))}.facts li{grid-template-columns:minmax(0,1fr);gap:0}.facts{grid-template-columns:minmax(0,1fr)}.over,.goal{grid-template-columns:minmax(0,1fr)}.goal li:not(:last-child)::after{content:"↓";right:auto;left:50%;top:auto;bottom:-21px;transform:translateX(-50%)}table{font-size:14px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--rule)}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:7em;text-align:start;width:auto!important;white-space:normal!important}.stack td::before{content:attr(data-l);float:inline-start;width:6.5em;margin-inline-start:-7em;color:var(--mute);font-size:13px}}
@page{size:A4 landscape;margin:9mm 10mm}
@media print{
:root{color-scheme:light}
body{-webkit-print-color-adjust:exact;print-color-adjust:exact}
.band{padding:0}
.alt{background:none}
.toc{display:none}
#goal,#scope,#hard,#decide,#plan{break-before:page}
#plan{padding-top:18px}.dec td,.sch td,.rv td{padding:5px 10px 5px 0}.sch{break-inside:avoid}#plan h2,.h3s{break-after:avoid}
.ws:first-of-type{border-top:0;padding-top:0}
.ws header,.bl li,.hg li,tr,.mr,.gr,.goal,.over,.ceil,.dblk h3,.call{break-inside:avoid}
.dt,.ws h4{break-after:avoid}
.dblk{margin-top:16px}
.hgs{display:block;columns:2;column-gap:36px}.hg{break-inside:avoid;margin-bottom:14px}.hg li{padding:8px 0}
.ws td{padding:4px 12px 4px 0}.ws td:first-child{white-space:nowrap}.ceil li{padding:6px 10px}.ws h4{margin:12px 0 6px}.ws{padding:10px 0}.when{margin-top:8px}
.mt{height:52px}.figs b{font-size:30px}.figs li{padding-top:8px}
.facts li{padding:4px 0;font-size:15px}.figs{margin-top:18px}.maph{margin-top:24px}
.gr{grid-template-columns:20rem minmax(0,1fr)}.gl{flex-wrap:nowrap;padding-block:0;line-height:1.15}.gl span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.gt{min-height:16px}.gg .gt{min-height:20px}.gg .gl{padding-top:6px}.gn{bottom:2px;font-size:12px}.gh .gt{height:40px}
.bar{height:15px;line-height:15px;font-size:12px}.bt{font-size:12px}.bar.cond{line-height:12px}
.pb{break-before:page}
.ws{padding:14px 0;display:block}.ws header{display:grid;grid-template-columns:16rem minmax(0,1fr);gap:0 20px;align-items:start;margin-bottom:8px}.ws header dl{margin:0;display:grid;grid-template-columns:3.5em minmax(0,1fr) 5em minmax(0,1fr);gap:0 8px}.ws header dt{margin:0}.ws header .tag{grid-column:1}.bl li{padding:4px 0 4px 20px}.bl li::before{top:12px}.ws td{padding:6px 12px 6px 0}
#plan h2{margin-bottom:10px}.rst li{padding:6px 10px 6px 0}.rst{break-inside:avoid}
.mapin,.gin{min-width:0}
}
</style></head>
<body>
<main>
<header class="band top"><div class="in">
<p class="kick">작업 계획 요약 · {{AS_OF}} 기준</p>
<h1>의원 물품 배송 자동화 작업 계획</h1>
<ul class="facts">{{FACTS}}</ul>
<ul class="figs">{{FIGS}}</ul>
<div class="maph"><h2>의사결정 {{NDEC}}건: 선정 기준 확정({{SELD}}) 후 로봇·방안별 독립 선정</h2>
<div class="lg">{{SLEG}}<span><i class="dm f"></i>선정 기준 확정({{SELD}})까지 {{NPRE}}건</span><span><i class="dm"></i>이후 결정</span><span><i class="b pre"></i>선정 기준 확정 전 구간</span></div></div>
<div class="mw"><div class="mapin">{{MAP}}</div></div>
</div></header>

<nav class="toc"><div class="scroll"><a href="#goal">목표·업무 구성</a><a href="#scope">업무 범위</a><a href="#hard">주요 난관</a><a href="#decide">의사결정</a><a href="#plan">로봇·방안별 일정</a><a href="#gantt">진행 계획표</a><a href="#factors">일정 고려 요소</a></div></nav>

<section class="band alt" id="goal"><div class="in">
<h2>목표 구조: 사람은 보충만, 선별·인계·배송은 자동</h2>
<ol class="goal">{{GOAL}}</ol>
<h3 class="h3s">업무 구성: 5개 업무 병행</h3>
<ul class="over">{{OVER}}</ul>
<p class="call"><b>로봇·협력사 선정 전 확정 필요(3/12까지):</b> 방안별 개념 확정(방안 1 1/22, 방안 3 1/29, 방안 2 2/5), 단계적 적용 안·로봇 운반 범위·방안별 적용 범위(3/5), 비용 상한·방안별 배분·가격 모델(3/12). 로봇·방안별 선정(로봇·방안 1 3/15, 방안 3 3/19)의 기준과 계약 조건의 입력</p>
</div></section>

<section class="band" id="scope"><div class="in">
<h2>업무 범위: 업무별 작업과 결정</h2>
{{WORK}}
</div></section>

<section class="band alt" id="hard"><div class="in">
<h2>주요 난관: 기술·일정·비용·운영·규제 {{NHARD}}건</h2>
<div class="hgs">{{HARD}}</div>
</div></section>

<section class="band" id="decide"><div class="in">
<h2>의사결정 포인트와 시점: 공통·비용·방안별</h2>
<div class="lg" style="margin:-8px 0 18px">{{SLEG}}<span><i class="dm f"></i>선정 기준 확정({{SELD}})까지 결정</span><span><i class="dm"></i>이후 결정</span></div>
{{DECT}}
</div></section>

<section class="band alt" id="plan"><div class="in">
<h2>진행 계획: 1단계 로봇 운반 5/24, 2단계 자동 출고 방안 1 6/7·방안 3 7/12, 3단계 11월~</h2>
<h3 class="h3s" style="margin-top:0">1단계 로봇 운반(공통 로봇 1종, 전 범위): 선정에서 개시까지</h3>
<ol class="rst">{{ROBOT}}</ol>
<h3 class="h3s">방안별 주요 일정(2단계 자동 출고, 방안 1·3 독립 진행·적용 범위 분담)</h3>
{{SCHED}}
<h3 class="h3s pb" id="gantt">진행 계획표: 공통·방안별 묶음, 막대 색은 업무</h3>
<div class="lg" style="margin:-4px 0 14px">{{SLEG}}<span><i class="b go"></i>진행</span><span><i class="b run"></i>자동화 가동</span><span><i class="b man"></i>수동 운영</span><span><i class="b cond"></i>조건부</span><span><i class="b pre"></i>선정 기준 확정 전 구간</span></div>
<p class="note" style="margin:-6px 0 10px">일정은 추정치, 공급사 회신·샘플 도착·인증 기간·로봇 납품에 따라 변동. 1단계 로봇 운반은 전 범위, 2단계 자동 출고는 방안 1·3 적용 범위 분담. 한 방안 불가 시 다른 방안이 해당 범위 인수, 방안 1·3 모두 불가 시 로봇 운반 유지·키팅 수작업. 전제: 총괄 측 {{PPL}} 투입(역할별 월 부하 1.0명분 이내)</p>
<div class="gw"><div class="gin">{{GANTT}}</div></div>

<h3 class="h3s pb" id="factors">일정 고려 요소: 로봇 납품·방안별 선행 조건·계약·인증·연동 기간 반영</h3>
{{REVIEW}}
</div></section>
</main>
</body>
</html>
"""

if __name__ == "__main__":
    build()
