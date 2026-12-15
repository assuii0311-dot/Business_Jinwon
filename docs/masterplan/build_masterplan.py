"""배송 자동화 적용 계획 페이지(자동화 총괄 작업용, 장비 미확정 기준)를 만든다.

python3 docs/masterplan/build_masterplan.py
→ docs/html/master-plan/index.html

발주자와 합의할 내용이 아니라, 자동화 시스템을 붙이려면 총괄이 무슨 일을 어떤 순서로 해야 하는지를 정리한다.
날짜는 추정이다. RFI 회신과 샘플 도착이 정해지면 TL과 WS의 날짜만 고치고 다시 돌린다.
"자료 n"은 docs/prework/owner-response-items.md의 자료 번호다.
"""
from datetime import date
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "html" / "master-plan" / "index.html"

AS_OF = date(2026, 12, 15)
T0, T1 = date(2026, 12, 15), date(2027, 7, 31)
TOTAL = (T1 - T0).days + 1


def e(s):
    return escape(s, quote=True)


def pct(d):
    return (d - T0).days / TOTAL * 100


def md(d):
    return f"{d.month}/{d.day}"


D = date

# 작업 흐름: 코드, 이름, 내 시간(추정), 확정하는 것, 이미 있는 것, 할 일(언제·무엇이 있어야, 내용), 산출물, 끝나는 조건
WS = [
    dict(
        id="w1", code="W1", name="공간·동선", days="4~6일",
        aim="로봇이 다닐 길, 출고 장치·도킹·충전·수취 자리, 공사에 넣을 규격을 정합니다.",
        have="선시공 규격표(12/10 계획 동기화 2절), 후보 로봇별 최소 통로 폭",
        tasks=[
            ("now", "지금", "도면 대조표를 만듭니다. 후보 로봇 1대 최소 통로(선반 견인형 650mm, Pudu T300 600mm·컨베이어 모듈 750mm, 롤러 일체형 추정 0.7~1.0m), 사람과 엇갈리는 구간 +약 0.6m, 문 폭, 장치 앞 도킹 1m×1m를 칸으로 둡니다. 도면이 오면 하루 안에 판정할 수 있게 합니다."),
            ("wait", "자료 2·3", "출고 지점에서 시술실마다 경로를 따라 통과·주의·불가를 표시하고 거리를 잽니다."),
            ("wait", "자료 2·3", "배치안 2개를 그립니다. A는 장치 앞 컨베이어·도킹 + 복도 쪽 수취대(P1·P2), B는 문 옆 선반 자리(P4)입니다. 둘 다 출고 장치 1~2곳, 충전 자리, AP 위치를 넣습니다."),
            ("wait", "자료 3", "선시공 반영 요청서를 씁니다. 문턱 제거, 바닥 평탄도, 장치 자리 전원·하중, 충전 전원, AP, 벽 개구 위치, 자동문 배관입니다."),
            ("later", "개원 전후", "현장에서 실제 통로 폭과 장애물을 확인하고, 동선을 따라 Wi-Fi 신호를 잽니다."),
            ("later", "로봇 도입", "공급사와 지도를 만들고 금지·감속 구역, 충전·대기 자리를 맞춥니다."),
        ],
        out="도면 대조표, 배치안 A·B, 선시공 반영 요청서, 현장 측정 기록",
        gate="반영 요청이 도면에 들어감(12/20경)",
    ),
    dict(
        id="w2", code="W2", name="물품·키트", days="6~8일",
        aim="자동으로 낼 품목, 칸 구성, 키트 규칙, 트레이·통 규격, 보충 방법을 정합니다.",
        have="수치 기준서 양식 2절(품목), 자판기 배출 방식 조사",
        tasks=[
            ("now", "지금", "품목 분류 기준을 정합니다. 자동 출고(칸에 맞고 상온·비규제), 조건부(개조 칸·냉장형 필요), 수동(마약류·대형·불규칙 포장), 방 비치로 나눕니다."),
            ("wait", "자료 4", "대표 품목 20~30종을 분류하고, 출고 방식(엘리베이터·XY, 락커, 칼럼·나선)마다 맞는 품목 수를 셉니다."),
            ("wait", "자료 6·7", "칸 맞춤표를 만듭니다. 품목마다 칸 크기, 칸당 적재량, 보충 주기를 정하고, 장치 대수(1대에 약 35~70종)를 냅니다."),
            ("wait", "자료 7", "키트 규칙을 정합니다. 시술별로 매번 배송할 품목·개수, 1회 최대 부피·무게를 내고, 여기서 트레이·통 바닥 치수안을 뽑습니다."),
            ("wait", "자료 9", "시험 품목 10~20종을 형태별로 고르고 품목별 시험지를 만듭니다."),
            ("later", "계약 후", "보충 절차를 정합니다. 칸 바코드를 찍고, 앞에서 꺼내고 뒤로 채우고, 유효기간을 칸에 표시합니다."),
        ],
        out="품목 분류표, 칸 맞춤표, 키트 규칙, 트레이·통 규격안, 보충 절차서",
        gate="자동 출고 품목이 키트 품목의 80% 이상인지 판정(기준은 안)",
    ),
    dict(
        id="w3", code="W3", name="용량·대수", days="2~3일",
        aim="로봇 대수, 출고 장치 처리량, RFI와 계약에 넣을 성능 조건을 숫자로 만듭니다.",
        have="4판 처리량 예시: 로봇 1대 시간당 P1 약 30회, P2 12~15회, P4 10~15회",
        tasks=[
            ("now", "지금", "용량 계산표를 만듭니다. 입력은 피크 시간당 오더, 키트당 품목 수, 경로 거리, 속도, 품목 1개 배출 시간(10~20초), 충전 주기이고, 출력은 1회 왕복 시간, 로봇 대수, 장치 시간당 배출 수입니다."),
            ("wait", "자료 2·5", "값을 넣어 묶음별 대수와 피크 대기시간을 내고, RFI 성능 조건으로 옮깁니다."),
            ("later", "개원 4주 기록", "실측값으로 다시 돌려 대수를 확정하고, 사람 1명이 피크를 감당하는지 봅니다."),
        ],
        out="용량 계산표, RFI 성능 조건, 대수 확정",
        gate="대수와 성능 기준이 계약 사양에 들어감",
    ),
    dict(
        id="w4", code="W4", name="출고 장치", days="15~20일",
        aim="출고 방식과 제품, 칸 구성, 외부 명령·완료 회신 방식, 인수 기준을 정합니다.",
        have="RFI 개정판 4절, 처음 후보 XY 로봇팔 + 엘리베이터 자판기(594만~1,320만 원/대), 결제 없이 배출하는 방법 3가지",
        tasks=[
            ("wait", "자료 4·5", "RFI (가)를 채워 12/22에 보냅니다. 필수 조건은 결제 없는 외부 주문 명령표, 완료·실패 회신, 배출구 개조 견적·납기, 국내 설치·AS·인증 포함가입니다."),
            ("wait", "12/22~", "샘플 후보 2곳의 납기와 가격을 비교해 1월 초에 주문합니다. 국내 재고가 있는 곳을 먼저 봅니다."),
            ("wait", "RFI 회신", "회신 비교표를 만듭니다. 필수 조건을 못 맞춘 곳은 빼고, 남은 곳만 같은 유형 안에서 점수를 매깁니다."),
            ("later", "샘플 도착", "배출 시험: 시험 품목마다 50회 이상 내려 걸림, 파손, 두 개 동시 배출을 셉니다."),
            ("later", "샘플 도착", "명령 → 배출 → 회신 100회: 누락, 지연, 잘못 배출을 셉니다. 회신이 없으면 무게·ID 센서로 대신하는 안을 시험합니다."),
            ("later", "형상 결정 후", "장치 사양서와 공장·현장 인수시험 항목을 씁니다."),
            ("later", "설치", "인수시험을 하고 출고 기록과 재고를 대조합니다."),
        ],
        out="RFI 회신 비교표, 샘플 시험 결과, 장치 사양서, 인수시험 기록",
        gate="배출·회신 시험 통과(2/26), 현장 인수(5/28)",
    ),
    dict(
        id="w5", code="W5", name="인계·운반·수취", days="12~16일",
        aim="장치에서 로봇으로 넘기는 방식, 로봇 유형, 시술실에 두는 방식, 묶음을 정합니다. 시스템이 성립하는지가 여기서 갈립니다.",
        have="묶음 P1·P2·P4 설계, RFI 5~7절, 사람 없이 넘기는 데 가까운 사례 3건",
        tasks=[
            ("now", "지금", "인계 목업을 설계합니다. 슈트 폭을 로봇 도킹 오차(게시값 ±10mm)보다 넓게 잡고, 도킹 신호는 기성 광 데이터 전송 장치로 맞춥니다."),
            ("wait", "12/22", "RFI (나) 롤러 상부 로봇, (다) 선반 견인 로봇, 수취대·선반 제작을 보냅니다. 데모와 단기 임대가 되는지 묻습니다."),
            ("later", "샘플 도착", "인계 시험 100회: 샘플 장치 + 로봇(데모 또는 목업 대차)으로 하고 실패 유형을 셉니다."),
            ("later", "샘플 도착", "하역 시험: 수취대에 굴려 넣기, 또는 선반 도킹을 목업으로 반복합니다."),
            ("later", "3월", "실증: 장치 + 로봇 1대 + 수취 1곳으로 실제 동선을 100회 연속 돌리고, 사람이 손댄 횟수를 셉니다."),
            ("later", "로봇 도입", "시범 시나리오를 돌립니다. 피크, 변경 재배송, 인수 반려, 장애물 정지, 문 닫힘, 통신 끊김, 충전 교대입니다."),
        ],
        out="인계 목업, 시험·실증 기록, 묶음 결정서, 시범 보고",
        gate="인계 시험 판정(2/26), 실증 통과(3/26), 시범 통과(6/30)",
    ),
    dict(
        id="w6", code="W6", name="연동·관제", days="10~14일",
        aim="배송 주문이 장치·로봇 명령이 되고 상태가 돌아오는 규칙과 예외 처리를 정합니다. 개발은 개발사가 하고, 총괄은 명세와 시험을 맡습니다.",
        have="블루프린트 2.4 식별자 안(일부 빈칸), 2.5 RES 예외, 상태값 AWAITING_RECEIPT·DELIVERED, 결제 이벤트 Invoice.Paid",
        tasks=[
            ("now", "지금", "상태 모델 v0를 씁니다. 결제 완료 → 배송 주문 → 출고 요청 → 배출 완료·실패 → 미션 생성 → 도착 → 하역 → AWAITING_RECEIPT → DELIVERED이고, 반려·재배송·취소로 갈라집니다."),
            ("now", "지금", "식별자 표를 채웁니다. fulfillment_id, cargo_id, mission_id, robot_task_id를 누가 만들고 어디에 두는지 2.4 빈칸을 메웁니다."),
            ("now", "지금", "예외 규칙 초안을 씁니다. 배출 실패, 인계 실패, 도착 뒤 수령 없음, 반려, 로봇 정지마다 누구에게 알리고 어디로 돌아가는지 정합니다."),
            ("wait", "자료 8", "연동 구조를 정합니다. Clinic OS가 장치·로봇 API를 바로 부를지, 얇은 중계 서비스를 둘지 RES 개발 주체와 맞춥니다."),
            ("wait", "RFI 회신·자료 10", "장치·로봇 API를 상태 모델에 대조하고 빈 곳을 표시합니다."),
            ("later", "실증 전", "모의 장치·로봇으로 연동 시험 시나리오를 돌립니다."),
            ("later", "도입", "장치 연동(4~5월), 로봇 미션·상태 연동(5~6월)을 시험합니다."),
        ],
        out="상태 모델, 식별자 표, 예외 규칙, 연동 명세, 연동 시험 기록",
        gate="실증 전 모의 연동 통과, 시범에서 상태 누락 0건",
    ),
    dict(
        id="w7", code="W7", name="운영 전환", days="6~9일",
        aim="개원부터 쓸 수동 방식과 기준선 측정, 보충·장애·수동 복귀 절차, 운영 지표를 정합니다.",
        have="수치 기준서 양식, 운영 전환 순서(수동 → 장치 키팅 → 로봇 배송)",
        tasks=[
            ("wait", "1월 초", "수동 운영 기록 양식을 만듭니다. 오더당 키팅·운반·인수 시간, 의료인 변경률, 반려율, 피크 시간당 오더입니다."),
            ("later", "개원 4주", "기록을 모아 분석합니다(자료 11). W3 재계산과 진행 범위 판정에 씁니다."),
            ("later", "장치 도입", "보충 절차, 장치가 멈출 때 수동 키팅으로 돌아가는 절차를 쓰고 교육합니다."),
            ("later", "로봇 도입", "로봇이 멈출 때 사람 운반으로 돌아가는 절차와 운영 지표(정시 시작률, 물품 오류율, 100회당 사람 개입)를 정합니다."),
            ("later", "7월", "운영 책임자에게 넘길 인계 목록을 만듭니다."),
        ],
        out="기록 양식, 기준선 분석, 절차서, 운영 지표",
        gate="인수",
    ),
]

