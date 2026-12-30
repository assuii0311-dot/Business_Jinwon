"""출고 장치 방안 1~3 정리(개념 설계, 내부 작업용).

python3 docs/onepager/build_options.py
→ docs/html/dispenser-options/index.html
PDF: node docs/onepager/make_pdf.js dispenser-options 0.8

근거: 개념 설계 세션 자료(docs/concept/: 현황 진단, A1 설계 입력서, A2 로봇 형태 비교, STATUS, 2026-12-30),
추진 계획(masterplan/build_masterplan.py DIRS), 실행 계획 관문(build_project_plan.py GATES), 저비용 설계 4판, research/.
샘플 설계·사례: 저비용 설계 4판 묶음(P1·P2·P4)과 후보(D1~D4), 자판기 배출 방식 조사(vending/, 보충 수집 L),
12/09 별도 검토의 칼럼 밀어내기 개념도(assets/push-locker-concept.jpg)와 견적 요청서(Claude Doc).
후보는 4판 후보 ID(D1~D4)와 근거 ID(EV-xxxx, S1-xx-exx)로만 표기, 공급사 이름·금액은 넣지 않음.
"""
import base64
from datetime import date
from html import escape
from pathlib import Path

from look import BASE_CSS, FONTS

OUT = Path(__file__).resolve().parents[1] / "html" / "dispenser-options" / "index.html"
AS_OF = date(2026, 12, 30)

# 진척 지도: 단계, (방안 1, 2, 3) 각 (수준 2/1/0, 한 줄)
STAGES = [
    ("정의·요구", [(2, "배출구·도킹만 개조"), (2, "사물함·자판기형, 무인 인계"), (2, "엘리베이터·XY식, 외부 배출")]),
    ("후보·구조안", [(1, "국내 후보 목록, 낙하식 위주"), (1, "칼럼식 개념도 1안, 나머지 이름만"), (2, "D3·D4 후보, 게시 제원")]),
    ("외형·배출구", [(0, "공개 자료 없음"), (0, "없음(자리에 맞춰 설계)"), (1, "D3 외형만, 배출구 없음")]),
    ("외부 명령·완료 신호", [(0, "명령표 없음"), (1, "칼럼안 연동 4메시지, 부품 근거"), (1, "외부 배출 방법 3가지")]),
    ("인계 방식", [(0, "4판 P1·P2 개념뿐, 개조안 없음"), (1, "칼럼 → 로봇 2안, 현재 기준 미반영"), (0, "4판 P1·P2 개념뿐, 개조 요청 전")]),
    ("비용 근거", [(1, "국내 공개가 2건, 개조비 없음"), (1, "부품 일부, 견적 요청서 초안"), (1, "게시가 다수, 견적 없음")]),
    ("인증 근거", [(1, "개조 시 인증 주체 미확인"), (1, "대상 확인, 경로 없음"), (2, "경로·기간 근거, 분류 확정 필요")]),
    ("개념안(3D·치수)", [(0, "회신 후 작성"), (0, "공통 인터페이스 후"), (0, "공통 인터페이스 후")]),
]
MARK = {2: ("●", "있음"), 1: ("◐", "일부"), 0: ("○", "없음")}

DECIDE = [
    ("K-0", "설계 처리량", "하루 150명 기준: 운영 시간당 39회, 처리능력 50회", "로봇 2대와 2대째 대기·충전 자리"),
    ("K-1", "로봇 형태·대수", "칸형(잠금 칸 3~4개, 칸 자동문) + 적재 스테이션, 2대", "문 앞 수취 대기 평균 60초 이하"),
    ("K-2", "방안 1·3 인계 범위", "세 방안 인계 기준을 '적재 스테이션 통에 배출'로 통일", "2단계는 사람이 통을 칸에 넣어 시작 가능"),
]

FLOW = [("방안 1·2·3", "출고 장치: 품목·개수 골라 배출"), ("통", "운반 단위, 치수 K-3"), ("적재 스테이션", "공통 설비, 통 → 칸"),
        ("로봇 칸", "칸형·잠금, 묶음 배송"), ("문 앞 수취", "직원이 칸을 열어 꺼냄")]

HANDOFF = [
    ("0 사람", "로봇을 부르지만 꺼내 싣는 것은 사람. 설계 기준 1에 어긋남(시연·학생 과제 사례)"),
    ("A 팔", "로봇 팔이 집어 로봇에 올림(국내 로봇 카페, 해외 병원 수술 꾸러미 입찰)"),
    ("B 배출구를 로봇 위로", "장치가 로봇 위로 바로 내려 줌. 4판 P2, 칼럼안 B(해외 피자 자판기 + 배송 로봇)"),
    ("C 컨베이어·스테이션", "장치가 내려 둔 통을 컨베이어·스테이션이 넘김. 4판 P1, 칼럼안 A, 적재 스테이션 기준안"),
]

