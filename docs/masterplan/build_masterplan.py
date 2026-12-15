"""배송 자동화 추진 계획 페이지(자동화 총괄 작업용, 개념 설계 단계)를 만든다.

python3 docs/masterplan/build_masterplan.py
→ docs/html/master-plan/index.html

뼈대: 요구 정의는 대부분 됐고, 지금 가장 어려운 일은 비용을 넣은 개념 설계다.
세 방향(1 기존 제품 소폭 커스텀, 2 독자 설계·제작, 3 중국 제품 + 인증)을 같은 요구·같은 비용 틀로 나란히 설계하고,
제품 제작 트랙(설계 → 협력사 협의·선정 → 제작)과 제품 적용 트랙(단계적 적용 → 사업화)을 함께 진행한다.
사업화 = (1) 비용 구조·가격 모델 설계: 효과와 지출 가능한 비용 상한을 정해 이를 달성하는 제품을 최종 선정,
(2) 제품 구매·운영 구조 설계: 고른 제품을 안정적으로 공급·설치·운영하는 구조와 프로세스.
날짜와 비용은 추정이다. "자료 n"·"결정 n"은 docs/prework/owner-response-items.md 번호다.
"""
from datetime import date
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "html" / "master-plan" / "index.html"

AS_OF = date(2026, 12, 15)
T0, T1 = date(2026, 12, 15), date(2027, 9, 30)
TOTAL = (T1 - T0).days + 1
D = date


def e(s):
    return escape(s, quote=True)


def pct(d):
    return (d - T0).days / TOTAL * 100


def md(d):
    return f"{d.month}/{d.day}"


# 세 방향: 무엇을, 구성 예, 기대, 우려, 인계, 1단계 가동, 구매·운영 관점, 협력사
DIRS = [
    dict(
        no="1", name="기존 제품 소폭 커스텀",
        what="국내외 기성 출고 장치(자판기·약품 불출기·스마트 캐비닛)와 기성 로봇을 사서, 배출구·외부 주문 보드·도킹 자리만 공급사가 고칩니다.",
        kit="국내 기성 출고 장치 + 개조, 국내 유통 로봇(롤러 상부 또는 선반 견인)",
        good=[
            "기구·전장이 이미 검증돼 있어 1단계(자동 출고)를 가장 빨리 열 수 있습니다",
            "국내 공급사면 설치·AS·인증이 갖춰져 있습니다",
            "개발 부담이 작아 총괄 시간을 개념 설계와 연동에 쓸 수 있습니다",
        ],
        bad=[
            "공급사가 배출구 위치와 외부 명령·완료 회신 개조를 받아들일지 모릅니다",
            "의료 키팅용 기성품이 없어 품목이 칸에 맞지 않거나 걸릴 수 있습니다",
            "가격·사양·단종을 공급사가 정합니다",
        ],
        handoff="공급사 개조 범위에 달림. 배출구 위치를 못 바꾸면 2단계(사람 1손)에 머뭅니다",
        first="5월(공급사가 개조를 받아들일 때)",
        biz="국내 공급사 한 곳이 공급·설치·AS를 맡아 창구가 단순합니다. 대신 부품·단종·AS 품질을 공급사 계약으로만 지킬 수 있습니다",
        partner="국내 제조사·대리점, 로봇 유통사",
    ),
    dict(
        no="2", name="독자 설계·제작",
        what="사물함·자판기형 출고 모델을 직접 설계하고 협력사가 만듭니다. 로봇은 기성품을 쓰되, 도킹·인계를 처음부터 설계에 넣습니다.",
        kit="자체 설계 출고 장치(칸 배출형 또는 XY·승강형, 기성 모듈 조합) + 기성 로봇 + 자체 상판·도킹",
        good=[
            "배출구와 로봇 도킹을 한 몸으로 설계할 수 있어, 완전 자동(무인 인계)에 가장 가깝습니다",
            "품목·공간·트레이 규격에 맞추고 필요 없는 기능을 빼, 원가를 목표에 맞춰 설계할 수 있습니다",
            "도면과 부품 목록을 가지므로, 공급사 단종에 묶이지 않고 수리·증설을 우리가 정할 수 있습니다",
            "기성 모듈(XY·승강 모듈, 락커 제어 보드)을 조합해 개발 범위를 줄일 여지가 있습니다",
        ],
        bad=[
            "1호기 설계·제작 기간을 아직 알 수 없고, 재설계가 생길 수 있습니다",
            "배출 기구의 신뢰도·안전·품질과 AS를 우리가 책임집니다",
            "자체 제품도 전기·전파 인증을 받아야 합니다",
            "제작 협력사의 역량과 계약(도면·소스 소유)에 좌우되고, 총괄 일이 가장 많습니다",
            "첫 의원 1·2단계 일정에는 맞추기 어렵습니다",
        ],
        handoff="설계로 풉니다. 세 방향 중 유일하게 장치 쪽을 우리가 정합니다",
        first="시제품 4~5월, 현장 7월 이후",
        biz="우리가 제품 책임자입니다. 제작사·부품 공급처·유지보수를 직접 묶고, 예비 부품과 수리 체계를 만들어야 합니다",
        partner="기구·판금 제작사, 제어·펌웨어 개발사, 부품 공급처(XY·승강 모듈, 락커 제어 보드)",
    ),
    dict(
        no="3", name="중국 제품 + 인증",
        what="중국 제조사의 기성 출고 장치와 로봇을 들여오고, 국내 인증(전파 적합성평가, 전기 안전)을 받아 설치합니다. 개조는 제조사에 요청합니다.",
        kit="중국 엘리베이터식·XY 자판기 + 중국 롤러 로봇(또는 선반 견인 로봇)",
        good=[
            "제품 종류가 많아 배출 방식과 로봇 형태의 선택지가 넓고, 장비 게시가가 낮은 편입니다",
            "원격 배출 API와 완료 회신을 문서로 낸 제조사가 있습니다(1곳 확인)",
            "인증은 모델 단위라, 같은 모델을 증설·교체할 때 다시 받지 않습니다",
        ],
        bad=[
            "인증 기간·비용을 모르고, 수입자로서 제품 안전과 AS 책임을 집니다",
            "국내 AS·부품 수급, 품질 편차, 단종 위험이 있습니다",
            "의료 현장 사례가 없고, 해외 운송·통관으로 샘플과 납기가 늦어질 수 있습니다",
        ],
        handoff="제조사 개조에 달림. 로봇이 자판기에 도킹해 받는 특허는 있으나 제품 사례는 없습니다",
        first="5~6월(인증 기간에 달림, 확인 필요)",
        biz="수입자가 인증·제품 안전·부품 재고를 집니다. 국내 설치·AS 대행을 따로 세워야 하고, 납기가 깁니다",
        partner="중국 제조사, 국내 시험기관·인증 대행, 통관 대행",
    ),
]

COMPARE = [
    ("무엇을 하나", "what"),
    ("장비 구성 예", "kit"),
    ("기대되는 부분", "good"),
    ("우려되는 부분", "bad"),
    ("인계(장치 → 로봇)", "handoff"),
    ("1단계 가동(추정)", "first"),
    ("구매·운영 관점", "biz"),
    ("협력사", "partner"),
]

# 공통 비용 틀 1: 적용 대상(비용 계산의 전제). 항목, 무엇, 출처
TARGET = [
    ("적용 대상", "첫 의원에서 자동화할 범위(층·방·품목군)", "결정"),
    ("적용 단계", "1 자동 출고 / 2 로봇 운반 / 3 완전 자동 중 어디까지", "결정"),
    ("시술실 수·층 수", "로봇이 가는 방과 층", "자료 2"),
    ("동선 거리", "출고 지점에서 가장 먼 방까지", "자료 2"),
    ("자동 출고 품목 수", "칸에 넣는 품목 수(냉장·규제 품목 제외)", "자료 4·6"),
    ("키트당 품목 수", "주문 1건에 나가는 품목·개수", "자료 7"),
    ("피크 시간당 오더", "장치 처리량과 로봇 대수를 정하는 값", "자료 5·11"),
]

