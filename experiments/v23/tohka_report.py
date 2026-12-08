"""Report for round v23 block T (Tohka search): python3 -I experiments/v23/tohka_report.py results/v23-tohka-tw.jsonl

Per variant: own HP margin and its change against the host's base on the same seeds, win %, and the same margin
restricted to long fights (the base's battle in that matchup and seed lasted more than LONG seconds), plus
Tohka's damage per fight, her share of her team's damage and how often she is alive at the end.
Tohka's case is long fights (user, 2026-12-08), so a variant that gains mainly in long fights is a lead even when
its overall change is small.
"""
import collections, json, statistics as st, sys

LONG = 60
TOHKA = 4614


def main(path):
    rows = [json.loads(l) for l in open(path)]
    by = collections.defaultdict(list)
    for r in rows:
        by[r["meta"]["team"]].append(r)
    base_len = {}
    for team, rs in by.items():
        if team.endswith("--base") or team.endswith("--ours"):
            for r in rs:
                base_len[(team.split("--")[0], r["meta"]["opp"], r["name"].split()[1], r["seed"])] = r["ms"] / 1000

    def own(r):
        return r["meta"]["sign"] * r["margin"]

    out = []
    for team, rs in by.items():
        host = team.split("--")[0]
        base = by.get(host + "--base") or []
        bm = {(r["meta"]["opp"], r["name"].split()[1], r["seed"]): own(r) for r in base}
        diffs = [own(r) - bm[k] for r in rs if (k := (r["meta"]["opp"], r["name"].split()[1], r["seed"])) in bm]
        longk = {k for k in bm if base_len.get((host,) + k, 0) > LONG}
        long_rows = [r for r in rs if (r["meta"]["opp"], r["name"].split()[1], r["seed"]) in longk]
        tside = lambda r: "left" if r["meta"]["sign"] == 1 else "right"
        td, share, alive = [], [], []
        for r in rs:
            mine = [u for u in r.get("pu", []) if u[0] == tside(r)]
            t = [u for u in mine if u[1] == TOHKA]
            if t:
                tot = sum(u[2] for u in mine) or 1
                td.append(t[0][2]); share.append(t[0][2] / tot); alive.append(t[0][5] is None)
        out.append(dict(
            team=team, n=len(rs), m=st.mean(map(own, rs)), win=100 * st.mean(own(r) > 0 for r in rs),
            d=st.mean(diffs) if diffs and not team.endswith("--base") else None,
            nl=len(long_rows), ml=st.mean(map(own, long_rows)) if long_rows else None,
            dl=(st.mean(own(r) for r in long_rows) - st.mean(bm[(r["meta"]["opp"], r["name"].split()[1], r["seed"])] for r in long_rows)) if long_rows and not team.endswith("--base") else None,
            td=st.mean(td) / 1e6 if td else None, share=100 * st.mean(share) if share else None,
            alive=100 * st.mean(alive) if alive else None))
    out.sort(key=lambda x: -(x["d"] if x["d"] is not None else 9))
    f = lambda v, s="{:+.2f}": "" if v is None else s.format(v)
    print(f"{'variant':52} {'n':>3} {'margin':>7} {'d':>6} {'win%':>5} | {'nLong':>5} {'mLong':>6} {'dLong':>6} | {'Tohka M':>7} {'share':>6} {'alive':>6}")
    for x in out:
        print(f"{x['team']:52} {x['n']:3d} {x['m']:+7.2f} {f(x['d']):>6} {x['win']:5.0f} | {x['nl']:5d} {f(x['ml']):>6} {f(x['dl']):>6} | "
              f"{f(x['td'], '{:.0f}'):>7} {f(x['share'], '{:.0f}%'):>6} {f(x['alive'], '{:.0f}%'):>6}")


if __name__ == "__main__":
    main(sys.argv[1])