# 일정 막대: (작업 흐름 코드, 이름, 시작, 끝, 임계 경로)
TL = [
    ("W1", "도면 대조·반영 요청", D(2026, 12, 16), D(2026, 12, 19), True),
    ("W1", "현장 측정", D(2027, 1, 11), D(2027, 1, 22), False),
    ("W1", "지도·충전 자리", D(2027, 5, 17), D(2027, 5, 28), False),
    ("W2", "대표 품목 분류", D(2026, 12, 18), D(2026, 12, 21), True),
    ("W2", "칸 맞춤·키트 규칙", D(2027, 1, 8), D(2027, 1, 22), False),
    ("W2", "시험 품목 확보", D(2027, 1, 22), D(2027, 1, 29), False),
    ("W3", "계산표·성능 조건", D(2026, 12, 16), D(2026, 12, 21), True),
    ("W3", "실측 재계산", D(2027, 2, 16), D(2027, 2, 26), False),
    ("W4", "RFI 발송·회신", D(2026, 12, 22), D(2027, 1, 19), True),
    ("W4", "샘플 주문·도착", D(2027, 1, 5), D(2027, 2, 5), True),
    ("W4", "배출·회신 시험", D(2027, 2, 8), D(2027, 2, 26), True),
    ("W4", "사양·인수 항목", D(2027, 3, 2), D(2027, 4, 9), False),
    ("W4", "제작·설치·인수", D(2027, 4, 12), D(2027, 5, 28), True),
    ("W5", "인계 목업", D(2027, 1, 5), D(2027, 2, 5), False),
    ("W5", "인계·하역 시험", D(2027, 2, 15), D(2027, 2, 26), True),
    ("W5", "실증 100회", D(2027, 3, 2), D(2027, 3, 26), True),
    ("W5", "로봇 설치·시범", D(2027, 5, 17), D(2027, 6, 30), True),
    ("W6", "상태 모델·예외 v0", D(2026, 12, 16), D(2027, 1, 8), False),
    ("W6", "연동 구조·API 대조", D(2027, 1, 12), D(2027, 2, 12), False),
    ("W6", "모의 연동 시험", D(2027, 2, 15), D(2027, 3, 12), False),
    ("W6", "장치·로봇 연동", D(2027, 4, 19), D(2027, 6, 30), False),
    ("W7", "기록 양식", D(2027, 1, 4), D(2027, 1, 14), False),
    ("W7", "개원 4주 기록·분석", D(2027, 1, 15), D(2027, 2, 26), False),
    ("W7", "절차서·교육", D(2027, 4, 12), D(2027, 5, 28), False),
    ("W7", "지표·인계", D(2027, 6, 1), D(2027, 7, 30), False),
]