# 공통 비용 틀 2: 비용 항목, 무엇을 넣나, 채우는 때·근거
FRAME = [
    ("설계·개발비(1회)", "개념·기본·상세 설계, 제어·펌웨어, 시제품, 재설계", "방향 2는 기본 설계 뒤, 방향 1·3은 개조 견적"),
    ("출고 장치", "본체 + 개조, 대수", "RFI 견적(2월), 대수는 용량 계산"),
    ("로봇", "본체 + 상판·도킹 모듈, 대수", "RFI 견적, 대수는 용량 계산"),
    ("수취·도킹 장치", "수취대 또는 선반, 도킹 자리", "배치안 확정 뒤"),
    ("인증·운송·통관", "전파 적합성평가, 전기 안전, 수입 비용", "시험기관·통관 견적"),
    ("설치·인프라", "전원, Wi-Fi, 바닥, 장치 자리", "도면 대조 뒤"),
    ("연동·시험·교육", "Clinic OS 연동, 통합 시험, 교육·절차서", "연동 구조 확정 뒤"),
    ("예비비", "위 합계의 일정 비율", "비율을 정함"),
    ("첫 적용 합계", "위 항목의 합(초기 지출)", "협력사 선정(2/26)"),
    ("연간 운영비", "유지보수 계약, 예비 부품, 소프트웨어·통신, 소모품", "견적(RFI 가격 항목)"),
    ("5년 총비용", "첫 적용 합계 + 연간 운영비 × 5. 리스·구독이면 월 요금 × 60 + 별도 비용. 사업화의 비용 상한과 맞대는 값", "RFI C-6 회신, 협력사 선정(2/26)"),
]

# 비용을 좌우하는 것: 항목, 첫 의원 폭, 설계로 줄이는 법, 크게 걸리는 방향
DRIVERS = [
    ("출고 장치 개조", "배출구가 도킹 높이에 맞는 모델을 고르고, 개조를 공급사 표준 옵션으로 받습니다", "1·3"),
    ("독자 설계·제어 개발", "칸 배출형 단순 구조와 기성 모듈(XY·승강 모듈, 락커 제어 보드) 조합으로 시작해 개발 범위를 줄입니다", "2"),
    ("연동·시험·교육", "세 방향이 같은 명령·회신 규격을 쓰게 하고, 공급사 API 문서를 필수 조건으로 둡니다", "전부"),
    ("공통 기반·인프라", "냉장·금고·랙·전기·Wi-Fi는 개원 공사 예산으로 돌릴 수 있습니다(결정 3)", "전부"),
    ("출고 장치 대수", "자동 출고 품목을 1대(35~70종)에 맞추고, 나머지는 방 비치나 수동으로 둡니다", "전부"),
    ("운반 구조", "선반 교체형(P4)은 컨베이어·수취대·회수 칸이 빠집니다. 대신 잠금과 실내 쪽 문이 없습니다", "전부"),
    ("인증·운송", "모델 수를 줄여 인증을 한 번에 끝냅니다. 자체 제품(방향 2)도 인증이 필요합니다", "3·2"),
]

# 세 방향이 함께 쓰는 공통 바탕(방향과 무관하게 먼저 고정)
COMMON = [
    ("공간 여유 규격", "문턱, 바닥, 통로·문 폭, 장치 자리 전원·하중, 충전 자리, Wi-Fi. 도면 확정(12/20경) 전에 넣습니다", "자료 2·3"),
    ("공통 인터페이스", "트레이·통 바닥 치수, 로봇 도킹 높이와 허용 오차, 출고 명령·완료·실패 메시지. 세 방향을 이 규격에 맞추면 방향을 바꿔도 나머지가 그대로 남습니다", "지금"),
    ("적용 대상 정의", "첫 의원에서 자동화할 범위와 규모(시술실, 품목, 피크 오더, 동선). 비용은 이 대상을 기준으로 냅니다", "자료 2·4·5"),
    ("효과와 비용 상한", "줄어드는 사람 시간·오류로 낸 효과와 예산(결정 3)에서 지출 가능한 상한. 세 방향의 5년 총비용을 이 상한으로 거릅니다(사업화 1)", "결정 3"),
    ("공통 비용 틀", "세 방향이 같은 칸을 같은 기준으로 채웁니다(아래 틀, 지금은 공란)", "지금"),
    ("용량 계산", "피크 시간당 오더, 키트당 품목 수, 거리로 장치 처리량과 로봇 대수를 냅니다", "자료 4·5"),
    ("연동 상태 모델", "결제 완료 → 출고 요청 → 배출 → 미션 → 도착 → AWAITING_RECEIPT → DELIVERED와 예외 분기", "지금"),
]

# 개념 설계 할 일: 시작, 끝, 내용, 산출물
CONCEPT_TASKS = [
    (D(2026, 12, 16), D(2027, 1, 8), "공통 인터페이스와 같은 비용 틀을 만듭니다.", "인터페이스 규격 v0, 비용 틀"),
    (D(2026, 12, 16), D(2026, 12, 31), "기능별 대안·비용표를 만듭니다. 채우기, 고르기·배출, 넘기기, 옮기기, 두기·돌아오기, 알리기마다 세 방향의 대안과 단가(4판, 구축 계획, RFI)를 적습니다.", "기능별 대안·비용표"),
    (D(2027, 1, 4), D(2027, 1, 22), "방향별 개념안을 씁니다. 방향 1은 대상 기성품 2~3종과 개조 범위, 방향 2는 구조 2안(칸 배출형, XY·승강형)과 BOM 원가, 방향 3은 모델 2~3종과 인증 경로입니다.", "방향별 개념안 3개"),
    (D(2027, 1, 18), D(2027, 1, 29), "같은 비용 틀로 세 개념안을 채우고, 판정 기준으로 방향마다 계속·축소·보류를 정합니다.", "개념 판정 기록, 2월 시험 목록"),
]

CONCEPT_GATE = [
    "설계 기준 1~3을 지키는가: 사람은 채우기만 하고, 자동으로 골라 로봇에 넘기고, 두고 돌아온다",
    "5년 총비용이 비용 상한 1차안 안에 드는가(결정 3)",
    "공급·설치·AS를 안정적으로 받을 길이 있는가(공급 주체, 국내 AS, 부품 공급 기간)",
    "1단계(자동 출고)를 5월 안에 열 수 있는가",
    "남은 미확인을 2월 시험으로 확인할 수 있는가",
]

# 제품 제작 트랙: 방향마다 설계 → 협력사 협의·선정 → 제작
TRACK = [
    dict(no="1", name="기존 제품 소폭 커스텀", stages=[
        ("설계", "12/16~1/22", ["대상 기성품 선정 기준: 외부 명령·회신, 배출구 위치·높이, 칸 맞춤", "개조 사양서: 배출구 → 트레이·도킹 슈트, 외부 주문 보드, 도착 신호", "로봇은 기성품 + 상판 모듈로 정합니다"]),
        ("협력사", "12/22~2/26", ["국내 제조사·대리점에 RFI(12/22)", "개조 수락, 견적, 납기, API 문서를 받습니다", "데모 장비로 배출·인계를 시험하고 선정합니다"]),
        ("제작", "3/2~4/30", ["공급사가 개조·제작합니다", "공장 인수시험(대표 품목 배출)", "설치, 현장 인수시험"]),
    ], gate="1단계(자동 출고)를 5월에 열 수 있게 됨"),
    dict(no="2", name="독자 설계·제작", stages=[
        ("설계", "12/16~3/12", ["개념 2안: 칸 배출형 락커, XY·승강형(1/22)", "기본 설계: 구조, 배출 기구, 칸 모듈, 도킹 인터페이스, 제어 보드·펌웨어, 안전(2/26)", "시제품 도면과 목표 원가(3/12)"]),
        ("협력사", "1/11~3/5", ["기구·판금 제작사, 제어·펌웨어 개발사, 부품 공급처를 찾습니다", "견적과 일정, 추가 제작·교체 부품 단가표를 받습니다", "계약에 도면·소스 소유권과 수정 횟수를 넣습니다"]),
        ("제작", "3/15~7/30", ["시제품 1호(3/15~4/30)", "배출·인계 시험과 개선(5월)", "2호 제작, 인증, 현장 설치(6~7월)"]),
    ], gate="시제품 판정(5/28), 현장 설치 뒤 3단계 후보"),
    dict(no="3", name="중국 제품 + 인증", stages=[
        ("설계", "12/16~1/15", ["모델 선정 기준: 엘리베이터·XY식, 외부 배출 API·회신, 배출구 개조 수락", "개조 요청서", "인증 경로: 수입자 명의 전파 적합성평가, 전기 안전 대상 여부, 국내 AS 방식"]),
        ("협력사", "12/22~2/26", ["제조사 3~5곳에 RFI(12/22)", "샘플 1대 주문(1월 초) → 도착(2월 초) → 배출·회신 시험", "시험기관·인증 대행·통관 견적을 받고 선정합니다"]),
        ("제작", "3/2~5/31", ["양산품 주문과 공장 개조", "인증 시험(기간 확인 필요)", "통관, 설치, 현장 인수시험"]),
    ], gate="인증을 마치고 1·2단계에 설치"),
]

