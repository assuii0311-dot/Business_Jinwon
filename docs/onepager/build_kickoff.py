"""배송 자동화 착수 계획(자동화 총괄 작업용): 총괄 1인 + Claude 수행 체계, 작업 단계 A~E 과업 상세,
과업별 Claude 수행 방안·한계·필요사항, 1인 수행 시 월별 총괄 부하(추정), 2주 실행 목록, 결정 사항.

python3 docs/onepager/build_kickoff.py
→ docs/html/kickoff-plan/index.html
PDF: node docs/onepager/make_pdf.js kickoff-plan

일정 기준: v5(build_brief_v5.py). 부하 산정: effort_data.py 과업별 MD × 총괄 잔여 비율(LEFT, 추정).
작성 기준: docs/writing-guide.md(개조식·명사형 종결, 메타 문장 없음, 변경 이력 없음). 의원·사람·공급사 이름 제외.
"""
from datetime import date, timedelta
from html import escape
from pathlib import Path

from effort_data import END, START, TASKS, workdays

OUT = Path(__file__).resolve().parents[1] / "html" / "kickoff-plan" / "index.html"
AS_OF = date(2026, 12, 18)
STREAMS = ["개념 설계", "협력사 선정", "제작", "단계적 적용", "비용 및 가격 모델 설계"]

# Claude와 함께 수행할 때 기존 역할 업무 중 총괄에게 남는 비율(추정). 나머지는 Claude 몫
LEFT = {"pm": 0.7, "pl": 0.25, "me": 0.5, "fw": 0.5, "ta": 0.8, "rb": 0.3}
HELPER_TA = 0.2  # 현장 보조 1명이 시험·측정·설치 보조를 맡을 때 총괄 잔여 비율(감독·판정)


def left(t, r, helper):
    if r == "sw":
        return 0.0
    if t[1].startswith("보고·회의") and r == "pm":
        return 0.4  # 팀 조율 감소, 발주자 보고는 유지
    if r == "ta":
        if t[1].startswith("개원 운영 실측"):
            return 0.1 if helper else 0.3  # 직원 자가 기록 도구
        return HELPER_TA if helper else LEFT["ta"]
    return LEFT[r]


def is2(t):
    return t[5] or t[1].startswith("방안 2")


def is3(t):
    return t[1].startswith("방안 3")


def months():
    out, m = [], date(START.year, START.month, 1)
    while m <= END:
        out.append(m)
        m = date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    return out


def mend(m):
    return date(m.year + (m.month == 12), m.month % 12 + 1, 1) - timedelta(days=1)


MS = months()
AVAIL = [workdays(max(m, START), mend(m)) for m in MS]


def load(tasks, helper=False):
    lo = [0.0] * len(MS)
    own = cl = 0.0
    for t in tasks:
        a, b, mds = t[2], t[3], t[4]
        n = workdays(a, b)
        for r, (l, h) in mds.items():
            if r == "sw":
                continue
            k = left(t, r, helper)
            own += (l + h) / 2 * k
            cl += (l + h) / 2 * (1 - k) * (0 if (helper and r == "ta") else 1)
        for i, m in enumerate(MS):
            x, y = max(a, m, START), min(b, mend(m))
            if x > y:
                continue
            f = workdays(x, y) / n
            for r, (l, h) in mds.items():
                lo[i] += f * (l + h) / 2 * left(t, r, helper)
    return [lo[i] / AVAIL[i] for i in range(len(MS))], own, cl


def gate(t):
    """권고안: 방안 2는 구조안(2/5), 방안 3은 샘플 시험(3/12)까지 진행 후 3/12에 계속 여부 결정."""
    if is2(t):
        return t[3] <= date(2027, 2, 5)
    if is3(t):
        return t[3] <= date(2027, 3, 12)
    return True


SCOPES = [
    ("v5 전체 · 총괄 1인", "로봇 + 방안 1·2·3", [t for t in TASKS], False),
    ("v5 전체 · 현장 보조 1명", "시험·측정·설치 보조 위임", [t for t in TASKS], True),
    ("권고안 · 현장 보조 1명", "로봇 + 방안 1 기본 경로, 방안 2는 구조안·방안 3은 샘플 시험까지 후 3/12 계속 여부 결정", [t for t in TASKS if gate(t)], True),
    ("로봇 + 방안 1만 · 총괄 1인", "방안 2·3 보류", [t for t in TASKS if not is2(t) and not is3(t)], False),
]
RES = [(n, s, *load(ts, h)) for n, s, ts, h in SCOPES]


def e(s):
    return escape(str(s), quote=True)


def sw(n):
    return f'<i class="sw" style="--c:var(--s{n})"></i>' if n else '<i class="sw" style="--c:var(--mute)"></i>'


KINDS = {
    "C": ("Claude 주도", "Claude가 작성·계산·개발, 총괄은 검토·확정"),
    "J": ("공동", "Claude 초안·분석 + 총괄 판단·대면·실물 확인"),
    "U": ("총괄 직접", "현장·대면·실물 시험·결정, Claude는 계획·기록·분석"),
    "X": ("외부 수행", "발주자·공급사·시험기관이 수행, 총괄·Claude는 요구·관리"),
}