INPUTS = [
    ("공간", "창고·로봇실 약 5.7 m², 장치 자리 북측 벽 2곳·대당 약 1.20 × 0.88 m 이하(판독). 실내 대기·충전은 로봇 1대까지"),
    ("배송처", "16실(일반 시술실 10, VIP 1, 관리실 5), 편도 평균 13.2 m·최대 24.4 m. 벽 개구 불가 → 문 앞 인계"),
    ("품목", "9개 품목군, 관리행 73개(활성 68), 아침 보유 목표 426단위, 하루 1회 보충. 냉장·마약류 없음"),
    ("출고품", "바이알 Ø17 × 27 mm ~ 팁 세트 100 × 260 × 25 mm, 인도당 평균 3개. 유리 용기 포함 → 낙하 충격 주의"),
    ("자동 출고 대상", "약 48~68행을 장치 2대에 배분, 대당 24~34행(추정). 카트리지·냉매 예비는 수동 보관 후보"),
    ("인증(공통)", "해외·자체 제작품 모두 전기안전·전파 적합성평가 필요, 주문 제작 1대 면제 없음. 자동판매기 KC 분류 미확정"),
]

OPTIONS = [
    dict(no="1", c="var(--c1)", name="국내 기성품 개조",
         head="방안 1 국내 기성품 개조: 후보 목록 단계, 공급사의 개조 수용이 관건",
         what="국내 기성 출고 장치(자판기·무인지급기)를 사서 배출구·외부 주문 보드·도킹 자리만 공급사가 개조",
         have=[
             ("후보", "국내 산업용 무인지급기(코일·벨트, EV-3591), 구급함형 자판기(28품목, EV-3380), 화상판매기(EV-3379). 병원용 약품 캐비닛은 사람이 꺼내는 방식이라 제외 후보"),
             ("외형·배출구", "국내 후보 외형·배출구 높이 공개 자료 없음"),
             ("외부 신호", "외부 명령·완료 회신 명령표 없음"),
             ("인계", "개조안 없음. 공통 기준안이면 '배출구 → 통 배출' 개조"),
             ("비용", "국내 공개가 2건, 개조비 근거 없음(4판 추정치만)"),
             ("인증", "국내 제품은 KC 보유 가능. 개조 시 인증 주체 미확인(규제 자문 질문 초안 있음)"),
         ],
         good=["기구·전장이 검증돼 있어 자동 출고를 가장 빨리 열 수 있음", "국내 공급사면 설치·AS·인증이 갖춰짐", "개발 부담이 작아 총괄 측이 연동·설계에 집중 가능"],
         bad=["배출구 위치·외부 명령·완료 회신 개조를 공급사가 받아들일지 미확인", "국내 후보 대부분 낙하식, 엘리베이터식 후보 없음 → 유리 용기 파손 위험", "의료 키팅용 기성품이 없어 품목이 칸에 맞지 않을 수 있음", "가격·사양·단종을 공급사가 정함"],
         gap=["국내 엘리베이터식 후보 탐색", "후보 외형·배출구 높이·외부 연동(API)", "개조 수용 여부(국내 공급사 회신)"],
         next=["대상 기성품 2~3종", "개조 사양: 배출구 → 통 배출 슈트, 외부 주문 보드, 배출 완료 신호", "자리(1.20 × 0.88 m)·스테이션 높이 맞춤표"],
         when="공통 인터페이스 v0와 국내 공급사 회신 후(B3)",
         smp=[
             ("4판 P2 직접형", "로봇이 빈 트레이를 싣고 배출구 아래에 서면 장치가 트레이에 바로 내려 줌. 컨베이어가 없어 가장 싸지만 배출하는 동안 로봇이 기다림. A2의 직접 배출과 같은 구조(95% 도착 25분)라 현재 권고와 맞지 않음"),
             ("4판 P1 대기열형", "장치가 트레이에 내려 주고, 찬 트레이가 출고 컨베이어에서 기다리다 로봇 위로 밀려 감. A2의 선배출·적재 스테이션과 같은 방향"),
             ("장치 후보", "D1 나선식(떨어뜨림, 대당 평균 35·최대 70품목, EV-0157), D2 엘리베이터식(받아 내림, 국내 냉장 엘리베이터식 제품 있음, EV-0797)"),
         ],
         cases=[
             ("국내 약국용 의약외품 자판기: 기본 28품목, 앱으로 재고 확인", "S1-12-e32"),
             ("국내 산업용 무인지급기(코일·벨트형): 대학·공장 납품, 40 cm 이하 품목", "S1-15-e17"),
             ("국내 일반의약품 화상투약기", "S1-12-e31"),
             ("산업용 자판기 API는 재고·거래 보고용. 밖에서 '이 칸을 내보내라'는 명령 기능 없음 → 외부 주문 개조 필요", "S1-15-e2, S1-15-e41"),
             ("기성 자판기가 로봇에 바로 넘기는 판매 제품은 찾지 못함", "보충 수집 L"),
         ],
         q="국내 기성품을 배출구·도킹 개조만으로 쓸 수 있는가",
         ok="공급사 개조 수용, 설계 기준 충족, 비용 상한 1차안 이내",
         alt="축소 시 장치 → 로봇 사람 인계 유지, 보류 시 방안 3 범위 확대"),
    dict(no="2", c="var(--c2)", name="독자 설계·제작",
         head="방안 2 독자 설계·제작: 칼럼식 개념도 1안 있음, 무인 인계에 가장 가까운 길",
         what="사물함·자판기형 출고 장치를 직접 설계하고 협력사가 제작. 배출구와 인계를 처음부터 한 몸으로 설계",
         have=[
             ("구조안", "칼럼(적층) 밀어내기 개념도 1안과 견적 요청서 초안(12/09). 칸 배출형 락커는 칸 → 통 이송 기구를 넣을 때만 후보, XY·승강형은 이름만"),
             ("외형·배출구", "없음. 자리 1.20 × 0.88 m 이하와 스테이션 높이에 맞춰 설계 가능"),
             ("외부 신호", "칼럼안 연동 4메시지(도착, 출고 명령, 배출 확인, 완료·오류). 락커 제어 보드 16채널 RS485(EV-3374) 등 부품 근거"),
             ("인계", "설계로 해결. 세 방안 중 유일하게 장치 쪽을 직접 정함"),
             ("비용", "부품 일부만, 원가·제작비 없음"),
             ("인증", "자체 제품도 전기안전·전파 인증 필요, 주문 제작 1대 면제 없음(EV-0439)"),
         ],
         good=["배출구와 인계를 한 몸으로 설계해 완전 자동(무인 인계)에 가장 가까움", "품목·공간·통 규격에 맞추고 필요 없는 기능을 빼 원가 목표 설계 가능", "도면·부품표를 가져 단종에 묶이지 않고 수리·증설을 직접 결정", "기성 모듈(XY·승강 모듈, 락커 제어 보드) 조합으로 개발 범위 축소 여지"],
         bad=["1호기 설계·제작 기간 미지수, 재설계 가능성", "배출 기구 신뢰도·안전·품질·AS를 직접 책임", "자체 제품 인증 필요", "제작사 역량과 계약(도면·소스 소유)에 좌우, 총괄 측 일이 가장 많음"],
         gap=["칼럼안을 현재 입력(품목·통 배출·자리)에 맞춰 고치기", "락커 + 이송, XY·승강 구조 스케치", "부품표·원가 범위, 제작사 견적", "인증 경로"],
         next=["구조 2안 스케치(칸 배출형 + 이송 기구, XY·승강형)", "부품표·원가 범위", "통 배출·인계 구조, 배출 감지"],
         when="공통 인터페이스 v0 후(B2)",
         smp=[
             ("칼럼 밀어내기 + 로봇 전달(12/09 개념도)", "같은 품목을 세로 칼럼에 쌓고, 명령이 오면 맨 아래 1개를 밀대로 밀어냄. 칼럼 1열 = 칼럼·밀대(상판으로 위 상자 받침)·모터 1개·센서 2개(원점·배출). 출구 높이 = 상자 높이 + 3~5 mm로 1개만 통과. 보충은 투명 덮개를 들어 위에서. 결제·화면·잠금 없음"),
             ("전달 2안", "A: 모든 칼럼이 공용 컨베이어로 밀어내고 로봇은 끝 1곳에서 수령(로봇 쪽 단순). B: 컨베이어 없이 로봇이 해당 칼럼 앞에 정차(장치 가장 단순, 로봇 정차 정밀도 필요)"),
             ("현재 기준과 맞춰 볼 점(판단)", "A안이 적재 스테이션·'통에 배출' 기준과 맞음, B안은 칸형 로봇 + 스테이션 권고와 맞지 않음. 대상이 단단한 상자(봉지·병 제외)라 한약·마스크 상자류는 맞고 바이알·시린지는 받침·통이 필요"),
             ("1차안", "칼럼 + 사물함 수령칸 일체형(결제·잠금·역방향 플랩이 있는 판매형). 원내용으로 단순화해 위 안으로 대체"),
         ],
         img=("assets/push-locker-concept.jpg", "칼럼 밀어내기 사물함 → 로봇 전달 단순화안(12/09 개념도, 치수는 비율 예시). 옆면 단면, 전면(칼럼 5열 + 공용 컨베이어, A안), 동작 순서"),
         cases=[
             ("의약품 도매용 A-frame 자동 피킹기: 같은 원리(세로 채널 적층 → 바닥에서 1개 배출), 상자 40 × 25 × 20 ~ 220 × 160 × 100 mm, 운전 중 보충. 원리는 검증됐지만 물류센터 규모. 국내 의약품 A-frame 제조사 1곳 있음(소형 맞춤 문의 1순위 후보)", "12/09 견적 요청서 부록"),
             ("약국용 상자 적층 → 아래 상자 꺼냄 장치 특허(판매 제품·가격 자료는 없음)", "자판기 배출 방식 조사"),
             ("국내 로봇 카페: 로봇 팔이 서빙 로봇 쟁반에 컵을 올림(두 로봇 근거리 무선 신호)", "S1-14-e10"),
             ("해외 병원 수술 꾸러미: 승강식 보관 장치 취출구에서 협동 로봇 팔이 운반 로봇에 올림(2026 입찰 요건)", "S1-13-e54"),
             ("해외 피자 자판기: 배송 로봇용 배출 기구를 넣고 로봇 도착 시각에 맞춰 배출(2020 발표)", "S1-14-e6"),
             ("판단: 장치가 로봇에 자동으로 넘긴 예는 모두 장치 쪽을 맞춤 제작한 것 → 방안 2의 근거", "자판기 배출 방식 조사"),
         ],
         q="독자 설계로 무인 인계 구조를 만들 수 있는가",
         ok="무인 인계 구조 성립, 설계 기준 충족, 비용 상한 1차안 이내",
         alt="보류 시 3단계(완전 자동) 제외, 재검토 시점에 다시 판단"),
    dict(no="3", c="var(--c3)", name="해외 제품 + 국내 인증",
         head="방안 3 해외 제품 + 국내 인증: 가장 앞서 있음, 인증 분류와 외형 맞춤이 관건",
         what="중국 등 해외 제조사의 엘리베이터식·XY 출고 장치를 들여와 국내 인증 후 설치. 개조는 제조사에 요청",
         have=[
             ("후보", "D3 XY + 엘리베이터식(외형 1300 × 1800 × 880 mm, 납기 30일, EV-3353), D4 엘리베이터식(EV-3393, EV-3395)"),
             ("외형·배출구", "D3 외형만, 배출구 높이·위치 없음. 폭 1300 mm면 자리(1.20 m)보다 약 100 mm 큼, 외형 방향 확인 필요"),
             ("외부 신호", "외부 배출 방법 3가지(결제 장치 흉내, 클라우드 API, 제어 보드 시리얼). 원격 배출·완료 회신 문서를 낸 제조사 1곳"),
             ("인계", "없음. 공통 기준안이면 '배출구 → 통 배출'을 제조사에 개조 요청"),
             ("비용", "게시가 다수(협상 전), 인증 수수료·시험비 근거, 운송·통관 별도"),
             ("인증", "전기안전 안전확인 대상 품목에 '자동판매기'(EV-0437), 전파는 수입자도 대상(EV-3398). 준비 포함 3~6개월, 길게 약 7개월 사례. 자판기 KC 분류는 조사 간 불일치"),
         ],
         good=["제품 종류가 많아 배출 방식 선택지가 넓고 게시가가 낮은 편", "원격 배출·완료 회신을 문서로 낸 제조사가 있음", "인증이 모델 단위라 같은 모델 증설·교체 시 재인증 불필요"],
         bad=["인증 기간·비용 불확실, 수입자로서 제품 안전·AS 책임", "국내 AS·부품 수급, 품질 편차, 단종 위험", "의료 현장 사례 없음", "운송·통관·춘절로 샘플·납기 지연 가능"],
         gap=["자판기 KC 분류 확정(시험기관 상담)", "수입자 명의, 국내 AS 방식", "실제 견적, 공식 명령표", "샘플 미주문"],
         next=["후보 2~3종 외형·배출구 맞춤표(자리·스테이션 높이)", "개조 요청서: 통 배출, 완료 회신", "인증 경로(분류·기간·명의)"],
         when="공통 인터페이스 v0 후 가장 먼저(B1)",
         smp=[
             ("4판 처음 후보: P2 직접형 + D3", "D3 XY 로봇팔 + 엘리베이터(1300 × 1800 × 880 mm, 용량 300~1,000개, 냉장 선택, 납기 30일, EV-3353). 1억 미만 검토 U1 구성. 직접형이라 로봇 대기 문제는 방안 1과 같음"),
             ("D4 엘리베이터식", "승강 판이 받아 내리는 자판기. 파손 주의 상품용 모델, 공급사는 파손 40% 감소 주장(EV-3393, EV-3395)"),
             ("4판 P4 선반 교체형", "선반 견인 로봇이 배출구 아래 선반 통에 받아 선반째 두고 옴. A2에서 선반 견인형을 제외해 지금은 무효"),
         ],
         cases=[
             ("약국·화장품용 XY 집기 자판기 판매, 소형 약국 배출 장치에 XYZ 갠트리 사용", "EV-0185, EV-0183"),
             ("엘리베이터식: 승강 판이 받아 내려 떨어뜨리지 않음, 광전 센서로 배출 확인", "EV-0178, EV-0179"),
             ("외부 배출: 클라우드 API로 잠금 → 선택 통지 → 승인 배출 → 결과 콜백, 또는 결제 장치 자리에 대리 장치", "S1-12-e3, S1-12-e28"),
             ("해외 의료 소모품 자판기 화이트라벨 공급, 병원 입찰·HIS 연동을 내세움(가격 없음)", "S1-12-e38"),
             ("해외 병원 간호부: 맞춤 자판기로 소모품을 24시간 꺼내게 해 연 282시간 절감, 도입 전 공급사와 더 시험했어야 했다고 기록", "S1-15-e9"),
             ("일본 병원 배송 로봇: 자판기와 IoT 연동, 엘리베이터로 병실까지(자판기 → 로봇 수납 기구는 미공개)", "S1-14-e3"),
         ],
         q="해외 제품을 국내 인증을 거쳐 단계 일정 안에 쓸 수 있는가",
         ok="인증 기간 포함 개시 가능, 설치 요건 충족, 비용 상한 1차안 이내",
         alt="보류 시 방안 1 범위 확대"),
]


