"""배송 자동화 전체 계획 페이지(장비 미확정 기준)를 만든다.

python3 docs/masterplan/build_masterplan.py
→ docs/html/master-plan/index.html

날짜는 추정이다. RFI 회신과 샘플 도착이 정해지면 STAGES의 날짜만 고치고 다시 돌린다.
"""
from datetime import date
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "html" / "master-plan" / "index.html"

AS_OF = date(2026, 12, 13)
T0, T1 = date(2026, 12, 13), date(2027, 7, 31)
TOTAL = (T1 - T0).days + 1


def e(s):
    return escape(s, quote=True)


def pct(d):
    return (d - T0).days / TOTAL * 100


def md(d):
    return f"{d.month}/{d.day}"


# 단계: 이름, 시작, 끝, 임계 경로 여부, 목적, 할 일(담당, 내용), 산출물, 넘어가는 조건, 막히면
STAGES = [
    dict(
        id="kickoff", name="착수 합의", s=date(2026, 12, 14), t=date(2026, 12, 16), crit=True,
        aim="결정권과 범위를 먼저 정해, 뒤의 일이 승인 없이 버려지지 않게 합니다.",
        tasks=[
            ("총괄", "발주자 응답 항목 문서와 선시공 규격표를 보냅니다. 블루프린트로 채운 칸은 맞는지만 확인받습니다."),
            ("발주자", "결정 1(공사 도면에 규격을 넣을 권한)과 결정 2(예산 상한, 공통 기반을 어느 예산에 넣을지)를 정합니다."),
            ("발주자", "결정권자와 자료 창구를 정합니다."),
            ("발주자", "블루프린트 실행 목록에서 완료로 표시된 03·04·08의 결과물(실측 도면, 기준 소요시간과 수요 가정, 개원 운영 범위)을 넘깁니다."),
            ("총괄·발주자", "자동화 총괄의 범위, 결정 권한, 보상을 합의합니다."),
        ],
        out="합의서, 결정 1·2 회신",
        gate="누가 도면 반영을 승인하는지 정해짐",
        fallback="회신이 늦으면 장비와 무관한 최소 규격(문턱 제거, 전원, Wi-Fi)만 인테리어 쪽에 먼저 권고합니다.",
    ),
    dict(
        id="envelope", name="선시공 규격 확정", s=date(2026, 12, 14), t=date(2026, 12, 20), crit=True,
        aim="공사 뒤에 고치면 비싼 것만 도면에 넣습니다. 어느 장비를 고르든 맞는 여유 규격입니다.",
        tasks=[
            ("총괄", "실측 도면으로 통로 폭·문 폭·회전 공간을 대조합니다. 로봇 1대 최소 통로는 선반 견인형 650mm, Pudu T300 600mm(컨베이어 모듈 750mm)이고, 롤러 일체형은 공개값이 없어 0.7~1.0m로 봅니다(추정). 사람과 엇갈리려면 약 0.6m를 더합니다."),
            ("총괄", "규격표를 확정합니다: 문턱 제거, 바닥 평탄도, 출고 장치 자리 1~2곳의 전원과 바닥 하중, 그 앞 도킹 공간 1m×1m 이상, 로봇 충전 자리 전원, 동선 전체 Wi-Fi(AP 위치)."),
            ("발주자", "수취대·회수 칸 벽 개구를 정합니다. 위치만 남기고 뚫지 않을지(나중에 내기 쉬운 벽체로), 개구 없이 선반 교체형(P4)을 기본으로 둘지 고릅니다."),
            ("발주자", "시술실 문 옆 선반 자리 2곳을 남길지 정합니다. 피난 통로 폭 밖, 벽 쪽 오목한 곳입니다."),
            ("인테리어", "도면에 반영합니다."),
        ],
        out="선시공 규격표, 반영 도면",
        gate="도면 반영 승인(12월 20일경 도면 확정)",
        fallback="벽 개구를 정하지 못하면 '위치만 남김'으로 둡니다. 개원 뒤에 내면 비용이 크게 늡니다.",
    ),
    dict(
        id="explore", name="자료 수집과 공급사 탐색", s=date(2026, 12, 17), t=date(2027, 1, 12), crit=True,
        aim="장비를 고를 증거를 모으기 시작합니다. 가장 오래 걸리는 샘플 조달을 먼저 겁니다.",
        tasks=[
            ("발주자", "먼저 주실 자료 14개를 보냅니다(품목 목록, 시술 메뉴, 대표 시술 준비물, Clinic OS 현황과 연동 문서 등)."),
            ("총괄", "품목 목록으로 출고 장치 칸 수와 대수를 정합니다(1대에 약 35~70종). 냉장·마약류처럼 자동 출고에서 뺄 품목을 가립니다."),
            ("총괄", "수치 기준서를 만듭니다: 시술실 수, 피크 시간당 키트 수, 가장 먼 시술실까지 거리."),
            ("총괄", "RFI를 보냅니다: 출고 장치, 롤러 상부 로봇, 선반 견인 로봇, 수취대·선반 제작. 유형마다 3곳 이상입니다."),
            ("발주자·총괄", "샘플 출고 장치 1대를 주문합니다(게시가 약 600만~1,300만 원, 운송비 별도)."),
            ("총괄", "규제 자문을 맡깁니다: 마약류·전문의약품을 장치에 보관해도 되는지, 의료기기 해당 여부, 감염관리."),
            ("개발사·총괄", "장비와 무관한 연동 규칙 초안을 씁니다: 출고 요청·완료·실패, 미션 생성·도착·하역·실패, 식별자 소유(블루프린트 2.4, 실행 목록 19)."),
            ("발주자", "개원 수동 운영 절차서와 기록 양식을 준비합니다(실행 목록 10)."),
        ],
        out="수치 기준서, RFI 발송 목록, 샘플 주문서, 연동 규칙 초안, 수동 운영 절차서",
        gate="RFI 발송, 샘플 주문, 절차서 준비",
        fallback="품목 목록이 늦으면 시술 메뉴와 준비물 목록에서 대표 품목 20~30종만 뽑아 RFI와 샘플을 먼저 겁니다.",
    ),
    dict(
        id="opening", name="개원과 수동 운영 측정", s=date(2027, 1, 15), t=date(2027, 2, 26), crit=False,
        aim="사람이 하는 방식으로 개원을 안정시키고, 장비 규모를 정할 실측값을 얻습니다.",
        tasks=[
            ("의원", "직원이 오더별로 트레이를 준비해 나르고, VIP실은 직원이 직접 배송합니다. 간호사 인수·반려를 기록합니다(블루프린트 1월 중순 단계)."),
            ("총괄", "기록 항목 6개를 고정합니다: 오더당 키팅 시간, 운반 시간, 인수 시간, 의료인 변경률, 반려율, 피크 시간당 오더 수."),
            ("총괄", "개원 뒤 이틀 관찰하고 원장, 실장, 시술 준비 담당, 구매 담당을 인터뷰합니다."),
            ("발주자", "선택: 배송 로봇 1대를 빌려 '수동 적재 + 로봇 운반'으로 엽니다(블루프린트 실행 목록 08)."),
        ],
        out="2주 이상의 기준선 측정값, 관찰 기록",
        gate="피크 시간당 오더와 변경률 값 확보",
        fallback="개원 부하로 기록이 어려우면 피크 시간대 2~3일만 집중해서 잽니다.",
    ),
    dict(
        id="decide", name="시험과 형상 결정", s=date(2027, 1, 19), t=date(2027, 2, 26), crit=True,
        aim="출고·운반·수취 방식을 증거로 고릅니다. 가장 큰 미확인인 '출고 장치에서 로봇으로 사람 없이 넘기기'를 여기서 확인합니다.",
        tasks=[
            ("공급사·총괄", "RFI 회신을 정리합니다: 국내 설치·AS 포함가, 결제 없는 외부 주문 명령표, 완료·실패 회신, 배출구 개조 견적·납기, 도킹 사양."),
            ("총괄", "샘플 배출 시험: 품목마다 50회 이상 내려 걸림·파손 수를 잽니다."),
            ("총괄", "명령 → 배출 → 회신 시험과, 로봇(또는 모형)으로 넘기는 인계 시험을 합니다."),
            ("총괄", "묶음 후보(P1·P2·P4·부분 자동·수동 유지)를 정리하고, 같은 유형 안에서만 평가 기준으로 점수를 매깁니다."),
            ("발주자", "형상과 예산을 정하고, 실증용 로봇 1대를 사거나 빌립니다."),
        ],
        out="시험 결과서, 형상 결정서, 확정 예산",
        gate="배출 시험을 통과한 품목이 키트 대부분을 덮고, 완료 회신 방식이 확인됨",
        fallback="인계가 안 되면 선반째 받는 P4나 '장치 + 사람 운반'(부분 자동)으로 갑니다. 물량이 너무 적으면 수동 유지도 결론이 될 수 있습니다.",
    ),
    dict(
        id="pilot", name="실증", s=date(2027, 3, 2), t=date(2027, 3, 26), crit=True,
        aim="계약 전에 실제 동선에서 100회 연속 돌려 사람이 손대는 횟수를 잽니다.",
        tasks=[
            ("총괄·공급사", "출고 장치 + 로봇 1대 + 수취대(또는 선반 자리) 1곳을 설치합니다."),
            ("총괄", "100회 연속 반복합니다: 사람 개입 횟수/100회, 인계 실패, 배출 실패, 문·장애물 정지와 복구."),
            ("개발사", "장치 API를 연동 규칙에 맞춰 시험 연결합니다."),
        ],
        out="실증 보고(개입 횟수, 실패 유형)",
        gate="개입 횟수가 형상 결정 때 정한 기준 이하",
        fallback="기준을 넘는 실패는 원인별로 계약의 공장 인수시험 항목에 넣거나 묶음을 바꿉니다.",
    ),
    dict(
        id="contract", name="계약·발주", s=date(2027, 3, 22), t=date(2027, 4, 9), crit=True,
        aim="보호 조항이 있는 계약으로 묶습니다(블루프린트 실행 목록 25~30 '검토 필수').",
        tasks=[
            ("총괄", "평가표, 일괄·분리 발주안, 통합 책임자 지정안을 냅니다."),
            ("총괄·발주자", "기술 부속서: 단계별 검수·지급, API 이용권, 완료 회신, 단종 사전 통지, 국내 AS·부품, 준공 도면·설정 인계."),
            ("발주자", "계약에 서명합니다."),
        ],
        out="계약서, 기술 부속서",
        gate="서명",
        fallback="우선협상 1곳이 무산되면 2순위로 갑니다. 그래서 후보를 2곳 이상 남겨 둡니다.",
    ),
    dict(
        id="dispenser", name="출고 장치 도입", s=date(2027, 4, 12), t=date(2027, 5, 28), crit=True,
        aim="출고 장치를 먼저 들여 자동 키팅을 시작합니다. 운반은 아직 사람이 합니다(운영 단계 P2).",
        tasks=[
            ("공급사", "개조·제작, 운송·통관, 전자파 적합성평가, 설치."),
            ("개발사", "Clinic OS와 장치를 연동합니다."),
            ("총괄", "공장 인수시험(대표 품목 배출), 현장 인수시험, 출고·재고 기록 대조."),
            ("의원", "보충 방법과 수동 복귀를 훈련합니다."),
        ],
        out="현장 인수시험 결과, 장치 사용 승인",
        gate="출고·재고 대조 합격, 물품 오류율이 수동 이하, 수동 복귀 훈련 끝",
        fallback="장치가 멈추면 칸에서 꺼내 담는 수동 키팅으로 돌아갑니다.",
    ),
    dict(
        id="robot", name="로봇 도입과 시범 운영", s=date(2027, 5, 17), t=date(2027, 6, 30), crit=True,
        aim="로봇 배송을 붙여 장치 → 로봇 → 수취까지 이어서 시범 운영합니다.",
        tasks=[
            ("공급사", "로봇 설치, 지도 작성, 충전·도킹 자리 맞춤."),
            ("개발사", "미션과 상태(AWAITING_RECEIPT, DELIVERED)를 연동합니다."),
            ("총괄", "시나리오 시범: 피크, VIP 우선, 변경 재배송, 인수 반려, 장애물 1분 정지, 문 닫힘, 통신 끊김 복구."),
        ],
        out="시범 운영 보고",
        gate="시나리오 통과, 정시 시작률·오류율 목표 달성",
        fallback="로봇이 멈추면 사람이 나르는 P2 운반으로 돌아갑니다.",
    ),
    dict(
        id="handover", name="정식 가동·인수", s=date(2027, 7, 1), t=date(2027, 7, 30), crit=False,
        aim="운영을 의원에 넘깁니다.",
        tasks=[
            ("발주자·의원", "운영 책임자와 장애 창구를 정하고 교육합니다(블루프린트 실행 목록 36·37)."),
            ("총괄", "인계 목록과 유지보수 계약 범위를 정리합니다."),
            ("발주자", "최종 인수에 서명합니다."),
        ],
        out="인수 서명, 유지보수 계약",
        gate="인수",
        fallback="",
    ),
]