# Claude 수행 범위: 작업 유형, 수행 방안, 한계, 필요사항
CAP = [
    ("조사", "웹 검색·공개 자료 조사(공급사, 사양, 가격, 인증 제도, 사례), 기존 조사 자료(도감·가격 자료·사례 기록) 갱신, 출처 표기", "로그인·자동 접속 차단 사이트(해외 B2B 거래처 페이지 등) 조회 불가, 비공개 가격·재고·납기 확인 불가, 공급사 신뢰성 실사 불가", "로그인이 필요한 자료는 총괄이 받아 저장소에 저장"),
    ("문서", "질의서·판단서·보고서·계약 조건표·절차서·교육 자료 작성, HTML·PDF·Word·슬라이드 출력, 작성 기준 적용", "법률·규제 최종 의견 불가(초안·질문 정리까지), 발주자 내부 양식 미보유", "발주자 양식, 법률·규제 검토 창구"),
    ("번역·소통 초안", "한·영·중 질의 메일·회신 번역, 공급사 문서 번역, 회신 비교표", "메일·메신저 발송, 전화, 화상 회의 참석 불가", "발신 명의·계정(총괄 또는 발주자), 회신 원문 공유"),
    ("계산·모델", "효과·비용 상한·5년 총비용·가격 모델 엑셀(수식), 민감도 분석, 공차·하중·처리 시간 간이 계산", "입력 수치 부재 시 가정치, 정밀 구조 해석(유한요소) 한계", "인건비·물량·예산 상한·견적(발주자·공급사)"),
    ("기구 설계", "파라메트릭 3D 모델 스크립트(STEP·STL 출력, 렌더로 확인), 2D 도면(DXF·PDF), 부품표·단가, 배출구·도킹 치수 검토", "화면 기반 CAD 조작 불가, 실물 맞춤·가공성 판단 한계, 제작 도면은 제작사·총괄 검토 필수", "공급사 외형도·상세 치수(DWG는 PDF·DXF로), 총괄 설계 판단"),
    ("제어·연동 SW", "연동 명세(OpenAPI), 제어 서버·모니터링 화면·장치·로봇 연동 코드, 자동 시험, 장치·로봇 가상 서버(시뮬레이터)", "현장망·실장비 직접 접근 불가(원격 연결 시 가능), 운영 서버 보안·백업 운영 책임 불가", "공급사 통신 규격·로봇 관제 API 문서·시험 계정, 실행 서버 위치, 발주자 OS 개발자"),
    ("펌웨어·전장", "펌웨어 코드 작성·빌드, 회로 구성·부품 선정 검토, 배선도 초안", "보드 기록·계측·배선 불가(원격 연결된 PC에 보드 연결 시 기록 가능), 전기안전 판정 불가", "개발 보드·부품, 총괄 실물 작업"),
    ("시험·측정", "시험 계획서·합격 기준·기록지, 직원용 기록 도구, 데이터 집계·분석·판정 보고서", "현장 관찰·측정·시험 진행 불가", "원내 기록 협조, 총괄 또는 현장 보조의 현장 진행"),
    ("일정·점검", "결정일·마감일 캘린더 등록, 주간 점검 예약 작업, 과업 보드·결정 기록 갱신", "세션 밖 자율 진행은 예약 작업 범위, 외부 발송·결정은 하지 않음", "점검 주기·시각, 캘린더 등록 승인"),
    ("현장 연결", "원내 PC를 원격 제어(Remote Control)로 연결하면 그 PC에서 로봇·출고 장치 통신 시험, 로그 수집, 펌웨어 기록 명령 실행", "PC 전원·네트워크·물리 조작 불가, 연결마다 총괄 승인 필요", "원내 PC 1대(Claude 앱, 원격 제어 설정, 작업 폴더), 원내망 접근 허가(발주자)"),
]

# 작업 단계: 키, 이름, 기간, 목표
PHASES = [
    ("A", "착수·개원 전", "12/18~1/14", "확정 도면 대조·마감 단계 요건, 국내·해외·로봇 질의 발송, OS 연동 요구사항, 공통 인터페이스·구조 설계 착수, 작업 환경 구성"),
    ("B", "개원·실측·개념 확정", "1/15~3/12", "개원 실측, 방안별 개념 확정(1/22·1/29·2/5), 데모·샘플·로봇 시운전, 적용 안(3/5), 비용 상한·배분(3/12)"),
    ("C", "선정·계약·제작·로봇 도입", "3/15~5/21", "로봇·방안 1 선정 3/15, 방안 3 3/19, 상세 설계, 제작·인증, 연동 개발, 로봇 납품·시범"),
    ("D", "운영 개시·연동", "5/24~8/17", "1단계 로봇 운반 5/24, 2단계 자동 출고 6/7·7/12, 자동 호출 연동 7/12·8/17, 방안 2 시제품 판정 7/23"),
    ("E", "안정화·3단계", "8/18~11/30", "효과 측정·운영 안정화, 3단계 선정 9/17, 방안 2 2호·설치(조건부), 3단계 11월~"),
]