# 판정 시점(점선). 이름은 아래 줄에 위·아래 번갈아 단다.
GATES = [
    (D(2026, 12, 20), "도면 확정", "lo"),
    (D(2027, 1, 15), "개원", "hi"),
    (D(2027, 2, 26), "출고·인계 판정", "lo"),
    (D(2027, 3, 26), "실증 판정", "hi"),
    (D(2027, 5, 28), "장치 인수", "lo"),
    (D(2027, 6, 30), "시범 판정", "hi"),
]

# 내가 정하거나 권고안을 낼 기술 결정: 결정, 선택지, 판정 기준(안), 근거 작업, 시점
DECISIONS = [
    ("배치안", "A 컨베이어·수취대 / B 선반 자리 / 둘 다 남김", "경로마다 통로가 로봇 최소 폭 이상(엇갈리는 구간은 +0.6m), 장치 앞 1m×1m", "W1", D(2026, 12, 19)),
    ("선시공 반영 범위", "공통 규격만 / + 벽 개구 위치 / + 선반 자리", "공사 뒤에 고치면 비싼 것만 넣음", "W1", D(2026, 12, 19)),
    ("RFI 성능 조건", "피크 처리량, 키트당 품목 수, 최대 거리", "피크 시간당 오더 × 여유 1.3", "W3", D(2026, 12, 21)),
    ("자동 출고 품목 범위", "전 품목 / 상온·비규제만 / 대표 품목만", "키트 품목의 80% 이상이 자동 출고되면 진행", "W2", D(2027, 1, 22)),
    ("출고 장치 대수", "1대 / 2대 / 냉장형 추가", "자동 출고 품목 수 ÷ 대당 35~70종, 냉장 품목 수", "W2", D(2027, 1, 22)),
    ("트레이·통 바닥 규격", "후보 2~3개", "1회 최대 부피·무게가 들어가고 배출구·로봇 상판·수취대에 함께 맞음", "W2·W5", D(2027, 1, 22)),
    ("연동 구조", "직접 호출 / 중계 서비스", "공급사 API 범위, RES 개발 주체", "W6", D(2027, 2, 12)),
    ("출고 방식·제품", "엘리베이터·XY / 락커 / 수동 키팅 유지", "품목마다 50회에 걸림 1회 이하·파손 0, 명령 100회에 회신 누락 0", "W4", D(2027, 2, 26)),
    ("인계·운반 묶음", "P1 대기열 / P2 직접 / P4 선반 교체 / 부분 자동 / 수동 유지", "인계 100회에 실패 2회 이하, 피크 처리량 충족, 예산 안", "W5", D(2027, 2, 26)),
    ("진행 범위", "완전 자동 / 부분 자동(장치만)부터 / 수동 유지", "개원 4주 실측: 사람 1명이 피크를 감당하면 부분 자동부터 권고", "W3·W7", D(2027, 2, 26)),
    ("로봇 대수", "1대 / 2대", "피크 오더 ÷ 1대 시간당 회수, 충전 교대(선반 견인형 약 2시간 운행·2시간 충전)", "W3", D(2027, 3, 26)),
    ("실증 통과", "계약 진행 / 묶음 변경", "100회 연속에 사람 개입 2회 이하", "W5", D(2027, 3, 26)),
]

