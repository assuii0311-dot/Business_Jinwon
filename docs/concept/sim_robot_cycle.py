"""A2 로봇 형태 비교용 처리량 모의 계산(추정).

python3 docs/concept/sim_robot_cycle.py
가정: 요청은 포아송 도착(시간당 rate건), 배송처 17곳(A1 1.3 거리) 균등, 로봇 1대.
로봇이 창고에 있으면 대기 요청을 최대 cap건 싣고 가까운 방부터 돈다.
적재: 건당 15초 + 품목당 loadper초(직접 배출) 또는 품목 0초(선배출 통 이송), 출발 전 20초.
이동: v m/s, 방마다 정차 5초. 문 앞 수취 대기: 로그정규(평균 wait초), 상한 timeout초.
출력: 요청→문 앞 도착 평균·95%(분), 로봇 가동률(%), 대기 상한 초과 비율(%).
"""
import random
import statistics as st

D = [2, 7.5, 7.9, 8.8, 9.0, 9.1, 9.6, 10.8, 11.1, 12.7, 15.0, 17.3, 18.7, 19.6, 22.0, 24.3, 24.4]


def run(rate=20, cap=3, wait=45, timeout=120, v=0.6, hours=200, seed=1, loadper=15, items=(2, 3)):
    r = random.Random(seed)
    t, arr = 0.0, []
    while t < hours * 3600:
        t += r.expovariate(rate / 3600)
        arr.append((t, r.choice(D)))
    q, i, now, lead, busy, over = [], 0, 0.0, [], 0.0, 0
    while i < len(arr) or q:
        while i < len(arr) and arr[i][0] <= now:
            q.append(arr[i]); i += 1
        if not q:
            now = arr[i][0]; continue
        b, q = q[:cap], q[cap:]
        start, tt, pos = now, now + sum(r.choice(items) * loadper + 15 for _ in b) + 20, 0.0
        for ta, d in sorted(b, key=lambda x: x[1]):
            tt += (d - pos) / v + 5; pos = d
            lead.append(tt - ta)
            w = min(r.lognormvariate(0, 0.6) * wait / 1.197, timeout)
            over += w >= timeout
            tt += w
        tt += pos / v + 10
        busy += tt - start; now = tt
    lead.sort(); n = len(lead)
    return round(st.mean(lead) / 60, 1), round(lead[int(.95 * n)] / 60, 1), round(busy / now * 100), round(over / n * 100, 1)


if __name__ == "__main__":
    print("구성, 수취 대기 평균(초) -> 평균 도착(분), 95%(분), 가동률(%), 대기 상한 초과(%)")
    for cap in (1, 2, 3, 4):
        for w in (30, 60, 90):
            print(f"칸형 직접 배출 cap{cap} 대기{w}", run(20, cap, w))
    for cap in (3, 4):
        for w in (30, 60, 90):
            print(f"칸형 선배출 cap{cap} 대기{w}", run(20, cap, w, loadper=0, items=(0,)))
    for cap in (1, 2):
        print(f"롤러형 수취대 cap{cap} 직접", run(20, cap, 15, timeout=1e9)[:3],
              "선배출", run(20, cap, 15, timeout=1e9, loadper=0, items=(0,))[:3])
    for rate in (25,):
        print(f"칸형 선배출 cap4 대기60 시간당{rate}", run(rate, 4, 60, loadper=0, items=(0,)))