def e(s):
    return escape(str(s), quote=True)


def ul(items, cls=""):
    return f'<ul class="{cls}">' + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>"


def img_tag(rel, alt):
    data = base64.b64encode((Path(__file__).resolve().parent / rel).read_bytes()).decode()
    return f'<img src="data:image/jpeg;base64,{data}" alt="{e(alt)}">'


def sample_block(o):
    smp = "".join(f"<li><b>{e(t)}</b><span>{e(x)}</span></li>" for t, x in o["smp"])
    cases = "".join(f'<li>{e(t)} <small class="ev">{e(ev)}</small></li>' for t, ev in o["cases"])
    fig = ""
    if o.get("img"):
        rel, cap = o["img"]
        fig = f'<figure class="sfig">{img_tag(rel, cap)}<figcaption>{e(cap)}</figcaption></figure>'
    return (f'<div class="smpw"><div class="g2s"><div><h3>샘플 설계</h3><ul class="kv sm">{smp}</ul></div>'
            f'<div><h3>사례</h3><ul class="cs">{cases}</ul></div></div>{fig}</div>')


def build():
    # 진척 지도
    hd = "".join(f'<th><span class="sw" style="--c:{o["c"]}"></span>방안 {o["no"]}<small>{e(o["name"])}</small></th>' for o in OPTIONS)
    rows = ""
    for st, cells in STAGES:
        tds = "".join(f'<td class="l{lv}" data-l="방안 {i + 1}"><b aria-label="{MARK[lv][1]}">{MARK[lv][0]}</b>{e(t)}</td>' for i, (lv, t) in enumerate(cells))
        rows += f'<tr><th scope="row">{e(st)}</th>{tds}</tr>'
    score = []
    for i, o in enumerate(OPTIONS):
        f = sum(1 for _, c in STAGES if c[i][0] == 2)
        p = sum(1 for _, c in STAGES if c[i][0] == 1)
        score.append(f'<td data-l="방안 {o["no"]}"><b class="n">{f}</b>있음 · <b class="n">{p}</b>일부</td>')
    rows += f'<tr class="sum"><th scope="row">합계({len(STAGES)}단계)</th>{"".join(score)}</tr>'
    matrix = f'<div class="tw"><table class="mx"><thead><tr><th>단계</th>{hd}</tr></thead><tbody>{rows}</tbody></table></div>'
    decide = "".join(f'<li><span class="k">{e(k)}</span><b>{e(t)}</b><span>{e(p)}</span><small>함께 받아들일 조건: {e(c)}</small></li>' for k, t, p, c in DECIDE)
    flow = "<i>→</i>".join(f'<span class="{"opt" if i == 0 else ""}"><b>{e(a)}</b>{e(b)}</span>' for i, (a, b) in enumerate(FLOW))
    inputs = "".join(f"<li><b>{e(k)}</b><span>{e(v)}</span></li>" for k, v in INPUTS)
    handoff = "".join(f"<li><b>{e(k)}</b><span>{e(v)}</span></li>" for k, v in HANDOFF)
    toc = "".join(f'<a href="#o{o["no"]}">방안 {o["no"]} {e(o["name"])}</a>' for o in OPTIONS)
    secs = ""
    for o in OPTIONS:
        have = "".join(f"<li><b>{e(k)}</b><span>{e(v)}</span></li>" for k, v in o["have"])
        secs += f"""
<section class="band{' paper' if o['no'] != '2' else ''} opt" id="o{o['no']}" style="--c:{o['c']}"><div class="in">
<p class="kick"><span class="sw"></span>방안 {o['no']} · {e(o['name'])}</p>
<h2>{e(o['head'])}</h2>
<p class="what">{e(o['what'])}</p>
<div class="g2">
<div><h3>지금까지 확보한 것</h3><ul class="kv">{have}</ul></div>
<div class="gb"><div><h3>기대되는 부분</h3>{ul(o['good'], 'pl')}</div><div><h3>우려되는 부분</h3>{ul(o['bad'], 'mi')}</div></div>
</div>
<div class="g3">
<div><h3>비어 있는 것</h3>{ul(o['gap'])}</div>
<div><h3>개념안에 들어갈 것</h3>{ul(o['next'])}<p class="note">{e(o['when'])}</p></div>
<div class="judge"><h3>계속·축소·보류 판단</h3><p class="q">{e(o['q'])}</p><p><em>계속 조건</em>{e(o['ok'])}</p><p><em>축소·보류 시</em>{e(o['alt'])}</p></div>
</div>
{sample_block(o)}
</div></section>"""
    html = TEMPLATE
    for k, v in {"{{FONTS}}": FONTS, "{{BASE}}": BASE_CSS, "{{PAGE}}": PAGE_CSS, "{{AS_OF}}": f"{AS_OF:%Y-%m-%d}",
                 "{{MATRIX}}": matrix, "{{DECIDE}}": decide, "{{FLOW}}": flow, "{{INPUTS}}": inputs, "{{HANDOFF}}": handoff, "{{TOC}}": toc, "{{SECS}}": secs}.items():
        html = html.replace(k, v)
    assert "{{" not in html
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(OUT, len(html))