# 과업: 단계, 업무, 이름, 기간, 구분, 산출물, Claude 수행, 한계, 필요사항
T = [
    ("A", 0, "작업 환경 구성", "12/18~12/22", "C", "프로젝트 상태 기록(CLAUDE.md), 과업 보드, 결정 기록, 공급사 연락 기록, 일정 캘린더",
     "저장소에 상태·규칙·결정 기록 정리, 결정일·마감일 캘린더 등록, 주간 점검 예약", "세션 간 기억은 저장소 기록에 의존, 클라우드 컨테이너 휘발로 매 세션 커밋 필수", "점검 요일·시각, 캘린더 등록 승인, 민감 자료(견적·계약) 보관 위치"),
    ("A", 1, "확정 도면 대조·마감 단계 요건(12/20)", "12/18~12/20", "J", "도면 대조표(충족·미충족), 마감 단계 요청 목록",
     "확정 평면·전선도면 판독(방 치수, 복도 폭, 시술실별 거리, 출고 장치 자리 2곳, 로봇 대기 위치, AP·LAN), v5 공간 요건 대조, 마감 단계 요청 목록(콘센트·문턱·바닥 마감·문 열림 고정)", "현장 실측 불가, 단순화 평면 기준 오차 ±0.2 m, 건축·소방 법규 판정 불가", "마감 단계 변경 가능 범위 확인(발주자·업체), 문 종류·폭·문턱 확인"),
    ("A", 2, "방안 3 해외 질의·샘플 주문(1/5)", "12/18~1/5", "J", "해외 후보 목록, 영·중문 질의서, 회신 비교표, 샘플 조건표",
     "기존 조사 후보 정리, RFI 개정판 기반 영·중문 질의서, 춘절 전 출하·인증용 기술 문서·외부 연동 기능 확인 항목, 회신 번역·비교", "발송·협상·결제 불가, 해외 B2B 사이트 로그인 조회 불가", "발신 명의·계정, 샘플 예산 승인(발주자), 결제·수입 주체. 12/22까지 발송해야 1/5 주문 가능"),
    ("A", 2, "방안 1 국내 질의(12/22)", "12/21~1/29", "J", "국내 수신처 목록, 질의서, 회신 비교표·보완 질의",
     "후보 목록 갱신, 질의서에 1단계 로봇·도킹·통신 규격·관제 API 항목 반영, 회신 마감 1/15 추적, 보완 질의 초안", "발송·통화 불가", "발신 명의, 대표 품목·예상 물량(발주자 자료)"),
    ("A", 2, "로봇 후보 조사·데모 섭외", "12/21~1/29", "J", "로봇 후보 비교표, 로봇 질의서, 데모·시운전 일정안",
     "국내 병원용 이송 로봇 사양 비교(잠금 칸 3~4개·묶음 배송, 목적지 지정 화면, 관제 API, 단독 운영, 창고·로봇실 실내 대기·충전, 4주 납품, 임대), 질의서, 시운전 시나리오 초안", "데모 일정 조율·참석 불가", "공급사 연락(총괄), 2/15~3/12 시운전 장소·시간 허가(발주자)"),
    ("A", 1, "공통 인터페이스 규격(1/8)", "12/16~1/8", "C", "규격서, 치수 도면(DXF·PDF), 3D 기준 모델, 후보 사양 대조표",
     "트레이·통 치수, 도킹 높이·허용 오차, 출고 명령·완료·실패 신호, 1단계 적재 위치 규격 작성, 후보 사양과 대조", "실물 치수 검증 불가, 후보 사양 미공개 시 가정치", "대표 품목 치수(발주자), 후보 사양서, 총괄 확정"),
    ("A", 1, "OS 연동 요구사항·제어·연동 구조 설계", "12/21~1/29", "C", "OS 연동 요구사항서(12/31), 구성도, 인계 순서·예외 시나리오, 연동 API 초안",
     "개발 중인 OS에 넣을 요구사항(출고 주문·완료·실패, 방 정보 기반 로봇 목적지, 재고 차감, 월패드 물품 요청 화면), OS–제어–출고 장치–로봇 구성·통신 방식, 상태 전이·예외 처리, 연동 API 초안(OpenAPI)", "OS 내부 구조·개발 일정 미확인, 협의 참석 불가", "OS 개발 담당 협의(총괄·발주자), 월패드 역할 확인"),
    ("A", 1, "방안 1 배출구·도킹 개조 개념 설계(1/22)", "12/21~1/22", "J", "개조안 2~3개(3D·렌더·치수), 개조 범위 질의 항목",
     "외형 기반 파라메트릭 모델, 배출구 위치·높이·트레이 수용 계산, 안별 장단점표", "장치 내부 도면 없으면 외형 가정, 강도·진동은 간이 계산까지", "공급사 외형도·사양, 총괄 개념 선택·개조 협의"),
    ("A", 1, "방안 2 구조 개념 설계(2/5)", "12/16~2/5", "J", "구조안 비교, 인계 방식 개념, 3D 개념 모델, 부품 후보·단가",
     "사물함·자판기형 배출 방식 비교(기존 배출 방식 자료 활용), 롤러·푸셔·리프트 인계 개념 모델, 액추에이터·센서 후보 조사", "동작 검증은 시제품 단계, 기구 신뢰성 판단 한계", "총괄 설계 결정, 품목 형상 자료"),
    ("A", 1, "방안 3 인증 경로·설치 요건(1/29)", "1/4~1/29", "J", "인증 경로 정리, 시험기관 비교·상담 질의서, 기술 문서 요구 목록",
     "전기안전·전파 적합성평가 대상·시험 항목·제출 서류 조사, 시험기관 비교, 공급사 요구 문서 목록, 중문 문서 번역", "공식 판정·시험 불가, 법령 해석 확정 불가", "시험기관 상담(총괄), 공급사 기술 문서, 규제 자문"),
    ("A", 5, "효과 지표·비용 상한 1차안(1/22)", "1/4~1/22", "C", "효과·비용 상한 계산 엑셀(수식), 1차안",
     "운영 가정 시나리오, 사람 시간·오류 감소 효과, 비용 상한 = 효과 × 3년과 예산 상한 중 낮은 값", "입력 수치 부재 시 가정치", "인건비·물량·예산 상한(발주자)"),
    ("A", 5, "실측 도구 준비", "1/4~1/22", "C", "직원용 기록 도구, 관찰 기록지, 집계 스크립트",
     "키팅·운반·인수 시간과 오류를 휴대폰으로 남기는 기록 페이지(공유 저장 가능 여부 확인 후, 불가 시 공유 시트), 기존 관찰 기록지 정비", "입력은 원내 인력, 환자 정보 입력 금지 설계", "원장·직원 협조, 기록 담당 지정"),
    ("B", 1, "방안별 개념 확정 자료", "1/18~2/5", "C", "개념 확정 판단서 3건(1/22·1/29·2/5)",
     "설계 기준 충족표, 비용 상한 1차안 대비, 계속·축소·보류 권고안", "결정은 총괄·발주자", "공급사 회신, 시험기관 상담 결과"),
    ("B", 5, "개원 운영 실측", "1/25~2/26", "U", "주간 실측 요약, 4주 실측 보고서",
     "일별 집계·이상치 점검·주간 요약, 키팅 대 운반·인수 시간 비교로 로봇 효과 판단 자료", "현장 관찰 불가", "원내 기록 협조, 총괄 현장 관찰(2일 이상)"),
    ("B", 2, "방안 1 데모 시험", "2/15~2/26", "U", "시험 계획서·기록지, 통신 연동 시험 스크립트, 결과 보고서",
     "배출·걸림·파손 시험 항목과 합격 기준, 통신 규격 기반 시험 스크립트·시뮬레이터, 결과 분석", "현장 진행 불가(원내 PC 원격 연결 시 통신 시험 실행 가능)", "데모 장비, 총괄 현장 진행, 통신 규격 문서"),
    ("B", 2, "로봇 데모·현장 시운전", "2/15~3/12", "U", "시운전 시나리오, 평가표, 후보 비교표",
     "경로·문턱·적재 위치·대기 위치·혼잡 시나리오, 평가 기준, 관제 API 시험 스크립트, 비교 분석", "주행 평가 현장 참석 불가", "데모 로봇, 총괄 현장, 진료 외 시간대"),
    ("B", 2, "방안 3 샘플 시험", "3/2~3/12", "U", "시험 계획서, 중문 매뉴얼 번역, 결과 보고서",
     "시험 항목·합격 기준, 매뉴얼 번역, 통신 연동 시험 스크립트, 결과 분석", "현장 진행 불가", "샘플 도착, 총괄 현장 진행"),
    ("B", 4, "단계적 적용 안(3/5)", "1/18~3/5", "C", "적용 안: 로봇 운반 범위, 방안별 적용 범위, 전환 조건, 수동 복귀 절차",
     "실측·시운전 반영 1단계 범위(방·경로), 2단계 방안별 범위 배분안, 대체 범위", "확정은 총괄·발주자", "실측 결과, 시운전 결과"),
    ("B", 2, "계약 조건 설계", "1/18~3/12", "C", "계약 조건표, 계약서 검토 점검표",
     "보증, 부품 공급 기간, 고장 대응 시간, 단종 통지, 개조·인증 책임, API 제공, 로봇 잠금·수취 조건", "법률 자문 아님, 계약서 최종 검토는 변호사·발주자", "발주자 표준 계약 양식"),
    ("B", 5, "비용 상한 확정·배분·가격 모델(3/12)", "2/1~3/12", "C", "5년 총비용 모델, 배분안, 가격 모델 권고",
     "일시 구매·리스·구독 비교, 로봇·방안 1·방안 3·공통 연동 배분, 민감도", "견적 미수령 시 범위값", "견적, 실측, 예산 상한"),
    ("B", 1, "방안 2 기본 설계", "2/10~4/2", "J", "3D 상세 모델, 부품표·단가, 제어 블록도, 펌웨어 구조, 2D 도면 초안",
     "모델 스크립트·도면·부품표 작성, 펌웨어 구조 설계, 설계 검토표", "제작 도면은 제작사 검토 필수, 공차·가공성 판단 한계", "총괄 설계 판단·검토, 제작사 의견"),
    ("B", 2, "방안 2 제작사·부품 공급처 선정(4/2)", "2/15~4/2", "J", "후보 목록, 견적 요청서, 비교표",
     "제작사·부품 공급처 조사, 견적 요청서(도면·소스 권리 포함), 견적 비교", "방문·미팅·협상 불가", "총괄 접촉·미팅"),
    ("C", 2, "로봇·협력사 선정(3/15·3/19)", "3/8~3/19", "U", "선정 보고서 3건(로봇, 방안 1, 방안 3)",
     "5년 총비용, 시험 결과, 공급·AS 조건 비교와 권고", "결정은 총괄·발주자", "견적 확정본, 시험 결과"),
    ("C", 2, "계약(3/19·3/31)", "3/15~3/31", "X", "계약 조건 대조표, 영문 계약서 검토 메모",
     "조건표 대조, 영문 계약서 번역·쟁점 정리", "서명·협상·법률 판단 불가", "발주자 서명, 법률 검토"),
    ("C", 3, "방안 1 개조 상세 설계", "3/15~3/26", "J", "상세 3D·도면·부품표, 공급사 승인용 도면 묶음",
     "상세 모델·도면·부품표 작성, 치수 검토", "실물 맞춤 확인 불가", "공급사 상세 치수, 총괄 최종 검토"),
    ("C", 3, "제어·연동 상세 설계·연동 명세(3/26·4/16)", "3/15~4/16", "C", "연동 명세(방안 1 3/26, 방안 3 4/16), 통합 시험 시나리오",
     "메시지·상태·오류·재시도 명세, 공통 모듈 범위, 방안 3 재사용 범위", "OS 측 구현은 발주자", "통신 규격, 로봇 관제 API 문서, OS 개발 범위 합의"),
    ("C", 3, "OS 연동·출고 장치·로봇 제어 개발", "3/29~6/18", "C", "제어 서버, 모니터링 화면, 장치·로봇 연동 코드, 자동 시험, 시뮬레이터",
     "코드 작성·시험, 장치·로봇 가상 서버로 선행 시험, 4월 납품 로봇과 원격 연결 시험", "운영 서버 보안·백업 운영 책임 불가, 현장 장비는 원격 연결 시에만", "실행 서버 위치 결정, 시험 계정, 원내 PC 원격 연결, 발주자 OS 개발자 연동 시험"),
    ("C", 3, "방안 1 제작·공장 인수시험", "3/29~5/7", "X", "인수시험 절차서·점검표, 진행 기록",
     "인수시험 기준·절차서, 공급사 진행 보고 검토, 일정 추적", "공장 방문·판정 불가", "총괄 공장 방문·판정"),
    ("C", 3, "방안 3 국내 인증 취득(6/4)", "3/22~6/4", "X", "신청 서류 초안, 보완 대응 초안, 진행 기록",
     "한글 사용설명서, 부품 목록·회로 자료 정리, 신청서 초안, 보완 요구 대응 초안", "신청인 명의 제출·시험 수행 불가", "신청인(발주자 또는 수입자), 시료, 시험기관"),
    ("C", 3, "방안 3 양산·운송·통관", "4/5~6/11", "X", "출하 검사 점검표, 무역 서류 점검 목록",
     "출하 검사 항목, 서류 점검, 일정 추적", "통관·운송 수행 불가", "관세사·운송사"),
    ("C", 4, "로봇 납품·지도 작성·설정", "4/5~4/30", "X", "설정 점검표, 목적지·경로·호출 규칙 목록",
     "목적지·경로·금지 구역·호출 규칙 정리, 설정 확인표", "지도 작성은 공급사", "공급사 설치, 총괄 입회"),
    ("C", 4, "운영 절차서·교육(1단계 로봇 4/19~5/4)", "3/29~5/21", "J", "절차서(적재·목적지 지정·수취 확인·잠금·장애 대응), 교육 자료, 점검표",
     "절차서·교육 슬라이드·1장 안내문·점검표 작성", "교육 진행 불가", "총괄 교육 진행, 직원 일정"),
    ("C", 4, "로봇 시범 운영(5/6~5/21)", "5/6~5/21", "U", "시범 기록 집계, 1단계 개시 판정서",
     "운반 성공률·수취 확인·운반 시간 집계, 판정 보고서", "현장 대응 불가", "직원 기록, 총괄 현장"),
    ("C", 3, "방안 1 설치·현장 인수시험(5/21)", "5/10~5/21", "U", "현장 인수시험 기록, 판정서",
     "시험 절차·기록지, 연동 시험 스크립트 원격 실행, 판정 보고서", "물리 설치·조정 불가", "공급사 설치, 총괄 현장, 원내 PC 연결"),
    ("D", 4, "1단계 로봇 운반 운영 지원", "5/24~6/18", "U", "주간 운영 보고, 경로·호출 조정안",
     "운반 기록 분석, 조정안, 장애 기록 분류", "현장 장애 조치 불가", "운영 기록, 총괄 현장"),
    ("D", 4, "방안 1 장치 시범·2단계 개시(6/7)", "5/24~6/7", "U", "시범 판정서, 2단계 운영 절차",
     "출고·재고 대조 결과 집계, 오류율 비교, 판정서", "현장 진행 불가", "직원 기록, 총괄 현장"),
    ("D", 4, "방안 1 도킹 연동·자동 호출 연동(7/12)", "5/24~7/12", "J", "통합 시험 결과, 연동 전환 판정서",
     "통합 시험 스크립트 원격 실행·분석·수정, 판정서", "도킹 위치 물리 조정 불가", "총괄 현장 조정, 발주자 OS 연동 시험 참여"),
    ("D", 3, "방안 3 설치·인수시험·시범·2단계(7/12)", "6/14~7/12", "U", "인수시험 기록, 시범 판정서",
     "절차·기록지, 연동 시험 원격 실행, 판정서", "직접 설치 불가", "총괄 직접 설치(현장 보조 권장)"),
    ("D", 4, "방안 3 도킹 연동·자동 호출 연동(8/17)", "6/28~8/17", "J", "통합 시험 결과, 연동 전환 판정서",
     "공통 모듈 재사용 연동, 시험 원격 실행·분석", "물리 조정 불가", "총괄 현장 조정"),
    ("D", 3, "방안 2 시제품 1호·시험·판정(7/23)", "4/5~7/23", "J", "펌웨어, 시험 계획서, 판정서",
     "펌웨어 작성·빌드, 운영 중 로봇과 인계 시험 계획, 결과 분석", "조립·배선·보드 기록 불가(원격 연결 PC 경유 기록 가능)", "제작사 제작, 총괄 조립·시험"),
    ("E", 5, "효과 측정·운영 안정화", "8/18~9/30", "C", "효과 측정 보고서(실측 대비), 개선안",
     "운영 기록과 개원 실측 비교, 비용 대비 효과, 개선 과제", "현장 관찰 불가", "운영 기록"),
    ("E", 5, "3단계 비용 재확인·선정(9/17)", "8/17~9/17", "C", "5년 총비용 재확인, 3단계 선정 보고서",
     "실적 반영 총비용, 시제품 판정 반영 권고", "결정은 총괄·발주자", "운영 비용 실적"),
    ("E", 3, "방안 2 2호·인증·설치(조건부)", "7/26~10/15", "X", "인증 서류 초안, 설치 절차",
     "2호 설계 수정, 인증 서류 초안, 설치 절차서", "제작·시험·설치 불가", "제작사, 시험기관, 총괄 현장"),
    ("E", 4, "3단계 시범·전환(11월~)", "10/18~11/30", "U", "시범 판정서, 전환 절차",
     "100회 연속 개입 횟수 집계, 판정서, 전환 절차", "현장 진행 불가", "총괄 현장, 직원 기록"),
    ("A", 0, "보고·리스크 관리(상시)", "12/18~11/30", "J", "주간 보고, 리스크 목록, 발주자 보고 자료",
     "주간 진행 요약·리스크 갱신·발주자 보고 자료 작성", "회의 참석 불가", "발주자 보고 일정"),
]