# 블루프린트 3.1 목표 일정(구간은 가운데 날짜로 찍는다). 위·아래 번갈아 이름을 단다.
BLUEPRINT = [
    (date(2026, 12, 20), "선시공", "lo"),
    (date(2027, 1, 15), "개원", "hi"),
    (date(2027, 2, 5), "계약", "lo"),
    (date(2027, 3, 25), "공장 인수", "hi"),
    (date(2027, 4, 5), "자판기", "lo"),
    (date(2027, 4, 24), "시범", "hi"),
    (date(2027, 5, 15), "완전 자동", "lo"),
]

KEYLINES = [(date(2026, 12, 20), "도면 확정"), (date(2027, 1, 15), "개원")]

STATUS = [
    ("총괄 준비 몫", "끝", "조사 근거 6,482건, 장비 후보와 묶음별 비용(4판), 공급사 정보 요청서(RFI), 발주자 응답 항목 문서."),
    ("착수 합의", "안 됨", "범위·권한·보상을 합의한 기록이 없습니다."),
    ("선시공 규격", "대기", "규격표는 준비됐습니다. 도면 반영 권한(결정 1) 회신을 기다립니다."),
    ("장비 결정", "대기", "품목 목록, RFI 회신, 샘플 시험이 아직 없습니다."),
    ("블루프린트 실행 목록", "3/38 완료 표시", "03 실측, 04 동선·시간 조사, 08 개원 운영 범위가 완료로 표시돼 있습니다. 결과물은 아직 받지 않았습니다. 25~30(공급사 평가·계약)은 '검토 필수' 표시입니다."),
]

