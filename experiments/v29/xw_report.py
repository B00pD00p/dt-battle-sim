"""Report for round v29 (Xuan Wu's survival): python3 -I experiments/v29/xw_report.py results/v29-<block>.jsonl [--hero ID]

Per variant, against the folder's base on the same seeds and sides (paired; ± = standard error of the mean difference):
  margin    own HP margin vs Green, and d = change vs base
  up s      Xuan Wu's time on the field (fall time, or the fight's length if she survives), and its change
  alive     % of battles she is alive at the end
  taken     damage she took (M per battle)
  Tohka     % of battles Tohka is alive at the end; fight length in s
Sorted by the change in her time on the field. With 22-36 variants a block, the best one lands about +2 SE above the
base by chance alone, so a lead needs fresh seeds before it counts.
"""
import collections, json, math, statistics as st, sys

XW, TOHKA = 1607, 4614


def key(r):
    return (r["meta"]["opp"], r["name"].split()[1], r["seed"])


def own(r):
    return r["meta"]["sign"] * r["margin"]


def unit(r, hero):
    side = "left" if r["meta"]["sign"] == 1 else "right"
    return next((u for u in r.get("pu", []) if u[0] == side and u[1] == hero), None)


def up(r, hero):
    u = unit(r, hero)
    return None if u is None else (u[5] if u[5] is not None else r["ms"]) / 1000


def mse(xs):
    return (st.mean(xs), st.stdev(xs) / math.sqrt(len(xs))) if len(xs) > 1 else (st.mean(xs), float("nan"))


def main(path, hero=XW):
    by = collections.defaultdict(list)
    for line in open(path):
        r = json.loads(line)
        by[r["meta"]["team"]].append(r)
    bases = {t.split("--")[0]: {key(r): r for r in rs} for t, rs in by.items() if t.endswith("--base")}
    out = []
    for team, rs in by.items():
        b = bases.get(team.split("--")[0], {})
        pairs = [(r, b[key(r)]) for r in rs if key(r) in b]
        isbase = team.endswith("--base")
        dm = mse([own(r) - own(q) for r, q in pairs]) if pairs and not isbase else None
        du = mse([up(r, hero) - up(q, hero) for r, q in pairs if up(r, hero) is not None and up(q, hero) is not None]) if pairs and not isbase else None
        xs = [unit(r, hero) for r in rs]
        ts = [unit(r, TOHKA) for r in rs]
        out.append(dict(team=team, n=len(rs), m=st.mean(map(own, rs)), win=100 * st.mean(own(r) > 0 for r in rs), dm=dm,
                        up=st.mean(up(r, hero) for r in rs if unit(r, hero)), du=du,
                        alive=100 * st.mean(x[5] is None for x in xs if x), taken=st.mean(x[4] for x in xs if x) / 1e6,
                        talive=100 * st.mean(t[5] is None for t in ts if t) if any(ts) else float("nan"),
                        len=st.mean(r["ms"] for r in rs) / 1000))
    out.sort(key=lambda x: (x["du"] is not None, x["du"][0] if x["du"] else 0), reverse=True)
    out.sort(key=lambda x: not x["team"].endswith("--base"))
    pm = lambda v: "" if v is None else f"{v[0]:+.2f}±{v[1]:.2f}"
    pu = lambda v: "" if v is None else f"{v[0]:+.1f}±{v[1]:.1f}"
    print(f"{'variant':38} {'n':>3} {'margin':>7} {'d margin':>11} {'win%':>5} | {'up s':>5} {'d up s':>9} {'alive':>6} {'taken':>6} | {'Tohka alive':>11} {'len s':>6}")
    for x in out:
        print(f"{x['team']:38} {x['n']:3d} {x['m']:+7.2f} {pm(x['dm']):>11} {x['win']:5.0f} | {x['up']:5.1f} {pu(x['du']):>9} "
              f"{x['alive']:5.0f}% {x['taken']:5.0f}M | {x['talive']:10.0f}% {x['len']:6.1f}")


if __name__ == "__main__":
    a = sys.argv[1:]
    hero = XW
    if "--hero" in a:
        i = a.index("--hero"); hero = int(a[i + 1]); del a[i:i + 2]
    for p in a:
        print(f"\n== {p}")
        main(p, hero)