OWN = [
    "결정·승인: 개념 확정, 적용 안, 비용 배분, 로봇·협력사 선정(발주자와 함께)",
    "대면·통화: 공급사·제작사·시험기관 상담과 협상, 발주자 보고, 직원 교육",
    "현장: 실측 관찰, 데모·샘플·로봇 시운전, 공장·현장 인수시험, 설치 입회·직접 설치(방안 3), 시범 운영 대응",
    "실물 작업: 기구 맞춤 확인, 배선·보드 기록·계측, 도킹 위치 조정",
    "발송: 질의 메일·견적 요청 발송(Claude 초안), 회신 원문 저장",
    "최종 검토: 도면·명세·계약 조건·절차서·외부 공유 문서",
]
EXT = [
    "발주자: 마감 단계 반영 권한, 예산 상한, 발신 명의, 샘플 예산, 계약 서명, OS 측 연동 개발, 원내망·PC 사용 허가",
    "공급사: 데모·샘플 제공, 통신 규격·관제 API 문서, 제작·공장 인수시험, 로봇 지도 작성",
    "시험기관·규제 자문: 인증 경로 확인·시험, 전문의약품·마약류 보관·운반 기준, 의료기기 해당 여부",
    "관세사·운송사: 방안 3 수입 통관·운송",
    "법률 검토: 계약서(특히 해외 계약)",
    "현장 보조(권장): 실측 보조, 시험·설치 보조, 시범 운영 기록",
]

