"""THE BEST STRATEGY SO FAR (K7 = K6 + never buy what already ran too far + winners may grow), written out: what it held on the last day of our data, and its money day by day (Dec 29, 2026).      python k7_today.py      after k6_today.py; saves k7_holdings.csv, k7_curves.csv.xz.   Rules and formula: ../WHERE_WE_ARE.md
Holdings = the average of the seven accounts begun 3 days apart, with the stakes they had grown to (k6_holdings.csv is only the lists' best, equal)."""
SRC7 = open("winners.py").read(); exec(SRC7[:SRC7.index('\nif __name__')]); K_ = dict(run=1, cap=.25)
def book(score, n, keep, ban, run=0, cap=1.):
    """What the account holds after the last day it decided on, average of the start days."""
    p, tot_ = order(score), {}
    for f in OFF:
        w = {}
        for t in range(A0, N - 1):
            for j in w: w[j] *= 1 + float(R[t + 1, j])
            for j in [j for j in w if GONE[t + 1, j]]: w.pop(j)
            d = ROW[f][t]
            if d < 0: continue
            x = [j for j in p[d] if j >= 0]; st = [j for j in x[:keep] if j in w][:n]; nw = [j for j in x if j not in w and not ban[d, j]][:n - len(st)]; T = sum(w.values()) or 1.
            if not run: w = {j: T / n for j in st + nw}
            else:
                z = {j: min(w[j], cap * T) for j in st}; c_ = T - sum(z.values()); low = [j for j in st if z[j] < cap * T * .999]
                for j in (nw or low): z[j] = z.get(j, 0) + c_ / len(nw or low)
                w = z
        T = sum(w.values())
        for j, v in w.items(): tot_[j] = tot_.get(j, 0) + v / T / len(OFF)
    return tot_
K6_, K7_ = k6h(False)[0], k6h(True, **K_)[0]; say("K6", row(K6_)); r7 = row(K7_); say("K7", r7); assert abs(r7[8] - 14.3) < .1 and abs(r7[9] - 5.2) < .1
r, v = wait(acch(s, FAR, **K_), BI, h_, .5), wait(acch(sv, FAR, **K_), BI, hv_, .5); pd.DataFrame({"day": DATES[A0:], "SPY": SP, "K7": K7_, "K6": K6_, "climb + research": TC[True], "recipe with brake": r, "votes with brake": v, "banks + industry": BI}).round(5).to_csv("k7_curves.csv.xz", index=False)
i = len(D) - 1; q = D[i]; hot, hotv = h_[i] > 25, hv_[i] > 25; act = [(z, e, j) for z, e, j, _ in J0 if z <= q < e][:6]; left = 1 - .05 * len(act); o = []
for nm, b, w in (("climb", book(C1[0], 30, 90, FAR), .25), ("research", book(C2[0], 30, 90, NO), .25), ("recipe", book(s, 10, 25, FAR, **K_), .25 * (.5 if hot else 1)), ("votes", book(sv, 10, 25, FAR, **K_), .25 * (.5 if hotv else 1))): o += [(nm, str(SY[j]), round(x * w * left, 4)) for j, x in sorted(b.items(), key=lambda a: -a[1]) if x * w * left >= .0005]
o += [("forecast jump, bought " + str(DATES[z]), str(SY[j]), .05) for z, e, j in act]; o.append(("waiting in banks + industry", "", round((.125 * hot + .125 * hotv) * left, 4))); d = pd.DataFrame(o, columns=["part", "stock", "share"]); d.to_csv("k7_holdings.csv", index=False)
print("day", DATES[q], "| recipe", round(float(h_[i])), "hot" if hot else "cool", "| votes", round(float(hv_[i])), "hot" if hotv else "cool", "| sum", round(d.share.sum(), 3)); print("biggest:", d[d.stock != ""].groupby("stock").share.sum().sort_values(ascending=False).head(12).round(3).to_dict()); print("can't be bought now (4.5 times SPY in 3 years):", {n: [str(SY[j]) for j in order(x)[i][:k] if FAR[i, j]] for n, x, k in (("recipe", s, 25), ("votes", sv, 25), ("climb", C1[0], 90))})
y = np.array([x[:4] for x in DATES[A0:]]); print("years against SPY:", {g: round(float(K7_[y == g][-1] / K7_[max(np.flatnonzero(y == g)[0] - 1, 0)] - SP[y == g][-1] / SP[max(np.flatnonzero(y == g)[0] - 1, 0)]) * 100) for g in sorted(set(y))}); print("money lost at worst", round(low_(K7_)), "SPY", round(low_(SP)), "| the six drops", drops(K7_), "SPY", drops(SP), "| 12,000 became", round(12000 * K7_[-1]), "SPY", round(12000 * SP[-1]))