# 단계적 적용: 단계, 무엇이 자동, 사람 몫, 시기, 맡을 방향, 넘어가는 조건
PHASES = [
    ("0 개원 수동", "없음(기록만)", "키팅, 운반, 인수 전부", "1/15~ 방향 1이면 4월, 방향 3이면 5월까지", "해당 없음", "4주 기록 확보(오더당 키팅·운반 시간, 피크 시간당 오더)"),
    ("1 자동 출고", "장치가 골라 트레이에 담음", "운반과 인계", "방향 1이면 5월, 방향 3이면 6월(인증 기간에 달림)", "2/26에 고른 방향 1 또는 3", "출고·재고 대조 합격, 물품 오류율이 수동 이하"),
    ("2 로봇 운반", "로봇이 옮기고 두고 돌아옴", "장치에서 로봇으로 트레이 옮기기(건당 1손)", "방향 1이면 6월, 방향 3이면 7월", "고른 방향 1 또는 3의 로봇", "시나리오 통과, 정시 시작률 목표"),
    ("3 완전 자동", "인계까지 사람 없이", "보충만", "방향 2면 8월~(5/28 판정 통과 시), 1·3은 인계 개조가 될 때", "방향 2, 또는 1·3의 인계 개조", "100회 연속에 사람 개입 2회 이하"),
]


# 사업화 1: 효과와 비용 상한(값은 공란). 항목, 무엇·계산, 근거·채우는 때
EFFECT = [
    ("줄어드는 사람 시간", "오더당 키팅·운반·인수 시간(수동 − 자동) × 하루 오더 수", "개원 4주 실측(2/12)"),
    ("인건비 환산", "줄어드는 시간 × 시간당 인건비(4대 보험 포함) × 연간 운영일", "실측 + 인건비 단가"),
    ("물품 오류·누락", "키트 오류율(수동 대비) × 오류 1건의 비용(재준비·시술 지연)", "실측, 1단계 넘어가는 조건"),
    ("시술 정시 시작", "물품 대기로 늦는 시술 수의 변화", "실측, 2단계 넘어가는 조건"),
    ("재고·유통기한", "재고 대조 차이와 폐기·분실 감소", "Clinic OS 재고 기록"),
    ("연간 효과", "위 금액의 합(정성 효과는 따로 적음)", "2/24 확정"),
    ("효과 기준 상한", "연간 효과 × 회수 기간 목표 3년", "연간 효과 확정 뒤(2/24)"),
    ("예산 상한", "발주자가 정한 지출 한도", "결정 3"),
    ("적용 상한", "효과 기준 상한과 예산 상한 중 낮은 값. 5년 총비용을 이 값과 맞댑니다", "1/22 1차안, 2/24 확정"),
]

# 사업화 1: 가격 모델(지불 방식) 대안. 모델, 지출 모양, 좋은 점, 확인할 것, 맞는 방향
PRICE = [
    ("일시 구매 + 유지보수 계약", "초기 지출이 크고, 연간 유지보수비", "자산을 가지며 5년 총비용이 대체로 낮음", "유지보수 요율, 보증 기간, 부품 공급 기간", "1·2·3"),
    ("리스·렌탈", "월 납입, 기간 뒤 반납·인수", "초기 지출이 작고, 기간 뒤 교체가 쉬움", "금융사 조건, 중도 해지 위약금, 인수 가격", "1(국내 공급사), 3은 국내 금융사 연계가 필요"),
    ("구독(장비 + 소프트웨어 + AS)", "월 요금, 약정 기간", "멈춘 기간 감액·가동률 보장을 계약에 넣을 수 있음", "가동률 보장, 감액, 해지·철수 조건(RFI C-5)", "공급사가 제공할 때(1·3)"),
    ("건당·성과 과금", "배송 건수만큼", "효과와 지출이 같이 움직임", "제공 여부, 최저 요금", "드묾, 확인만"),
]

# 사업화 1: 최종 선정 기준
SELECT = [
    "5년 총비용이 적용 상한 안에 든다(가격 모델이 달라도 같은 5년 기준으로 바꿔 맞댐)",
    "기대 효과를 시험으로 보인다: 설계 기준 1~3과 단계별 넘어가는 조건(오류율, 정시 시작률)",
    "공급·설치·운영 구조가 선다(아래 2): 공급 주체, 국내 AS, 부품 공급 기간, 응답 시간",
]

# 사업화 2: 구매·운영 구조. 항목, 무엇을 정하나, 방향별로 다른 점, 정하는 때
OPS = [
    ("공급·계약", "계약 주체, 가격 모델, 납기, 보증 기간, 부품 공급 연한, 단종·철수 통지, 도면·소스·API 권리",
     "1 국내 공급사 한 창구 · 2 제작사·부품처 여럿을 우리가 묶고 도면·소스를 받음 · 3 해외 제조사 + 수입·통관, 납기가 김",
     "RFI(12/22) 질의 → 계약(3월 초)"),
    ("설치·인수", "설치 책임, 현장 조건 점검표(전원·바닥·Wi-Fi), 공장·현장 인수시험 기준, 시범 운영 기간",
     "1 공급사 · 2 제작사 + 우리 · 3 국내 설치 대행을 따로 세움",
     "계약 때 기준, 설치 전 점검"),
    ("일상 운영", "보충 담당과 주기, 재고 대조, 멈춤·오출고 때 앞 단계(수동)로 돌아가는 절차, 교육·절차서",
     "세 방향 같음(공통 인터페이스·상태 모델 위에서)",
     "1단계 가동 전(방향 1은 4/30, 방향 3은 5/31)"),
    ("유지보수·AS", "1차 대응(원내 담당)과 2차 대응(공급사) 나눔, 응답·복구 시간, 원격 진단, 정기 점검, 원내 예비 부품 목록",
     "1 공급사 AS망 · 2 제작사 유지보수 계약 또는 자체, 예비 부품을 우리가 보관 · 3 국내 AS 대행 + 원내 예비 부품을 넉넉히",
     "계약(3월 초), 목록은 1단계 가동 전"),
    ("연동·데이터", "Clinic OS 연동 장애 대응, 소프트웨어 갱신 책임, 기록 보관과 계약 종료 때 데이터 인계",
     "공급사 API 범위에 따라 다름(1·3), 2는 우리가 정함",
     "연동 구조 확정 뒤"),
    ("책임·보험", "고장으로 시술이 늦을 때 책임, 제품 안전 책임(제조자·수입자), 보험",
     "3은 수입자가 제품 안전 책임을 짐",
     "계약(3월 초)"),
]

# 공급부터 운영까지 프로세스: 단계, 누가
FLOW = [
    ("발주·계약", "총괄"), ("제작·공장 인수시험", "공급사·제작사"), ("운송·설치", "공급사·대행"),
    ("현장 인수시험", "총괄 + 공급사"), ("시범 운영 2주", "원내 + 공급사"), ("정식 운영", "원내"),
    ("점검·장애 대응", "1차 원내, 2차 공급사"), ("교체·증설", "총괄"),
]

BIZ_TASKS = [
    (D(2026, 12, 16), D(2026, 12, 21), "RFI의 공급·AS·가격 모델 질의(C-2, C-3, C-5~C-7)가 세 방향 수신처 모두에 들어가는지 확인합니다."),
    (D(2027, 1, 4), D(2027, 1, 22), "효과와 비용 상한 1차안: 블루프린트 가정과 예산(결정 3)으로 연간 효과와 적용 상한을 냅니다. 개념 판정(1/29)에 씁니다."),
    (D(2027, 1, 11), D(2027, 2, 26), "구매·운영 구조 1차안: 공급·설치·AS 책임 나눔, 응답 시간, 부품 공급 연한, 계약 조건. 3월 초 계약에 넣습니다."),
    (D(2027, 2, 1), D(2027, 2, 26), "가격 모델 비교와 1·2단계 제품 최종 선정: 회신 견적을 같은 5년 총비용으로 바꿔 적용 상한과 맞대고, 선정 기준 3개로 고릅니다."),
    (D(2027, 2, 13), D(2027, 2, 24), "실측으로 상한 확정: 개원 4주 실측(오더당 키팅·운반 시간, 오류)으로 효과를 다시 내고 적용 상한을 확정합니다."),
    (D(2027, 3, 2), D(2027, 4, 30), "운영 프로세스: 보충, 재고 대조, 멈춤 때 수동 전환, 1차·2차 대응, 원내 예비 부품, 교육·절차서. 1단계 가동 전(방향 1은 4/30, 방향 3은 5/31)에 끝냅니다."),
    (D(2027, 6, 1), D(2027, 7, 30), "3단계 제품 선정과 운영 구조 확정: 1·2단계 운영 데이터로 효과와 비용을 다시 확인하고, 3단계 제품과 유지보수 계약을 정합니다."),
]