HOW = [
    ("단일 기록", "저장소(docs/)를 기준 기록으로 운영: 프로젝트 상태(CLAUDE.md), 과업 보드, 결정 기록, 공급사 연락 기록, 회신 원문·견적·도면 보관. 견적·계약 등 민감 자료는 비공개 저장소 유지"),
    ("세션 운영", "세션 시작 시 상태·과업 보드 확인 → 작업 → 커밋·푸시·과업 보드 갱신. 하나의 세션은 하나의 과업 묶음 단위"),
    ("정기 점검", "주 1회 예약 점검(이번 주 마감·결정, 지연 과업, 다음 주 할 일). 결정일·마감일은 캘린더 등록"),
    ("공유 문서", "외부 공유 문서는 작성 기준 적용 후 PDF·공유 링크. 내부 작업 문서는 저장소 HTML·마크다운"),
    ("자료 입력", "공급사 회신·도면·사진은 PDF·이미지 그대로 저장소 또는 드라이브에 올림. DWG는 PDF·DXF로 변환해 공유"),
    ("현장 연결", "원내 PC 1대에 Claude 앱·원격 제어 설정 → 로봇·출고 장치 통신 시험, 로그 수집, 펌웨어 기록을 원격 실행(연결마다 총괄 승인)"),
]

NOW = [
    ("12/18~12/19", "작업 환경 구성: 상태 기록·과업 보드·결정 기록·캘린더·주간 점검", "작성·등록", "점검 시각, 등록 승인"),
    ("12/18~12/19", "발주자 회신 정리, 확정 도면 대조표, 추가 확인 질의", "도면 판독·거리 계산·질의 초안", "질의 전달"),
    ("12/20", "마감 단계 반영 항목 확정(콘센트·문턱·바닥 마감·문 열림 고정)", "요청 목록 작성", "업체·발주자 확인"),
    ("12/18~12/21", "해외 후보 목록·영·중문 질의서, 국내 질의서, 로봇 질의서", "작성·번역", "발신 명의·계정 확정"),
    ("12/22", "국내·해외·로봇 질의 발송, 샘플 예산 요청", "발송 목록·연락 기록 정리", "발송, 발주자 요청"),
    ("12/21~12/31", "방안 1 개조 개념안·방안 2 구조 개념안 1차", "3D 개념 모델·비교표", "개념 방향 검토"),
    ("12/21~12/31", "OS 연동 요구사항서, OS 개발 담당 협의", "요구사항서·API 초안", "협의 일정·참석"),
    ("12/23~12/31", "공통 인터페이스 규격 초안(확정 1/8)", "규격서·치수 도면", "대표 품목 치수 요청(발주자)"),
    ("12/28~12/31", "실측 도구·관찰 기록지 초안, 효과 계산 틀", "기록 페이지·엑셀", "기록 담당·협조 요청"),
]