FIXED_NOW = [
    "선시공 여유 규격: 문턱, 바닥, 문·복도 폭, 장치 자리 전원·하중, 충전 자리, Wi-Fi",
    "수동 운영 절차와 기록 양식: 개원부터 쓰고, 장치가 멈출 때 돌아갈 곳",
    "연동 규칙: 식별자, 상태값, 출고 요청·완료·실패, 미션 생성·도착·하역·실패",
    "트레이·통 바닥 치수를 교환 규격으로(높이·칸막이는 여러 종 허용)",
    "평가 기준과 가중치(점수는 형상이 정해진 뒤 같은 유형 안에서만)",
]

DECIDE_LATER = [
    ("출고 장치 방식과 대수", "품목 목록, 샘플 배출 시험"),
    ("운반·수취 묶음", "인계 시험, 1월 실측, 도면, RFI 회신"),
    ("로봇 제품", "RFI 회신, 실증"),
    ("선배송 품목 범위", "1월 의료인 변경률"),
    ("발주 구조와 통합 책임자", "평가표, 실증 결과"),
]

PRINCIPLES = [
    ("되돌리기 어려운 것만 일찍", "벽 개구, 전원, 바닥은 공사 뒤에 고치면 비용이 몇 배라 지금 정합니다. 나머지는 미룹니다."),
    ("결정은 증거가 생길 때", "장비는 품목 목록·RFI 회신·샘플 시험이 모이는 2월 말에 고릅니다."),
    ("후보를 둘 이상 남긴 채", "계약 직전까지 묶음과 공급사를 2개 이상 살려 둡니다."),
    ("장치 먼저, 로봇은 뒤", "출고 장치만 들인 단계(사람 운반)를 거쳐 로봇을 붙입니다. 한 번에 둘을 검증하지 않습니다."),
    ("모든 단계에 수동 복귀", "장치나 로봇이 멈춰도 시술은 멈추지 않습니다."),
]

DECISIONS = [
    ("1. 공사 규격 반영 권한", "있음·없음, 승인자", "-", date(2026, 12, 16), "발주자"),
    ("2. 예산 상한과 공통 기반 구분", "공통 기반(약 1,700만~4,600만 원)을 공사 예산 또는 자동화 예산에", "예산 계획", date(2026, 12, 16), "발주자"),
    ("3. 벽 개구", "위치만 남김(권고), 개구 없이 P4 기본, 지금 뚫음", "도면, 방화구획", date(2026, 12, 18), "발주자"),
    ("4. 공급사 접촉 명의와 샘플 예산", "의원 명의 또는 총괄 명의, 샘플 1대 시험 여부", "예산", date(2026, 12, 18), "발주자"),
    ("5. 개원 운반 방식", "직원, 또는 배송 로봇 1대 임대", "블루프린트 실행 목록 08, 예산", date(2027, 1, 8), "발주자"),
    ("6. 출고 장치 대수와 냉장", "1대 또는 2대, 냉장형 추가 여부", "품목 목록", date(2027, 1, 8), "총괄 권고"),
    ("7. 출고 방식", "엘리베이터·XY, 락커, 칼럼, 박스 피커, 수동 키팅 유지", "샘플 배출 시험, RFI", date(2027, 2, 26), "발주자(총괄 권고)"),
    ("8. 운반·수취 묶음", "P1 대기열, P2 직접, P4 선반 교체, 부분 자동, 수동 유지", "인계 시험, 1월 실측, 도면, RFI", date(2027, 2, 26), "발주자(총괄 권고)"),
    ("9. 선배송 품목 범위", "전 품목, 또는 고가·변경 잦은 품목 제외", "1월 의료인 변경률", date(2027, 2, 26), "발주자·의료진"),
    ("10. 자동 출고에서 뺄 품목", "마약류, 전문의약품, 냉장", "규제 자문", date(2027, 2, 26), "발주자"),
    ("11. 발주 구조", "일괄 또는 분리, 통합 책임자", "평가표", date(2027, 3, 26), "발주자"),
    ("12. 운영 전환", "수동 → 장치 키팅, 장치 키팅 → 로봇 배송", "현장 인수시험, 시범 결과", date(2027, 5, 28), "발주자"),
]

BOTTLENECKS = [
    ("발주자 응답(결정 1·2, 자료 14개)", "선시공, RFI, 샘플, 그 뒤 전부", "응답 항목 문서로 이번 주에 받습니다. 블루프린트로 채운 칸은 확인만 받습니다.", "발주자"),
    ("도면 확정(12월 20일경)", "되돌리기 어려운 규격: 벽 개구, 전원, 바닥", "장비와 무관한 규격만 먼저 넣고, 벽 개구는 위치만 남깁니다.", "발주자·인테리어"),
    ("품목 목록", "출고 장치 칸·대수 → RFI 조건 → 샘플", "늦으면 대표 품목 20~30종으로 먼저 겁니다.", "발주자"),
    ("샘플 조달(해외 운송·통관)", "배출·인계 시험 → 형상 결정", "12월 안에 주문합니다. 국내 재고가 있는 곳을 먼저 찾습니다.", "총괄·발주자"),
    ("출고 장치 → 로봇 무인 인계", "4판 묶음 P1·P2가 성립하는지", "샘플과 로봇(또는 모형)으로 시험하고, 안 되면 P4나 부분 자동으로 갑니다.", "총괄"),
    ("Clinic OS·RES 연동", "실증, 시범, 가동", "장비와 무관한 연동 규칙을 먼저 정하고(실행 목록 19 앞당김), RES를 누가 만드는지 정합니다.", "개발사·발주자"),
    ("개원 부하(1월)", "측정, 관찰, 교육", "기록 항목을 6개로 줄이고 관찰은 이틀만 합니다.", "의원"),
    ("적합성평가와 국내 AS", "설치 일정", "RFI에서 인증 상태·기간·비용을 받고, 국내 대리점이 있는 곳을 우선합니다.", "공급사"),
]