# 일정: (묶음, 이름, 시작, 끝, 임계)
TL = [
    ("공통 바탕", "도면 대조·반영 요청", D(2026, 12, 16), D(2026, 12, 19), True),
    ("공통 바탕", "공통 인터페이스·비용 틀", D(2026, 12, 16), D(2027, 1, 8), True),
    ("공통 바탕", "개원 실측 4주", D(2027, 1, 15), D(2027, 2, 12), False),
    ("개념 설계", "기능별 대안·비용표", D(2026, 12, 16), D(2026, 12, 31), True),
    ("개념 설계", "방향별 개념안", D(2027, 1, 4), D(2027, 1, 22), True),
    ("개념 설계", "비용 비교·개념 판정", D(2027, 1, 18), D(2027, 1, 29), True),
    ("방향 1 커스텀", "개조 사양", D(2026, 12, 16), D(2027, 1, 22), False),
    ("방향 1 커스텀", "국내 공급사 협의·데모 시험", D(2026, 12, 22), D(2027, 2, 26), False),
    ("방향 1 커스텀", "개조 제작·설치", D(2027, 3, 2), D(2027, 4, 30), True),
    ("방향 2 독자 설계", "개념·기본 설계", D(2026, 12, 16), D(2027, 3, 12), False),
    ("방향 2 독자 설계", "제작사 협의·선정", D(2027, 1, 11), D(2027, 3, 5), False),
    ("방향 2 독자 설계", "시제품 1호", D(2027, 3, 15), D(2027, 4, 30), False),
    ("방향 2 독자 설계", "시험·2호·현장 설치", D(2027, 5, 3), D(2027, 7, 30), False),
    ("방향 3 중국 + 인증", "모델·인증 경로", D(2026, 12, 16), D(2027, 1, 15), False),
    ("방향 3 중국 + 인증", "제조사 접촉·샘플 시험", D(2026, 12, 22), D(2027, 2, 26), False),
    ("방향 3 중국 + 인증", "양산·인증·통관", D(2027, 3, 2), D(2027, 5, 31), True),
    ("단계적 적용", "단계적 적용 안 수립(2/19 확정)", D(2027, 1, 4), D(2027, 2, 19), True),
    ("단계적 적용", "0 개원 수동(방향 3이면 5월까지)", D(2027, 1, 15), D(2027, 4, 30), False),
    ("단계적 적용", "1·2단계, 방향 1을 고르면(출고 5월, 운반 6월)", D(2027, 5, 3), D(2027, 9, 30), True),
    ("단계적 적용", "1·2단계, 방향 3을 고르면(출고 6월, 운반 7월)", D(2027, 6, 1), D(2027, 9, 30), True),
    ("단계적 적용", "3 완전 자동, 방향 2(판정 통과 시)", D(2027, 8, 2), D(2027, 9, 30), False),
    ("사업화", "효과·비용 상한 1차안", D(2027, 1, 4), D(2027, 1, 22), True),
    ("사업화", "구매·운영 구조 1차안", D(2027, 1, 11), D(2027, 2, 26), False),
    ("사업화", "가격 모델 비교·1·2단계 선정", D(2027, 2, 1), D(2027, 2, 26), True),
    ("사업화", "실측 반영·상한 확정", D(2027, 2, 13), D(2027, 2, 24), True),
    ("사업화", "운영 프로세스·교육", D(2027, 3, 2), D(2027, 4, 30), True),
    ("사업화", "3단계 선정·운영 구조 확정", D(2027, 6, 1), D(2027, 7, 30), False),
]

GATES = [
    (D(2026, 12, 20), "도면 확정", "lo"),
    (D(2027, 1, 15), "개원", "hi"),
    (D(2027, 1, 29), "개념 판정", "lo"),
    (D(2027, 2, 26), "제품 선정", "hi"),
    (D(2027, 5, 28), "시제품 판정", "lo"),
    (D(2027, 7, 30), "3단계 선정", "hi"),
]

# 판정 시점: 날짜, 이름, 무엇을 정하나, 무엇으로
GATE_ROWS = [
    (D(2026, 12, 20), "도면 확정", "공간 여유 규격", "도면 대조, 배치안"),
    (D(2027, 1, 29), "개념 판정", "방향마다 계속·축소·보류, 2월 시험 목록", "같은 비용 틀, 비용 상한 1차안, 판정 기준 5개"),
    (D(2027, 2, 19), "단계적 적용 안 확정", "단계별 적용 범위(층·방·품목), 넘어가는 조건, 수동 복귀 절차, 단계별 맡을 방향과 여는 시점", "개원 운영 기록, 방향별 개념안"),
    (D(2027, 2, 24), "비용 상한 확정·가격 모델 결정", "적용 상한 확정, 가격 모델(일시 구매·리스·구독 등)", "개원 4주 실측 효과, 5년 총비용 환산"),
    (D(2027, 2, 26), "협력사·제품 선정", "1·2단계 제품 최종 선정(방향 1 또는 3), 방향별 협력사, 계약 조건", "5년 총비용 대 적용 상한, 샘플·데모 시험, 공급·AS 조건, 단계적 적용 안(2/19), 가격 모델(2/24)"),
    (D(2027, 5, 28), "시제품 판정", "방향 2를 현장에 넣을지, 3단계 경로", "시제품 배출·인계 시험"),
    (D(2027, 7, 30), "3단계 선정·운영 구조 확정", "3단계 제품(방향 2 또는 1·3 인계 개조), 유지보수·예비 부품·AS 체계", "1·2단계 운영 데이터, 현장 시험, 5년 총비용 대 상한"),
]

# 리스크: 무엇, 왜, 먼저 하는 것
RISKS = [
    ("세 방향 병행으로 총괄 일이 넘침", "한 사람이 세 갈래 설계·협의를 동시에 끌고 갑니다.", "공통 인터페이스와 같은 비용 틀로 묶고, RFI는 국내·중국을 같은 질의로 보냅니다. 1/29에 방향별 계속·축소·보류를 정합니다."),
    ("장치 → 로봇 무인 인계가 미확인", "어느 방향에서도 상용 사례가 없습니다.", "1·2단계는 사람 1손을 허용해 먼저 열고, 인계는 방향 2 설계와 샘플 시험으로 따로 풉니다."),
    ("방향 1: 공급사가 개조를 거절하거나 비쌈", "국내 기성품은 결제 뒤 배출하게 만들어져 있습니다.", "개조 수락과 API 문서를 RFI 필수 조건으로 두고, 데모 장비로 확인합니다."),
    ("방향 2: 설계비·일정 초과, 제작 품질", "1호기 설계·제작비와 기간을 아직 알 수 없고, 재설계가 생길 수 있습니다.", "칸 배출형 단순 구조와 기성 모듈로 시작하고, 시제품 판정(5/28)을 둡니다. 도면·소스 소유권을 계약에 넣습니다."),
    ("방향 3: 인증 기간·비용, 국내 AS, 단종", "인증 기간과 비용 자료가 아직 없습니다.", "시험기관 견적을 12월에 먼저 받고, 모델 2개를 후보로 남기고, 예비 부품을 둡니다."),
    ("비용 상한의 근거가 약함", "효과(줄어드는 사람 시간)를 아직 재지 않았고, 예산 상한(결정 3)도 정해지지 않았습니다.", "1월에는 블루프린트 가정과 예산으로 1차안을 쓰고, 개원 4주 실측으로 2/24에 확정합니다."),
    ("공급·AS가 끊김", "단종, 해외 제조사 AS 지연, 제작사 폐업이면 장치를 고칠 수 없습니다.", "계약에 부품 공급 연한·응답 시간·철수 통지를 넣고, 방향 2는 도면·소스를 받고, 원내 예비 부품을 둡니다."),
    ("규제: 의료기기 해당 여부, 규제 품목", "전문의약품 장치 보관과 마약류 금고 기준이 걸립니다.", "규제 자문 질문지에 넣고, 해당 품목은 자동 출고에서 뺍니다."),
]