# 기다리는 것: 무엇, 막히는 작업, 언제까지 와야, 늦으면
WAITS = [
    ("도면(자료 2·3)", "W1 대조·배치안·반영 요청", D(2026, 12, 17), "벽 개구는 위치만 남기고, 장비와 무관한 규격(문턱, 전원, AP)만 넣습니다."),
    ("대표 품목·물량(자료 4·5)", "W2 분류, W3 성능 조건 → RFI", D(2026, 12, 18), "시술 메뉴에서 대표 품목을 직접 뽑고, 물량은 가정값으로 RFI를 보냅니다."),
    ("공급사 접촉 명의(결정 5)", "RFI 발송, 샘플 주문", D(2026, 12, 18), "RFI를 질의 형태(견적 없음)로 먼저 보내 회신 기간을 앞당깁니다."),
    ("샘플 장치 도착", "W4·W5 시험 전부 → 묶음 결정", D(2027, 2, 5), "국내 재고·전시 장비로 시험하거나, 목업 대차로 인계 시험부터 합니다."),
    ("Clinic OS 현황·연동 문서(자료 8·10)", "W6 연동 구조, 모의 시험", D(2027, 1, 8), "상태 모델과 모의 장치로 먼저 시험하고, 실증은 수동 트리거로 돌립니다."),
]