DECIDE = [
    ("수행 범위·인력", "v5 전체를 총괄 1인이 맡으면 12~7월 월 {P1} → 권고안(로봇 + 방안 1 기본 경로, 방안 2·3은 3/12에 계속 여부 결정, 현장 보조 1명) 채택 여부"),
    ("발신 명의·계정", "공급사 질의를 총괄 명의로 보낼지 발주자 명의로 보낼지, 사용할 메일 계정"),
    ("샘플·데모 예산", "방안 3 샘플 1~2대 구매·운송, 로봇 시운전 비용(무상 여부)"),
    ("실행 서버 위치", "제어 서버·모니터링을 원내 PC·서버에 둘지 클라우드에 둘지(원내망 접근, 보안·백업 책임)"),
    ("원격 연결용 원내 PC", "개원 전후 원내 PC 1대 지정, Claude 앱 설치·원격 제어 허가"),
    ("민감 자료 보관", "견적·계약서·도면 보관 위치(비공개 저장소, 드라이브)"),
]


def kind_badge(k):
    return f'<em class="kd k{k}">{e(KINDS[k][0])}</em>'


def heat():
    head = "".join(f"<th>{m.month}월</th>" for m in MS)
    rows = []
    for name, sub, fte, own, cl in RES:
        cells = ""
        for v in fte:
            cls = (" ov" if v > 1.0 else "") + (" dk" if v >= 1.4 else "")
            cells += (f'<td class="hc{cls}" style="--v:{min(v, 2.2) / 2.2:.3f}"><span>{v:.1f}</span></td>' if v >= 0.05
                      else '<td class="hc z"><span>·</span></td>')
        rows.append(f'<tr><th>{e(name)}<small>{e(sub)}</small></th>{cells}<td class="tt">{own:.0f}</td></tr>')
    return (f'<div class="tw"><table class="heat"><thead><tr><th></th>{head}<th>총괄 MD</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def table(head, rows, cls="stack"):
    th = "".join(f"<th>{e(h)}</th>" for h in head)
    body = "".join(
        "<tr>" + "".join(f'<td data-l="{e(h)}">{c}</td>' for h, c in zip(head, r)) + "</tr>" for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def phase_blocks():
    out = []
    for key, name, period, goal in PHASES:
        ts = [t for t in T if t[0] == key]
        cnt = {k: sum(1 for t in ts if t[4] == k) for k in KINDS}
        rows = []
        for _p, n, nm, per, k, outp, cl, lim, need in ts:
            rows.append((f'<b>{sw(n)}{e(nm)}</b><small class="per">{e(per)}</small>{kind_badge(k)}<small class="op">{e(outp)}</small>',
                         e(cl), e(lim), e(need)))
        c = " · ".join(f"{KINDS[k][0]} {v}" for k, v in cnt.items() if v)
        out.append(f'<div class="ph" id="p{key}"><h3 class="pt"><span class="pk">{key}</span>{e(name)}<small>{e(period)} · {len(ts)}건 · {e(c)}</small></h3>'
                   f'<p class="pg">{e(goal)}</p>'
                   + table(["과업·기간·산출물", "Claude 수행", "한계", "필요사항"], rows, "stack tk") + "</div>")
    return "".join(out)


def build():
    n = len(T)
    cnt = {k: sum(1 for t in T if t[4] == k) for k in KINDS}
    f0, own0, cl0 = RES[0][2], RES[0][3], RES[0][4]
    pk = max(range(len(MS)), key=lambda i: f0[i])
    rng = lambda f: f"{min(f[:8]):.1f}~{max(f[:8]):.1f}명분"
    p1 = rng(f0)
    facts = [
        ("수행 체계", "자동화 총괄 1인 + Claude(조사·문서·계산·코드·설계 초안). 발주자는 결정·서명·OS 측 연동, 공급사·시험기관은 제작·지도 작성·인증 시험"),
        ("기준 일정", "v5: 1단계 로봇 운반 5/24, 2단계 자동 출고 6/7·7/12, 자동 호출 연동 7/12·8/17, 3단계 11월~"),
        ("과업", f"{n}건, 작업 단계 A~E(12/18~11/30). Claude 주도 {cnt['C']}, 공동 {cnt['J']}, 총괄 직접 {cnt['U']}, 외부 수행 {cnt['X']}"),
        ("1인 수행 부하(추정)", f"v5 전체 12~7월 월 {p1}, 최대 {f0[pk]:.1f}명분({MS[pk].month}월). 권고안(현장 보조·범위 단계 결정) {rng(RES[2][2])}"),
        ("당면 일정", "12/20 마감 단계 항목, 12/22 질의 발송, 12/31 OS 요구사항, 1/5 샘플 주문, 1/8 공통 인터페이스, 1월 중순 개원(미확정)"),
        ("Claude 불가 영역", "발송·통화·회의, 현장 측정·시험·설치, 서명·결제, 법률·규제 최종 판단, 로그인 사이트 조회"),
    ]
    figs = [
        (f"약 {round(cl0, -1):.0f} MD", "Claude 수행 몫(추정)", "기존 역할 업무 중 문서·계산·코드·설계 초안"),
        (f"약 {round(own0, -1):.0f} MD", "총괄 몫(추정)", "결정·대면·현장·실물·최종 검토"),
        (f"{f0[pk]:.1f}명분", f"총괄 월 최대 부하({MS[pk].month}월)", "v5 전체 범위, 총괄 1인"),
        ("12/20", "첫 마감", "마감 단계 반영 항목, 12/22 질의 발송"),
    ]
    html = TEMPLATE
    for k, v in {
        "{{AS_OF}}": f"{AS_OF.year}-{AS_OF.month:02d}-{AS_OF.day:02d}",
        "{{FACTS}}": "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in facts),
        "{{FIGS}}": "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span><small>{e(c)}</small></li>" for a, b, c in figs),
        "{{HEAT}}": heat(),
        "{{LEFT}}": f"총괄 잔여 비율: 총괄 업무 {LEFT['pm']}(보고·회의 0.4), 기획·분석 {LEFT['pl']}, 기구 설계 {LEFT['me']}, 펌웨어·전장 {LEFT['fw']}, 제어·연동 SW {LEFT['rb']}, 시험·측정 {LEFT['ta']}(실측은 직원 자가 기록 0.3, 현장 보조 투입 시 {HELPER_TA}). 인력·비용 산정의 과업별 MD 기준, OS 측 연동(발주자) 제외",
        "{{KINDS}}": "".join(f'<li>{kind_badge(k)}<span>{e(d)}</span><b>{cnt[k]}건</b></li>' for k, (nm, d) in KINDS.items()),
        "{{CAP}}": table(["작업 유형", "Claude 수행 방안", "한계", "필요사항"], [(f"<b>{e(a)}</b>", e(b), e(c), e(d)) for a, b, c, d in CAP], "stack cp"),
        "{{PHASES}}": phase_blocks(),
        "{{PNAV}}": "".join(f'<a href="#p{k}">{k} {e(nm)}</a>' for k, nm, *_ in PHASES),
        "{{OWN}}": "".join(f"<li>{e(x)}</li>" for x in OWN),
        "{{EXT}}": "".join(f"<li>{e(x)}</li>" for x in EXT),
        "{{HOW}}": "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in HOW),
        "{{NOW}}": table(["날짜", "할 일", "Claude", "총괄"], [(f"<b>{e(a)}</b>", e(b), e(c), e(d)) for a, b, c, d in NOW], "stack nw"),
        "{{DECIDE}}": "".join(f"<li><b>{e(a)}</b><span>{e(b.replace('{P1}', p1))}</span></li>" for a, b in DECIDE),
        "{{NT}}": str(n),
        "{{P1}}": p1,
        "{{P3}}": rng(RES[2][2]),
        "{{REC}}": (f"로봇 + 방안 1을 기본 경로로 진행, 방안 2는 구조안(2/5)·방안 3은 샘플 시험(3/12)까지 진행 후 3/12 선정 기준 확정 때 계속 여부 결정, "
                    f"현장 보조 1명(시간제, 실측·시험·설치 보조). 총괄 부하 12~1월 월 {max(RES[2][2][:2]):.1f}명분(개념 설계 3건 동시), 2월 이후 {max(RES[2][2][2:]):.1f}명분 이하. "
                    "방안 3·2 계속 시 v5 일정 그대로면 3월 부하 2명분 수준 → 순연 또는 인력 추가를 3/12에 함께 결정"),
    }.items():
        html = html.replace(k, v)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(OUT, len(html), f"과업 {n}건", cnt)
    for name, sub, fte, own, cl in RES:
        print(f"{name:24s}", " ".join(f"{m.month}:{v:.1f}" for m, v in zip(MS, fte)), f"총괄 {own:.0f} MD, Claude {cl:.0f} MD")


TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>배송 자동화 착수 계획</title>
<meta name="claude:search" content="의원 물품 배송 자동화를 자동화 총괄 1인과 Claude가 함께 수행하는 착수 계획(내부 작업용). 작업 단계 A~E별 과업 상세와 과업마다 Claude 수행 방안·한계·필요사항, 1인 수행 시 월별 총괄 부하 열지도, Claude 수행 범위 표, 총괄·외부 몫, 작업 방식, 2주 실행 목록, 결정 사항. 흰 바탕, 세리프 제목, 업무별 색, A4 가로 PDF.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Libre+Caslon+Text:wght@400;700&family=Noto+Serif+KR:wght@600;700&family=Inter:wght@400;600;700&family=Noto+Sans+KR:wght@400;500;700&display=swap">
<style>
:root{color-scheme:light dark;
--bg:light-dark(#fff,#0d1416);--ink:light-dark(#14161a,#e6ecec);--mute:light-dark(#596068,#9aa7a9);--rule:light-dark(#d9dde0,#29373a);--soft:light-dark(#f4f6f7,#132022);--teal:light-dark(#0b5d63,#5cb7bc);--heat:light-dark(#0b5d63,#3fa3a9);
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
.facts li{display:grid;grid-template-columns:9rem minmax(0,1fr);gap:14px;font-size:16px;padding:9px 0;border-bottom:1px solid var(--rule)}
.figs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0 18px;margin:28px 0 0}
.figs li{padding:12px 0 0;border-top:2px solid var(--ink)}
.figs b{display:block;font-family:var(--hd);font-size:clamp(26px,3.2vw,38px);line-height:1.15}
.figs span{display:block;font-weight:700;margin-top:6px}
.figs small{display:block;font-size:14px}
.h2s{font-size:22px;margin:38px 0 6px}
.lg{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13.5px;color:var(--mute);margin:0 0 12px}
.lg span{display:inline-flex;align-items:center;gap:6px}
.lg i.b{display:inline-block;width:24px;height:12px;border-radius:3px}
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
.heat{min-width:880px;font-variant-numeric:tabular-nums}
.heat th,.heat td{text-align:center;padding:6px 3px}
.heat tbody th{text-align:left;color:var(--ink);font-size:14px;border-bottom:1px solid var(--rule);white-space:nowrap;padding-right:10px}
.heat tbody th small{display:block;font-weight:400;white-space:normal}
.hc span{display:block;padding:7px 0;border-radius:4px;background:color-mix(in srgb,var(--heat) calc(var(--v) * 85%),var(--bg));font-weight:600;font-size:14px;color:var(--ink)}
.hc.dk span{color:var(--bg)}
.hc.ov span{box-shadow:inset 0 0 0 2.5px var(--ink);font-weight:700}
.hc.z span{color:var(--mute);background:none}
.heat .tt{font-weight:700}
.roles{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.roles li{padding:16px 18px;background:var(--bg);border:1px solid var(--rule);border-radius:8px}
.roles b{display:block;font-family:var(--hd);font-size:20px;margin-bottom:6px}
.roles span{font-size:15px}
.kinds{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:14px}
.kinds li{display:flex;flex-direction:column;gap:6px;padding:12px 14px;border:1px solid var(--rule);border-radius:8px;background:var(--bg);font-size:14px}
.kinds li b{font-family:var(--hd);font-size:22px}
.kd{display:inline-block;width:fit-content;font-style:normal;font-size:13px;font-weight:700;padding:1px 8px;border-radius:4px;white-space:nowrap}
.kC{background:var(--teal);color:var(--bg)}.kJ{box-shadow:inset 0 0 0 1.5px var(--teal);color:var(--teal)}.kU{background:var(--ink);color:var(--bg)}.kX{border:1.5px dashed var(--mute);color:var(--mute);padding:0 7px}
.cp th:first-child{width:8rem}
.ph{margin-top:34px}.ph:first-of-type{margin-top:0}
.pt{display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 12px;font-size:22px}
.pt small{font-family:Inter,"Noto Sans KR",sans-serif;font-size:14px;font-weight:600}
.pk{display:inline-grid;place-items:center;width:34px;height:34px;border-radius:6px;background:var(--ink);color:var(--bg);font-size:19px;align-self:center}
.pg{margin:6px 0 10px;font-size:15px}
.tk{table-layout:fixed}.tk th:first-child{width:27%}.tk th:nth-child(2){width:29%}.tk th:nth-child(3){width:21%}
.tk td:first-child b{display:block;font-size:15px}
.tk .per{display:block;margin:2px 0 4px}.tk .op{display:block;margin-top:4px}
.two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:26px 36px}
.two h3{font-size:19px;padding-bottom:6px;border-bottom:2px solid var(--ink);margin-bottom:4px}
ul.bl li{position:relative;padding:7px 0 7px 20px;border-bottom:1px solid var(--rule);font-size:15px}
ul.bl li::before{content:"";position:absolute;left:2px;top:16px;width:8px;height:8px;background:var(--teal);border-radius:2px}
.dl li{display:grid;grid-template-columns:9rem minmax(0,1fr);gap:14px;padding:9px 0;border-bottom:1px solid var(--rule);font-size:15px}
.nw td:first-child{white-space:nowrap}.nw th:first-child{width:7.5rem}
.dec li{display:grid;grid-template-columns:11rem minmax(0,1fr);gap:14px;padding:11px 0;border-bottom:1px solid var(--rule)}
.dec li:first-child b{color:var(--teal)}
@media screen and (max-width:900px){.facts,.two{grid-template-columns:minmax(0,1fr);gap:0}.figs{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}.roles{grid-template-columns:minmax(0,1fr)}.kinds{grid-template-columns:repeat(2,minmax(0,1fr))}.two{gap:22px}}
@media screen and (max-width:600px){.facts li,.dl li,.dec li{grid-template-columns:minmax(0,1fr);gap:0}table{font-size:14px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--rule)}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:7em;text-align:start;width:auto!important;white-space:normal!important}.stack td::before{content:attr(data-l);float:inline-start;width:6.5em;margin-inline-start:-7em;color:var(--mute);font-size:13px}.stack td:empty{display:none}.tk td:first-child{padding-inline-start:0}.tk td:first-child::before{display:none}}
@page{size:A4 landscape;margin:9mm 10mm}
@media print{
:root{color-scheme:light}
body{-webkit-print-color-adjust:exact;print-color-adjust:exact}
.band{padding:0}.alt{background:none}.toc{display:none}
#team,#tasks,#own,#now{break-before:page}
.ph{break-before:page;margin-top:0}.ph:first-of-type{break-before:auto}
tr,.roles,.kinds,.figs,.call,.dec li,.dl li,ul.bl li{break-inside:avoid}
h2,h3,.pt,.pg{break-after:avoid}
.heat{min-width:0}.heat th,.heat td{padding-block:3px}
.facts li{padding:6px 0;font-size:15px}.figs{margin-top:18px}.h2s{margin-top:24px}
td{padding:5px 10px 5px 0}th{padding:6px 10px 4px 0}
#cap{padding-top:16px}#cap h2{margin-bottom:8px}#team table{font-size:14px}#team td{padding:3px 10px 3px 0;line-height:1.4}#team h2{margin-bottom:12px}.kinds{margin-top:10px}
.roles li{padding:10px 14px}.roles b{font-size:18px;margin-bottom:2px}.kinds li{padding:8px 12px;gap:3px}.kinds li b{font-size:19px}
}
</style></head>
<body>
<main>
<header class="band top"><div class="in">
<p class="kick">착수 계획(내부 작업용) · {{AS_OF}} 기준</p>
<h1>배송 자동화 착수 계획: 총괄 1인과 Claude</h1>
<ul class="facts">{{FACTS}}</ul>
<ul class="figs">{{FIGS}}</ul>
<h2 class="h2s">1인 수행 시 월별 총괄 부하: v5 전체 12~7월 {{P1}}, 권고안 {{P3}}</h2>
<div class="lg"><span><i class="b" style="background:color-mix(in srgb,var(--heat) 30%,var(--bg))"></i>낮음</span><span><i class="b" style="background:var(--heat)"></i>높음(명분 = 월 MD ÷ 근무일)</span><span><i class="b" style="box-shadow:inset 0 0 0 2.5px var(--ink)"></i>1.0명분 초과</span></div>
{{HEAT}}
<p class="note">추정. {{LEFT}}</p>
<p class="call"><b>권고:</b> {{REC}}</p>
</div></header>