# 영향, 가능성: 3 높음, 2 중간, 1 낮음
RISKS = [
    ("R01", "도면 확정까지 반영 권한·도면을 못 받음", 3, 3, "12/16까지 결정 1 회신 없음", "장비와 무관한 최소 규격만 먼저 넣고 벽 개구는 위치만 남깁니다", "발주자"),
    ("R02", "의원 물량이 적어 자동화 효과가 작거나 비용이 뒤집힘", 3, 2, "1월 피크 시간당 오더가 예상보다 적음", "형상 결정에서 진행 여부를 판단합니다. 부분 자동과 수동 유지도 선택지에 둡니다", "총괄"),
    ("R03", "출고 장치 → 로봇 무인 인계 실패(상용 사례 없음)", 3, 2, "인계 시험 실패, 공급사가 도킹 신호를 주지 않음", "선반째 받는 P4, 또는 장치 + 사람 운반으로 갑니다", "총괄"),
    ("R04", "품목 배출 걸림·파손(앰플, 바이알, 불규칙 포장)", 3, 2, "샘플 배출 시험 실패", "떨어뜨리지 않는 엘리베이터·XY식만 봅니다. 맞지 않는 품목은 수동 출고나 시술실 비치로 돌립니다", "총괄"),
    ("R05", "결제 없는 외부 주문 배출과 완료 회신을 주지 않음", 3, 2, "RFI 회신에 명령표·회신 없음", "RFI 필수 조건으로 두고, 없으면 탈락시킵니다. 무게·ID 센서로 대신할 수 있는지 봅니다", "총괄"),
    ("R06", "Clinic OS·RES 연동 지연", 3, 2, "1월 초까지 연동 문서와 RES 주체가 정해지지 않음", "장비와 무관한 규칙을 먼저 정하고 연동 공수 상한을 합의합니다", "개발사"),
    ("R07", "자동화 총괄의 범위·권한이 정해지지 않음", 3, 2, "12월 안에 착수 합의 회의가 없음", "착수 합의(범위, 결정 권한, 보상)를 먼저 합니다", "총괄·발주자"),
    ("R08", "해외 장비 운송·통관·인증·AS", 2, 3, "국내 대리점 없음, 인증 미보유", "국내 설치·AS 포함가로 비교하고 예비 부품을 둡니다", "공급사"),
    ("R09", "4월·5월 목표를 약속으로 보고 시험·실증을 건너뜀", 2, 3, "계약을 2월 초로 고정하자는 요구", "목표로 다시 합의하고, 단계마다 넘어가는 조건을 둡니다", "발주자"),
    ("R10", "예산 초과(4판 상한 2.56억)", 2, 2, "개조 견적·연동 공수가 상한 쪽으로 나옴", "공통 기반을 분리하고, 장치 1대·P4·단계 도입으로 줄입니다", "발주자"),
    ("R11", "개원 부하로 측정·관찰 누락", 2, 2, "기록 양식이 채워지지 않음", "기록 항목을 줄이고 피크 2~3일만 집중합니다", "의원"),
    ("R12", "규제: 마약류·전문의약품의 장치 보관, 냉장 기록", 2, 2, "자문 회신이 '불가' 또는 '조건부'", "해당 품목은 수동으로 보관·출고합니다", "발주자"),
    ("R13", "통로·문·회전 공간 부족", 2, 2, "복도 1.2m 미만, 수취대 앞 공간 없음", "도면 대조, 작은 선반 견인 로봇, 수취대 위치 변경", "총괄"),
    ("R14", "의료인 변경률이 높아 선배송 재배송이 많음", 2, 2, "1월 변경률", "선배송 품목 범위를 줄입니다", "의료진"),
    ("R15", "공급사 단종·소형 업체 의존", 2, 2, "단종 통지 조항 거부", "단종 사전 통지 조항, 후보 2곳 유지", "총괄"),
    ("R16", "한 대 고장으로 배송 전체 정지", 2, 2, "부품 받는 데 오래 걸림", "수동 대체 절차, 예비 부품, 원격 진단", "의원·공급사"),
    ("R17", "운영 책임자 부재, 직원 수용", 2, 2, "운영 책임자가 정해지지 않음", "운영 책임자 지정, 교육, 수동 복귀 훈련", "발주자"),
    ("R18", "감염관리: 청결 물품과 반품을 같은 로봇·용기로", 2, 1, "자문에서 분리를 요구", "용기를 나누고 표면 소독 기준을 둡니다", "발주자"),
]

LEVEL = {3: "높음", 2: "중간", 1: "낮음"}

BRANCHES = [
    ("P1 대기열형", "장치가 트레이에 내려 주고, 찬 트레이는 출고 컨베이어에서 기다리다 롤러 로봇으로 넘어갑니다", "장치 앞 컨베이어 자리, 수취대·회수 칸 벽 개구", "1번", "1.16~2.56억", "컨베이어 → 로봇 인계, 수취대에 굴려 넣기"),
    ("P2 직접형", "로봇이 배출구 아래에서 바로 받습니다. 배출하는 동안 로봇이 기다립니다", "배출구 앞 도킹 공간, 수취대·회수 칸 벽 개구", "1번", "1.09~2.44억", "배출구 → 로봇 위 트레이 낙하·정렬"),
    ("P4 선반 교체형", "선반 견인 로봇이 선반째 받아 시술실 앞에 두고, 빈 선반을 끌고 옵니다", "시술실마다 선반 자리 2곳, 벽 개구 없음", "0번", "0.86~2.08억", "선반 도킹, 선반 위 통으로 배출"),
    ("부분 자동", "출고 장치만 들이고 운반은 사람이 합니다", "장치 자리·전원", "운반 1번", "장치·연동 비용만(따로 산정)", "배출 시험, 명령 → 배출 → 회신"),
    ("수동 유지", "직원이 키팅하고 나릅니다", "없음", "키팅·운반 2번 이상", "공통 기반만(약 1,700만~4,600만)", "-"),
]