PAGE_CSS = """
h1,h2,.lede,.what{word-break:keep-all}
h1{font-size:clamp(28px,3.6vw,44px)}
.hero{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(0,1fr);gap:clamp(18px,3vw,36px);margin-top:26px;align-items:start}
.mx{width:100%;border-collapse:collapse;font-size:14.5px;background:var(--paper);border-radius:10px;overflow:hidden}
.mx th,.mx td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
.mx thead th{font:700 15px var(--hd),var(--tx);border-bottom:2px solid var(--ink)}
.mx thead small{display:block;font:500 13px var(--tx);color:var(--ink2)}
.mx tbody th{font-weight:700;white-space:nowrap}
.mx td b{display:inline-block;width:1.3em;font-size:16px}
.mx .l2 b{color:var(--ink)}.mx .l1 b{color:var(--ink2)}.mx .l0{color:var(--ink2)}.mx .l0 b{color:var(--ink2);opacity:.7}
.mx .sum td,.mx .sum th{border-top:2px solid var(--ink);border-bottom:0;font-weight:600}
.mx .n{font:700 20px var(--hd);width:auto;margin-right:3px}
.sw{display:inline-block;width:12px;height:12px;border-radius:3px;background:var(--c);margin-right:7px;vertical-align:-1px}
.dec h2{font-size:20px;margin-bottom:10px;color:var(--bg)}
.dec ul{margin:0;padding:0;list-style:none}
.dec li{display:grid;grid-template-columns:3em minmax(0,1fr);gap:2px 10px;padding:10px 0;border-top:1px solid color-mix(in srgb,var(--bg) 25%,transparent)}
.dec li:first-of-type{border-top:0}
.dec .k{grid-row:span 3;font:700 18px var(--hd);color:light-dark(#ff5c97,#c4124f)}
.dec b{font-size:16px}.dec span,.dec small{font-size:14.5px}.dec small{color:color-mix(in srgb,var(--bg) 78%,var(--ink));font-size:13.5px}
.dec .note{color:color-mix(in srgb,var(--bg) 78%,var(--ink));margin-top:8px}
.chain.big span{padding:8px 14px;border-radius:10px;font-size:14px;background:var(--paper);white-space:normal}
.chain.big span b{display:block;font-size:15px;margin:0 0 2px}
.chain.big .opt{border:2px solid var(--ink)}
.ins{margin:18px 0 0;padding:0;list-style:none;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 32px}
.ins li,.kv li{display:grid;grid-template-columns:7.5em minmax(0,1fr);gap:4px 12px;padding:9px 0;border-top:1px solid var(--line);font-size:15px}
.ins b,.kv b{font-weight:700}
.toc2{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}
.toc2 a{padding:8px 14px;border-radius:999px;background:var(--ink);color:var(--bg);text-decoration:none;font-weight:600;font-size:15px}
.opt .kick .sw{width:14px;height:14px}
.opt h2{margin-bottom:8px}
.what{font-size:17px;max-width:62em;margin:0 0 20px}
.g2{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:clamp(18px,3vw,40px)}
.g2 h3,.g3 h3{font-size:17px;margin-bottom:6px}
.kv{margin:0;padding:0;list-style:none}
.kv li:first-child{border-top:2px solid var(--c)}
.gb{display:grid;gap:16px;align-content:start}
.pl,.mi,.g3 ul{margin:0;padding-left:1.2em;font-size:15px}
.pl li,.mi li,.g3 li{margin:4px 0}
.pl li::marker{content:"+  ";color:var(--ink);font-weight:700}
.mi li::marker{content:"−  ";color:var(--ink);font-weight:700}
.g3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(16px,2.5vw,32px);margin-top:22px;padding-top:16px;border-top:2px solid var(--c)}
.judge{background:var(--ink);color:var(--bg);border-radius:10px;padding:14px 16px}
.judge h3{color:var(--bg)}
.judge p{margin:6px 0;font-size:14.5px}
.judge .q{font-weight:700;font-size:16px}
.judge em{display:block;font-style:normal;font-size:13px;font-weight:700;color:light-dark(#ff5c97,#c4124f)}
.src{font-size:14px;color:var(--ink2)}
.smpw{margin-top:22px;padding-top:16px;border-top:1px dashed var(--line)}
.g2s{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:clamp(18px,3vw,40px)}
.g2s h3{font-size:17px;margin-bottom:6px}
.kv.sm li{grid-template-columns:10.5em minmax(0,1fr)}
.kv.sm li:first-child{border-top:2px solid var(--c)}
.cs{margin:0;padding-left:1.2em;font-size:15px}.cs li{margin:5px 0}
.ev{font-size:13px;color:var(--ink2);white-space:nowrap}
.sfig{margin:18px 0 0;padding:12px;background:#fff;border:1px solid var(--line);border-radius:10px}
.sfig img{display:block;width:100%;height:auto}
.sfig figcaption{font-size:13.5px;color:#4a5560;margin-top:8px}
.hw li{grid-template-columns:10em minmax(0,1fr)}
@media screen and (max-width:1000px){.hero,.g2,.g2s{grid-template-columns:minmax(0,1fr)}.g3{grid-template-columns:minmax(0,1fr)}}
@media screen and (max-width:700px){.ins{grid-template-columns:minmax(0,1fr)}.ins li,.kv li,.kv.sm li,.hw li{grid-template-columns:minmax(0,1fr)}
.mx thead{display:none}.mx tr{display:grid;grid-template-columns:minmax(0,1fr);padding:8px 0;border-bottom:1px solid var(--line)}.mx th,.mx td{border:0;padding:3px 10px}
.sfig{overflow-x:auto}.sfig img{min-width:760px}
.mx td::before{content:attr(data-l);display:inline-block;width:4.5em;font-size:13px;font-weight:700;color:var(--ink2)}}
@media print{.band{padding:0}h1{font-size:28px}.lede{font-size:14px}.hero{margin-top:12px;gap:16px}.mx{font-size:12.5px}.mx th,.mx td{padding:4px 8px}
.toc2{display:none}.opt{break-before:page}.sec2{break-before:page}.sec2 h2{break-after:auto}.chain.big{display:block}.chain.big span{display:inline-block;margin:0 0 6px}.what{font-size:15px;margin-bottom:10px}.kv li,.ins li{padding:5px 0;font-size:13.5px}
.pl,.mi,.g3 ul{font-size:13.5px}.g3{margin-top:12px;padding-top:10px}
.smpw{break-before:page;border-top:0;margin-top:0}.cs{font-size:13.5px}.sfig{break-inside:avoid;padding:6px}.sfig img{max-height:120mm;width:auto;margin:0 auto}}
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>출고 장치 방안 1~3 정리</title>
<meta name="claude:search" content="의원 물품 배송 자동화의 출고 장치 개념 설계 정리. 방안 1 국내 기성품 개조, 방안 2 독자 설계·제작, 방안 3 해외 제품 + 국내 인증을 같은 틀(확보한 것, 기대·우려, 비어 있는 것, 개념안에 들어갈 것, 계속·축소·보류 판단)로 정리하고, 단계별 진척 지도와 결정 대기 3건, 세 방안이 맞출 공통 인계 흐름을 보여 줌. 얼음색 바탕, 잉크색 표, 방안별 색 표시.">
{{FONTS}}
<style>{{BASE}}{{PAGE}}</style></head>
<body>
<main>
<section class="band"><div class="in">
<p class="kick">출고 장치 개념 설계 · 방안 1~3 정리 · {{AS_OF}} 기준 · 내부 작업용</p>
<h1>세 방안 모두 개념안 전 단계, 방안 3이 가장 앞서고 공통 인계 기준이 정해지면 개념안 착수</h1>
<p class="lede">진척은 방안 3이 가장 앞서고 방안 1·2는 비슷(방안 2는 12/09 칼럼식 개념도 반영). 셋 다 현재 입력에 맞춘 치수안·인계 방식이 없고, 막힌 곳은 로봇 형태와 인계 기준. 총괄 측 결정 3건(K-0~K-2) 후 공통 인터페이스 v0 → 방안 3 → 방안 2 → 방안 1(국내 회신 후) 순서로 개념안 작성.</p>
<div class="hero">
<div><h3>개념 설계 진척 지도</h3>{{MATRIX}}<p class="note">● 있음 · ◐ 일부 · ○ 없음(문서 근거 기준, 시험 전)</p></div>
<div class="band dark dec"><h2>먼저 정할 것 3건</h2><ul>{{DECIDE}}</ul><p class="note">세 방안 개념안이 모두 이 결정에 달림</p></div>
</div>
<nav class="toc2">{{TOC}}</nav>
</div></section>
<section class="band paper sec2"><div class="in">
<h2>세 방안은 '통에 배출'까지만 맞추면 되도록 인계 기준을 통일하는 안</h2>
<div class="chain big">{{FLOW}}</div>
<p class="note">적재 스테이션이 장치와 로봇 사이를 끊어, 방안 1~3의 차이는 출고 장치 안에서 끝남. 2단계는 사람이 통을 칸에 넣는 방식으로 시작 가능(K-2 제안).</p>
<h3 style="margin-top:22px">장치 → 로봇 인계 방식 4가지(사례 기준)</h3>
<ul class="ins hw">{{HANDOFF}}</ul>
<h3 style="margin-top:22px">세 방안 공통 설계 입력</h3>
<ul class="ins">{{INPUTS}}</ul>
</div></section>
{{SECS}}
<section class="band"><div class="in">
<p class="src">근거: 개념 설계 자료(docs/concept/ 현황 진단·A1 설계 입력서·A2 로봇 형태 비교, 2026-12-30), 추진 계획(masterplan), 실행 계획 관문, 저비용 설계 4판, 조사 자료(research/), 자판기 배출 방식 조사(보충 수집 L), 12/09 칼럼 밀어내기 개념도·견적 요청서. 후보는 4판 후보 ID와 근거 ID(EV-xxxx, S1-xx-exx)로 표기, 공급사 이름·금액은 근거 기록부 참조. 처리량·로봇 대수는 모의 계산 추정.</p>
</div></section>
</main>
</body>
</html>
"""

if __name__ == "__main__":
    build()