<nav class="toc"><div class="scroll"><a href="#team">수행 체계</a><a href="#cap">Claude 수행 범위</a><a href="#tasks">단계별 과업</a>{{PNAV}}<a href="#own">총괄·외부 몫</a><a href="#how">작업 방식</a><a href="#now">2주 실행</a><a href="#decide">결정 사항</a></div></nav>

<section class="band alt" id="team"><div class="in">
<h2>수행 체계: Claude는 작성·계산·개발, 총괄은 결정·대면·현장</h2>
<ul class="roles">
<li><b>Claude</b><span>조사, 질의서·판단서·보고서·절차서, 번역, 비용·효과 모델, 3D 모델·도면 초안, 연동 명세·제어 SW·시뮬레이터, 펌웨어 코드, 시험 계획·분석, 일정·기록 관리</span></li>
<li><b>자동화 총괄</b><span>결정·승인, 공급사·시험기관·발주자 대면, 질의 발송, 현장 실측·시험·설치, 실물 기구·전장 작업, 직원 교육, 모든 산출물 최종 검토</span></li>
<li><b>외부</b><span>발주자(권한·예산·서명·OS 측 연동), 공급사(데모·제작·지도 작성), 시험기관·규제 자문, 관세사·운송사, 법률 검토, 현장 보조(권장)</span></li>
</ul>
<ul class="kinds">{{KINDS}}</ul>