# 앞으로 3주: 날짜, 할 일, 필요한 것, 묶음
NEXT = [
    (D(2026, 12, 16), "공통 인터페이스 v0(트레이·도킹·명령)와 같은 비용 틀", "", "공통"),
    (D(2026, 12, 18), "도면 대조, 배치안, 선시공 반영 요청서", "자료 2·3", "공통"),
    (D(2026, 12, 18), "기능별 대안·비용표 초안(4판·구축 계획 단가)", "", "개념"),
    (D(2026, 12, 21), "RFI를 국내(방향 1)·중국(방향 3) 수신처로 나눠 확정, 공급·AS·가격 모델 질의 확인", "자료 4·5", "1·3"),
    (D(2026, 12, 22), "RFI 발송", "결정 5", "1·3"),
    (D(2026, 12, 23), "방향 2 구조 스케치 2안과 BOM 단가 조사 목록", "", "2"),
    (D(2026, 12, 28), "방향 3 인증 경로 정리, 시험기관 견적 요청", "", "3"),
    (D(2026, 12, 30), "방향 2 협력사 후보 목록(기구·판금, 제어·펌웨어)", "", "2"),
    (D(2027, 1, 5), "샘플 주문 비교(중국 샘플 vs 국내 데모)", "결정 5", "1·3"),
    (D(2027, 1, 8), "효과 지표와 비용 상한 계산식(예산, 회수 기간 3년)", "결정 3", "사업화"),
]

SOURCES = [
    "블루프린트(AI & Robotics System Blueprint, 22쪽): 운영 기준, 식별자, 예외 처리, 목표 일정",
    "docs/2026-12-09-low-cost-design.md: 묶음 P1~P4, 비용 항목, 위험과 확인 방법",
    "docs/2026-12-05-automation-build-plan.md: 사는가·고치는가·만드는가(Buy·Adapt·Make) 판단, 커스텀 개발 리스크",
    "docs/html/vending-dispense: 자판기 배출 방식 9가지, 락커 제어 보드",
    "docs/prework/rfi-draft.md: 공급사 정보 요청서(인증 질의 C-1 포함)",
    "docs/prework/owner-response-items.md: 발주자 자료·결정 번호",
]


def timeline():
    months = []
    m = date(2027, 1, 1)
    while m <= T1:
        months.append(m)
        m = date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    grid = "".join(f'<i class="vl" style="left:{pct(d):.2f}%"></i>' for d in months)
    keys = "".join(f'<i class="vl key" style="left:{pct(d):.2f}%"></i>' for d, _, _ in GATES)
    head = '<div class="tl-row tl-head"><div class="tl-lab"></div><div class="trk">'
    head += '<span class="mon" style="left:0">12월</span>'
    head += "".join(f'<span class="mon" style="left:{pct(d):.2f}%">{d.month}월</span>' for d in months)
    head += "</div></div>"
    rows, last = [], None
    for grp, name, s, t, crit in TL:
        if grp != last:
            rows.append(f'<div class="tl-row tl-grp"><div class="tl-lab">{e(grp)}</div><div class="trk">{grid}{keys}</div></div>')
            last = grp
        left, width = pct(s), pct(t) - pct(s) + 100 / TOTAL
        cls = "bar crit" if crit else "bar"
        lab = f"{md(s)}~" if t == T1 else f"{md(s)}~{md(t)}"
        rows.append(
            f'<div class="tl-row"><div class="tl-lab">{e(name)}<small>{lab}</small></div>'
            f'<div class="trk">{grid}{keys}<i class="{cls}" style="left:{left:.2f}%;width:{width:.2f}%" '
            f'title="{e(name)} {lab}"></i></div></div>'
        )
    gs = "".join(f'<span class="bp {pos}" style="left:{pct(d):.2f}%"><i></i><b>{e(t)}</b></span>' for d, t, pos in GATES)
    rows.append(f'<div class="tl-row tl-bp"><div class="tl-lab">판정 시점</div><div class="trk">{grid}{keys}{gs}</div></div>')
    return head + "".join(rows)


def track_svg():
    """공통 바탕 위에 제작 트랙(세 방향 × 설계·협력사·제작)과 적용 트랙(단계·사업화)."""
    out = [
        '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>'
    ]

    def box(x, y, w, h, t1, t2="", kind="ok", size=13):
        if kind == "hl":
            out.append(f'<g class="hl"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4"/>')
        else:
            dash = ' stroke-dasharray="5 3"' if kind == "dash" else ""
            out.append(f'<g><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="none" stroke="currentColor" stroke-width="1.3"{dash}/>')
        cy = y + h / 2
        if t2:
            out.append(f'<text x="{x + w / 2}" y="{cy - 4}" text-anchor="middle" font-size="{size}" font-weight="700">{e(t1)}</text>')
            out.append(f'<text x="{x + w / 2}" y="{cy + 13}" text-anchor="middle" font-size="11.5">{e(t2)}</text></g>')
        else:
            out.append(f'<text x="{x + w / 2}" y="{cy + 5}" text-anchor="middle" font-size="{size}" font-weight="700">{e(t1)}</text></g>')

    def arrow(x1, y1, x2, y2):
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="currentColor" stroke-width="1.4" marker-end="url(#ah)"/>')

    def text(x, y, t, size=12.5, bold=False, anchor="start", op=1):
        w = ' font-weight="700"' if bold else ""
        o = f' opacity="{op}"' if op < 1 else ""
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}"{w}{o}>{e(t)}</text>')

    # 공통 바탕
    out.append('<rect x="20" y="8" width="960" height="34" rx="4" fill="none" stroke="currentColor" stroke-width="1.3"/>')
    text(500, 30, "공통 바탕: 요구 정의(대부분 됨) · 공간 여유 규격 · 공통 인터페이스(트레이·도킹·명령) · 같은 비용 틀", 12.5, True, "middle")

    # 제작 트랙
    text(20, 70, "제품 제작", 14, True)
    cols = [(190, "개념 설계(비용)"), (390, "협력사 협의·선정"), (590, "제작")]
    for x, t in cols:
        text(x + 80, 70, t, 12, True, "middle", .8)
    lanes = [(84, "1 기존 제품 커스텀", "1·2단계로"), (138, "2 독자 설계·제작", "3단계 후보로"), (192, "3 중국 제품 + 인증", "1·2단계로")]
    for y, name, to in lanes:
        text(20, y + 26, name, 13, True)
        box(190, y, 160, 42, "설계", "", "hl")
        arrow(352, y + 21, 388, y + 21)
        box(390, y, 160, 42, "협력사", "", "ok")
        arrow(552, y + 21, 588, y + 21)
        box(590, y, 160, 42, "시제품 1·2호" if name.startswith("2") else "제작·인증" if name.startswith("3") else "개조 제작", "", "ok")
        arrow(752, y + 21, 788, y + 21)
        text(796, y + 26, to, 12.5)
    for x, t in [(370, "개념 판정 1/29"), (570, "제품 선정 2/26")]:
        out.append(f'<line x1="{x}" y1="78" x2="{x}" y2="240" stroke="currentColor" stroke-width="1.5" stroke-dasharray="4 3"/>')
        text(x, 254, t, 11.5, True, "middle")

    # 적용 트랙
    text(20, 292, "제품 적용", 14, True)
    phases = [("0 개원 수동", "1/15~"), ("1 자동 출고", "방향 1은 5월, 3은 6월"), ("2 로봇 운반", "6~7월, 사람 1손"), ("3 완전 자동", "8월~, 방향 2")]
    for i, (t1, t2) in enumerate(phases):
        x = 190 + i * 200
        box(x, 276, 180, 44, t1, t2, "ok" if i < 3 else "dash")
        if i < 3:
            arrow(x + 182, 298, x + 198, 298)
    text(20, 356, "사업화", 14, True)
    biz = [("효과·비용 상한", "1월 1차, 2월 실측 확정"), ("가격 모델 비교", "같은 5년 총비용으로"),
           ("제품 최종 선정", "2/26 1·2단계, 7/30 3단계"), ("구매·운영 구조", "공급·설치·AS, 4월까지")]
    for i, (t1, t2) in enumerate(biz):
        x = 190 + i * 200
        box(x, 336, 180, 44, t1, t2, "ok")
        if i < 3:
            arrow(x + 182, 358, x + 198, 358)
    return (
        '<svg viewBox="0 0 1000 392" role="img" aria-label="공통 바탕 위에 제품 제작 트랙이 있다. 기존 제품 커스텀, 독자 설계·제작, '
        '중국 제품과 인증의 세 방향이 각각 설계, 협력사, 제작으로 가고, 1월 29일 개념 판정과 2월 26일 협력사 선정을 지난다. '
        '아래 제품 적용 트랙은 개원 수동, 자동 출고(방향 1은 5월, 방향 3은 6월), 로봇 운반, 완전 자동(방향 2, 8월부터)의 네 단계다. 사업화는 효과와 비용 상한, 가격 모델 비교, 제품 최종 선정, 구매·운영 구조 순서다.">'
        + "".join(out)
        + "</svg>"
    )