# 리스크: 막히는 곳, 왜, 가장 빨리 확인하는 법, 알게 되는 때, 안 되면, 시스템 성립을 가르는가
RISKS = [
    ("장치 → 로봇 무인 인계", "상용 사례가 없습니다. 가까운 사례는 서빙 로봇 쟁반, 스마트 픽업함, 도킹 특허뿐입니다.", "목업 대차 + 샘플로 인계 100회", "2월", "선반째 받는 P4, 또는 장치 + 사람 운반(부분 자동)", True),
    ("품목 배출 걸림·파손", "앰플·바이알·불규칙 포장. 나선식은 걸림·낙하 파손이 알려져 있고, 실패율 공개값이 없습니다.", "품목마다 50회 배출, 떨어뜨리지 않는 엘리베이터·XY식만 시험", "2월", "맞지 않는 품목은 수동 출고나 방 비치", True),
    ("외부 명령·완료 회신 없음", "자판기는 결제 뒤 배출하게 만들어져 있습니다. 완료 회신이 문서로 확인된 곳은 1곳입니다.", "RFI 필수 조건, 샘플로 명령 100회", "1월 회신, 2월 시험", "무게·ID 센서로 출고를 확인하고, 명령표가 없으면 탈락", True),
    ("물량이 적어 효과가 작음", "의원 규모 직접 자료가 거의 없고, 물량이 적으면 비용이 뒤집힌다는 자료가 많습니다.", "개원 4주 기록", "2월 말", "부분 자동이나 수동 유지를 권고", False),
    ("통로·문·단차", "롤러 일체형은 최소 통로 공개값이 없습니다(추정 0.7~1.0m).", "도면 대조", "12/17", "선반 견인형, 자동문, 경로 변경", False),
    ("연동 지연", "RES를 누가 만드는지 정해지지 않았습니다.", "자료 8, 상태 모델 v0 공유", "1월 초", "모의 장치로 먼저 시험, 연동 범위를 줄여 실증", False),
    ("샘플 조달 지연", "해외 운송·통관이 끼면 4~6주가 걸립니다(추정).", "견적 때 납기 확인", "12월 말", "국내 재고·전시 장비, 목업으로 인계부터", False),
    ("Wi-Fi 음영·통신 끊김", "로봇이 길에서 멈추거나 상태가 빠집니다.", "개원 전후 동선 측정", "1월", "AP 추가(선시공에 배관 여유)", False),
    ("보충 실수·유효기간", "장치는 칸 단위로만 압니다. 잘못 채우면 잘못 나갑니다.", "샘플 시험 때 보충 절차도 시험", "2월", "칸 바코드 스캔, 출고 무게 확인", False),
    ("규제 품목", "마약류는 이중 잠금 금고에 둬야 합니다. 전문의약품 장치 보관은 확인이 필요합니다.", "규제 자문 질문지", "1월", "해당 품목은 수동 보관·출고", False),
    ("한 대 고장", "장치나 로봇이 멈추면 배송 전체가 멈춥니다. 해외 제품은 부품이 늦습니다.", "RFI에서 국내 AS·부품 확인", "1월", "수동 복귀 절차, 예비 부품", False),
]

# 앞으로 3주: 날짜, 할 일, 필요한 것(없으면 지금 가능), 작업 흐름
NEXT = [
    (D(2026, 12, 16), "상태 모델 v0와 식별자 표", "", "W6"),
    (D(2026, 12, 16), "용량 계산표 틀", "", "W3"),
    (D(2026, 12, 16), "도면 대조표(로봇별 최소 폭·도킹·문)", "", "W1"),
    (D(2026, 12, 17), "품목 분류 기준", "", "W2"),
    (D(2026, 12, 18), "도면 대조, 배치안 A·B", "자료 2·3", "W1"),
    (D(2026, 12, 19), "선시공 반영 요청서", "자료 3", "W1"),
    (D(2026, 12, 19), "대표 품목 분류, 계산표에 물량 넣기", "자료 4·5", "W2·W3"),
    (D(2026, 12, 21), "RFI 성능 조건·품목 첨부 확정", "W2·W3 결과", "W4·W5"),
    (D(2026, 12, 22), "RFI (가)(나)(다) 발송", "결정 5", "W4·W5"),
    (D(2026, 12, 30), "샘플 후보 2곳 납기·가격 비교, 예외 규칙 초안, 인계 목업 설계", "", "W4·W5·W6"),
    (D(2027, 1, 8), "시험 계획서(배출·회신·인계 판정 기준), 수동 운영 기록 양식", "", "W4·W5·W7"),
]