<h2 class="h2s" id="cap">Claude 수행 범위: 작업 유형별 수행 방안·한계·필요사항</h2>
{{CAP}}
</div></section>

<section class="band" id="tasks"><div class="in">
<h2>단계별 과업 {{NT}}건: 수행 방안·한계·필요사항</h2>
{{PHASES}}
</div></section>

<section class="band alt" id="own"><div class="in">
<h2>총괄·외부 몫: Claude가 대신할 수 없는 일</h2>
<div class="two">
<div><h3>총괄 직접</h3><ul class="bl">{{OWN}}</ul></div>
<div><h3>외부 필요</h3><ul class="bl">{{EXT}}</ul></div>
</div>
<h2 class="h2s" id="how">작업 방식: 저장소 기준 기록, 세션 단위 진행, 주간 점검</h2>
<ul class="dl">{{HOW}}</ul>
</div></section>

<section class="band" id="now"><div class="in">
<h2>2주 실행(12/18~12/31): 마감 단계 항목 12/20, 질의 발송 12/22, OS 요구사항 12/31</h2>
{{NOW}}
<h2 class="h2s" id="decide">결정 사항: 착수 전 확정 필요</h2>
<ul class="dec">{{DECIDE}}</ul>
</div></section>
</main>
</body>
</html>
"""

if __name__ == "__main__":
    build()
