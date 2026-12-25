"""Writes city names into the plot-area pictures of the two Expansion charts, at positions computed from latitude, longitude, density and income.
Power BI places its own labels on top of neighbouring dots, so a reader cannot tell which name belongs to which city."""
import csv, math
from PIL import Image, ImageDraw, ImageFont
FONT_FILE = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
LON, LAT = (67.0, 98.5), (6.0, 38.0)                 # must equal the axis range of the map visual
INC, DEN = (40000.0, 560000.0), (250.0, 50000.0)     # must equal the axis range of the density chart
L, R = "end", "start"
MAP = {  # city: (dx, dy, anchor) in canvas px from the dot. A leader line is drawn when the name sits far from its dot
 "Amritsar": (-8, 0, L), "Ludhiana": (9, 0, R), "Delhi": (-15, 0, L), "Ghaziabad": (34, -12, R), "Faridabad": (34, 10, R), "Jaipur": (-9, 0, L), "Lucknow": (9, -3, R), "Kanpur": (-9, 3, L), "Varanasi": (0, 15, "mid"), "Patna": (9, 0, R),
 "Bhopal": (8, 0, R), "Indore": (-9, -14, "mid"), "Nagpur": (9, 0, R), "Ahmedabad": (-14, -17, "mid"), "Rajkot": (-8, 0, L), "Vadodara": (8, 7, R), "Surat": (-11, 0, L), "Nashik": (8, 0, R), "Mumbai": (-15, 0, L), "Pune": (10, 2, R),
 "Hyderabad": (-12, 0, L), "Vijayawada": (8, 2, R), "Visakhapatnam": (8, 0, R), "Bengaluru": (-13, 0, L), "Chennai": (13, 0, R), "Coimbatore": (8, 0, R), "Madurai": (8, 0, R), "Kochi": (-8, 0, L), "Thiruvananthapuram": (8, 3, R), "Kolkata": (-15, 0, L)}
DENS = {"Delhi": (0, 21, "mid"), "Chennai": (0, -17, "mid"), "Mumbai": (-8, 21, "mid"), "Hyderabad": (13, 1, R), "Kolkata": (15, 0, R), "Bengaluru": (13, 0, R), "Patna": (0, -13, "mid"), "Varanasi": (9, -4, R), "Kanpur": (9, 6, R),
 "Faridabad": (9, 0, R), "Surat": (12, 0, R), "Kochi": (-10, 0, L), "Ludhiana": (0, -13, "mid"), "Ahmedabad": (-9, 0, L), "Pune": (-11, -4, L), "Madurai": (10, -5, R), "Jaipur": (0, 13, "mid"), "Visakhapatnam": (0, 13, "mid"), "Bhopal": (0, -13, "mid"), "Rajkot": (9, 3, R), "Coimbatore": (10, 8, R)}
def rows(p): return list(csv.DictReader(open(p, encoding="utf-8")))
def draw(im, pts, place, sx, sy, size, dots=None):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT_FILE, round(size * sx))
    if dots: [d.ellipse((x - r * sx, y - r * sx, x + r * sx, y + r * sx), fill=c) for x, y, r, c in dots]
    for c, (x, y) in pts.items():
        if c not in place: continue
        dx, dy, a = place[c]; tx, ty = x + dx * sx, y + dy * sy
        if abs(dx) >= 20: d.line((x, y, tx - (3 if dx > 0 else -3) * sx, ty), fill="#93A69B", width=max(1, round(sx)))
        d.text((tx, ty), c, font=f, anchor={"end": "rm", "start": "lm", "mid": "mm"}[a], fill="#F1F4EF", stroke_width=round(1.4 * sx), stroke_fill="#122A23")
    return im
def map_points(rs, w, h): return {r["city"]: ((float(r["longitude"]) - LON[0]) / (LON[1] - LON[0]) * w, (LAT[1] - float(r["latitude"])) / (LAT[1] - LAT[0]) * h) for r in rs}
def den_points(rs, w, h):
    lg = math.log10; return {r["city"]: ((float(r["state_nsdp_per_capita_2024_25"]) - INC[0]) / (INC[1] - INC[0]) * w, (lg(DEN[1]) - lg(float(r["district_density_per_sqkm"]))) / (lg(DEN[1]) - lg(DEN[0])) * h) for r in rs}
def build(outline, cities, out_map, out_den, preview=False):
    rs = rows(cities); im = Image.open(outline).convert("RGBA").resize((1500, 1638), Image.LANCZOS)
    size = lambda r: 3.4 + 8.2 * (float(r["ua_population_2011"]) / 18394912) ** .5 * (1 if float(r["ua_population_2011"]) > 1 else 0)
    tier = lambda r: "#FF7816" if r["city"] in ("Delhi", "Chennai", "Mumbai", "Hyderabad", "Bengaluru", "Kolkata", "Surat", "Ahmedabad") else "#5FB4D8" if r["city"] in ("Pune", "Ghaziabad", "Kochi", "Faridabad", "Thiruvananthapuram", "Coimbatore", "Lucknow", "Indore", "Jaipur", "Nagpur") else "#93A69B"
    big = sorted(rs, key=lambda r: -float(r["ua_population_2011"]))
    for (img, pf, pl, cw, ch, fs, out) in ((im, map_points, MAP, 545, 595, 12, out_map), (Image.new("RGBA", (1101, 891), (0, 0, 0, 0)), den_points, DENS, 367, 297, 11, out_den)):
        w, h = img.size; p = pf(rs, w, h)
        dots = [(p[r["city"]][0], p[r["city"]][1], size(r), tier(r)) for r in big] if preview else None
        if preview: b = Image.new("RGBA", img.size, "#1A211F"); b.alpha_composite(img); img = b
        draw(img, p, pl, w / cw, h / ch, fs, dots).save(out)