WEEK = [
    (date(2026, 12, 14), "발주자 응답 항목 문서 보내기(블루프린트로 채운 칸은 확인만 요청)"),
    (date(2026, 12, 16), "결정 1·2와 결정권자 회신 받기"),
    (date(2026, 12, 16), "실행 목록 03·04·08 결과물(실측 도면 등) 받기"),
    (date(2026, 12, 16), "착수 합의 회의(범위·권한·보상)"),
    (date(2026, 12, 17), "실측 도면으로 통로·문·회전 공간을 대조하고 선시공 규격표 확정"),
    (date(2026, 12, 18), "벽 개구를 정하고 도면 반영 요청"),
    (date(2026, 12, 18), "공급사 접촉 명의를 정하고 RFI 빈칸 채우기"),
]

SOURCES = [
    "블루프린트(AI & Robotics System Blueprint, 22쪽): 운영 기준, 작업 단계, 목표 일정, 실행 목록",
    "docs/2026-12-10-status-and-plan-sync.md: 현재 판단, 선시공 규격, 막힌 곳",
    "docs/2026-12-09-low-cost-design.md: 묶음 P1~P4, 비용, 위험과 확인 방법",
    "docs/2026-12-04-execution-plan.md: 운영 전환 단계, 프로젝트 단계, 리스크",
    "docs/prework/owner-request.md, owner-response-items.md: 발주자 자료와 결정",
    "docs/prework/rfi-draft.md: 공급사 정보 요청서",
    "docs/research/R2-summary.md, research/r3/desk/README.md: 조사 결론과 가설 판정",
]


def who(o):
    return f'<span class="who">{e(o)}</span>'


def timeline():
    months = []
    m = date(2027, 1, 1)
    while m <= T1:
        months.append(m)
        m = date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    grid = "".join(f'<i class="vl" style="left:{pct(d):.2f}%"></i>' for d in months)
    keys = "".join(f'<i class="vl key" style="left:{pct(d):.2f}%"></i>' for d, _ in KEYLINES)

    head = '<div class="tl-row tl-head"><div class="tl-lab"></div><div class="trk">'
    head += f'<span class="mon" style="left:0">12월</span>'
    head += "".join(f'<span class="mon" style="left:{pct(d):.2f}%">{d.month}월</span>' for d in months)
    head += "</div></div>"

    rows = []
    for s in STAGES:
        left, width = pct(s["s"]), pct(s["t"]) - pct(s["s"]) + 100 / TOTAL
        cls = "bar crit" if s["crit"] else "bar"
        rows.append(
            f'<div class="tl-row"><div class="tl-lab"><a href="#st-{s["id"]}">{e(s["name"])}</a>'
            f'<small>{md(s["s"])}~{md(s["t"])}</small></div>'
            f'<div class="trk">{grid}{keys}<i class="{cls}" style="left:{left:.2f}%;width:{width:.2f}%" '
            f'title="{e(s["name"])} {md(s["s"])}~{md(s["t"])}"></i></div></div>'
        )
    bp = "".join(
        f'<span class="bp {pos}" style="left:{pct(d):.2f}%"><i></i><b>{e(t)}</b></span>' for d, t, pos in BLUEPRINT
    )
    rows.append(
        f'<div class="tl-row tl-bp"><div class="tl-lab">블루프린트 목표<small>3.1 마일스톤</small></div>'
        f'<div class="trk">{grid}{keys}{bp}</div></div>'
    )
    return head + "".join(rows)