def table(head, rows, cls="stack"):
    th = "".join(f"<th>{e(h)}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def compare_table():
    def cell(v, k):
        if isinstance(v, list):
            return f'<td class="{k}"><ul>' + "".join(f"<li>{e(x)}</li>" for x in v) + "</ul></td>"
        return f"<td>{e(v)}</td>"

    head = "<th></th>" + "".join(f"<th>방향 {d['no']}<br>{e(d['name'])}</th>" for d in DIRS)
    body = "".join(
        f"<tr><th scope=\"row\">{e(lab)}</th>" + "".join(cell(d[k], k) for d in DIRS) + "</tr>"
        for lab, k in COMPARE
    )
    return f'<div class="tw"><table class="cmp"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def blank_table(rows, head, sums=()):
    th = "".join(f"<th>{e(h)}</th>" for h in head)
    body = "".join(
        f'<tr class="{"sum" if a in sums else ""}"><td><b>{e(a)}</b></td><td>{e(b)}</td><td class="v"></td><td>{e(c)}</td></tr>'
        for a, b, c in rows
    )
    return f'<div class="tw"><table class="stack frame t1"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def frame_tables():
    t1 = blank_table(TARGET, ["항목", "무엇", "값", "출처"])
    dirs = [f"방향 {d['no']} {d['name']}" for d in DIRS]
    rows = []
    for a, b, c in FRAME:
        sum_row = a in ("첫 적용 합계", "연간 운영비", "5년 총비용")
        rows.append(
            f'<tr class="{"sum" if sum_row else ""}"><td><b>{e(a)}</b></td><td>{e(b)}</td>'
            + '<td class="v"></td>' * 3
            + f"<td>{e(c)}</td></tr>"
        )
    th = "".join(f"<th>{e(h)}</th>" for h in ["비용 항목", "무엇을 넣나", *dirs, "채우는 때·근거"])
    t2 = f'<div class="tw"><table class="stack frame t2"><thead><tr>{th}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    return t1, t2


def track_blocks():
    out = []
    for t in TRACK:
        cols = "".join(
            f'<div><h4>{e(n)} <span>{e(when)}</span></h4><ul>' + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul></div>"
            for n, when, items in t["stages"]
        )
        out.append(
            f'<article class="dir"><header><h3>방향 {t["no"]} {e(t["name"])}</h3>'
            f'<p class="gate">끝나는 조건: {e(t["gate"])}</p></header><div class="c3">{cols}</div></article>'
        )
    return "".join(out)


def build():
    concept = "".join(
        f'<li><span class="d">{md(s)}~{md(t)}</span><span>{e(x)}</span><span class="wc">{e(o)}</span></li>'
        for s, t, x, o in CONCEPT_TASKS
    )
    gate = "".join(f"<li>{e(x)}</li>" for x in CONCEPT_GATE)
    common = "".join(
        f'<li><b>{e(a)}</b> {e(b)} <span class="st {"now" if c == "지금" else "wait"}">{e(c)}</span></li>' for a, b, c in COMMON
    )
    drivers = [(f"<b>{e(a)}</b>", e(b), e(c)) for a, b, c in DRIVERS]
    t_target, t_frame = frame_tables()
    phases = [(f"<b>{e(a)}</b>", e(b), e(c), e(d), e(f), e(g)) for a, b, c, d, f, g in PHASES]
    price = [(f"<b>{e(a)}</b>", e(b), e(c), e(d), e(f)) for a, b, c, d, f in PRICE]
    ops = [(f"<b>{e(a)}</b>", e(b), e(c), e(d)) for a, b, c, d in OPS]
    flow = "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in FLOW)
    biztasks = "".join(f'<li><span class="d">{md(s)}~{md(t)}</span><span>{e(x)}</span></li>' for s, t, x in BIZ_TASKS)
    gates = [(md(d), f"<b>{e(n)}</b>", e(w), e(b)) for d, n, w, b in GATE_ROWS]
    risks = [(f"<b>{e(a)}</b>", e(b), e(c)) for a, b, c in RISKS]
    nxt = "".join(
        f'<li><span class="d">{md(d)}</span><span>{e(t)}</span>'
        + (f'<span class="st wait">{e(n)}</span>' if n else '<span class="st now">지금</span>')
        + f'<span class="wc">{e(w)}</span></li>'
        for d, t, n, w in NEXT
    )
    html = TEMPLATE
    for k, v in {
        "{{AS_OF}}": f"{AS_OF.year}-{AS_OF.month:02d}-{AS_OF.day:02d}",
        "{{TRACK_SVG}}": track_svg(),
        "{{COMPARE}}": compare_table(),
        "{{DRIVERS}}": table(["비용 항목", "설계로 줄이는 법", "해당 방향"], drivers),
        "{{TARGET}}": t_target,
        "{{FRAME}}": t_frame,
        "{{COMMON}}": common,
        "{{CONCEPT}}": concept,
        "{{GATE}}": gate,
        "{{TRACK}}": track_blocks(),
        "{{PHASES}}": table(["단계", "자동", "사람 몫", "시기(추정)", "맡을 방향", "넘어가는 조건"], phases),
        "{{EFFECT}}": blank_table(EFFECT, ["항목", "무엇·계산", "값", "근거·채우는 때"], ("연간 효과", "적용 상한")),
        "{{PRICE}}": table(["가격 모델", "지출 모양", "좋은 점", "확인할 것", "맞는 방향"], price),
        "{{SELECT}}": "".join(f"<li>{e(x)}</li>" for x in SELECT),
        "{{OPS}}": table(["항목", "무엇을 정하나", "방향별로 다른 점", "정하는 때"], ops),
        "{{FLOW}}": flow,
        "{{BIZTASKS}}": biztasks,
        "{{TIMELINE}}": timeline(),
        "{{GATES}}": table(["날짜", "판정", "무엇을 정하나", "무엇으로"], gates),
        "{{RISKS}}": table(["리스크", "왜", "먼저 하는 것"], risks),
        "{{NEXT}}": nxt,
        "{{SOURCES}}": "".join(f"<li>{e(s)}</li>" for s in SOURCES),
    }.items():
        html = html.replace(k, v)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(OUT, len(html))


TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>배송 자동화 추진 계획</title>
<meta name="claude:search" content="의원 물품 배송 자동화의 추진 계획. 비용을 넣은 개념 설계를 중심으로 기존 제품 소폭 커스텀, 독자 설계·제작, 중국 제품과 인증의 세 방향을 나란히 비교하고, 방향마다 설계·협력사 선정·제작 단계, 개원 뒤 단계적 적용, 사업화(효과와 비용 상한으로 제품 최종 선정, 공급·설치·운영 구조), 일정과 판정 시점, 리스크, 앞으로 3주 할 일을 정리했다. 민트 색 머리에 추진 구조 도식, 비교표, 간트형 일정표가 있다. 추진 계획서, 개념 설계 비교.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600&family=Noto+Sans+KR:wght@400;500;700&display=swap">
<style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#0b0b0b);--ink:light-dark(#111,#f1f1f1);--mute:light-dark(#555,#a8a8a8);--line:light-dark(#e2e2e2,#2b2b2b);--soft:light-dark(#f3f3f3,#171717);--mint:#b8f5d0;--field:light-dark(#b8f5d0,#0b0b0b);--fink:light-dark(#0b0b0b,#b8f5d0);--hd:"Space Grotesk","Noto Sans KR",sans-serif}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,"Noto Sans KR",sans-serif;overflow-x:clip}
pre,.scroll{overflow-x:auto}.scroll a{flex:none}code{overflow-wrap:anywhere}html{scroll-padding-top:72px}
a{color:inherit}
.wrap{max-width:1240px;margin:0 auto;padding:0 20px}
h1,h2,h3{font-family:var(--hd);line-height:1.1;margin:0;word-break:keep-all}
h1{font-size:clamp(34px,5vw,50px)}
h2{font-size:clamp(26px,3.4vw,34px);margin-bottom:10px}
h3{font-size:20px}
h4{font-size:13px;margin:14px 0 4px;color:var(--mute);font-weight:600}
p,li{word-break:keep-all;overflow-wrap:anywhere}
.hero{background:var(--field);color:var(--fink);padding:28px 0 26px}
.kick{font-size:14px;margin:0 0 14px;font-weight:600}
.lead{font-size:clamp(18px,2.1vw,21px);line-height:1.5;max-width:64ch;margin:16px 0 8px}
.must{font-size:16.5px;max-width:68ch;margin:0}
.must b{border-bottom:2px solid currentColor}
.kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:2px;margin-top:20px;border-top:2px solid currentColor}
.kpis div{padding:12px 12px 0 0}
.kpis b{display:block;font-family:var(--hd);font-size:clamp(24px,3vw,34px);line-height:1.1}
.kpis span{font-size:14px}
@media(max-width:720px){.kpis{grid-template-columns:repeat(2,minmax(0,1fr))}}
.sys{overflow-x:auto;margin:22px 0 0;border-top:2px solid currentColor;padding-top:12px}
.sys svg{display:block;width:100%;min-width:820px;height:auto;color:var(--fink);font-family:Inter,"Noto Sans KR",sans-serif}
.sys text{fill:currentColor}
.sys .hl rect{fill:var(--fink)}.sys .hl text{fill:var(--field)}
.sys p{font-size:14px;margin:6px 0 0;max-width:80ch}
nav.toc{border-bottom:1px solid var(--line);background:var(--bg)}
nav.toc .scroll{display:flex;gap:6px;padding:8px 0}
nav.toc a{text-decoration:none;font-size:14px;padding:10px 12px;border-radius:999px;border:1px solid var(--line);white-space:nowrap}
nav.toc a:hover,nav.toc a:focus-visible{border-color:var(--ink);outline:none}
@media(min-width:900px){nav.toc{position:sticky;top:0;z-index:5}}
section{padding:40px 0 8px}
section>.wrap>p.sub{color:var(--mute);margin:0 0 18px;max-width:74ch}
h3.sm{font-size:18px;margin:28px 0 8px}
.tw{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:15px}
th{text-align:left;font-size:13px;color:var(--mute);font-weight:600;border-bottom:2px solid var(--ink);padding:8px 10px 6px 0;vertical-align:bottom}
td{border-bottom:1px solid var(--line);padding:9px 10px 9px 0;vertical-align:top;word-break:keep-all;overflow-wrap:anywhere}
.cmp{min-width:860px;table-layout:fixed}
.cmp thead th{font-family:var(--hd);font-size:17px;color:var(--ink);line-height:1.2}
.cmp thead th:first-child{width:9.5rem}
.cmp tbody th{font-size:13.5px;color:var(--mute);border-bottom:1px solid var(--line);vertical-align:top;padding-top:10px}
.cmp td{font-size:14.5px}
.cmp ul{margin:0;padding-left:16px}.cmp li{margin:2px 0}
.cmp td.good,.cmp td.bad{background:light-dark(#f4fdf7,#0f1712)}.cmp td.bad{background:light-dark(#fafafa,#141414)}
.cmp td{padding-left:8px}
.frame td.v{background:var(--soft);border-left:2px solid var(--bg);min-width:6rem}
.frame.t1 td:nth-child(3){width:22%}
.frame tr.sum td{border-top:2px solid var(--ink);font-weight:600}
.frame.stack td.v:empty{display:table-cell}
@media(max-width:600px){.frame.stack td.v:empty{display:flow-root;min-height:1.7em;margin:2px 0}.frame.t1 td:nth-child(3){width:auto}}
@media(max-width:600px){.cmp{min-width:720px}.cmp thead th:first-child{width:6.4rem}.cmp tbody th,.cmp thead th:first-child{position:sticky;left:0;background:var(--bg);z-index:1}}
.flow{list-style:none;padding:0;margin:6px 0 4px;display:grid;grid-template-columns:repeat(auto-fit,minmax(118px,1fr));gap:6px;counter-reset:f}
.flow li{counter-increment:f;border:1px solid var(--line);border-radius:6px;padding:8px 10px;font-size:14px;line-height:1.35}
.flow li b{display:block}.flow li b::before{content:counter(f) ". ";color:var(--mute);font-weight:600}
.flow li span{color:var(--mute);font-size:13px}
.cols2{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:28px}
@media(max-width:760px){.cols2{grid-template-columns:minmax(0,1fr);gap:0}}
.box{border-top:2px solid var(--ink);padding-top:10px}
.box h3{font-size:18px;margin-bottom:6px}
.common{list-style:none;padding:0;margin:0}
.common li{border-bottom:1px solid var(--line);padding:8px 0}
.gate-l{margin:0;padding-left:20px}.gate-l li{margin:5px 0}
.week{list-style:none;padding:0;margin:0;max-width:980px}
.week li{display:grid;grid-template-columns:6.6rem minmax(0,1fr) auto 4.4rem;gap:10px;align-items:baseline;border-bottom:1px solid var(--line);padding:9px 0}
.week.two li{grid-template-columns:6.6rem minmax(0,1fr)}
.week.tri li{grid-template-columns:6.6rem minmax(0,1fr) 12rem}
.week .d{font-family:var(--hd);font-weight:700;white-space:nowrap}
.week .wc{color:var(--mute);font-size:13.5px;text-align:right}
@media(max-width:600px){.week li,.week.tri li,.week.two li{grid-template-columns:6.4rem minmax(0,1fr);row-gap:4px}.week .st,.week .wc{grid-column:2;justify-self:start;text-align:left}}
.st{display:inline-block;font-size:12px;font-weight:600;border:1px solid var(--ink);border-radius:4px;padding:0 6px;margin-left:4px;white-space:nowrap}
.st.now{background:var(--mint);color:#0b0b0b;border-color:#0b0b0b}
.dir{border-top:2px solid var(--ink);padding:16px 0 14px}
.dir header{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 18px}
.dir .gate{margin:0;font-weight:600;font-size:15px}
.c3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px}
@media(max-width:760px){.c3{grid-template-columns:minmax(0,1fr);gap:0}}
.c3 h4 span{font-weight:400;margin-left:4px}
.c3 ul{margin:0;padding-left:18px}.c3 li{margin:4px 0;font-size:15px}
.c3>div:first-child h4{color:var(--ink)}
.tl{overflow-x:auto;margin-top:10px}
.tl-in{min-width:740px}
.tl-row{display:grid;grid-template-columns:12.5rem minmax(0,1fr);align-items:stretch}
@media(max-width:600px){.tl-in{min-width:660px}.tl-row{grid-template-columns:9.6rem minmax(0,1fr)}}
.tl-lab{padding:5px 10px 5px 0;font-size:13.5px;line-height:1.2;border-bottom:1px solid var(--line)}
.tl-lab small{display:block;color:var(--mute);font-size:12px}
.tl-grp .tl-lab{padding-top:12px;font-weight:700;font-size:14px;border-bottom:0}
.tl-grp .trk{border-bottom:0;min-height:30px}
.trk{position:relative;border-bottom:1px solid var(--line);min-height:36px}
.vl{position:absolute;top:0;bottom:0;width:1px;background:var(--line)}
.vl.key{width:0;border-left:2px dashed var(--ink);opacity:.45}
.bar{position:absolute;top:10px;height:16px;border:1.5px solid var(--ink);background:var(--soft);border-radius:3px;min-width:5px}
.bar.crit{background:var(--mint);border-color:light-dark(#111,#b8f5d0)}
.tl-head .trk,.tl-head .tl-lab{border-bottom:2px solid var(--ink);min-height:30px}
.mon{position:absolute;top:6px;font-size:13px;font-weight:600;padding-left:4px}
.tl-bp .tl-lab{padding-top:24px;font-weight:600}
.tl-bp .trk{min-height:64px}
.bp{position:absolute;top:0;bottom:0}
.bp i{position:absolute;top:26px;left:-6px;width:12px;height:12px;transform:rotate(45deg);border:2px solid var(--ink);background:var(--bg)}
.bp b{position:absolute;transform:translateX(-50%);font-size:12px;white-space:nowrap;font-weight:600}
.bp.hi b{top:6px}.bp.lo b{top:42px}
.bp:first-of-type b{transform:none;left:-6px}
.note{font-size:14px;color:var(--mute);margin:10px 0 0;max-width:80ch}
.src{font-size:14px;color:var(--mute);padding-left:18px}
footer{padding:20px 0 40px}
@media(max-width:600px){table{font-size:13px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:8em;text-align:start}.stack td::before{content:attr(data-l);float:inline-start;width:7.5em;margin-inline-start:-8em;white-space:normal;color:var(--mute)}.stack td:empty{display:none}}
</style><script>new MutationObserver(()=>{for(const c of document.querySelectorAll('.stack td:not([data-l])')){let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}).observe(document,{childList:true,subtree:true})</script></head>
<body>
<header class="hero"><div class="wrap">
<p class="kick">자동화 총괄 작업용 · {{AS_OF}} 기준 · 개념 설계 단계</p>
<h1>배송 자동화 추진 계획</h1>
<p class="lead">요구 정의는 대부분 됐고, 지금 가장 어려운 일은 비용 안에 들어오는 개념 설계입니다. 세 방향을 같은 요구와 같은 비용 틀로 나란히 설계하고, 제품 제작과 제품 적용·사업화를 함께 진행합니다. 개원 때 자동화를 맞출 수 없으니 적용은 네 단계로 나눕니다.</p>
<p class="must">이번 주: 세 방향이 함께 쓸 <b>공통 인터페이스</b>(트레이·도킹·명령)와 <b>같은 비용 틀</b>을 먼저 만들고, 도면(자료 2·3)으로 공간 여유 규격을 12/20 전에 넣습니다.</p>
<div class="kpis">
<div><b>1/29</b><span>개념 판정, 방향별 계속·축소·보류</span></div>
<div><b>2/26</b><span>제품 선정, 5년 총비용 대 비용 상한</span></div>
<div><b>5~6월</b><span>1단계 자동 출고(방향 1은 5월, 3은 6월)</span></div>
<div><b>8월~</b><span>3단계 완전 자동(추정)</span></div>
</div>
<figure class="sys">{{TRACK_SVG}}<p>칠한 칸이 지금 가장 어려운 개념 설계입니다. 점선 칸은 인계가 풀려야 열리는 단계입니다. 사업화의 비용 상한이 1/29 개념 판정과 2/26 제품 선정의 기준이 됩니다.</p></figure>
</div></header>

<nav class="toc"><div class="wrap scroll">
<a href="#concept">개념 설계</a><a href="#frame">공통 비용 틀</a><a href="#make">제품 제작</a><a href="#apply">단계적 적용</a><a href="#biz">사업화</a><a href="#plan">일정·판정</a><a href="#risks">리스크</a><a href="#next">앞으로 3주</a>
</div></nav>

<section id="concept"><div class="wrap">
<h2>개념 설계: 세 방향을 같은 비용 틀로 나란히</h2>
<p class="sub">방향 1은 빠르고, 방향 2는 무인 인계에 가장 가깝고 원가를 우리가 정하며, 방향 3은 선택지가 넓습니다. 각자의 우려가 달라 1/29까지 셋을 함께 설계하고 판정합니다.</p>
{{COMPARE}}
<h3 class="sm" id="frame">공통 비용 틀: 적용 대상과 설계가 정해지면 채웁니다</h3>
<p class="sub">방향별 비용은 설계가 끝나지 않았고 적용 대상도 정하지 않아 아직 공란입니다. 먼저 적용 대상을 정하고, 세 방향이 아래 칸을 같은 기준으로 채웁니다. 5년 총비용은 <a href="#biz">사업화</a>의 적용 상한과 맞대어 최종 선정에 씁니다.</p>
<h4>1. 적용 대상(비용 계산의 전제)</h4>
{{TARGET}}
<h4>2. 비용 항목</h4>
{{FRAME}}
<h3 class="sm">비용을 좌우하는 것과 설계로 줄이는 법</h3>
{{DRIVERS}}
<div class="cols2" style="margin-top:28px">
<div class="box"><h3>세 방향이 함께 쓰는 공통 바탕</h3><ul class="common">{{COMMON}}</ul></div>
<div class="box"><h3>1/29 개념 판정 기준</h3><ul class="gate-l">{{GATE}}</ul><p class="note">방향마다 계속, 범위 축소, 보류 중 하나로 정하고, 남은 미확인을 2월 시험 목록으로 넘깁니다.</p></div>
</div>
<h3 class="sm">개념 설계 할 일</h3>
<ul class="week tri">{{CONCEPT}}</ul>
</div></section>

<section id="make"><div class="wrap">
<h2>제품 제작: 방향마다 설계 → 협력사 협의·선정 → 제작</h2>
<p class="sub">세 방향을 2/26 협력사 선정까지 함께 끌고 갑니다. 그 뒤에는 첫 의원 1·2단계를 맡을 방향(1 또는 3)과, 3단계 후보인 방향 2를 나눠 진행합니다.</p>
{{TRACK}}
</div></section>

<section id="apply"><div class="wrap">
<h2>단계적 적용: 개원은 수동, 고른 방향에 따라 5~6월부터 한 단계씩</h2>
<p class="sub">개원(1월 중순)에 자동화를 맞출 수 없으므로, 사람 손을 한 구간씩 덜어 냅니다. 여는 시점은 2/26에 고른 방향에 따라 다르고(방향 1은 5월, 방향 3은 6월), 3단계는 방향 2의 시제품 판정(5/28)에 달려 있습니다. 단계마다 장치나 로봇이 멈추면 앞 단계 방식으로 돌아갑니다. 단계별 적용 범위·넘어가는 조건·수동 복귀 절차·맡을 방향을 담은 단계적 적용 안은 협력사 선정의 기준이므로 2/19까지 확정합니다(1/4부터, 개원 운영 기록 반영). VIP실은 모든 단계에서 직원이 전달합니다(블루프린트).</p>
{{PHASES}}
</div></section>

<section id="biz"><div class="wrap">
<h2>사업화: 비용 상한으로 제품을 고르고, 공급·설치·운영 구조를 만듭니다</h2>
<p class="sub">사업화는 두 가지입니다. 1) 제품의 효과와 지출할 수 있는 비용의 상한을 정해, 이를 달성하는 제품을 최종 선정합니다. 2) 고른 제품을 안정적으로 공급·설치·운영할 구조와 프로세스를 설계합니다.</p>
<h3 class="sm">1. 비용 구조·가격 모델 설계: 효과 → 비용 상한 → 최종 선정</h3>
<p class="note" style="margin:0 0 6px">값은 실측과 예산 결정 전이라 공란입니다. 적용 상한은 1/22에 1차안(개념 판정용), 2/24에 실측으로 확정(제품 선정용)합니다.</p>
<h4>효과와 비용 상한</h4>
{{EFFECT}}
<h4>가격 모델(지불 방식) 대안</h4>
{{PRICE}}
<p class="note">가격 모델이 달라도 공통 비용 틀의 5년 총비용으로 바꿔 같은 기준으로 맞댑니다(RFI C-5·C-6).</p>
<div class="box" style="margin-top:18px"><h3>최종 선정 기준</h3><ul class="gate-l">{{SELECT}}</ul><p class="note">1·2단계 제품은 2/26, 3단계 제품은 7/30에 이 기준으로 고릅니다.</p></div>
<h3 class="sm">2. 제품 구매·운영 구조 설계: 안정적으로 공급·설치·운영하기</h3>
<h4>공급부터 운영까지 프로세스</h4>
<ol class="flow">{{FLOW}}</ol>
<h4>정해야 할 구조</h4>
{{OPS}}
<h3 class="sm">할 일</h3><ul class="week two">{{BIZTASKS}}</ul>
</div></section>

<section id="plan"><div class="wrap">
<h2>일정과 판정 시점</h2>
<p class="sub">민트 막대는 첫 의원 적용을 정하는 경로입니다. 날짜는 RFI 회신, 샘플 도착, 인증 기간에 따라 움직이는 추정입니다.</p>
<div class="tl"><div class="tl-in">{{TIMELINE}}</div></div>
<h3 class="sm">판정 시점</h3>
{{GATES}}
</div></section>

<section id="risks"><div class="wrap">
<h2>리스크: 병행의 부담과 방향별 약점</h2>
{{RISKS}}
</div></section>

<section id="next"><div class="wrap">
<h2>앞으로 3주</h2>
<p class="sub">도면 확정, RFI 발송, 방향 2 착수까지입니다. 민트 표시는 자료 없이 할 수 있는 일입니다.</p>
<ul class="week">{{NEXT}}</ul>
</div></section>

<footer id="src"><div class="wrap">
<h4>근거</h4>
<ul class="src">{{SOURCES}}</ul>
</div></footer>
</body>
</html>
"""

if __name__ == "__main__":
    build()
