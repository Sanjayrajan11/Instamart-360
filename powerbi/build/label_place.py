"""Places the 30 city names on the opportunity matrix so that no name touches another name or a dot.

    python label_place.py        writes city_labels.json, which build_model.py reads

Two passes. The names that are always shown (top ten with the default weights and the extremes of both axes) are placed
first and stay close to their dots. The other names are placed around them. They appear when the weights change or a shorter list is chosen.
"""
import csv, json, math, random, sys, tempfile
from pathlib import Path
from PIL import ImageFont
W, H = 960, 624; INC, DEN = (40000.0, 560000.0), (250.0, 50000.0)
F = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 13)
CITIES = Path(__file__).resolve().parents[2] / "data/processed/dim_city.csv"
def pos(inc, den): return (inc - INC[0]) / (INC[1] - INC[0]) * W, (math.log(DEN[1]) - math.log(den)) / (math.log(DEN[1]) - math.log(DEN[0])) * H
def score(rows):
    """The report's market score with its default weights."""
    L = lambda f: (lambda v: [(x - min(v)) / (max(v) - min(v)) for x in v])([f(r) for r in rows]); g = lambda k: (lambda r: float(r[k])); lg = lambda k: (lambda r: math.log(float(r[k])))
    parts = zip(L(lg("ua_population_2011")), L(g("ua_growth_pct_2001_2011")), L(lg("district_density_per_sqkm")), L(g("internet_household_pct")), L(g("state_nsdp_per_capita_2024_25")))
    return {r["city"]: 30 * a + 15 * b + 20 * c + 20 * d + 15 * e for r, (a, b, c, d, e) in zip(rows, parts)}
def place(path=CITIES, top=10):
    rows = list(csv.DictReader(open(path, encoding="utf-8"))); s = score(rows); order = sorted(s, key=s.get, reverse=True)
    inc, den = {r["city"]: float(r["state_nsdp_per_capita_2024_25"]) for r in rows}, {r["city"]: float(r["district_density_per_sqkm"]) for r in rows}
    ends = {c for d in (inc, den) for c in d if d[c] in (min(d.values()), max(d.values()))}; first = set(order[:top]) | ends
    r = [(x["city"], *pos(inc[x["city"]], den[x["city"]]), 1 + 21 * (float(x["ua_population_2011"]) / 18394912) ** .5) for x in rows]  # last value: dot radius, measured on the page
    random.seed(7); cand = {}
    for c, x, y, rad in r:
        w = F.getlength(c) + 6; L = []
        for d in (rad + 6, rad + 14, rad + 24, rad + 38, rad + 54):
            for a in range(0, 360, 15):
                ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); an = "start" if ca > .3 else "end" if ca < -.3 else "middle"
                tx, ty = x + d * ca, y + (d + (5 if an == "middle" else 0)) * sa
                x0 = tx if an == "start" else tx - w if an == "end" else tx - w / 2
                L.append((d - rad - 6 + (0 if an != "middle" else 3), tx, ty, an, (x0, ty - 9, x0 + w, ty + 9)))
        cand[c] = L
    hit = lambda a, b: max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
    dots = [(c, (x - q - 2, y - q - 2, x + q + 2, y + q + 2)) for c, x, y, q in r]
    corners = [(0, 0, 200, 28), (W - 200, 0, W, 28), (0, H - 28, 200, H), (W - 200, H - 28, W, H)]   # quadrant titles
    def cost(c, k, S):
        d, tx, ty, an, b = cand[c][k]; z = d * .6
        if b[0] < 4 or b[2] > W - 4 or b[1] < 4 or b[3] > H - 4: z += 500
        z += sum(hit(b, q) * 3 + (40 if hit(b, q) else 0) for n, q in dots if n != c) + sum(200 for q in corners if hit(b, q))
        return z + sum(hit(b, cand[o][S[o]][4]) * 3 + (40 if hit(b, cand[o][S[o]][4]) else 0) for o in S if o != c)
    S = {}
    for group in (sorted(first), sorted(set(cand) - first)):
        S.update({c: 0 for c in group})
        for _ in range(60):
            o = list(group); random.shuffle(o)
            for c in o: S[c] = min(range(len(cand[c])), key=lambda k: cost(c, k, S))
    bad = [(c, round(cost(c, S[c], S))) for c in S if cost(c, S[c], S) > 60]
    return [[c, round(cand[c][S[c]][1] - x, 1), round(cand[c][S[c]][2] - y, 1), cand[c][S[c]][3]] for c, x, y, q in r], bad, r, first, order
if __name__ == "__main__":
    o, bad, r, first, order = place(); print("overlaps", bad, "| always named", len(first), sorted(first)); print("rank", order)
    Path(__file__).with_name("city_labels.json").write_text(json.dumps(sorted(o), ensure_ascii=False), encoding="utf-8")
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W * 2, H), "#1A211F"); d = ImageDraw.Draw(im); m = {q[0]: q for q in o}
    for k in (0, 1):
        for c, x, y, q in r:
            x += k * W; d.ellipse((x - q, y - q, x + q, y + q), fill="#FF7816"); t = m[c]; tx, ty = x + t[1], y + t[2]
            if k == 0 and c not in first: continue
            if math.hypot(t[1], t[2]) > q + 18: d.line((x, y, tx, ty), fill="#93A69B")
            d.text((tx, ty), c, font=F, fill="#F7F8F5", anchor={"start": "lm", "end": "rm", "middle": "mm"}[t[3]])
    im.save(str(Path(tempfile.gettempdir()) / "lp.png"))
