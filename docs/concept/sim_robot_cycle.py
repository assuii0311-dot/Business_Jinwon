"""로봇 처리량 모의 계산(추정). A2·A3에서 사용.

python3 docs/concept/sim_robot_cycle.py
가정: 방 인도 요청은 포아송 도착(시간당 rate건), 배송처 16실(A1 1.3 거리, 좌식마취 제외) 균등.
비어 있는 로봇이 대기 요청을 최대 cap건 싣고 가까운 방부터 돈다(로봇 robots대).
적재: 건당 15초 + 품목당 loadper초(직접 배출) 또는 0초(선배출 통 이송), 출발 전 20초.
이동: v m/s, 방마다 정차 5초. 문 앞 수취 대기: 로그정규(평균 wait초), 상한 timeout초.
출력: 요청→문 앞 도착 평균·95%(분), 로봇 평균 가동률(%).
"""
import heapq
import random
import statistics as st

D = [2, 7.5, 7.9, 8.8, 9.0, 9.1, 9.6, 10.8, 11.1, 12.7, 15.0, 17.3, 19.6, 22.0, 24.3, 24.4]


def run(rate=20, cap=3, wait=45, timeout=120, v=0.6, hours=200, seed=1, loadper=15, items=(2, 3), robots=1):
    r = random.Random(seed)
    t, arr = 0.0, []
    while t < hours * 3600:
        t += r.expovariate(rate / 3600)
        arr.append((t, r.choice(D)))
    free = [(0.0, k) for k in range(robots)]
    heapq.heapify(free)
    q, i, lead, busy, end = [], 0, [], 0.0, 0.0
    while i < len(arr) or q:
        now, k = heapq.heappop(free)
        while i < len(arr) and arr[i][0] <= now:
            q.append(arr[i]); i += 1
        if not q:
            now = arr[i][0]
            while i < len(arr) and arr[i][0] <= now:
                q.append(arr[i]); i += 1
        b, q = q[:cap], q[cap:]
        tt, pos = now + sum(r.choice(items) * loadper + 15 for _ in b) + 20, 0.0
        for ta, d in sorted(b, key=lambda x: x[1]):
            tt += (d - pos) / v + 5; pos = d
            lead.append(tt - ta)
            tt += min(r.lognormvariate(0, 0.6) * wait / 1.197, timeout)
        tt += pos / v + 10
        busy += tt - now; end = max(end, tt)
        heapq.heappush(free, (tt, k))
    lead.sort(); n = len(lead)
    return round(st.mean(lead) / 60, 1), round(lead[int(.95 * n)] / 60, 1), round(busy / end / robots * 100)


PRE = dict(loadper=0, items=(0,))

if __name__ == "__main__":
    print("구성 -> 평균 도착(분), 95% 도착(분), 가동률(%)")
    for cap in (1, 3):
        for w in (30, 60, 90):
            print(f"20건/h 칸형 직접 배출 칸{cap} 대기{w}초", run(20, cap, w))
    for w in (30, 60, 90):
        print(f"20건/h 칸형 선배출 칸3 대기{w}초", run(20, 3, w, **PRE))
    for rate in (30, 39, 50):
        for robots in (1, 2):
            for cap in (3, 4):
                for w in (30, 60):
                    print(f"{rate}건/h 로봇{robots} 칸형 선배출 칸{cap} 대기{w}초", run(rate, cap, w, robots=robots, **PRE))
    for rate in (30, 39, 50):
        for robots in (1, 2):
            print(f"{rate}건/h 로봇{robots} 롤러형 2단 선배출(두기 15초)", run(rate, 2, 15, timeout=1e9, robots=robots, **PRE))
