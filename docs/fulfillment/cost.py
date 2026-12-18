"""80평 병원 물류 풀필먼트 샘플 비용 산정. 단위 백만 원, 부가세 별도.
환율: 기기 유형 도감 2026-12-03(USD 1,319.6, EUR 1,428.61).
근거 ID는 research/price-benchmark.xlsx '가격 점(보충)'·'가격 범위' 시트.
"""
USD, EUR = 1319.6, 1428.61
m = lambda v, fx=1: round(v * fx / 1e6)

# (묶음, 항목, 수량·구성, 하한, 기준, 상한, 근거)
ITEMS = [
 ("장비", "큐브형 자동창고", "빈 1,800·로봇 5·포트 2", m(250e3,USD), m(400e3,USD), m(600e3,USD),
  "소형 시스템 P100 $15.3만·P600 $48.0만(PR-1238·1239), 소형 GTP $25만(PR-1169)"),
 ("장비", "로봇팔 피킹 셀", "1셀(비전·그리퍼 포함)", m(50e3,USD), m(100e3,USD), m(150e3,USD),
  "피스 피킹 로봇 구매 $5만~15만(가격 범위, 추정)"),
 ("장비", "박스 피커", "1,500종·약 8천 상자", m(120e3,EUR), m(250e3,USD), m(380e3,USD),
  "약국 설치 €12만(PR-0343), 대형 기종 $38만(PR-0362)"),
 ("장비", "컨베이어·검수·봉인·인계 도크", "약 16 m, 무게·영상 검수, 도크 2", 80, 150, 250,
  "소형 컨베이어 설치 포함 $2.5만~3.5만/구간(가격 범위), 검수·봉인은 추정"),
 ("장비", "배송 로봇", "롤러 탑 7 + 견인 1", m(8*18e3,USD), 8*35, 8*50,
  "중국산 롤러 탑 $1.8만~3만(PR-0451), 국내 병원 공급 5,000만/대(PR-0299)"),
 ("장비", "충전기·관제 서버", "충전 8면", 15, 25, 40, "충전 스테이션 $1,500~2,500(PR-0011)"),
 ("장비", "랙·카트·작업대·냉장·금고·토트", "랙 2열, 교체 카트 3, 냉장 2, 금고 1, 토트 300", 45, 75, 120,
  "의약품 냉장고 150만~1,034만/대(가격 범위), 나머지 추정"),
 ("연동·SW", "WMS·WES 구축", "재고·로트, 장치 작업 배분, 병원 시스템 연동", 100, 180, 300,
  "추정: 연동 대상 장치 5종 + 병원 시스템"),
 ("연동·SW", "승강기·자동문 연동", "승강기 2, 자동문 4", 30, 60, 120, "추정: 제조사 연동 모듈 단가 미확보"),
 ("설치·공사", "운송·통관·설치·시운전", "수입 장비 대상", None, None, None, "수입 장비(큐브·로봇팔·박스 피커) 합의 10·15·20%"),
 ("설치·공사", "공간 공사", "바닥 보강, 전기·네트워크, 자동문", 40, 80, 150, "추정: 바닥 보강 여부가 좌우"),
 ("설치·공사", "설계·사업관리·통합 시험", "총괄 측", 60, 100, 150, "추정"),
]
IMPORT = ["큐브형 자동창고", "로봇팔 피킹 셀", "박스 피커"]
RATE = (0.10, 0.15, 0.20)
imp = [sum(i[3+k] for i in ITEMS if i[1] in IMPORT) for k in range(3)]
for idx, i in enumerate(ITEMS):
    if i[3] is None:
        ITEMS[idx] = i[:3] + tuple(round(imp[k]*RATE[k]) for k in range(3)) + i[6:]
sub = [sum(i[3+k] for i in ITEMS) for k in range(3)]
CONT = (0.10, 0.10, 0.10)
cont = [round(sub[k]*CONT[k]) for k in range(3)]
total = [sub[k]+cont[k] for k in range(3)]
equip = [sum(i[3+k] for i in ITEMS if i[0]=="장비") for k in range(3)]
# 연간 운영비
OPEX = [
 ("장비 유지보수", "장비 합계의 8~12%", round(equip[0]*.08), round(equip[1]*.10), round(equip[2]*.12), "AMR 케어 플랜 8~12% 추정(가격 범위)"),
 ("로봇 관제·WMS 구독", "로봇 8대 + WMS", m(8*2400+0,USD)+6, m(8*3500,USD)+9, m(8*9600,USD)+12, "관제 $200~800/대/월(PR-0433), $3,500/대/년, WMS 50만~100만/월"),
 ("소모품·예비 부품", "토트·배터리·그리퍼 패드", 10, 20, 35, "추정"),
]
opex = [sum(o[2+k] for o in OPEX) for k in range(3)]
if __name__ == "__main__":
    for i in ITEMS: print(i[0], i[1], i[3:6])
    print("소계", sub, "예비비", cont, "합계", total, "장비", equip)
    for o in OPEX: print(o[0], o[2:5])
    print("연간", opex)


# ---- 대안: 박스 피커 없이 큐브형만(빈 약 2,500·로봇 7·로봇팔 포트 2 + 수동 포트 1) ----
def totals(items, imp_names):
    """설치비(수입 장비 합 × RATE)와 예비비를 다시 계산해 (하한, 기준, 상한) 합계를 낸다."""
    base = [i for i in items if i[1] != "운송·통관·설치·시운전"]
    imp_ = [sum(i[3+k] for i in base if i[1] in imp_names) for k in range(3)]
    s = [sum(i[3+k] for i in base) + round(imp_[k]*RATE[k]) for k in range(3)]
    return [s[k] + round(s[k]*CONT[k]) for k in range(3)]

CUBE_EXTRA = ("장비", "큐브 확장", "빈 약 700·로봇 2 추가", 120, 160, 220, "추정: 기준 큐브 값의 약 30%")
ARM2 = ("장비", "로봇팔 피킹 셀 추가", "2번째 셀", 66, 132, 198, "피스 피킹 로봇 구매 $5만~15만(추정)")
CUBE_ONLY = [i for i in ITEMS if i[1] != "박스 피커"] + [CUBE_EXTRA, ARM2]
cube_only = totals(CUBE_ONLY, IMPORT + ["큐브 확장", "로봇팔 피킹 셀 추가"])
assert totals(ITEMS, IMPORT) == total

# ---- 다른 대안의 참고 금액(백만 원) ----
VLM3 = (m(3*61206, USD), m(3*96470, USD))           # PR-0023·PR-0030, 본체만
PICK_AMR_YEAR = m(4*2190*12, USD)                    # PR-0504, 4대 대여 연간
PICK_AMR_SETUP = m(70e3, USD)                        # PR-0505, 최소 구축비

if __name__ == "__main__":
    print("큐브 단독", cube_only, "VLM 3대", VLM3, "피킹 AMR 연", PICK_AMR_YEAR, "구축", PICK_AMR_SETUP)
