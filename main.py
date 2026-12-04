import json, math, os, statistics, sys

# log R by robust log-slope bucket, fitted on the 12 public practice weeks:
# R = next-30-days visits / (level * 30); (slope center, mean log R, sd log R)
STAT = [(-0.06, -0.24, 0.42), (0.0, 0.06, 0.57), (0.035, 0.22, 0.63),
        (0.065, 0.31, 0.50), (0.10, 0.71, 0.59), (0.14, 0.89, 0.58),
        (0.19, 1.46, 0.80), (0.31, 1.82, 0.80)]


def theil(d):
    # robust log-linear fit: median pairwise slope, median intercept level
    pts = [(i, math.log(x)) for i, x in enumerate(d) if x > 0]
    if len(pts) < 2:
        return 0.0, float(d[-1] if d else 0)
    sl = [(pts[b][1] - pts[a][1]) / (pts[b][0] - pts[a][0])
          for a in range(len(pts)) for b in range(a + 1, len(pts))]
    s = statistics.median(sl)
    lv = statistics.median([y - s * x for x, y in pts])
    return s, math.exp(lv + s * (len(d) - 1))


def despike(d):
    # a one-day spike that fades for days is not growth: refit before the peak
    if len(d) < 7:
        return d
    pk = max(range(len(d)), key=lambda i: d[i])
    if len(d) - 1 - pk < 2 or d[-1] >= 0.5 * d[pk]:
        return d
    after = d[pk + 1:]
    if max(after) != after[0] or pk < 4:
        return d
    return d[:pk]


def prob(s, need):
    if need <= 0:
        return 1.0
    if s <= STAT[0][0]:
        mu, sd = STAT[0][1], STAT[0][2]
    elif s >= STAT[-1][0]:
        mu, sd = STAT[-1][1], STAT[-1][2]
    else:
        for (x0, m0, v0), (x1, m1, v1) in zip(STAT, STAT[1:]):
            if s <= x1:
                t = (s - x0) / (x1 - x0)
                mu, sd = m0 + (m1 - m0) * t, v0 + (v1 - v0) * t
                break
    return 0.5 * (1 - math.erf((math.log(need) - mu) / sd / math.sqrt(2)))


def rank(games):
    scored, fast, strong = [], 0, 0
    for g in games:
        if g.get("id") is None or g.get("visits", 0) >= 25000:
            continue
        d = despike(g.get("daily_visits") or [])
        nz = sum(x > 0 for x in d)
        s, lv = theil(d)
        visits = g.get("visits", 0)
        if nz >= 7:
            if s > 0.12 and lv > 150:
                fast += 1
            if s > 0.05 and lv > 150:
                strong += 1
            se = s if nz >= 10 else s * nz / 10.0
            p = prob(se, (100000 - visits) / max(lv * 30, 1))
            if abs(s) < 0.02 and lv < 500:
                p *= 0.3
        else:
            # new launch: level 700-2000 breaks out ~15% of the time, the rest rarely
            for top, prior in ((300, 0.01), (700, 0.03), (1200, 0.17), (2000, 0.11)):
                if lv < top:
                    p = prior
                    break
            else:
                p = 0.02
            fv = g.get("favorites", 0) / max(visits, 1)
            p *= (0.7 + 0.6 * min(fv / 0.08, 1.5)) * (0.8 + 0.4 * min(g.get("avg_session_min", 13) / 20, 1.5))
        scored.append((p, g["id"]))
    scored.sort(key=lambda t: -t[0])
    # week kind from the count of growing games; tiny snapshots skip the gate
    if len(games) < 100:
        cap = 3
    elif fast >= 16 or strong >= 24:
        cap = 10
    elif fast >= 6:
        cap = 7
    elif strong >= 8:
        cap = 3
    else:
        cap = 0
    return [i for p, i in scored if p >= 0.15][:cap]


def main():
    # the sandbox mounts the case at /input and /output; the process driver
    # hands the same directories over as env vars instead
    inp = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    ins = [f for f in os.listdir(inp) if f.endswith(".in")] if os.path.isdir(inp) else []
    if ins:
        os.makedirs(out, exist_ok=True)
        for f in sorted(ins):
            try:
                with open(os.path.join(inp, f)) as fh:
                    snap = json.load(fh)
                res = {"ranked": rank(snap["games"])}
            except Exception:
                res = {"ranked": []}
            with open(os.path.join(out, f[:-3] + ".out"), "w") as fh:
                json.dump(res, fh)
    elif len(sys.argv) >= 3:
        with open(sys.argv[1]) as fh:
            snap = json.load(fh)
        with open(sys.argv[2], "w") as fh:
            json.dump({"ranked": rank(snap["games"])}, fh)


if __name__ == "__main__":
    main()