def critical_path_svg():
    cx = [180, 360, 540, 720, 900]
    ly = {"space": 70, "equip": 165, "ops": 260, "int": 345}
    bw, bh = 130, 50
    out = []

    def box(col, lane, l1, l2, crit=False):
        x, y = cx[col] - bw / 2, ly[lane] - bh / 2
        if crit:
            out.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="4" fill="#b8f5d0" stroke="currentColor" stroke-width="2"/>')
            tf = ' fill="#0b0b0b"'
        else:
            out.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="4" fill="none" stroke="currentColor" stroke-width="1"/>')
            tf = ' fill="currentColor"'
        out.append(f'<text x="{cx[col]}" y="{ly[lane] - 4}" text-anchor="middle" font-size="12.5" font-weight="700"{tf}>{e(l1)}</text>')
        out.append(f'<text x="{cx[col]}" y="{ly[lane] + 13}" text-anchor="middle" font-size="12"{tf}>{e(l2)}</text>')

    def harrow(c1, c2, lane, label="", crit=False):
        y = ly[lane]
        x1, x2 = cx[c1] + bw / 2, cx[c2] - bw / 2
        sw = 2.4 if crit else 1.2
        mk = "ah2" if crit else "ah"
        out.append(f'<line x1="{x1}" y1="{y}" x2="{x2 - 2}" y2="{y}" stroke="currentColor" stroke-width="{sw}" marker-end="url(#{mk})"/>')
        if label:
            out.append(f'<text x="{(x1 + x2) / 2}" y="{y - 32}" text-anchor="middle" font-size="11.5" fill="currentColor">{e(label)}</text>')

    def varrow(x, y1, y2, label, lx, lyy, dashed=False):
        dash = ' stroke-dasharray="4 3"' if dashed else ""
        out.append(f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="currentColor" stroke-width="1.2"{dash} marker-end="url(#ah)"/>')
        out.append(f'<text x="{lx}" y="{lyy}" font-size="11.5" fill="currentColor">{e(label)}</text>')

    out.append(
        '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M0 0L10 5L0 10z" fill="currentColor"/></marker>'
        '<marker id="ah2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
        '<path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>'
    )
    for i, t in enumerate(["12월", "1월", "2월", "3월", "4~6월"]):
        out.append(f'<text x="{cx[i]}" y="20" text-anchor="middle" font-size="12" font-weight="700" fill="currentColor" opacity=".6">{t}</text>')
    for lane, t in [("space", "공간·규제"), ("equip", "장비"), ("ops", "운영"), ("int", "연동")]:
        out.append(f'<text x="8" y="{ly[lane] + 4}" font-size="12.5" font-weight="700" fill="currentColor">{t}</text>')
    out.append(f'<text x="8" y="{ly["equip"] + 20}" font-size="11" fill="currentColor" opacity=".7">임계 경로</text>')

    box(0, "space", "선시공 규격", "도면 확정 12/20경")
    box(2, "space", "규제 자문", "제외 품목")
    box(0, "equip", "자료 14개", "품목 목록", True)
    box(1, "equip", "RFI 발송", "샘플 1대 주문", True)
    box(2, "equip", "배출·인계 시험", "형상 결정", True)
    box(3, "equip", "실증 100회", "계약", True)
    box(4, "equip", "제작·통관·인증", "설치·시범", True)
    box(0, "ops", "수동 절차서", "기록 양식")
    box(1, "ops", "개원", "수동 운영")
    box(2, "ops", "실측값", "피크·변경률")
    box(0, "int", "연동 문서", "RES 주체")
    box(1, "int", "장비 무관", "연동 규칙")
    box(3, "int", "장치 API", "시험 연결")

    harrow(0, 1, "equip", "칸 수·대수", True)
    harrow(1, 2, "equip", "샘플 도착 4~6주(추정)", True)
    harrow(2, 3, "equip", "묶음 선택", True)
    harrow(3, 4, "equip", "납기는 RFI로 확인", True)
    harrow(0, 1, "ops", "1월 중순")
    harrow(1, 2, "ops", "2주 이상")
    harrow(0, 1, "int")
    harrow(1, 3, "int", "장치가 정해진 뒤")

    # 선시공 → RFI 조건(통로·전원)
    sx = cx[0] + bw / 2
    tx = cx[1] - bw / 2 + 30
    out.append(
        f'<polyline points="{sx},{ly["space"]} {tx},{ly["space"]} {tx},{ly["equip"] - bh / 2 - 2}" fill="none" '
        f'stroke="currentColor" stroke-width="1.2" stroke-dasharray="4 3" marker-end="url(#ah)"/>'
    )
    out.append(f'<text x="{tx + 8}" y="{ly["space"] + 30}" font-size="11.5" fill="currentColor">통로·전원 조건</text>')
    varrow(cx[2], ly["space"] + bh / 2, ly["equip"] - bh / 2 - 2, "뺄 품목", cx[2] + 8, ly["space"] + 48)
    varrow(cx[2], ly["ops"] - bh / 2, ly["equip"] + bh / 2 + 2, "물량 근거", cx[2] + 8, ly["ops"] - 38)
    varrow(cx[3], ly["int"] - bh / 2, ly["equip"] + bh / 2 + 2, "연동", cx[3] + 8, ly["ops"] - 38)

    return (
        '<svg viewBox="0 0 1000 380" role="img" aria-label="임계 경로는 자료와 품목 목록, RFI와 샘플 주문, 배출·인계 시험과 형상 결정, '
        '실증과 계약, 제작과 설치 순서다. 선시공 규격, 규제 자문, 개원 실측값, 연동 규칙이 이 경로에 들어온다.">'
        + "".join(out)
        + "</svg>"
    )


def risk_grid():
    cells = []
    for imp in (3, 2, 1):
        cells.append(f'<div class="rg-ax">영향 {LEVEL[imp]}</div>')
        for lik in (1, 2, 3):
            ids = [r[0] for r in RISKS if r[2] == imp and r[3] == lik]
            hot = " hot" if imp == 3 and lik >= 2 else ""
            pills = "".join(f'<a href="#{i}">{i}</a>' for i in ids)
            cells.append(f'<div class="rg-c{hot}">{pills}</div>')
    cells.append('<div></div>' + "".join(f'<div class="rg-ax b">가능성 {LEVEL[x]}</div>' for x in (1, 2, 3)))
    return '<div class="rg">' + "".join(cells) + "</div>"


def stage_block(s):
    cls = "stage crit" if s["crit"] else "stage"
    weeks = round(((s["t"] - s["s"]).days + 1) / 7, 1)
    span = f'{md(s["s"])}~{md(s["t"])}' + (f" · 약 {weeks:g}주" if weeks >= 1 else f' · {(s["t"] - s["s"]).days + 1}일')
    tasks = "".join(f"<li>{who(o)} {e(t)}</li>" for o, t in s["tasks"])
    fb = f'<h4>막히면</h4><p>{e(s["fallback"])}</p>' if s["fallback"] else ""
    tag = '<span class="cp">임계 경로</span>' if s["crit"] else ""
    return (
        f'<article class="{cls}" id="st-{s["id"]}"><header><h3>{e(s["name"])}</h3>'
        f'<p class="when">{span}{tag}</p></header>'
        f'<p class="aim">{e(s["aim"])}</p><div class="cols"><div><h4>할 일</h4><ul>{tasks}</ul></div>'
        f'<div class="side"><h4>산출물</h4><p>{e(s["out"])}</p><h4>넘어가는 조건</h4><p class="gate">{e(s["gate"])}</p>{fb}</div></div></article>'
    )


def table(head, rows, cls="stack"):
    th = "".join(f"<th>{e(h)}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def build():
    status_rows = [(e(a), f'<b>{e(b)}</b>', e(c)) for a, b, c in STATUS]
    dec_rows = [(f"<b>{e(a)}</b>", e(b), e(c), md(d), e(o)) for a, b, c, d, o in DECISIONS]
    bn_rows = [(f"<b>{e(a)}</b>", e(b), e(c), e(o)) for a, b, c, o in BOTTLENECKS]
    risk_rows = [
        (f'<b id="{i}">{i}</b>', e(t), LEVEL[imp], LEVEL[lik], e(sig), e(act), e(o))
        for i, t, imp, lik, sig, act, o in RISKS
    ]
    br_rows = [(f"<b>{e(a)}</b>", e(b), e(c), e(d), e(f), e(g)) for a, b, c, d, f, g in BRANCHES]
    week = "".join(f"<li><span class=\"d\">{md(d)}</span>{e(t)}</li>" for d, t in WEEK)
    fixed = "".join(f"<li>{e(t)}</li>" for t in FIXED_NOW)
    later = "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in DECIDE_LATER)
    princ = "".join(f"<li><b>{e(a)}</b> {e(b)}</li>" for a, b in PRINCIPLES)
    stages = "".join(stage_block(s) for s in STAGES)
    srcs = "".join(f"<li>{e(s)}</li>" for s in SOURCES)

    html = TEMPLATE
    for k, v in {
        "{{AS_OF}}": f"{AS_OF.year}-{AS_OF.month:02d}-{AS_OF.day:02d}",
        "{{TIMELINE}}": timeline(),
        "{{STATUS}}": table(["항목", "상태", "내용"], status_rows),
        "{{FIXED}}": fixed,
        "{{LATER}}": later,
        "{{PRINCIPLES}}": princ,
        "{{STAGES}}": stages,
        "{{DECISIONS}}": table(["결정", "선택지", "무엇으로 정하나", "시한", "정하는 사람"], dec_rows),
        "{{CPATH}}": critical_path_svg(),
        "{{BOTTLENECKS}}": table(["병목", "막히면 밀리는 것", "푸는 법", "누가"], bn_rows),
        "{{RISKGRID}}": risk_grid(),
        "{{RISKS}}": table(["ID", "리스크", "영향", "가능성", "먼저 보이는 신호", "대응", "담당"], risk_rows, "stack risk"),
        "{{BRANCHES}}": table(["묶음", "모습", "선시공에 필요한 것", "배송 1건당 사람 손", "초기 투자", "먼저 볼 시험"], br_rows),
        "{{WEEK}}": week,
        "{{SOURCES}}": srcs,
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
<title>배송 자동화 전체 계획</title>
<meta name="claude:search" content="의원 물품 배송 자동화의 전체 추진 계획. 출고 장치와 로봇이 정해지지 않은 상태에서 착수 합의부터 선시공, 개원 수동 운영, 시험과 형상 결정, 실증, 계약, 장치·로봇 도입, 인수까지 단계별 할 일과 넘어가는 조건, 결정 일정, 병목, 리스크를 정리했다. 흰 바탕과 민트 색 면에 간트형 일정표, 임계 경로 도식, 리스크 격자가 있다. 프로젝트 로드맵, 추진 계획서.">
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
.hero{background:var(--field);color:var(--fink);padding:28px 0 30px}
.kick{font-size:14px;margin:0 0 14px;font-weight:600}
.lead{font-size:clamp(18px,2.1vw,21px);line-height:1.5;max-width:60ch;margin:16px 0 8px}
.must{font-size:16.5px;max-width:64ch;margin:0}
.must b{border-bottom:2px solid currentColor}
.kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:2px;margin-top:22px;border-top:2px solid currentColor}
.kpis div{padding:12px 12px 0 0}
.kpis b{display:block;font-family:var(--hd);font-size:clamp(24px,3vw,34px);line-height:1.1}
.kpis span{font-size:14px}
@media(max-width:720px){.kpis{grid-template-columns:repeat(2,minmax(0,1fr))}}
nav.toc{border-bottom:1px solid var(--line);background:var(--bg)}
nav.toc .scroll{display:flex;gap:6px;padding:8px 0}
nav.toc a{text-decoration:none;font-size:14px;padding:10px 12px;border-radius:999px;border:1px solid var(--line);white-space:nowrap}
nav.toc a:hover,nav.toc a:focus-visible{border-color:var(--ink);outline:none}
@media(min-width:900px){nav.toc{position:sticky;top:0;z-index:5}}
section{padding:40px 0 8px}
section>.wrap>p.sub{color:var(--mute);margin:0 0 18px;max-width:72ch}
.road{padding-top:24px}
.road h2{font-size:22px}
.tl{overflow-x:auto;margin-top:10px}
.tl-in{min-width:680px}
.tl-row{display:grid;grid-template-columns:12.5rem minmax(0,1fr);align-items:stretch}
@media(max-width:600px){.tl-in{min-width:620px}.tl-row{grid-template-columns:8.8rem minmax(0,1fr)}}
.risk td:nth-child(1),.risk td:nth-child(3),.risk td:nth-child(4),.risk th{white-space:nowrap}
.tl-lab{padding:7px 10px 7px 0;font-size:14px;line-height:1.25;border-bottom:1px solid var(--line)}
.tl-lab a{text-decoration:none;font-weight:600}
.tl-lab small{display:block;color:var(--mute);font-size:12.5px}
.trk{position:relative;border-bottom:1px solid var(--line);min-height:44px}
.vl{position:absolute;top:0;bottom:0;width:1px;background:var(--line)}
.vl.key{width:0;border-left:2px dashed var(--ink);opacity:.55}
.bar{position:absolute;top:12px;height:20px;border:1.5px solid var(--ink);background:var(--soft);border-radius:3px}
.bar.crit{background:var(--mint);border-color:light-dark(#111,#b8f5d0)}
.tl-head .trk,.tl-head .tl-lab{border-bottom:2px solid var(--ink);min-height:30px}
.mon{position:absolute;top:6px;font-size:13px;font-weight:600;padding-left:4px}
.tl-bp .trk{min-height:64px}
.bp{position:absolute;top:0;bottom:0}
.bp i{position:absolute;top:26px;left:-6px;width:12px;height:12px;transform:rotate(45deg);border:2px solid var(--ink);background:var(--bg)}
.bp b{position:absolute;transform:translateX(-50%);font-size:12px;white-space:nowrap;font-weight:600}
.bp.hi b{top:6px}.bp.lo b{top:42px}
.note{font-size:14px;color:var(--mute);margin:10px 0 0;max-width:80ch}
.tw{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:15px}
th{text-align:left;font-size:13px;color:var(--mute);font-weight:600;border-bottom:2px solid var(--ink);padding:8px 10px 6px 0}
td{border-bottom:1px solid var(--line);padding:9px 10px 9px 0;vertical-align:top;word-break:keep-all;overflow-wrap:anywhere}
.two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:28px}
@media(max-width:760px){.two{grid-template-columns:minmax(0,1fr)}}
.box{border-top:2px solid var(--ink);padding-top:10px}
.box h3{font-size:18px;margin-bottom:6px}
.box ul{margin:0;padding-left:18px}.box li{margin:4px 0}
.later{list-style:none;padding:0!important}
.later li{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:10px;border-bottom:1px solid var(--line);padding:6px 0;margin:0!important}
.later span{color:var(--mute);font-size:14.5px}
.fixed li::marker{content:"■ ";color:light-dark(#111,#b8f5d0)}
.princ{margin:22px 0 0;padding-left:20px;max-width:80ch}.princ li{margin:6px 0}
.stage{border-top:2px solid var(--ink);padding:16px 0 18px}
.stage header{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 14px}
.when{margin:0;color:var(--mute);font-size:14.5px}
.cp{margin-left:8px;background:var(--mint);color:#0b0b0b;font-size:12.5px;font-weight:600;padding:2px 8px;border-radius:999px}
.aim{margin:8px 0 0;font-size:16.5px;max-width:80ch}
.cols{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(0,1fr);gap:26px}
@media(max-width:760px){.cols{grid-template-columns:minmax(0,1fr);gap:0}}
.cols ul{margin:0;padding-left:0;list-style:none}
.cols li{margin:6px 0;padding-left:0}
.side p{margin:0}
.gate{font-weight:600}
.who{display:inline-block;font-size:12.5px;font-weight:600;border:1px solid var(--ink);border-radius:4px;padding:0 6px;margin-right:4px;white-space:nowrap}
figure{margin:0}
.fig{overflow-x:auto;border-top:2px solid var(--ink);padding-top:12px}
.fig svg{display:block;width:100%;min-width:820px;height:auto;color:var(--ink);font-family:Inter,"Noto Sans KR",sans-serif}
figcaption{font-size:14.5px;color:var(--mute);margin-top:8px;max-width:80ch}
.rg{display:grid;grid-template-columns:5.5rem repeat(3,minmax(0,1fr));gap:3px;max-width:560px;margin:6px 0 22px}
.rg-ax{font-size:13px;font-weight:600;align-self:center}
.rg-ax.b{text-align:center}
.rg-c{min-height:64px;background:var(--soft);padding:6px;display:flex;flex-wrap:wrap;gap:4px;align-content:flex-start}
.rg-c.hot{background:var(--mint)}
.rg-c a{font-size:12.5px;font-weight:600;text-decoration:none;border:1px solid currentColor;border-radius:4px;padding:1px 5px;background:var(--bg);color:var(--ink)}
.week{list-style:none;padding:0;margin:0;max-width:820px}
.week li{display:grid;grid-template-columns:4.2rem minmax(0,1fr);gap:10px;border-bottom:1px solid var(--line);padding:9px 0}
.week .d{font-family:var(--hd);font-weight:700}
.src{font-size:14px;color:var(--mute);padding-left:18px}
footer{padding:20px 0 40px}
@media(max-width:600px){table{font-size:13px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:8em;text-align:start}.stack td::before{content:attr(data-l);float:inline-start;width:7.5em;margin-inline-start:-8em;white-space:normal;color:var(--mute)}.stack td:empty{display:none}}
</style><script>new MutationObserver(()=>{for(const c of document.querySelectorAll('.stack td:not([data-l])')){let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}).observe(document,{childList:true,subtree:true})</script></head>
<body>
<header class="hero"><div class="wrap">
<p class="kick">배송 자동화 · {{AS_OF}} 기준 · 출고 장치와 로봇은 아직 정하지 않음</p>
<h1>배송 자동화 전체 계획</h1>
<p class="lead">장비를 정하지 않아도 계획은 지금 움직일 수 있습니다. 공사 도면에는 어느 안이든 필요한 규격만 넣고, 개원은 사람이 하는 방식으로 열고, 출고 장치와 로봇은 품목 목록·공급사 회신·샘플 시험이 모이는 2월 말에 고릅니다.</p>
<p class="must">이번 주에 할 일: 발주자에게 <b>결정 1(공사 도면에 규격을 넣을 권한)</b>과 <b>결정 2(예산 구분)</b>를 받아야 12월 20일경 도면 확정에 맞출 수 있습니다.</p>
<div class="kpis">
<div><b>영업일 5일</b><span>도면 확정(12/20경)까지</span></div>
<div><b>1월 중순</b><span>개원, 사람이 하는 방식으로</span></div>
<div><b>2월 말</b><span>장비 묶음 결정(추정)</span></div>
<div><b>0.86~2.56억</b><span>묶음별 초기 투자 범위</span></div>
</div>
</div></header>

<section class="road" id="road"><div class="wrap">
<h2>일정: 블루프린트 목표와 추정 경로</h2>
<div class="tl"><div class="tl-in">{{TIMELINE}}</div></div>
<p class="note">민트 막대가 임계 경로이고, 점선은 도면 확정(12월 20일경)과 개원(1월 중순)입니다. 추정 경로는 샘플 시험과 실증을 계약 앞에 둡니다. 그래서 블루프린트보다 출고 장치는 약 2개월, 완전 자동은 1.5~2.5개월 늦습니다. RFI를 12월 22일까지 보내고 샘플이 2월 초까지 온다는 전제의 추정입니다. 샘플 시험을 건너뛰고 국내 기성품으로 바로 계약하면 4월이 가능할 수 있지만, 인계를 확인하지 않고 계약하게 됩니다.</p>
</div></section>

<nav class="toc"><div class="wrap scroll">
<a href="#now">지금 위치</a><a href="#fix">정할 것과 미룰 것</a><a href="#stages">단계별 계획</a><a href="#decisions">결정 일정</a><a href="#bottlenecks">병목</a><a href="#risks">리스크</a><a href="#branches">장비가 정해지면</a><a href="#week">이번 주</a>
</div></nav>

<section id="now"><div class="wrap">
<h2>지금 위치: 준비는 끝났고 발주자 응답을 기다린다</h2>
<p class="sub">총괄이 혼자 할 수 있는 준비는 거의 끝났습니다. 남은 일은 모두 발주자의 결정과 자료에서 시작합니다.</p>
{{STATUS}}
</div></section>

<section id="fix"><div class="wrap">
<h2>장비 없이 지금 정하는 것과 증거가 생기면 고르는 것</h2>
<p class="sub">장비가 바뀌어도 그대로 쓰이는 것은 지금 고정합니다. 장비를 고르는 결정은 그 결정을 가를 증거가 생기는 때로 미룹니다.</p>
<div class="two">
<div class="box"><h3>지금 고정</h3><ul class="fixed">{{FIXED}}</ul></div>
<div class="box"><h3>나중에 고름(무엇으로 정하나)</h3><ul class="later">{{LATER}}</ul></div>
</div>
<ul class="princ">{{PRINCIPLES}}</ul>
</div></section>

<section id="stages"><div class="wrap">
<h2>단계별 계획</h2>
<p class="sub">단계는 날짜가 아니라 넘어가는 조건으로 끝납니다. 날짜는 추정이며, RFI 회신과 샘플 도착에 따라 움직입니다.</p>
{{STAGES}}
</div></section>

<section id="decisions"><div class="wrap">
<h2>결정 일정: 12개, 앞의 4개는 이번 주</h2>
<p class="sub">시한은 그 결정을 가를 증거가 생기는 때와, 늦으면 뒤가 밀리는 때 중 빠른 쪽입니다.</p>
{{DECISIONS}}
</div></section>

<section id="bottlenecks"><div class="wrap">
<h2>병목: 발주자 응답과 샘플 도착이 전체 속도를 정한다</h2>
<figure class="fig">{{CPATH}}<figcaption>임계 경로(민트)는 자료 → 품목 목록 → RFI·샘플 → 시험·형상 결정 → 실증·계약 → 제작·설치입니다. 가장 긴 대기는 샘플 도착이고, 발주자 응답이 늦어지는 날만큼 전체가 밀립니다. 선시공 규격, 규제 자문, 개원 실측값, 연동 규칙은 옆에서 이 경로로 들어옵니다.</figcaption></figure>
{{BOTTLENECKS}}
</div></section>

<section id="risks"><div class="wrap">
<h2>리스크: 18개, 영향이 큰 것은 장비 성립과 연동</h2>
<p class="sub">영향과 가능성은 지금 자료로 매긴 첫 판단입니다. 민트 칸이 먼저 막을 것입니다.</p>
{{RISKGRID}}
{{RISKS}}
</div></section>

<section id="branches"><div class="wrap">
<h2>장비가 정해지면 바뀌는 것</h2>
<p class="sub">어느 묶음을 고르든 위 단계는 같고, 선시공 항목·사람 손·비용·먼저 볼 시험만 달라집니다. 박스 피커형(P3, 2.02~3.59억)은 참고로만 둡니다.</p>
{{BRANCHES}}
</div></section>

<section id="week"><div class="wrap">
<h2>이번 주</h2>
<ul class="week">{{WEEK}}</ul>
</div></section>

<footer><div class="wrap">
<h4>근거</h4>
<ul class="src">{{SOURCES}}</ul>
</div></footer>
</body>
</html>
"""

if __name__ == "__main__":
    build()
