"""Totals for the low-cost packages. Usage: python3 calc.py [robot_lo robot_hi]"""
import json, sys
D = json.load(open(__file__.replace("calc.py", "lowcost.json"), encoding="utf-8"))
P = {k: v["v"] for k, v in D["params"].items()}

def line(it, robot=(None, None), rooms=None):
    rooms = rooms or P["rooms"]
    q = it["q"]
    if it.get("robot"):
        lo, hi = robot
        return (lo, hi) if lo is not None else (None, None)
    if isinstance(q, list):
        return q[0] * P["md"], q[1] * P["md"]
    n = rooms if q == "rooms" else q
    return n * it["lo"], n * it["hi"]

def totals(pi, robot=(None, None), rooms=None):
    r = {"ext": [0, 0], "int": [0, 0], "groups": {}, "robot_missing": False}
    for it in D["items"]:
        if not it["pk"][pi]:
            continue
        lo, hi = line(it, robot, rooms)
        if lo is None:
            r["robot_missing"] = True
            continue
        k = "ext" if it["pay"] == "외부" else "int"
        r[k][0] += lo; r[k][1] += hi
        g = r["groups"].setdefault(it["g"], [0, 0]); g[0] += lo; g[1] += hi
    c = P["cont"]
    r["cont"] = [r["ext"][0] * c, r["ext"][1] * c]
    r["total"] = [r["ext"][i] + r["int"][i] + r["cont"][i] for i in (0, 1)]
    return r

if __name__ == "__main__":
    rb = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 else (None, None)
    for i, p in enumerate(D["packages"]):
        t = totals(i, rb)
        print(p["id"], {k: [round(x) for x in v] for k, v in t["groups"].items()})
        print("   ext", [round(x) for x in t["ext"]], "int", [round(x) for x in t["int"]], "cont", [round(x) for x in t["cont"]], "TOTAL", [round(x) for x in t["total"]], "robot missing" if t["robot_missing"] else "")