SOURCES = [
    "블루프린트(AI & Robotics System Blueprint, 22쪽): 운영 기준, 식별자(2.4), 예외 처리(2.5), 목표 일정, 실행 목록",
    "docs/2026-12-09-low-cost-design.md: 묶음 P1~P4, 처리량, 위험과 확인 방법, 확인 순서",
    "docs/2026-12-10-status-and-plan-sync.md: 선시공 규격, 현재 판단",
    "docs/prework/rfi-draft.md: 공급사 정보 요청서 개정판",
    "docs/prework/numeric-baseline-template.md: 수치 기준서 양식",
    "docs/prework/owner-response-items.md: 발주자 자료 번호(자료 1~11, 결정 1~6)",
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

    names = {w["code"]: w["name"] for w in WS}
    ids = {w["code"]: w["id"] for w in WS}
    rows, last = [], None
    for code, name, s, t, crit in TL:
        if code != last:
            rows.append(
                f'<div class="tl-row tl-grp"><div class="tl-lab"><a href="#{ids[code]}">{code} {e(names[code])}</a></div>'
                f'<div class="trk">{grid}{keys}</div></div>'
            )
            last = code
        left, width = pct(s), pct(t) - pct(s) + 100 / TOTAL
        cls = "bar crit" if crit else "bar"
        rows.append(
            f'<div class="tl-row"><div class="tl-lab">{e(name)}<small>{md(s)}~{md(t)}</small></div>'
            f'<div class="trk">{grid}{keys}<i class="{cls}" style="left:{left:.2f}%;width:{width:.2f}%" '
            f'title="{e(name)} {md(s)}~{md(t)}"></i></div></div>'
        )
    gs = "".join(
        f'<span class="bp {pos}" style="left:{pct(d):.2f}%"><i></i><b>{e(t)}</b></span>' for d, t, pos in GATES
    )
    rows.append(f'<div class="tl-row tl-bp"><div class="tl-lab">판정 시점</div><div class="trk">{grid}{keys}{gs}</div></div>')
    return head + "".join(rows)


def system_svg():
    """물품 흐름 6구간과 그 위의 연동 신호. 상용 사례가 없는 인계 구간을 칠한다."""
    xs = [100, 260, 420, 580, 740, 900]
    bw = 140
    # 구간: 이름, 장치, 상태, 작업 흐름, 모양(hl 칠함, test 점선, ok 실선)
    nodes = [
        ("보충", "사람이 품목별로 채움", "절차만 정하면 됨", "W2·W7", "ok"),
        ("자동 선택·배출", "출고 장치", "배출·외부 명령 시험", "W4", "test"),
        ("인계", "장치 → 로봇", "상용 사례 없음", "W5", "hl"),
        ("운반", "로봇", "기성품, 통로 확인", "W1·W5", "ok"),
        ("하역", "수취대 또는 선반", "목업 시험", "W5", "test"),
        ("복귀", "빈 용기·선반 회수", "묶음에 따라 다름", "W5", "test"),
    ]
    sig = ["재고 수량·보충 알림", "출고 명령·완료 회신", "도킹·인계 신호", "미션 생성·도착", "AWAITING_RECEIPT → DELIVERED", "다음 미션·충전"]
    out = [
        '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>',
        '<text x="30" y="22" font-size="13" font-weight="700" fill="currentColor">연동(W6): 결제 완료(Invoice.Paid)로 배송 주문이 생기면 구간마다 아래 신호가 오갑니다</text>',
    ]
    for x, s in zip(xs, sig):
        out.append(f'<rect x="{x - bw / 2}" y="38" width="{bw}" height="40" rx="4" fill="none" stroke="currentColor" stroke-width="1"/>')
        if " → " in s and len(s) > 14:
            a, b = s.split(" → ")
            out.append(f'<text x="{x}" y="55" text-anchor="middle" font-size="11" fill="currentColor">{e(a)}</text>')
            out.append(f'<text x="{x}" y="70" text-anchor="middle" font-size="11" fill="currentColor">→ {e(b)}</text>')
        else:
            out.append(f'<text x="{x}" y="62" text-anchor="middle" font-size="12" fill="currentColor">{e(s)}</text>')
        out.append(f'<line x1="{x}" y1="78" x2="{x}" y2="150" stroke="currentColor" stroke-width="1" stroke-dasharray="3 3"/>')
    out.append('<text x="30" y="140" font-size="13" font-weight="700" fill="currentColor">물품 흐름</text>')
    for i, (x, (t, sub, st, w, kind)) in enumerate(zip(xs, nodes)):
        x0 = x - bw / 2
        if kind == "hl":
            out.append(f'<g class="hl"><rect x="{x0}" y="150" width="{bw}" height="92" rx="4"/>')
        else:
            dash = ' stroke-dasharray="5 3"' if kind == "test" else ""
            sw = 2 if kind == "test" else 1.2
            out.append(f'<g><rect x="{x0}" y="150" width="{bw}" height="92" rx="4" fill="none" stroke="currentColor" stroke-width="{sw}"{dash}/>')
        out.append(f'<text x="{x}" y="176" text-anchor="middle" font-size="15" font-weight="700">{e(t)}</text>')
        out.append(f'<text x="{x}" y="196" text-anchor="middle" font-size="12">{e(sub)}</text>')
        out.append(f'<text x="{x}" y="217" text-anchor="middle" font-size="11.5" font-weight="700">{e(st)}</text>')
        out.append(f'<text x="{x}" y="234" text-anchor="middle" font-size="11" opacity=".75">{e(w)}</text></g>')
        if i < len(xs) - 1:
            out.append(f'<line x1="{x + bw / 2 + 2}" y1="196" x2="{xs[i + 1] - bw / 2 - 3}" y2="196" stroke="currentColor" stroke-width="1.6" marker-end="url(#ah)"/>')
    out.append(
        f'<polyline points="{xs[5]},242 {xs[5]},270 {xs[1]},270 {xs[1]},245" fill="none" stroke="currentColor" '
        'stroke-width="1.2" marker-end="url(#ah)"/>'
    )
    out.append(f'<text x="{(xs[1] + xs[5]) / 2}" y="290" text-anchor="middle" font-size="12" fill="currentColor">로봇이 출고 장치로 돌아와 반복합니다</text>')
    return (
        '<svg viewBox="0 0 1000 300" role="img" aria-label="물품 흐름은 보충, 자동 선택·배출, 인계, 운반, 하역, 복귀의 여섯 구간이고 '
        '로봇이 출고 장치로 돌아와 반복한다. 인계 구간은 상용 사례가 없고, 배출·하역·복귀는 시험이 필요하다. 위에는 구간마다 오가는 연동 신호가 있다.">'
        + "".join(out)
        + "</svg>"
    )


def ws_block(w):
    tasks = "".join(
        f'<li><span class="st {k}">{e(lab)}</span> {e(t)}</li>' for k, lab, t in w["tasks"]
    )
    return (
        f'<article class="stage" id="{w["id"]}"><header><h3>{w["code"]} {e(w["name"])}</h3>'
        f'<p class="when">내 시간 약 {e(w["days"])}(추정)</p></header>'
        f'<p class="aim">{e(w["aim"])}</p><div class="cols"><div><h4>할 일</h4><ul>{tasks}</ul></div>'
        f'<div class="side"><h4>이미 있는 것</h4><p>{e(w["have"])}</p><h4>산출물</h4><p>{e(w["out"])}</p>'
        f'<h4>끝나는 조건</h4><p class="gate">{e(w["gate"])}</p></div></div></article>'
    )


def table(head, rows, cls="stack"):
    th = "".join(f"<th>{e(h)}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def build():
    dec_rows = [(f"<b>{e(a)}</b>", e(b), e(c), e(w), md(d)) for a, b, c, w, d in DECISIONS]
    wait_rows = [(f"<b>{e(a)}</b>", e(b), md(d), e(f)) for a, b, d, f in WAITS]
    risk_rows = [
        (f'<b>{e(a)}</b>' + ('<span class="cp">성립을 가름</span>' if k else ""), e(b), e(c), e(d), e(f))
        for a, b, c, d, f, k in RISKS
    ]
    nxt = "".join(
        f'<li><span class="d">{md(d)}</span><span>{e(t)}</span>'
        + (f'<span class="st wait">{e(n)}</span>' if n else '<span class="st now">지금</span>')
        + f'<span class="wc">{e(w)}</span></li>'
        for d, t, n, w in NEXT
    )
    html = TEMPLATE
    for k, v in {
        "{{AS_OF}}": f"{AS_OF.year}-{AS_OF.month:02d}-{AS_OF.day:02d}",
        "{{SYSTEM}}": system_svg(),
        "{{TIMELINE}}": timeline(),
        "{{WS}}": "".join(ws_block(w) for w in WS),
        "{{DECISIONS}}": table(["결정", "선택지", "판정 기준(안)", "근거 작업", "시점"], dec_rows),
        "{{WAITS}}": table(["기다리는 것", "막히는 작업", "와야 할 때", "늦으면"], wait_rows),
        "{{RISKS}}": table(["막히는 곳", "왜", "가장 빨리 확인하는 법", "알게 되는 때", "안 되면"], risk_rows),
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
<title>배송 자동화 적용 계획</title>
<meta name="claude:search" content="의원 물품 배송 자동화를 실제로 붙이기 위한 자동화 총괄의 작업 계획. 공간·동선, 물품·키트, 용량·대수, 출고 장치, 인계·운반·수취, 연동·관제, 운영 전환의 일곱 갈래 작업마다 할 일, 산출물, 끝나는 조건을 적고, 작업별 일정, 기술 결정과 판정 기준, 기다리는 것과 리스크, 앞으로 3주 할 일을 정리했다. 민트 색 머리에 물품 흐름 구간 도식, 간트형 일정표와 표가 있다. 실행 계획서, 작업 분해 구조.">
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
.lead{font-size:clamp(18px,2.1vw,21px);line-height:1.5;max-width:62ch;margin:16px 0 8px}
.must{font-size:16.5px;max-width:66ch;margin:0}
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
section>.wrap>p.sub{color:var(--mute);margin:0 0 18px;max-width:72ch}
h3.sm{font-size:18px;margin:26px 0 8px}
.tl{overflow-x:auto;margin-top:10px}
.tl-in{min-width:700px}
.tl-row{display:grid;grid-template-columns:12.5rem minmax(0,1fr);align-items:stretch}
@media(max-width:600px){.tl-in{min-width:640px}.tl-row{grid-template-columns:9.4rem minmax(0,1fr)}}
.tl-lab{padding:5px 10px 5px 0;font-size:13.5px;line-height:1.2;border-bottom:1px solid var(--line)}
.tl-lab small{display:block;color:var(--mute);font-size:12px}
.tl-grp .tl-lab{padding-top:12px;font-weight:700;font-size:14px;border-bottom:0}
.tl-grp .tl-lab a{text-decoration:none}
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
.tw{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:15px}
th{text-align:left;font-size:13px;color:var(--mute);font-weight:600;border-bottom:2px solid var(--ink);padding:8px 10px 6px 0}
td{border-bottom:1px solid var(--line);padding:9px 10px 9px 0;vertical-align:top;word-break:keep-all;overflow-wrap:anywhere}
.stage{border-top:2px solid var(--ink);padding:16px 0 18px}
.stage header{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 14px}
.when{margin:0;color:var(--mute);font-size:14.5px}
.cp{display:inline-block;margin-left:8px;background:var(--mint);color:#0b0b0b;font-size:12px;font-weight:600;padding:1px 8px;border-radius:999px;white-space:nowrap}
.aim{margin:8px 0 0;font-size:16.5px;max-width:80ch}
.cols{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(0,1fr);gap:26px}
@media(max-width:760px){.cols{grid-template-columns:minmax(0,1fr);gap:0}}
.cols ul{margin:0;padding-left:0;list-style:none}
.cols li{margin:7px 0}
.side p{margin:0}
.gate{font-weight:600}
.st{display:inline-block;font-size:12px;font-weight:600;border:1px solid var(--ink);border-radius:4px;padding:0 6px;margin-right:4px;white-space:nowrap}
.st.now{background:var(--mint);color:#0b0b0b;border-color:#0b0b0b}
.st.later{border-style:dashed;color:var(--mute);border-color:var(--mute)}
.week{list-style:none;padding:0;margin:0;max-width:900px}
.week li{display:grid;grid-template-columns:3.6rem minmax(0,1fr) auto 5.6rem;gap:10px;align-items:baseline;border-bottom:1px solid var(--line);padding:9px 0}
.week .d{font-family:var(--hd);font-weight:700}
.week .wc{color:var(--mute);font-size:13.5px;text-align:right}
@media(max-width:600px){.week li{grid-template-columns:3.2rem minmax(0,1fr);row-gap:4px}.week .st{grid-column:2;justify-self:start}.week .wc{grid-column:2;text-align:left}}
.src{font-size:14px;color:var(--mute);padding-left:18px}
footer{padding:20px 0 40px}
@media(max-width:600px){table{font-size:13px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:8em;text-align:start;white-space:normal}.stack td::before{content:attr(data-l);float:inline-start;width:7.5em;margin-inline-start:-8em;white-space:normal;color:var(--mute)}.stack td:empty{display:none}}
</style><script>new MutationObserver(()=>{for(const c of document.querySelectorAll('.stack td:not([data-l])')){let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}).observe(document,{childList:true,subtree:true})</script></head>
<body>
<header class="hero"><div class="wrap">
<p class="kick">자동화 총괄 작업용 · {{AS_OF}} 기준 · 출고 장치와 로봇은 아직 정하지 않음</p>
<h1>배송 자동화 적용 계획</h1>
<p class="lead">자동화를 붙이는 일은 일곱 갈래이고, 순서는 출고 장치에서 로봇으로 넘기는 구간이 정합니다. 이 구간은 상용 사례가 없어 2월 말 샘플 시험에서 판정이 나기 전까지 어느 묶음에도 묶이지 않게 일합니다.</p>
<p class="must">자료 없이 지금 시작할 일: <b>상태 모델과 식별자 표</b>, <b>용량 계산표</b>, <b>도면 대조표</b>, <b>품목 분류 기준</b>. 도면(자료 2·3)이 오면 하루 안에 판정하고, 12/22에 RFI를 보냅니다.</p>
<div class="kpis">
<div><b>12/20경</b><span>도면 확정, 공간 규격 마감</span></div>
<div><b>12/22</b><span>RFI 발송, 샘플 주문 준비</span></div>
<div><b>2/26</b><span>출고·인계 판정, 묶음 결정</span></div>
<div><b>55~75일</b><span>내 작업 시간, 7개월(추정)</span></div>
</div>
<figure class="sys">{{SYSTEM}}<p>칠한 칸은 상용 사례가 없는 구간, 점선 칸은 시험으로 확인할 구간, 실선 칸은 기성품이나 절차로 되는 구간입니다. 아래 W1~W7은 각 구간을 맡는 작업 흐름입니다.</p></figure>
</div></header>

<nav class="toc"><div class="wrap scroll">
<a href="#plan">작업 일정</a><a href="#ws">작업 흐름 7개</a><a href="#decisions">내가 내릴 결정</a><a href="#blocks">기다리는 것과 리스크</a><a href="#next">앞으로 3주</a><a href="#src">근거</a>
</div></nav>

<section id="plan"><div class="wrap">
<h2>작업 일정: 12월은 공간과 사양, 2월은 시험, 3월부터 실증과 도입</h2>
<p class="sub">민트 막대가 임계 경로입니다. 점선은 판정 시점이고, 날짜는 RFI 회신과 샘플 도착에 따라 움직이는 추정입니다.</p>
<div class="tl"><div class="tl-in">{{TIMELINE}}</div></div>
<p class="note">블루프린트 목표(출고 장치 4월 초, 완전 자동 5월 중순)보다 장치는 약 2개월, 로봇은 1.5~2.5개월 늦습니다. 샘플 시험과 실증을 계약 앞에 두기 때문입니다.</p>
</div></section>

<section id="ws"><div class="wrap">
<h2>작업 흐름 7개: 할 일, 이미 있는 것, 끝나는 조건</h2>
<p class="sub">표시는 시작 조건입니다. <span class="st now">지금</span>은 자료 없이 시작할 수 있고, <span class="st">자료 n</span>은 발주자 요청 문서의 자료 번호가 와야 하며, <span class="st later">점선</span>은 앞 작업이나 장비가 있어야 합니다.</p>
{{WS}}
</div></section>

<section id="decisions"><div class="wrap">
<h2>내가 내릴 결정 12개: 앞의 3개는 이번 주</h2>
<p class="sub">총괄이 정하거나 권고안을 낼 기술 결정입니다. 판정 기준은 제 안이며, 시험 계획서를 쓸 때 숫자를 고정합니다.</p>
{{DECISIONS}}
</div></section>

<section id="blocks"><div class="wrap">
<h2>기다리는 것과 리스크: 성립을 가르는 것은 세 구간</h2>
<h3 class="sm">기다리는 것</h3>
{{WAITS}}
<h3 class="sm">리스크</h3>
{{RISKS}}
</div></section>

<section id="next"><div class="wrap">
<h2>앞으로 3주</h2>
<p class="sub">도면 확정과 RFI 발송까지 할 일입니다. 민트 표시는 자료 없이 할 수 있는 일입니다.</p>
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
