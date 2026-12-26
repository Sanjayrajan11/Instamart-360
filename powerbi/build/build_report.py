"""Builds the Instamart 360 report pages, theme and backgrounds. Run: python build_report.py <project folder> <assets folder>"""
import tempfile
from pathlib import Path
import base64, json, subprocess, sys
from pathlib import Path
from pbir import *
OUT, ASSETS = Path(sys.argv[1]), Path(sys.argv[2])
import os
LIVE = os.environ.get("I360_EDITION", "portfolio") == "live"; NAME = "Instamart_360_Live" if LIVE else "Instamart_360"
X0, CW, YE = 212, 1372, 884
IC = {  # original line icons on a 24 px grid
 "overview": "M4 4h7v7H4zM13 4h7v4h-7zM13 11h7v9h-7zM4 14h7v6H4z", "finance": "M4 20h16M6 16v-4M10.5 16V8M15 16v-6M19 16V5", "store": "M4 10l1.5-5h13L20 10M4 10v10h16V10M4 10h16M9 20v-6h6v6", "sim": "M5 6h14M5 12h14M5 18h14M9 4v4M15 10v4M8 16v4",
 "peers": "M7 20v-8M12 20V6M17 20v-5M4 20h16", "map": "M12 21s-6-6-6-11a6 6 0 0 1 12 0c0 5-6 11-6 11zM12 12.2a2.2 2.2 0 1 0 0-4.4 2.2 2.2 0 0 0 0 4.4", "matrix": "M4 4v16h16M8 15a1.4 1.4 0 1 0 0-.1M12.5 9.5a1.8 1.8 0 1 0 0-.1M17 13a1.2 1.2 0 1 0 0-.1M18 6a1 1 0 1 0 0-.1", "city": "M4 20h16M6 20V9l5-3v14M11 20V4l7 4v12M8 12h1M8 15h1M14 10h1M14 13h1M14 16h1", "live": "M7 17h10a4 4 0 0 0 .6-7.9A6 6 0 0 0 6 10.6 3.3 3.3 0 0 0 7 17M9 20l-.6 1.4M13 20l-.6 1.4", "data": "M5 6c0-1.7 3.1-3 7-3s7 1.3 7 3-3.1 3-7 3-7-1.3-7-3v12c0 1.7 3.1 3 7 3s7-1.3 7-3V6M5 12c0 1.7 3.1 3 7 3s7-1.3 7-3",
 "home": "M4 11l8-7 8 7M6 10v10h12V10", "reset": "M19 12a7 7 0 1 1-2-4.9M19 4v4h-4", "help": "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18M9.7 9.5a2.4 2.4 0 1 1 3.4 2.2c-.8.4-1.1.9-1.1 1.8M12 16.8v.1", "back": "M11 6l-6 6 6 6M5 12h14",
 "rupee": "M7 5h10M7 9h10M7 5h3.5a4 4 0 0 1 0 8H7l7 7", "bag": "M6 8h12l1 12H5zM9 8V7a3 3 0 0 1 6 0v1", "basket": "M4 10h16l-2 9H6zM8 10l3-6M16 10l-3-6", "trend": "M4 17l5-5 4 3 7-8M15 7h5v5", "percent": "M6 18L18 6M8 9a2 2 0 1 0 0-4 2 2 0 0 0 0 4M16 19a2 2 0 1 0 0-4 2 2 0 0 0 0 4", "area": "M5 5h14v14H5zM5 9h3M5 13h4M9 19v-3M13 19v-4", "target": "M12 20a8 8 0 1 0 0-16 8 8 0 0 0 0 16M12 15.5a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7", "check": "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18M8.5 12.2l2.5 2.5 4.8-5", "clock": "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18M12 7.5V12l3 2", "copy": "M8 8h11v11H8zM5 16V5h11",
}
def icon(n, x, y, s, c, sw=1.8): return f'<g transform="translate({x},{y}) scale({s/24})" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"><path d="{IC[n]}"/></g>'
def pic(name, x, y, w, h, op=1): return f'<image x="{x}" y="{y}" width="{w}" height="{h}" opacity="{op}" preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{base64.b64encode((ASSETS/"3d/optimised"/name).read_bytes()).decode()}"/>'
NAV = [("overview", "Overview", "overview"), ("finance", "Financial Analytics", "finance"), ("store", "Store Economics", "economics"), ("sim", "Profit Simulator", "simulator"), ("peers", "Competitors", "peers"), ("map", "Expansion", "expansion"), ("matrix", "City Matrix", "matrix"), ("city", "City Explorer", "city"), ("live", "Weather", "live"), ("data", "Data Health", "health")]
TIP = uid("page", "tooltip"); CTIP = uid("page", "citytip"); WTIP = uid("page", "wxtip")
P = {}

CLASS = {"H": ("HISTORICAL", BLUE, "Reported each quarter"), "S": ("SIMULATION", YELLOW, "2024 benchmark costs"), "L": ("WEATHER EVERY 15 MIN", GREEN, "PostgreSQL, Open-Meteo") if LIVE else ("WEATHER SNAPSHOT", CYAN, "Open-Meteo"), "D": ("PUBLIC DATA", CYAN, "Census 2011 and state NSDP"), "G": ("LOGS", CYAN, "Pipeline and checks")}
KIND = {"overview": "HS", "finance": "H", "economics": "HS", "simulator": "S", "peers": "H", "expansion": "D", "matrix": "D", "city": "D", "live": "L", "health": "G"}
def badges(p, key):
    x = 640
    for k in KIND.get(key, ""):
        t, c, d = CLASS[k]; w = 30 + len(t) * 7.4
        p.svg.append(f'<rect x="{x}" y="14" width="{w}" height="21" rx="10.5" fill="{c}" opacity=".16"/><circle cx="{x+13}" cy="24.5" r="3.6" fill="{c}"/><text x="{x+23}" y="28.6" font-family="Open Sans, DejaVu Sans" font-size="10.5" font-weight="700" fill="{c}">{t}</text><text x="{x+w+7}" y="28.6" font-family="Open Sans, DejaVu Sans" font-size="10.5" fill="{MUTED}">{d}</text>')
        x += w + 24 + len(d) * 5.9
def frame(key, name, title, sub, hidden=False, quarter=True):
    p = Page(key, name, title, sub, hidden); P[key] = p
    p.svg.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#au1)"/><rect width="{W}" height="{H}" fill="url(#au2)"/><rect width="{W}" height="{H}" fill="url(#au3)"/><rect width="{W}" height="{H}" fill="url(#geo)" opacity=".028"/><rect width="196" height="{H}" fill="#0A0D0C" fill-opacity=".88"/><rect width="196" height="{H}" fill="url(#side)"/><rect x="195" width="1" height="{H}" fill="{LINE}"/><rect x="196" width="{W-196}" height="1.5" fill="url(#hl)"/>')
    p.svg.append(f'<g transform="translate(22,24)"><circle cx="19" cy="19" r="16" fill="none" stroke="{LINE}" stroke-width="5"/><path d="M19 3a16 16 0 1 1-13.9 8" fill="none" stroke="{ORANGE}" stroke-width="5" stroke-linecap="round"/><circle cx="19" cy="19" r="5" fill="{ORANGE2}"/></g>')
    p.svg.append(f'<g font-family="Inter, Open Sans, Segoe UI, DejaVu Sans, sans-serif"><text x="68" y="42" font-size="15.5" font-weight="700" fill="{TEXT}">INSTAMART</text><text x="68" y="62" font-size="15.5" font-weight="700" fill="{ORANGE}">360°</text></g>')
    for i, (ic, lab, k) in enumerate(NAV):
        y = 98 + i * 47; on = k == key
        if on: p.svg.append(f'<rect x="10" y="{y}" width="176" height="40" rx="9" fill="{ORANGE}" opacity=".16"/><rect x="10" y="{y+8}" width="3.5" height="26" rx="1.75" fill="{ORANGE}"/>')
        p.svg.append(icon(ic, 24, y + 10, 20, GOLD if on else MUTED))
        p.add("actionButton", 10, y, 176, 40, objects={"icon": [ob(shapeType="blank", sel=DEF), ob(show=False)], "outline": [ob(show=False)], "fill": [ob(show=False)] if on else [ob(show=True), ob(fillColor="#202A26", transparency=100.0, sel=DEF), ob(fillColor="#202A26", transparency=20.0, sel={"id": "hover"})],
              "text": [ob(show=True), ob(text=lab, fontColor=TEXT if on else MUTED, fontSize=10.5, fontFamily=SEMI if on else FONT, horizontalAlignment="left", leftMargin=44, sel=DEF), ob(fontColor=TEXT, sel={"id": "hover"})]},
              link={"type": "PageNavigation", "navigationSection": uid("page", k), "tooltip": f"Go to {lab}"}, name=f"nav{i}", alt=f"Go to {lab}")
    for i, (ic, lab, lk) in enumerate([("home", "Home", {"type": "PageNavigation", "navigationSection": uid("page", "overview"), "tooltip": "Go to the overview"}), ("reset", "Reset", {"type": "ClearAllSlicers", "tooltip": "Clear every slicer on this page"}), ("help", "Help", {"type": "PageNavigation", "navigationSection": uid("page", "help"), "tooltip": "Definitions, methods and how to use the report"}), ("back", "Back", {"type": "Back", "tooltip": "Return to the previous page"})]):
        x, y = 14 + (i % 2) * 86, 760 + (i // 2) * 42
        p.svg.append(f'<rect x="{x}" y="{y}" width="82" height="36" rx="8" fill="{CARD}" stroke="{LINE}"/>' + icon(ic, x + 9, y + 10, 16, MUTED))
        p.add("actionButton", x, y, 82, 36, objects={"icon": [ob(shapeType="blank", sel=DEF), ob(show=False)], "outline": [ob(show=False)], "fill": [ob(show=True), ob(fillColor=ORANGE, transparency=100.0, sel=DEF), ob(fillColor=ORANGE, transparency=80.0, sel={"id": "hover"})], "text": [ob(show=True), ob(text=lab, fontColor=TEXT, fontSize=9.0, fontFamily=FONT, horizontalAlignment="left", leftMargin=30, sel=DEF)]}, link=lk, name="util" + lab, alt=lab)
    p.svg.append(f'<g font-family="Inter, Open Sans, Segoe UI, DejaVu Sans, sans-serif" font-size="9.5" fill="#9BAC9F"><text x="16" y="862">Independent portfolio project.</text><text x="16" y="876">Not affiliated with Swiggy.</text></g>')
    p.add("textbox", X0 - 6, 4, 700, 70, objects={"general": [{"properties": {"paragraphs": [{"textRuns": [{"value": title, "textStyle": {"fontFamily": "Segoe UI Semibold", "fontSize": "21pt", "color": TEXT}}]}, {"textRuns": [{"value": sub, "textStyle": {"fontFamily": "Segoe UI", "fontSize": "10pt", "color": MUTED}}]}]}}]}, name="title")
    badges(p, key)
    text_card(p, 900, 42, 684, 36, "Header Status", 9.0, MUTED, "right")
    if quarter:
        dropdown(p, 1408, 3, 176, 42, "QuarterPick.Reporting quarter", sync="Quarter", name="quarter", default="Latest")
        label(p, 1250, 9, 150, 32, "Reporting quarter", "right")
    return p
KEEP = {(1250, 9): 13, (218, 262): 264}
def label(p, x, y, w, h, t, al="left", size="9pt", c=MUTED, font="Segoe UI"): return p.add("textbox", x, y, w, h, objects={"general": [{"properties": {"paragraphs": [{"textRuns": [{"value": t, "textStyle": {"fontFamily": font, "fontSize": size, "color": c}}], "horizontalTextAlignment": al}]}}]}, name="lbl1254220" if (x, y) == (1274, 220) else f"lbl{x}{KEEP.get((x, y), y)}")
def dropdown(p, x, y, w, h, ref, sync=None, name=None, default=None, single=True):
    o = {"data": [ob(mode="Dropdown")], "selection": [ob(singleSelect=single, strictSingleSelect=name == "explorepick")], "header": [ob(show=False)], "items": [ob(fontColor=TEXT, background=CARD, textSize=10.0, fontFamily=FONT, outlineStyle=0)]}
    if default: o["general"] = [{"properties": {"filter": {"filter": inlist(ref, [default])}}}]
    return p.add("slicer", x, y, w, h, {"Values": [ref]}, o, sync=sync, name=name, alt="Choose " + ref.split(".")[1].lower())
CARD0 = lambda size, c, al="left", font=SEMI: {"layout": [ob(cellPadding=0, orientation=0.0, columnCount=1, rowCount=1, alignment="middle")], "fillCustom": [ob(show=False)], "outline": [ob(show=False), ob(show=False, sel=DEF)], "label": [ob(show=False, sel=DEF)], "divider": [ob(show=False, sel=DEF)],
    "padding": [ob(paddingSelection="Custom", leftMargin=4, rightMargin=4, topMargin=0, bottomMargin=0, sel=DEF)], "value": [ob(show=True), ob({"fontSize": size, "fontColor": c, "fontFamily": font, "horizontalAlignment": al, "labelDisplayUnits": 1.0}, DEF)]}
def text_card(p, x, y, w, h, m, size, c, al="left", font=FONT, name=None): return p.add("cardVisual", x, y, w, h, {"Data": [f"[{m}]"]}, CARD0(size, c, al, font), name=name or "tc" + m, alt=m)
def kpi(p, x, y, w, h, title, m, sub=None, ic=None, c=ORANGE, trend=None, size=22.0, vcol=TEXT, est=False):
    p.panel(x, y, w, h, c); c = c if c in (ORANGE, RED) else CYAN
    if ic: p.svg.append(f'<rect x="{x+w-42}" y="{y+12}" width="30" height="30" rx="8" fill="{EMERALD}"/>' + icon(ic, x + w - 36, y + 18, 18, GOLD))
    if est: p.svg.append(f'<rect x="{x+w-54}" y="{y+h-28}" width="42" height="17" rx="8.5" fill="{YELLOW}" opacity=".16"/><text x="{x+w-33}" y="{y+h-16}" font-family="Open Sans, DejaVu Sans" font-size="9.5" font-weight="700" fill="{YELLOW}" text-anchor="middle">EST.</text>')
    p.add("cardVisual", x + 8, y + 6, w - (46 if ic else 14), h - 10, {"Data": [f"[{m}]"]}, CARD0(size, mx(vcol) if isinstance(vcol, str) and not vcol.startswith("#") else vcol), title=title, tcol=MUTED, sub=(mx(sub[0]), mx(sub[1])) if isinstance(sub, tuple) else sub, name="kpi" + m, tsize=10)
    if trend:
        p.add("areaChart", x + w - 82, y + h - 50, 74, 42, {"Category": ["DimQuarter.Quarter End"], "Y": [f"[{trend}]"]}, {"categoryAxis": [ob(show=False, showAxisTitle=False, axisType="Scalar", gridlineShow=False)], "valueAxis": [ob(show=False, showAxisTitle=False, gridlineShow=False)], "legend": [ob(show=False)], "dataPoint": [ob(fill=c), ob(fill=c, sel={"metadata": f"Metrics.{trend}"})], "lineStyles": [ob(strokeWidth=2.0, showMarker=False, areaShow=True)], "general": [ob(responsive=False)]},
              vco={"padding": [ob(top=0, bottom=0, left=0, right=0)], "visualHeader": [ob(show=False)]}, name="sp" + m, tip=TIP, alt=title + " trend")
AX = {"categoryAxis": [ob(show=True, labelColor="#DDE3DC", fontSize=9.0, fontFamily=SEMI, showAxisTitle=False, gridlineShow=False, concatenateLabels=False)], "valueAxis": [ob(show=True, labelColor=MUTED, fontSize=9.0, fontFamily=FONT, showAxisTitle=False, gridlineShow=True, gridlineColor=LINE, gridlineStyle="dotted")]}
AX["categoryAxis"][0]["properties"].pop("concatenateLabels")
QAX = lambda size=8.0, margin=40: [ob(show=True, labelColor="#DDE3DC", fontSize=size, fontFamily=SEMI, showAxisTitle=False, gridlineShow=False, maxMarginFactor=margin)]  # smaller type for narrow charts, so no quarter is cut
LEG = lambda show=True: [ob(show=show, position="Top", labelColor=MUTED, fontSize=9.0, fontFamily=FONT, showTitle=False)]
def series(**c): return [ob(fill=v, sel={"metadata": f"Metrics.{k.replace('_', ' ')}"}) for k, v in c.items()]
def brand(): return [ob({"fill": c}, {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": col("DimCompany.Brand"), "Right": {"Literal": {"Value": f"'{b}'"}}}}}]}) for b, c in (("Instamart", ORANGE), ("Blinkit", YELLOW), ("Zepto", PURPLE))]
def labels(show=True, size=9.0, c=TEXT, **k): return [ob({"show": show, "color": c, "fontSize": size, "fontFamily": FONT, **k})]
LBG = {"enableBackground": True, "backgroundColor": CARD, "backgroundTransparency": 10.0}  # keeps a label readable when a line runs behind it
def comp(): return [ob({"fill": c}, {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": col("CostComponent.Short name"), "Right": {"Literal": {"Value": f"'{b}'"}}}}}]}) for b, c in (["Delivery", ORANGE], ["Supply chain", CYAN], ["Packaging", PURPLE], ["Staff", YELLOW], ["Rent", "#DDE3DC"], ["Utilities", BLUE])]
def no_y(): return [ob(show=False, showAxisTitle=False, gridlineShow=False)]
def chart(p, t, x, y, w, h, roles, objs=None, title=None, sub=None, accent=None, **k):
    p.panel(x, y, w, h, accent); ax = {} if t == "donutChart" else json.loads(json.dumps(AX))
    if t == "waterfallChart": ax["categoryAxis"][0]["properties"].pop("gridlineShow")
    return p.add(t, x + 8, y + 6, w - 16, h - 12, roles, {**ax, "legend": LEG(False), **(objs or {})}, title=title, sub=sub, **k)
def insights(p, page, x, y, w, h, size=10.0, pad=1.0):
    reading = "Weather Reading" if page == "Live" else "Insight Text"
    p.panel(x, y, w, h, ORANGE)
    p.add("tableEx", x + 8, y + 5, w - 16, h - 8, {"Values": [("Insight.Type", "Type"), (f"[{reading}]", "Reading")]}, {"grid": [ob(gridHorizontal=False, gridVertical=False, rowPadding=pad, outlineWeight=0.0, textSize=size)], "columnHeaders": [ob(fontColor=CARD, backColor=CARD, fontSize=5.0, outlineStyle=0, columnAdjustment="fixedWidth", wordWrap=False)],
        "values": [ob(fontColorPrimary=TEXT, fontColorSecondary=TEXT, backColorPrimary=CARD, backColorSecondary=CARD, fontSize=size, fontFamily=FONT, wordWrap=True, outlineStyle=0), ob({"fontColor": mx("Insight Colour"), "bold": True}, {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": "Insight.Type"})],
        "columnWidth": [ob({"value": 104.0}, {"metadata": "Insight.Type"}), ob({"value": float(w - 150)}, {"metadata": f"Metrics.{reading}"})], "total": [ob(totals=False)]}, filters=[vfilter("Insight.Page", [page])], sort=("Insight.Slot", "Ascending") if False else None, name="insight", alt="Generated readings", vco={"visualHeader": [ob(show=False)], "padding": [ob(top=0, bottom=0, left=4, right=0)]})
def table(p, x, y, w, h, cols_, title, widths=None, cf=(), size=9.0, sub=None, sort=None, filters=None, name=None, accent=None, wrap=False, hdr=True, pad=3.0):
    p.panel(x, y, w, h, accent)
    v = [ob(fontColorPrimary=TEXT, fontColorSecondary=TEXT, backColorPrimary=CARD, backColorSecondary="#202A26", fontSize=size, fontFamily=FONT, wordWrap=wrap, outlineStyle=0)]
    v += [ob({"fontColor": mx(m)}, {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": ref}) for ref, m in cf]
    o = {"grid": [ob(gridHorizontal=True, gridHorizontalColor=LINE, gridVertical=False, rowPadding=pad, outlineWeight=0.0, textSize=size)], "columnHeaders": [ob(fontColor=MUTED, backColor=CARD, fontSize=9.0, fontFamily=SEMI, outlineStyle=1, outlineColor=LINE, columnAdjustment="growToFit")], "values": v, "total": [ob(totals=False)]}
    if widths: o["columnWidth"] = [ob({"value": float(a)}, {"metadata": r}) for r, a in widths]
    return p.add("tableEx", x + 8, y + 6, w - 16, h - 12, {"Values": cols_}, o, title=title, sub=sub, sort=sort, filters=filters, name=name)
def matrix(p, x, y, w, h, roles, title, sub=None, size=9.5, fill=None, font=None, metric=None, rowh="", filters=None, accent=None, name=None, pad=4.0, colw=None):
    p.panel(x, y, w, h, accent); sel = {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": metric}; cf = {}
    if fill: cf["backColor"] = mx(fill)
    if font: cf["fontColor"] = mx(font)
    o = {"grid": [ob(gridHorizontal=True, gridHorizontalColor=BG2, gridVertical=True, gridVerticalColor=BG2, rowPadding=pad, outlineWeight=0.0, textSize=size)], "columnHeaders": [ob(fontColor=MUTED, backColor=CARD, fontSize=9.0, fontFamily=SEMI, outlineStyle=0, alignment="Center", columnAdjustment="fixedWidth" if colw else "growToFit")],
         "rowHeaders": [ob(fontColor=TEXT, backColor=CARD, fontSize=size, fontFamily=FONT, outlineStyle=0, showExpandCollapseButtons=False, wordWrap=False)], "values": [ob(fontColorPrimary=TEXT, fontColorSecondary=TEXT, backColorPrimary=CARD, backColorSecondary=CARD, fontSize=size, fontFamily=FONT, outlineStyle=0, wordWrap=False)] + ([ob(cf, sel)] if cf else []),
         "subTotals": [ob(rowSubtotals=False, columnSubtotals=False)], "columnFormatting": [ob({"alignment": "Center"}, {"metadata": metric})]}
    if colw: o["columnWidth"] = [ob({"value": float(colw)}, {"metadata": metric}), ob({"value": 142.0}, {"metadata": roles["Rows"][0]})]
    return p.add("pivotTable", x + 8, y + 6, w - 16, h - 12, roles, o, title=title, sub=sub, filters=filters, name=name)
def slider(p, x, y, w, h, t, c):
    ref = f"{t}.{c}"
    return p.add("slicer", x, y, w, h, {"Values": [ref]}, {"data": [ob(mode="Single")], "header": [ob(show=False)], "slider": [ob(show=True, color=ORANGE)], "numericInputStyle": [ob(fontColor=TEXT, background=BG2, textSize=10.0, fontFamily=SEMI)]}, title=" ", tsize=9.5, tcol=TEXT, name="sl" + t, alt="Set " + c)
def PLOT(n): return [{"properties": {"image": {"image": {"name": lit(n), "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": n}}}, "scaling": lit("Fit")}}, "transparency": lit(0.0)}}]
def slider_labels(p, x, y, w, h, m):
    p.add("image", x, y, w, h, None, {"image": [ob({"sourceType": "imageData", "transparency": 0.0, "effects": False, "fit": "Fit", "sourceField": mx(m)})]}, vco={"padding": [ob(top=0, bottom=0, left=0, right=0)]}, name="vals" + m, alt="Value in force for each slider")
    p.n -= 1; p.visuals[-1]["position"]["z"] -= 500  # keep the numbering of the unnamed visuals unchanged; stays behind the sliders
Q = "DimQuarter.Quarter"
def scene(p, x, y, w, h, m, alt, name): return p.add("image", x, y, w, h, None, {"image": [ob({"sourceType": "imageData", "transparency": 0.0, "effects": False, "fit": "Fit", "sourceField": mx(m)})]}, vco={"padding": [ob(top=0, bottom=0, left=0, right=0)]}, name=name, alt=alt)
def head(p, x, y, w, t): return label(p, x, y, w, 34, t, size="10.5pt", c=TEXT, font="Segoe UI Semibold")
def tiles(p, x, y, w, h, ref, n, name, alt, default=None, size=9.5, rows=1, multi=False):
    o = json.loads(json.dumps(TILE(n, size))); o["layout"] = [ob(rowCount=rows, columnCount=n, cellPadding=6)]
    if default: o["general"] = [{"properties": {"filter": {"filter": inlist(ref, [default])}}}]
    return p.add("advancedSlicerVisual", x, y, w, h, {"Values": [ref]}, o, name=name, alt=alt)
def reset_button(p, x, y, w, t):
    p.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="32" rx="8" fill="{BG2}" stroke="{LINE}"/>' + icon("reset", x + 10, y + 8, 16, ORANGE2))
    p.add("actionButton", x, y, w, 32, objects={"icon": [ob(shapeType="blank", sel=DEF), ob(show=False)], "outline": [ob(show=False)], "fill": [ob(show=True), ob(fillColor=ORANGE, transparency=100.0, sel=DEF), ob(fillColor=ORANGE, transparency=80.0, sel={"id": "hover"})], "text": [ob(show=True), ob(text=t, fontColor=TEXT, fontSize=9.0, fontFamily=FONT, horizontalAlignment="left", leftMargin=32, sel=DEF)]}, link={"type": "ClearAllSlicers", "tooltip": "Clear the choices on this page"}, name="reset" + t, alt=t)

# ============ 1 Overview ============
p = frame("overview", "Overview", "Executive overview", "How Instamart is growing, what each store does and where the loss comes from")
kw = (CW - 60) / 6; kw = 218.6; kx = lambda i: round(X0 + i * (kw + 12), 1)
for i, (t, m, s, ic, c) in enumerate([("Gross order value", "GOV", ("GOV Change", "GOV Colour"), "rupee", ORANGE), ("Revenue", "Revenue", ("Revenue Change", "Revenue Colour"), "finance", BLUE), ("Orders", "Orders", ("Orders Change", "Orders Colour"), "bag", CYAN), ("Average order value", "AOV", ("AOV Change", "AOV Colour"), "basket", PURPLE), ("Active dark stores", "Stores", ("Stores Change", "Stores Colour"), "store", GREEN), ("Adjusted EBITDA", "EBITDA", ("EBITDA Change", "EBITDA Colour"), "trend", RED)]):
    kpi(p, kx(i), 84, kw, 118, t, m, s, ic, c, m + " Trend", 21.0)
chart(p, "areaChart", X0, 214, 860, 284, {"Category": [Q], "Y": [("[GOV Trend]", "GOV"), ("[NOV Trend]", "NOV"), ("[Revenue Trend]", "Revenue")]}, {"legend": LEG(), "dataPoint": series(GOV_Trend=ORANGE, NOV_Trend=GOLD, Revenue_Trend=BLUE), "lineStyles": [ob(strokeWidth=3.0, showMarker=True, markerSize=5.0)], "labels": labels(False)}, title="Order value and revenue by quarter (₹ crore)", sub="GOV is before discounts. NOV is after all discounts.", accent=ORANGE, tip=TIP, name="trend")
p.panel(1084, 214, 500, 284, CYAN); p.svg.append(pic("premium_dark_store_iso.png", 1144, 236, 380, 208))
label(p, 1090, 218, 300, 34, "Inside a dark store", size="10.5pt", c=TEXT, font="Segoe UI Semibold")
for i, (m, t) in enumerate((("Stores", "Active stores"), ("Productivity", "Orders per store a day"), ("Store Size", "Average size"))):
    p.add("cardVisual", 1096 + i * 162, 440, 156, 54, {"Data": [f"[{m}]"]}, CARD0(14.0, TEXT, "center"), title=t, tsize=9, tcol=MUTED, vco={"title": [ob(show=True, text=t, fontColor=MUTED, fontSize=9.0, fontFamily=FONT, alignment="center")]}, name="wh" + m)
chart(p, "clusteredColumnChart", X0, 510, 449, 242, {"Category": [Q], "Y": [("[Orders Trend]", "Orders (million)")]}, {"dataPoint": [ob(fill=CYAN)], "labels": labels(labelPrecision=0), "valueAxis": no_y()}, title="Orders (million)", accent=CYAN, tip=TIP, name="orders")
chart(p, "clusteredColumnChart", 673, 510, 449, 242, {"Category": [Q], "Y": [("[EBITDA Bars]", "Adjusted EBITDA (₹ Cr)")]}, {"dataPoint": [ob(fill=RED), ob({"fill": mx("EBITDA Bar Colour")}, EACH)], "labels": labels(labelDisplayUnits=1, labelPrecision=0), "valueAxis": no_y()}, title="Adjusted EBITDA (₹ crore)", sub="Bars below zero are losses", accent=RED, tip=TIP, name="ebitda")
wf = {"sentimentColors": [ob(increaseFill=GREEN, decreaseFill=RED, totalFill=GOLD)], "labels": labels(labelDisplayUnits=1, labelPrecision=0), "valueAxis": no_y()}
chart(p, "waterfallChart", 1134, 510, 450, 242, {"Category": ["EbitdaBridge.Driver"], "Y": [("[EBITDA Bridge]", "₹ crore")]}, wf, title="What moved adjusted EBITDA (₹ crore)", sub=(mx("Bridge Note"), MUTED), accent=PURPLE, name="bridge")
insights(p, "Overview", X0, 764, CW, 120)

# ============ 2 Finance ============
p = frame("finance", "Financial Analytics", "Financial analytics", "Reported and derived Instamart financials. A larger negative number is a larger loss")
for i, (t, m, s, ic, c) in enumerate([("Net order value", "NOV", ("NOV Change", "NOV Colour"), "rupee", CYAN), ("Revenue", "Revenue", ("Revenue Change", "Revenue Colour"), "finance", BLUE), ("Revenue realisation", "Realisation", ("Realisation Change", "Realisation Colour"), "percent", PURPLE), ("Contribution margin", "Contribution Margin", ("Contribution Margin Change", "Contribution Margin Colour"), "target", GREEN), ("Revenue per order", "Revenue per Order", ("Revenue per Order Change", "Revenue per Order Colour"), "bag", ORANGE), ("EBITDA per order", "EBITDA per Order", ("EBITDA per Order Change", "EBITDA per Order Colour"), "trend", RED)]):
    kpi(p, kx(i), 84, kw, 118, t, m, s, ic, c, m + " Trend", 20.0)
W4 = (366, 348, 308, 314); x4 = lambda i: X0 + sum(W4[:i]) + 12 * i
chart(p, "lineClusteredColumnComboChart", x4(0), 214, W4[0], 262, {"Category": [Q], "Y": [("[Revenue Trend]", "Revenue (₹ Cr)")], "Y2": [("[Orders Trend]", "Orders (million)")]}, {"legend": LEG(), "dataPoint": [ob(fill=BLUE)] + series(Revenue_Trend=BLUE, Orders_Trend=ORANGE), "lineStyles": [ob(strokeWidth=3.0, showMarker=True)], "categoryAxis": QAX(), "valueAxis": [ob(show=True, gridlineShow=False, showAxisTitle=False, labelColor=MUTED, fontSize=9.0, labelDisplayUnits=1, start=0.0, secShow=True, secStart=0.0, secShowAxisTitle=False, secLabelColor=MUTED, secFontSize=9.0)]}, title="Revenue and orders", sub="Left axis: ₹ crore. Right axis: million orders", accent=BLUE, tip=TIP)
chart(p, "lineChart", x4(1), 214, W4[1], 262, {"Category": [Q], "Y": [("[Contribution Margin Trend]", "Contribution margin")]}, {"dataPoint": series(Contribution_Margin_Trend=GREEN), "lineStyles": [ob(strokeWidth=3.0, showMarker=True)], "labels": labels(labelPrecision=1, **LBG), "valueAxis": no_y(), "categoryAxis": QAX()}, title="Contribution margin (% of GOV)", sub="Reported by Swiggy from Q2 FY25", accent=GREEN, tip=TIP)
chart(p, "clusteredColumnChart", x4(2), 214, W4[2], 262, {"Category": [Q], "Y": [("[Contribution per Order Trend]", "Contribution per order"), ("[EBITDA per Order Trend]", "Adj. EBITDA per order")]}, {"legend": LEG(), "categoryAxis": QAX(), "dataPoint": series(Contribution_per_Order_Trend=CYAN, EBITDA_per_Order_Trend=RED)}, title="Result per order (₹)", accent=RED, tip=TIP)
p.panel(x4(3), 214, W4[3], 262, ORANGE)
fp = {"projections": [f("[Orders Trend]")], "fieldParameters": [{"parameterExpr": col("Explore.Explore Metric"), "index": 0, "length": 1}]}
p.add("areaChart", x4(3) + 8, 254, W4[3] - 16, 216, {"Category": [Q], "Y": fp}, {**AX, "categoryAxis": QAX(), "legend": LEG(False), "dataPoint": [ob(fill=ORANGE)], "lineStyles": [ob(strokeWidth=3.0, showMarker=True)]}, name="explore", alt="Trend of the chosen metric")
label(p, x4(3) + 4, 220, 120, 28, "Explore a metric", size="10.5pt", c=TEXT, font="Segoe UI Semibold")
dropdown(p, x4(3) + 126, 214, 182, 42, "Explore.Explore Metric", name="explorepick")
p.visuals[-1]["visual"]["objects"]["general"] = [{"properties": {"filter": {"filter": inlist("Explore.Explore Fields", ["'Metrics'[Orders Trend]"])}}}]
KEYM = ["Orders", "Gross order value (GOV)", "Net order value (NOV)", "Revenue", "Revenue realisation", "Contribution margin", "Adjusted EBITDA", "Adjusted EBITDA per order"]
matrix(p, X0, 488, 660, 286, {"Rows": ["DimMetric.Metric Name"], "Columns": ["Period View.View"], "Values": [("[Metric Value]", "Value")]}, "Key figures by period", "Percentages change in points. A widening loss is negative", metric="Metrics.Metric Value", filters=[vfilter("DimMetric.Metric Name", KEYM)], accent=BLUE, name="kpimatrix", pad=2.0)
matrix(p, 884, 488, 700, 286, {"Rows": ["DimMetric.Metric Name"], "Columns": [Q], "Values": [("[Growth]", "Growth")]}, "Growth heatmap", "Red marks a decline or a wider loss", size=8.7, fill="Growth Fill", metric="Metrics.Growth", filters=[vfilter("DimMetric.Metric Name", ["Orders", "Gross order value (GOV)", "Net order value (NOV)", "Revenue", "Adjusted EBITDA", "Active dark stores", "Orders per store per day"])], accent=PURPLE, name="heat", colw=52.4, pad=3.0)
NOPAD = None  # tile height already allows for the built-in margin
TILE = lambda n, size=9.5: {"padding": [ob(paddingSelection="Custom", leftMargin=2, rightMargin=2, topMargin=0, bottomMargin=0, sel=DEF)], "layout": [ob(rowCount=1, columnCount=n, cellPadding=6)], "shapeCustomRectangle": [ob(tileShape="rectangleRoundedByPixel", rectangleRoundedCurve=8, sel=DEF)], "fillCustom": [ob(show=True), ob(fillColor=BG2, transparency=0.0, sel=DEF), ob(fillColor=ORANGE, transparency=0.0, sel={"id": "selection:selected"}), ob(fillColor="#2A3731", transparency=0.0, sel={"id": "interaction:hover"})],
    "outline": [ob(show=True), ob(lineColor=LINE, weight=1.0, sel=DEF), ob(lineColor=ORANGE, weight=1.0, sel={"id": "selection:selected"})], "value": [ob(fontColor=TEXT, fontSize=size, fontFamily=SEMI, horizontalAlignment="center", sel=DEF), ob(fontColor="#1A0E02", sel={"id": "selection:selected"})], "label": [ob(show=False, sel=DEF)], "selectionIcon": [ob(show=False)], "selection": [ob(singleSelect=True)]}
p.add("advancedSlicerVisual", 1420, 484, 160, 52, {"Values": ["GrowthMode.Growth View"]}, {**TILE(2, 9.0), "general": [{"properties": {"filter": {"filter": inlist("GrowthMode.Growth View", ["QoQ"])}}}]}, name="growthmode", alt="Choose quarter on quarter or year on year", vco=NOPAD)
insights(p, "Finance", X0, 786, CW, 98)

# ============ 3 Economics ============
p = frame("economics", "Store Economics", "Dark store unit economics", "Reported store productivity beside a modelled average store. EST. marks values built on 2024 broker cost estimates")
for i, (t, m, s, ic, c, e) in enumerate([("Orders per store a day", "Productivity", ("Productivity Change", "Productivity Colour"), "bag", CYAN, 0), ("Average store size", "Store Size", "Store area divided by stores", "area", BLUE, 0), ("Revenue per order", "Revenue per Order", ("Revenue per Order Change", "Revenue per Order Colour"), "rupee", ORANGE, 0), ("Store contribution / order", "Unit Contribution", "Revenue less variable cost", "target", GREEN, 1), ("Break-even orders a day", "Break-even Text", "To cover staff, rent, utilities", "store", PURPLE, 1), ("Monthly store result", "Result Text", "At current volume", "trend", RED, 1)]):
    kpi(p, kx(i), 84, kw, 118, t, m, s, ic, c, None, 22.0, est=bool(e))
p.panel(X0, 214, 806, 408, ORANGE); head(p, X0 + 4, 218, 420, "Interactive dark store: choose a cost to light up its zone")
COST = "Cost Choice.Cost view"
pick = tiles(p, X0 + 134, 246, 664, 44, COST, 6, "costpick", "Choose a cost to highlight its store zone")
view = tiles(p, X0 + 8, 246, 112, 196, "Store View.Camera", 1, "camera", "Choose a camera angle", "Isometric", 9.0, 4)
reset_button(p, X0 + 13, 450, 102, "Reset model")
label(p, X0 + 4, 490, 124, 90, "Pre-rendered 3D model with four fixed camera angles.", size="8pt")
p.svg.append(pic("premium_dark_store_iso.png", X0 + 126, 290, 500, 328))
stage = scene(p, X0 + 126, 290, 500, 328, "Store Scene", "3D dark store with the chosen cost zone highlighted", "store3d")
info = []
for i, (t, m, sz, c) in enumerate([("Zone", "Zone Name", 11.0, ORANGE2), ("Cost per order", "Zone Cost", 18.0, TEXT), ("Share", "Zone Share", 10.0, TEXT), ("Per store", "Zone Month", 10.0, TEXT), ("Type", "Zone Kind", 10.0, TEXT), ("Evidence", "Zone Evidence", 8.5, MUTED)]):
    info.append(p.add("cardVisual", X0 + 628, 292 + i * 54, 174, 54, {"Data": [f"[{m}]"]}, CARD0(sz, c), title=t, tsize=8.5, tcol=MUTED, name="zi" + m))
BARV = chart(p, "barChart", 1030, 214, 554, 208, {"Category": ["CostComponent.Component"], "Y": [("[Component Cost]", "₹ per order")]}, {"dataPoint": [ob(fill=ORANGE), ob({"fill": mx("Cost Colour")}, EACH)], "labels": labels(size=10.0, labelPrecision=1), "valueAxis": no_y(), "categoryAxis": [ob(show=True, labelColor=TEXT, fontSize=9.5, fontFamily=FONT, showAxisTitle=False, maxMarginFactor=45, innerPadding=24.0)]}, title="Cost per order by component (₹, estimate)", sub="The chosen cost stays bright", accent=ORANGE, sort=("CostComponent.Component", "Ascending"), name="costbar")
# The bars drive nothing, and Power BI keeps a clicked bar highlighted after a slicer reset. A clear button over the plot stops the click.
p.add("actionButton", 1038, 258, 538, 158, objects={"icon": [ob(shapeType="blank", sel=DEF), ob(show=False)], "outline": [ob(show=False)], "fill": [ob(show=False)], "text": [ob(show=False)]}, name="costshield", alt="Cost bars. Choose a cost with the tiles beside the 3D store")
p.n -= 1; p.visuals[-1]["position"]["z"] -= 500; p.visuals[-1]["position"]["tabOrder"] -= 500  # keep the other visuals' order and names
chart(p, "waterfallChart", 1030, 434, 554, 188, {"Category": ["UnitBridge.Line"], "Y": [("[Unit Bridge Value]", "₹ per order")]}, {**wf, "labels": labels(labelPrecision=1), "categoryAxis": QAX(8.5)}, title="From revenue to store result (₹ per order, estimate)", accent=GREEN, name="unitbridge")
p.visuals[-1]["visual"]["objects"]["categoryAxis"][0]["properties"].pop("gridlineShow")
DON = chart(p, "donutChart", X0, 634, 400, 162, {"Category": ["CostComponent.Short name"], "Y": [("[Component Cost]", "₹ per order")]}, {"legend": LEG(False), "labels": labels(labelStyle="Category, percent of total", size=9.0, percentageLabelPrecision=0), "slices": [ob(innerRadiusRatio=58)], "dataPoint": comp()}, title="Cost mix (estimate)", accent=PURPLE, name="donut")
chart(p, "lineChart", 624, 634, 600, 162, {"Category": [Q], "Y": [("[Productivity Trend]", "Orders per store a day")]}, {"dataPoint": series(Productivity_Trend=CYAN), "lineStyles": [ob(strokeWidth=3.0, showMarker=True)], "labels": labels(labelDisplayUnits=1), "valueAxis": no_y(), "categoryAxis": QAX()}, title="Orders per store a day (reported)", accent=CYAN, tip=TIP, name="prod")
p.off(BARV, DON, *info, stage); p.off(DON, BARV, *info, stage)
GAUGE = {"axis": [ob({"min": 0.0, "max": mx("Gauge Max")})], "dataPoint": [ob(fill=ORANGE, target=TEXT)], "calloutValue": [ob(show=True, color=TEXT, labelDisplayUnits=1)], "labels": [ob(show=False)], "target": [ob(show=True, color=TEXT, fontSize=9.0, labelDisplayUnits=1)]}
def gauge(p, x, y, w, h, t): p.panel(x, y, w, h, GREEN); p.add("gauge", x + 8, y + 6, w - 16, h - 12, {"Y": [("[Sim Orders]", "Daily orders")], "TargetValue": [("[Break-even Orders]", "Break-even")]}, GAUGE, title=t, sub="The marker is break-even", name="gauge")
gauge(p, 1236, 634, 348, 162, "Orders against break-even (estimate)")
insights(p, "Economics", X0, 808, CW, 76, 9.0, 0.0)

# ============ 4 Simulator ============
p = frame("simulator", "Profit Simulator", "Store profitability simulator", "Pick a scenario, then move any slider. These are model results, not Swiggy store results", quarter=False)
preset = p.add("advancedSlicerVisual", X0, 80, CW, 56, {"Values": ["ScenarioPreset.Scenario"]}, {**TILE(9), "general": [{"properties": {"filter": {"filter": inlist("ScenarioPreset.Scenario", ["Base case"])}}}]}, name="preset", alt="Choose a scenario", vco=NOPAD)
p.panel(X0, 146, 404, 738, ORANGE); label(p, X0 + 4, 150, 390, 34, "Assumptions. Orange marks a change from base", size="10.5pt", c=TEXT, font="Segoe UI Semibold")
SET = [("Set Basket", "Basket value (₹)"), ("Set Orders", "Daily orders"), ("Set Delivery", "Delivery cost (₹)"), ("Set Realisation", "Realisation rate (%)"), ("Set Supply", "Supply chain (₹)"), ("Set Packaging", "Packaging and support (₹)"), ("Set Area", "Store area (sq ft)"), ("Set Rent", "Rent (₹ per sq ft)"), ("Set Staff", "Employees"), ("Set Salary", "Salary (₹ a month)"), ("Set Utilities", "Utilities (₹ per sq ft)"), ("Set Wastage", "Extra wastage (% basket)")]
slider_labels(p, X0 + 10, 178, 382, 697, "Slider Labels")
for i, (t, c) in enumerate(SET): slider(p, X0 + 10 + (i % 2) * 194, 178 + (i // 2) * 117, 188, 112, t, c)
rx, rw = 628, 956; tw = (rw - 50) / 6
for i, (t, m, vc, ic, c) in enumerate([("Monthly result", "Result Text", "Result Colour", "rupee", ORANGE), ("Break-even orders", "Break-even Text", TEXT, "store", PURPLE), ("Orders gap", "Gap Text", "Result Colour", "target", BLUE), ("Margin of safety", "Safety Text", "Result Colour", "percent", CYAN), ("Contribution / order", "Unit Contribution", TEXT, "bag", GREEN), ("Payback", "Payback Text", TEXT, "clock", YELLOW)]):
    x = round(rx + i * (tw + 10), 1); p.panel(x, 146, round(tw, 1), 84, c)
    p.add("cardVisual", x + 6, 150, round(tw - 10, 1), 78, {"Data": [f"[{m}]"]}, CARD0(15.0 if m != "Gap Text" else 13.0, mx(vc) if not vc.startswith("#") else vc), title=t, tsize=9, tcol=MUTED, name="out" + m)
p.panel(rx, 240, rw, 56)
for i, (t, m) in enumerate([("Revenue per order", "Unit Revenue"), ("Monthly revenue", "Revenue Text"), ("Monthly variable cost", "Variable Text"), ("Monthly fixed cost", "Fixed Text")]):
    p.add("cardVisual", rx + 10 + i * 236, 242, 228, 52, {"Data": [f"[{m}]"]}, CARD0(13.0, TEXT), title=t, tsize=9, tcol=MUTED, name="out2" + m)
def xref(i, m, c, name, shade=None): return {"properties": props({"show": True, "displayName": name, "value": mx(m), "lineColor": c, "style": "dashed", "width": 2.0, "transparency": 0.0, "dataLabelShow": False, "position": "front"}), "selector": {"id": str(i + 1)}}
curve = chart(p, "lineChart", rx, 306, 548, 246, {"Category": ["Axis Orders.Orders a day"], "Y": [("[Curve Revenue]", "Revenue"), ("[Curve Total Cost]", "Total cost"), ("[Curve Fixed Cost]", "Fixed cost")]}, {"legend": LEG(), "dataPoint": series(Curve_Revenue=GREEN, Curve_Total_Cost=RED, Curve_Fixed_Cost=MUTED), "lineStyles": [ob(strokeWidth=3.0, showMarker=False), ob(lineStyle="dotted", strokeWidth=2.0, sel={"metadata": "Metrics.Curve Fixed Cost"})], "categoryAxis": [ob(show=True, axisType="Scalar", labelColor=MUTED, fontSize=9.0, showAxisTitle=True, titleText="Orders a day", titleColor=MUTED, titleFontSize=9.0, gridlineShow=False)],
   "xAxisReferenceLine": [xref(0, "Sim Orders", ORANGE, "Now"), xref(1, "Break-even Orders", TEXT, "Break-even")]}, title="Monthly revenue and cost by daily orders (₹ lakh)", sub=mx("Curve Note"), accent=GREEN, name="curve")
heat = matrix(p, rx + 558, 306, 398, 246, {"Rows": ["Grid Basket.Basket"], "Columns": ["Grid Delivery.Delivery"], "Values": [("[Grid Text]", "Break-even")]}, "Break-even orders a day", "Rows: basket value. Columns: delivery cost per order", size=9.0, fill="Grid Fill", metric="Metrics.Grid Text", accent=PURPLE, name="sens", pad=1.0)
scen = chart(p, "barChart", rx, 562, 322, 238, {"Category": ["ScenarioPreset.Scenario"], "Y": [("[Scenario Result]", "₹ lakh a month")]}, {"dataPoint": [ob(fill=GREEN), ob({"fill": mx("Scenario Colour")}, EACH)], "labels": labels(labelDisplayUnits=1, labelPrecision=2), "valueAxis": no_y(), "categoryAxis": [ob(show=True, labelColor=TEXT, fontSize=9.0, showAxisTitle=False, maxMarginFactor=40, innerPadding=30.0, preferredCategoryWidth=12.0)]}, title="Monthly result by scenario (₹ lakh)", accent=BLUE, sort=("[Scenario Result]", "Descending"), filters=[vfilter("ScenarioPreset.Scenario", ["Base case", "Best case", "Worst case", "Delivery -10%", "Basket +₹50", "Volume 1,400", "Combined", "Basket -₹50"])], name="scen")
chart(p, "waterfallChart", rx + 332, 562, 382, 238, {"Category": ["BridgeStep.Step"], "Y": [("[Bridge Value]", "₹ lakh a month")]}, {**wf, "labels": labels(labelDisplayUnits=1, labelPrecision=2)}, title="From base case to this case (₹ lakh a month)", accent=ORANGE, name="simbridge")
gauge(p, rx + 724, 562, 232, 238, "Orders and break-even")
p.off(preset, scen)
insights(p, "Simulator", rx, 808, rw, 76, 9.0, 0.0)

# ============ 5 Competitors ============
p = frame("peers", "Competitors", "Competitor intelligence", "Instamart, Blinkit and Zepto on the closest published measures. A blank means not published")
matrix(p, X0, 84, 610, 336, {"Rows": ["BenchmarkRow.Measure"], "Columns": ["DimCompany.Brand"], "Values": [("[Bench Text]", "Value")]}, "Benchmark at the last quarter all three report", mx("Comparable Quarter"), size=10.0, font="Bench Colour", metric="Metrics.Bench Text", accent=ORANGE, name="bench", pad=3.5)
line = {"legend": LEG(), "dataPoint": brand(), "lineStyles": [ob(strokeWidth=3.0, showMarker=True, markerSize=5.0)]}
chart(p, "lineChart", 834, 84, 369, 336, {"Category": [Q], "Series": ["DimCompany.Brand"], "Y": ["[Peer Orders]"]}, line, title="Orders (million)", accent=CYAN, name="porders")
chart(p, "lineChart", 1215, 84, 369, 336, {"Category": [Q], "Series": ["DimCompany.Brand"], "Y": ["[Peer Net Value]"]}, line, title="Net order value (₹ crore)", sub="NOV for Instamart and Blinkit, NRV for Zepto", accent=BLUE, name="pnet")
chart(p, "lineChart", X0, 432, 369, 320, {"Category": [Q], "Series": ["DimCompany.Brand"], "Y": ["[Peer Stores]"]}, line, title="Active dark stores", accent=GREEN, name="pstores")
chart(p, "lineChart", 593, 432, 369, 320, {"Category": [Q], "Series": ["DimCompany.Brand"], "Y": ["[Peer Productivity]"]}, line, title="Orders per store a day", sub="Blinkit is derived from orders and average stores", accent=PURPLE, name="pprod")
chart(p, "clusteredColumnChart", 974, 432, 610, 320, {"Category": [Q], "Y": [("[Peer EBITDA]", "Adjusted EBITDA (₹ Cr)")], "Rows": ["DimCompany.Brand"]}, {"dataPoint": [ob(fill=RED), ob({"fill": mx("Peer EBITDA Colour")}, EACH)], "smallMultiplesLayout": [ob(columnCount=3, rowCount=1)], "subheader": [ob(show=True, fontColor=TEXT, fontSize=10.0)]}, title="Adjusted EBITDA by company, last six quarters (₹ crore)", accent=RED, name="pebitda")
insights(p, "Peers", X0, 764, CW, 120, 10.5, 4.0)

# ============ 6 Expansion ============
p = frame("expansion", "Expansion", "Expansion intelligence", "Where to test new stores first. A public data screen of 30 cities, not Instamart sales", quarter=False)
p.panel(X0, 84, 571, 668, CYAN)
p.add("scatterChart", X0 + 8, 90, 555, 656, {"Category": ["DimCity.City"], "X": ["[City Longitude]"], "Y": ["[City Latitude]"], "Size": ["[Urban Population]"], "Tooltips": ["[Market Score]", "[Market Rank]", "[City Density]", "[City Income]"]},
   {"categoryAxis": [ob(show=False, start=67.0, end=98.5, showAxisTitle=False, gridlineShow=False)], "valueAxis": [ob(show=False, start=6.0, end=38.0, showAxisTitle=False, gridlineShow=False)], "legend": LEG(False), "bubbles": [ob(bubbleSize=-26)], "dataPoint": [ob(fill=ORANGE), ob({"fill": mx("Tier Colour")}, EACH)], "categoryLabels": [ob(show=False)],
    "plotArea": [{"properties": {"image": {"image": {"name": lit("india_outline.png"), "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": "india_outline.png"}}}, "scaling": lit("Fit")}}, "transparency": lit(0.0)}}]}, title="Market score by city", sub="Orange: test first. Gold: study. Grey: watch. Bigger dot, more people", name="map", tip=CTIP)
chart(p, "barChart", 795, 84, 340, 668, {"Category": ["DimCity.City"], "Y": [("[Market Score]", "Market score")]}, {"dataPoint": [ob(fill=BLUE), ob({"fill": mx("Tier Colour")}, EACH)], "labels": labels(labelPrecision=0), "valueAxis": no_y(), "categoryAxis": [ob(show=True, labelColor=TEXT, fontSize=9.0, showAxisTitle=False, maxMarginFactor=40, innerPadding=30.0, preferredCategoryWidth=14.0)]}, title="Top 20 cities by market score", sub="0 to 100. Right-click a city to drill through", sort=("[Market Score]", "Descending"), accent=ORANGE, name="rank", tip=CTIP, filters=[{"name": uid("flt", "rank20"), "field": meas("Market Rank"), "type": "Advanced", "filter": {"Version": 2, "From": [{"Name": "m", "Entity": "Metrics", "Type": 0}], "Where": [{"Condition": {"Comparison": {"ComparisonKind": 4, "Left": {"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": "Market Rank"}}, "Right": {"Literal": {"Value": "20D"}}}}}]}}])
p.panel(1147, 84, 437, 250, PURPLE); label(p, 1151, 88, 420, 34, "Set the weights", size="10.5pt", c=TEXT, font="Segoe UI Semibold")
slider_labels(p, 1153, 116, 428, 203.5, "Weight Labels")
for i, (t, c) in enumerate([("Weight Size", "Market size"), ("Weight Density", "Density"), ("Weight Digital", "Internet homes"), ("Weight Growth", "Population growth"), ("Weight Income", "State income")]): slider(p, 1153 + (i % 3) * 144.6, 116 + (i // 3) * 103, 139, 101, t, c)
label(p, 1440, 222, 138, 104, "Defaults: size 30, density 20, internet 20, growth 15, income 15.", size="9pt")
table(p, 1147, 346, 437, 406, ["DimCity.City", ("[Market Score]", "Score"), ("[Index Size]", "Size"), ("[Index Density]", "Density"), ("[Index Digital]", "Internet"), ("[Index Growth]", "Growth"), ("[Index Income]", "Income")], "What builds the score (each 0 to 100)", sub="Open City Matrix for density against income", accent=GREEN, name="comp", sort=("[Market Score]", "Descending"), size=9.0, pad=4.5, widths=[("DimCity.City", 92)] + [(f"Metrics.{m}", 53) for m in ("Market Score", "Index Size", "Index Density", "Index Digital", "Index Growth", "Index Income")], filters=[{"name": uid("flt", "rank14"), "field": meas("Market Rank"), "type": "Advanced", "filter": {"Version": 2, "From": [{"Name": "m", "Entity": "Metrics", "Type": 0}], "Where": [{"Condition": {"Comparison": {"ComparisonKind": 4, "Left": {"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": "Market Rank"}}, "Right": {"Literal": {"Value": "11D"}}}}}]}}])
p.visuals[-1]["visual"]["objects"]["columnHeaders"][0]["properties"].update(props({"fontSize": 8.0, "wordWrap": False}))
insights(p, "Expansion", X0, 764, CW, 120, 10.5, 4.0)

# ============ City matrix ============
p = frame("matrix", "City Matrix", "City opportunity matrix", "Population density against purchasing power for 30 large cities. Income is a state average", quarter=False)
p.panel(X0, 84, 1068, 704, ORANGE); MW, MH = 1046, 682; mx0, my0 = X0 + 11, 95
scene(p, mx0, my0, MW, MH, "Matrix Overlay", "Quadrants, medians and city names behind the city dots", "overlay")
PADX, PADT, PADB = 5, 14, 7   # inner margins that Power BI keeps around a scatter plot
p.add("scatterChart", mx0 + 72 - PADX, my0 + 8 - PADT, 960 + 2 * PADX, 624 + PADT + PADB, {"Category": ["DimCity.City"], "X": ["[Matrix Income]"], "Y": ["[Matrix Density]"], "Size": ["[Urban Population]"]}, {"categoryAxis": [ob(show=False, start=40000.0, end=560000.0, showAxisTitle=False, gridlineShow=False)], "valueAxis": [ob(show=False, logAxisScale=True, start=250.0, end=50000.0, showAxisTitle=False, gridlineShow=False)], "legend": LEG(False), "bubbles": [ob(bubbleSize=-22)], "dataPoint": [ob(fill=ORANGE), ob({"fill": mx("Matrix Colour")}, EACH)], "categoryLabels": [ob(show=False)]}, name="quad", alt="Population density against state income per person, one dot for each city", tip=CTIP, vco={"visualHeader": [ob(show=False)]})
SX, SW = 1292, 292
p.panel(SX, 84, SW, 206, ORANGE); head(p, SX + 4, 88, 270, "Choose the cities"); label(p, SX + 6, 112, 200, 26, "Cities shown")
tiles(p, SX + 4, 134, SW - 8, 44, "City Scope.Cities shown", 3, "scope", "Show all 30 cities, the top 10 or the top 5", "All 30 cities", 9.0)
label(p, SX + 6, 180, 200, 26, "Focus on one city"); FOC = dropdown(p, SX + 8, 198, 146, 42, "City Focus.Choose a city", name="focus"); reset_button(p, SX + 162, 203, 120, "Reset matrix")
label(p, SX + 6, 248, SW - 12, 26, "An orange ring marks the city. Others fade.", size="8.5pt")
p.panel(SX, 302, SW, 200, CYAN); head(p, SX + 4, 306, 270, "How to read the matrix")
for i, (c, t) in enumerate(((ORANGE, "Test first: ranks 1 to 8 on the score"), (GOLD, "Study: ranks 9 to 18"), ("#93A69B", "Watch: ranks 19 to 30"))): p.svg.append(f'<circle cx="{SX + 19}" cy="{346 + i * 21}" r="5.5" fill="{c}"/>'); label(p, SX + 32, 333 + i * 21, SW - 36, 26, t, c=TEXT)
p.svg.append(f'<circle cx="{SX + 14}" cy="409" r="3" fill="{MUTED}"/><circle cx="{SX + 23}" cy="409" r="5" fill="{MUTED}"/><line x1="{SX + 11}" x2="{SX + 27}" y1="430" y2="430" stroke="{GOLD}" stroke-dasharray="4 3" stroke-width="1.5"/><text x="{SX + 19}" y="455" font-family="Inter, DejaVu Sans" font-size="11" font-weight="700" fill="{MUTED}" text-anchor="middle">Aa</text><path d="M{SX + 13} 478h12M{SX + 13} 472h12M{SX + 13} 464h12" stroke="{MUTED}" stroke-width="1.4"/>')
for y, t in ((396, "Bigger dot: more people (Census 2011)"), (417, "Dashed lines: medians of the 30 cities"), (438, "Names: top 10, extremes, city in focus"), (459, "Log scale: each line is about 3 times more")): label(p, SX + 32, y, SW - 36, 26, t, c=TEXT)
p.panel(SX, 514, SW, 274, PURPLE); scene(p, SX + 6, 520, SW - 12, 262, "Focus City Card", "Details of the city in focus", "focuscard")
insights(p, "Matrix", X0, 800, CW, 84, 9.5, 1.0)

# ============ City explorer ============
p = frame("city", "City Explorer", "City explorer", "Public indicators beside an illustrative city model", quarter=False)
p.kind = "Drillthrough"; fid = uid("dt", "city")
p.extra["filterConfig"] = {"filters": [{"name": fid, "field": col("DimCity.City"), "type": "Categorical", "howCreated": "Drillthrough"}]}
p.extra["pageBinding"] = {"name": uid("bind", "city"), "type": "Drillthrough", "referenceScope": "Default", "parameters": [{"name": uid("par", "city"), "boundFilter": fid, "fieldExpr": col("DimCity.City")}]}
for i, (t, m, c, d, ic) in enumerate([("Market score", "View Score", ORANGE, "0 to 100, your weights", "target"), ("Rank of 30", "View Rank", BLUE, "1 is highest", "peers"), ("Urban population", "View Population", CYAN, "Census 2011", "map"), ("People per sq km", "View Density", PURPLE, "Census 2011, district", "area"), ("State income per person", "View Income", GREEN, "2024-25, state level", "rupee"), ("Internet homes", "View Internet", YELLOW, "Census 2011, district", "live")]): kpi(p, kx(i), 84, kw, 96, t, m, d, ic, c, None, 20.0)
p.panel(X0, 192, 900, 612, ORANGE); head(p, X0 + 4, 196, 420, "Quick commerce urban delivery ecosystem")
p.svg.append(f'<rect x="{X0+668}" y="202" width="220" height="22" rx="11" fill="{YELLOW}" opacity=".15"/><text x="{X0+778}" y="217" font-family="Open Sans, DejaVu Sans" font-size="11" font-weight="700" fill="{YELLOW}" text-anchor="middle">ILLUSTRATIVE CITY MODEL</text>')
tiles(p, X0 + 8, 226, 884, 44, "City Zone.City part", 5, "part", "Highlight one part of the model")
p.svg.append(pic("premium_smart_city.png", X0 + 32, 270, 836, 530)); scene(p, X0 + 32, 270, 836, 530, "City Scene", "Illustrative 3D city with a dark store, homes, offices, roads and delivery routes", "city3d")
p.panel(1124, 192, 460, 128, CYAN); head(p, 1128, 196, 300, "Choose a city"); dropdown(p, 1132, 226, 270, 42, "City Focus.Choose a city", name="focus"); reset_button(p, 1418, 231, 154, "Reset page"); text_card(p, 1130, 274, 446, 36, "City Source Note", 9.0, MUTED)
chart(p, "clusteredBarChart", 1124, 332, 460, 318, {"Category": ["Indicator.Indicator"], "Y": [("[View Indicator]", "City in view"), ("[Average Indicator]", "Average of 30 cities")]}, {"legend": LEG(), "labels": labels(size=10.0, labelPrecision=0), "valueAxis": [ob(show=False, start=0.0, end=110.0, gridlineShow=False, showAxisTitle=False)], "categoryAxis": [ob(show=True, labelColor=TEXT, fontSize=10.0, showAxisTitle=False, maxMarginFactor=40, innerPadding=22.0)], "dataPoint": series(View_Indicator=ORANGE, Average_Indicator="#6E8379")}, title=mx("City Bars Title"), sub="Each indicator scaled from 0 to 100 across the 30 cities", accent=PURPLE, sort=("Indicator.Indicator", "Ascending"), name="citybars")
p.panel(1124, 662, 460, 142, GREEN); head(p, 1128, 666, 300, "Public data for this part"); text_card(p, 1130, 698, 446, 98, "City Part Text", 11.0, TEXT)
p.visuals[-1]["visual"]["objects"]["value"].append(ob({"textWrap": True}, DEF))
insights(p, "City", X0, 816, CW, 68, 9.5, 0.0)

# ============ 7 Weather ============
p = frame("live", "Weather", "Weather intelligence", "Hourly temperature trends for seven cities. Weather describes the city, not Instamart service", quarter=False)
scene(p, X0, 80, CW, 114, "Weather Cards", "Current weather in seven cities", "cards")
p.panel(X0, 200, CW, 74)
label(p, X0 + 6, 199, 160, 32, "City"); tiles(p, X0 + 4, 224, 584, 46, "Weather Pick.Weather city", 7, "wxcity", "Choose the main city", "Chennai", 9.0)
label(p, 806, 199, 240, 32, "Compare with up to two cities"); dropdown(p, 806, 224, 132, 42, "Compare 1.First comparison", name="cmp1"); dropdown(p, 942, 224, 132, 42, "Compare 2.Second comparison", name="cmp2")
label(p, 1086, 199, 200, 32, "Time range"); tiles(p, 1082, 224, 500, 46, "Time Range.Time range", 5, "wxrange", "Choose the time range", "Recent and next", 8.5)
def wxchart(p, x, y, w, h):
    p.panel(x, y, w, h, ORANGE); scene(p, x + 14, y + 38, 820, 22, "WX Legend", "Legend of the temperature chart", "wxleg")
    past, fc, pts = ("WX B Past", "WX C Past", "WX City Past"), ("WX B Forecast", "WX C Forecast", "WX City Forecast"), ("WX High Point", "WX Low Point", "WX Now Point")
    md = lambda m: {"metadata": f"Metrics.{m}"}; cl = {"WX City Past": ORANGE, "WX City Forecast": ORANGE, "WX B Past": CYAN, "WX B Forecast": CYAN, "WX C Past": PURPLE, "WX C Forecast": PURPLE, "WX High Point": RED, "WX Low Point": BLUE, "WX Now Point": "#F7F8F5"}
    st = [ob(strokeWidth=3.0, showMarker=False, lineStyle="solid", strokeLineJoin="round")] + [ob(strokeWidth=4.4 if "City" in m else 2.8, showMarker=False, lineStyle="solid", sel=md(m)) for m in past] + [ob(strokeWidth=3.8 if "City" in m else 2.4, showMarker=False, lineStyle="dashed", sel=md(m)) for m in fc] + [ob(strokeWidth=0.0, showMarker=True, markerShape="circle", markerSize=9.0, sel=md(m)) for m in pts]
    st[3]["properties"].update(props({"areaShow": True})) if False else None
    lb = [ob(show=True, color=TEXT, fontSize=10.5, fontFamily=SEMI, labelPrecision=1)] + [ob(showSeries=False, sel=md(m)) for m in past + fc] + [ob(showSeries=True, color=cl[m], labelPosition="Under" if m == "WX Low Point" else "Above", sel=md(m)) for m in pts]
    now = {"properties": props({"show": True, "displayName": "Now", "value": mx("WX Now"), "lineColor": "#F7F8F5", "style": "dashed", "width": 1.5, "transparency": 25.0, "dataLabelShow": False, "shadeShow": True, "shadeRegion": "after", "shadeColor": PURPLE, "shadeTransparency": 93.0, "position": "back", "shadeShow": True, "shadeRegion": "after", "shadeColor": PURPLE, "shadeTransparency": 90.0}), "selector": {"id": "1"}}
    return p.add("lineChart", x + 8, y + 6, w - 16, h - 12, {"Category": ["LiveHourly.Hour"], "Y": [(f"[{m}]", n) for m, n in (("WX B Past", "Second city, past"), ("WX B Forecast", "Second city, forecast"), ("WX C Past", "Third city, past"), ("WX C Forecast", "Third city, forecast"), ("WX City Past", "Main city, past"), ("WX City Forecast", "Main city, forecast"), ("WX High Point", "High"), ("WX Low Point", "Low"), ("WX Now Point", "Now"))]},
        {"legend": LEG(False), "dataPoint": [ob(fill=c, sel=md(m)) for m, c in cl.items()], "lineStyles": st, "labels": lb, "categoryAxis": [ob(show=True, axisType="Scalar", labelColor=MUTED, fontSize=9.5, fontFamily=FONT, showAxisTitle=False, gridlineShow=False)], "valueAxis": [ob({"start": mx("WX Axis Low"), "end": mx("WX Axis High")}, show=True, labelColor=MUTED, fontSize=9.5, fontFamily=FONT, showAxisTitle=False, gridlineShow=True, gridlineColor=LINE, gridlineStyle="dotted")], "xAxisReferenceLine": [now], "plotArea": [ob(transparency=100.0)]}, title=mx("WX Title"), tip=WTIP, name="wxmain", alt="Hourly temperature of the chosen cities, with past hours and forecast", sub=" ", tsize=12.0)
wxchart(p, X0, 284, 1046, 314)
p.svg.append(f'<rect x="1096" y="296" width="150" height="30" rx="8" fill="{BG2}" stroke="{LINE}"/>')
p.add("actionButton", 1096, 296, 150, 30, objects={"icon": [ob(shapeType="blank", sel=DEF), ob(show=False)], "outline": [ob(show=False)], "fill": [ob(show=True), ob(fillColor=ORANGE, transparency=100.0, sel=DEF), ob(fillColor=ORANGE, transparency=80.0, sel={"id": "hover"})], "text": [ob(show=True), ob(text="All seven cities", fontColor=TEXT, fontSize=9.0, fontFamily=SEMI, horizontalAlignment="center", sel=DEF)]}, link={"type": "PageNavigation", "navigationSection": uid("page", "wxall"), "tooltip": "Compare all seven cities in separate panels"}, name="toall", alt="Open the all cities view")
for i, (t, m, d, c, ic) in enumerate([("Now", "WX Temperature", "WX Read Note", ORANGE, "live"), ("Humidity", "WX Humidity", "WX Feels Note", CYAN, "live"), ("Highest in range", "WX High", "WX High Note", RED, "trend"), ("Lowest in range", "WX Low", "WX Low Note", BLUE, "trend"), ("Rain, last 24 h", "WX Rain", "Weather model total", CYAN, "live"), ("Wind", "WX Wind", "At 10 m above ground", PURPLE, "live")]):
    x, y = 1270 + (i % 2) * 160, 284 + (i // 2) * 107; p.panel(x, y, 154, 100, c)
    p.add("cardVisual", x + 6, y + 4, 146, 94, {"Data": [f"[{m}]"]}, CARD0(18.0, TEXT), title=t, tcol=MUTED, tsize=9.5, sub=mx(d) if d.startswith("WX") else d, name="wk" + m)
chart(p, "columnChart", X0, 610, 420, 196, {"Category": ["DimDate.Date"], "Y": [("[WX Rain Past]", "Past hours"), ("[WX Rain Forecast]", "Forecast")]}, {"legend": LEG(), "labels": labels(False), "dataPoint": series(WX_Rain_Past=BLUE, WX_Rain_Forecast=GOLD), "categoryAxis": [ob(show=True, axisType="Categorical", labelColor=MUTED, fontSize=9.0, showAxisTitle=False, innerPadding=25.0)]}, title=mx("WX Rain Title"), accent=BLUE, name="rain")
table(p, 644, 610, 560, 196, ["DimCity.City", ("[Temperature]", "Now"), ("[Feels Like]", "Feels like"), ("[Rain Last 24h]", "Rain 24 h"), ("[Rain Next 6h]", "Next 6 h"), ("[Wind]", "Wind"), ("[Risk Level]", "Risk"), ("LiveCurrent.Observed At", "Model time, IST")], "Latest reading by city", pad=0.5, cf=[("Metrics.Risk Level", "Risk Colour")], accent=CYAN, name="wxtable")
table(p, 1216, 610, 368, 196, [("FactHoliday.Date", "Date"), ("FactHoliday.Holiday", "Holiday"), ("[Days to Holiday]", "In days")], "Gazetted holidays 2027 (DoPT)", accent=PURPLE, sort=("FactHoliday.Date", "Ascending"), name="hol", pad=1.5)
insights(p, "Live", X0, 816, CW, 68, 9.5, 2.0)

# ============ All cities weather ============
p = frame("wxall", "All cities weather", "Weather intelligence: all seven cities", "Each city has its own panel and shares one scale", hidden=True, quarter=False)
p.panel(X0, 84, CW, 62); label(p, X0 + 8, 100, 120, 28, "Time range", c=TEXT, size="10pt"); tiles(p, X0 + 100, 92, 620, 46, "Time Range.Time range", 5, "wxrange", "Choose the time range", "Recent and next", 9.0)
text_card(p, 1000, 96, 420, 38, "Weather Status", 9.5, mx("Weather Status Colour"), "right", SEMI)
p.svg.append(f'<rect x="1436" y="99" width="136" height="32" rx="8" fill="{BG2}" stroke="{LINE}"/>')
p.add("actionButton", 1436, 99, 136, 32, objects={"icon": [ob(shapeType="blank", sel=DEF), ob(show=False)], "outline": [ob(show=False)], "fill": [ob(show=True), ob(fillColor=ORANGE, transparency=100.0, sel=DEF), ob(fillColor=ORANGE, transparency=80.0, sel={"id": "hover"})], "text": [ob(show=True), ob(text="One city view", fontColor=TEXT, fontSize=9.0, fontFamily=SEMI, horizontalAlignment="center", sel=DEF)]}, link={"type": "PageNavigation", "navigationSection": uid("page", "live"), "tooltip": "Return to the one city view"}, name="toone", alt="Return to the one city view")
WC = ["Chennai", "Bengaluru", "Hyderabad", "Mumbai", "Delhi", "Pune", "Kolkata"]
chart(p, "lineChart", X0, 158, CW, 646, {"Category": ["LiveHourly.Hour"], "Y": [("[All Past]", "Past hours"), ("[All Forecast]", "Forecast")], "Rows": ["DimCity.City"]}, {"legend": LEG(), "dataPoint": [ob(fill=ORANGE, sel={"metadata": "Metrics.All Past"}), ob(fill=PURPLE, sel={"metadata": "Metrics.All Forecast"})], "lineStyles": [ob(strokeWidth=3.0, showMarker=False), ob(strokeWidth=2.6, showMarker=False, lineStyle="dashed", sel={"metadata": "Metrics.All Forecast"})], "categoryAxis": [ob(show=True, axisType="Scalar", labelColor=MUTED, fontSize=9.0, showAxisTitle=False, gridlineShow=False)], "smallMultiplesLayout": [ob(columnCount=4, rowCount=2, gridLineShow=False)], "subheader": [ob(show=True, fontColor=TEXT, fontSize=11.0, fontFamily=SEMI)]}, title="Hourly temperature by city (°C)", accent=ORANGE, tip=WTIP, name="wxmulti", filters=[vfilter("DimCity.City", WC)])
p.add("tableEx", 1240, 510, 336, 290, {"Values": ["DimCity.City", ("[Temperature]", "Now"), ("[All High]", "Highest"), ("[All Low]", "Lowest")]}, {"grid": [ob(gridHorizontal=True, gridHorizontalColor=LINE, gridVertical=False, rowPadding=5.0, outlineWeight=0.0, textSize=10.0)], "columnHeaders": [ob(fontColor=MUTED, backColor=CARD, fontSize=9.5, fontFamily=SEMI, outlineStyle=1, outlineColor=LINE, columnAdjustment="growToFit")], "values": [ob(fontColorPrimary=TEXT, fontColorSecondary=TEXT, backColorPrimary=CARD, backColorSecondary=CARD, fontSize=10.0, fontFamily=FONT, outlineStyle=0)], "total": [ob(totals=False)]}, title="Now, highest and lowest in the range", vco={"background": [ob(show=True, color=CARD, transparency=0.0)]}, name="wxrangeT", filters=[vfilter("DimCity.City", WC)])
insights(p, "Live", X0, 816, CW, 68, 9.5, 2.0)

# ============ 8 Health ============
p = frame("health", "Data Health", "Data and pipeline health", "Every status on this page is read from a log or counted from the data", quarter=False)
for i, (t, m, s, ic, c) in enumerate([("Company facts", "Fact Rows", "Company, quarter and metric", "data", BLUE), ("Sources", "Source Count", "Filings, research, open data", "copy", CYAN), ("Checked against source", "Verified Share", "Matched or recalculated", "check", GREEN), ("Failed checks", "Failed Checks", "Newest pipeline run", "target", RED), ("Duplicate rows", "Duplicate Rows", "Newest pipeline run", "copy", PURPLE), ("Failed steps, all runs", "Failed Steps Total", "Includes failed API requests", "reset", YELLOW)]):
    kpi(p, kx(i), 84, kw, 96, t, m, s, ic, c, None, 20.0)
p.panel(X0, 190, 1000, 300, ORANGE); head(p, X0 + 4, 194, 500, "Data pipeline: choose a stage to see its log")
STG = tiles(p, X0 + 8, 220, 984, 46, "Pipeline Stage.Stage", 5, "stage", "Choose a pipeline stage", None, 10.0)
p.svg.append(pic("premium_data_pipeline.png", X0 + 8, 268, 984, 216)); scene(p, X0 + 8, 268, 984, 216, "Pipeline Scene", "3D data pipeline from sources to Power BI", "pipe3d")
p.panel(1224, 190, 360, 300, CYAN); text_card(p, 1230, 194, 240, 34, "Stage Title", 11.0, TEXT, "left", SEMI); reset_button(p, 1474, 198, 100, "All stages")
p.add("tableEx", 1230, 232, 348, 230, {"Values": [("Stage Line.Detail", "Item"), ("[Stage Detail]", "Recorded value")]}, {"grid": [ob(gridHorizontal=True, gridHorizontalColor=LINE, gridVertical=False, rowPadding=9.0, outlineWeight=0.0, textSize=9.5)], "columnHeaders": [ob(fontColor=MUTED, backColor=CARD, fontSize=9.0, fontFamily=SEMI, outlineStyle=1, outlineColor=LINE, columnAdjustment="growToFit")], "values": [ob(fontColorPrimary=TEXT, fontColorSecondary=TEXT, backColorPrimary=CARD, backColorSecondary=CARD, fontSize=9.5, fontFamily=FONT, wordWrap=True, outlineStyle=0), ob({"fontColor": mx("Stage Colour")}, {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": "Metrics.Stage Detail"})], "total": [ob(totals=False)]}, name="stagelog", alt="Recorded facts about the chosen pipeline stage")
label(p, 1230, 458, 348, 30, "Weather times: PostgreSQL. Other rows: last import." if LIVE else "Read from pipeline logs and loaded rows. Not a live monitor.", size="8.5pt")
table(p, X0, 502, 560, 210, [("DataQuality.Check", "Check"), ("[Records Checked]", "Checked"), ("[Exceptions]", "Exceptions"), ("[Check State]", "Result")], "Data quality checks", cf=[("Metrics.Check State", "Check Colour")], accent=BLUE, name="dq", pad=0.5)
table(p, 784, 502, 330, 210, [("PipelineStep.Step", "Step"), ("[Step State]", "State"), ("[Step Rows]", "Rows")], "Newest run, step by step", cf=[("Metrics.Step State", "Step Colour")], accent=GREEN, name="steps", sub=mx("Last Run Time"), pad=0.0, size=8.5)
chart(p, "barChart", 1126, 502, 458, 210, {"Category": ["Audit Class.Audit class"], "Y": [("[Class Values]", "Values")]}, {"dataPoint": [ob(fill=GREEN), ob({"fill": mx("Audit Colour")}, EACH)], "labels": labels(size=10.0), "valueAxis": no_y(), "categoryAxis": [ob(show=True, labelColor=TEXT, fontSize=9.5, showAxisTitle=False, maxMarginFactor=45, innerPadding=22.0)]}, title=mx("Audit Title"), sub=mx("Verified Note"), accent=GREEN, sort=("Audit Class.Audit class", "Ascending"), name="audit")
table(p, X0, 724, CW, 160, [("DimSource.Source ID", "ID"), ("DimSource.Publisher", "Publisher"), ("DimSource.Title", "Document"), ("DimSource.Published", "Published"), ("DimSource.Authority", "Authority"), ("[Source Uses]", "Facts citing it"), ("DimSource.URL", "Link")], "Source register", accent=CYAN, name="src", cf=[], widths=[("DimSource.Source ID", 40), ("DimSource.Publisher", 150), ("DimSource.Title", 640), ("DimSource.URL", 50)], sort=("[Source Uses]", "Descending"), pad=2.0)
p.visuals[-1]["visual"]["objects"]["values"][0]["properties"]["urlIcon"] = lit(True)
p.visuals[-1]["visual"]["objects"]["columnFormatting"] = p.visuals[-1]["visual"]["objects"].get("columnFormatting", []) + [ob({"backColor": "#DDE3DC", "styleHeader": False, "styleValues": True, "styleTotal": False}, {"metadata": "DimSource.URL"})]  # the link icon is always dark blue

# ============ Help ============
p = frame("help", "Help", "Help and methods", "What each number means, where it comes from and what the model leaves out", hidden=True, quarter=False)
def para(p, x, y, w, h, head, lines, accent):
    p.panel(x, y, w, h, accent); ps = [{"textRuns": [{"value": head, "textStyle": {"fontFamily": "Segoe UI Semibold", "fontSize": "14pt", "color": TEXT}}]}]
    ps += [{"textRuns": [{"value": l, "textStyle": {"fontFamily": "Segoe UI", "fontSize": "12pt", "color": "#D9E0DA"}}]} for l in lines]
    p.add("textbox", x + 10, y + 8, w - 20, h - 14, objects={"general": [{"properties": {"paragraphs": ps}}]}, name="para" + head)
cw = 680
para(p, X0, 84, cw, 292, "How to use the report", ["Choose a reporting quarter at the top right. 'Latest' follows new data after each refresh.", "Hover over a trend for a quarter summary. Select a bar to filter the other visuals.", "On Store Economics, choose a cost to light up its zone, and a camera angle to change the view.", "On Profit Simulator, choose a scenario, then move a slider or type a value. A slider overrides the scenario. The value in use is written above it, in orange when it differs from the base case.", "Reset clears every slicer on the page. The quarter box then reads All, which means Latest.", "Right-click a city on Expansion to open it in City Explorer. On Weather, compare up to three cities."], ORANGE)
para(p, 904, 84, cw, 292, "Order value is not one measure", ["GOV: orders at MRP before discounts, plus fees and taxes. Swiggy reports it.", "NOV: GOV less all discounts. Swiggy and Eternal report it.", "NRV: goods net of discounts, plus fees, subscriptions and advertising, with taxes. Zepto reports it.", "Competitor charts use NOV and NRV. They are close, not identical.", "Blinkit revenue rose in FY26 because it moved to owned inventory. It is not compared here."], CYAN)
para(p, X0, 388, cw, 250, "Store model", ["Revenue per order = basket × (Swiggy revenue ÷ GOV).", "Contribution = revenue per order less delivery, supply chain, packaging and support.", "Fixed cost = 25 staff × ₹17,500 + store area × (₹95 rent + ₹40 utilities).", "Break-even orders a day = fixed cost ÷ (30 × contribution), rounded up.", "Cost inputs are JM Financial estimates for Blinkit from February 2024. The report's ₹2 discount per order is left out."], GREEN)
para(p, 904, 388, cw, 250, "Market score and weather index", ["Market score scales five public indicators from 0 to 100 and applies your weights.", "Population and density use a log scale. City data is from Census 2011, the last completed census.", "Weather is model output from Open-Meteo, for past hours and for the forecast. 'Now' means the " + ("last API reply." if LIVE else "time of the snapshot."), "Risk index = rain (up to 50) + wind above 20 km/h (up to 25) + heat above 35°C feels-like (up to 25).", "The index is not a measure of Instamart delays."], PURPLE)
para(p, X0, 650, CW, 234, "How far to trust each number", [("WEATHER EVERY 15 MIN: stored in PostgreSQL by a scheduled task. Weather pages ask the database again every 15 minutes while they are open." if LIVE else "WEATHER SNAPSHOT: Open-Meteo values at the time shown. They do not update by themselves.") + " HISTORICAL: company figures as filed each quarter.", "SIMULATION: store costs, break-even and scenarios. They use 2024 broker benchmarks and your sliders. PUBLIC DATA: census and income data for cities.", "Officially verified: matched to a company filing, offer document or shareholder letter. Derived and reconciled: rebuilt from verified inputs within a small tolerance.", "Every company value can be traced to a source. Cost benchmarks are broker estimates. City data comes from copies of Census and RBI tables, so check the original before a decision.", "No Instamart operating data is live, because Swiggy does not publish it.", "Contribution in rupees comes from a percentage rounded to one decimal, so it is accurate to about ₹5 crore."], YELLOW)

# ============ Tooltips: three compact pages of one size ============
for key, name, m, alt in (("tooltip", "Quarter tooltip", "Quarter Tooltip", "Figures of one quarter"), ("citytip", "City tooltip", "Tooltip City Card", "Details of one city"), ("wxtip", "Weather tooltip", "WX Tooltip", "Weather in one hour")):
    t = Page(key, name, hidden=True, size=(360, 240), kind="Tooltip"); P[key] = t
    t.extra["pageBinding"] = {"name": uid("bind", {"tooltip": "tip"}.get(key, key)), "type": "Tooltip", "referenceScope": "Default", "parameters": []}
    t.svg.append(f'<rect width="360" height="240" fill="{BG2}"/>'); scene(t, 0, 0, 360, 240, m, alt, "card")

# ============ write ============
if LIVE:  # these pages ask PostgreSQL again every 15 minutes while they are open
    for k in ("live", "wxall", "health"): P[k].refresh = "PT15M"
rep = OUT / f"{NAME}.Report"; res = rep / "StaticResources/RegisteredResources"; res.mkdir(parents=True, exist_ok=True); (rep / "StaticResources/SharedResources/BaseThemes").mkdir(parents=True, exist_ok=True)
w = lambda path, d: (path.parent.mkdir(parents=True, exist_ok=True), path.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8"))
import shutil; shutil.rmtree(rep / "definition/pages", ignore_errors=True)  # a renamed visual must not leave its old file behind
items = []; HEAD = f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#111715"/><stop offset="1" stop-color="{BG}"/></linearGradient><radialGradient id="au1" cx=".80" cy="-.10" r=".68"><stop offset="0" stop-color="#17483D" stop-opacity=".72"/><stop offset="1" stop-color="#17483D" stop-opacity="0"/></radialGradient><radialGradient id="au2" cx=".20" cy="1.08" r=".60"><stop offset="0" stop-color="#10372F" stop-opacity=".62"/><stop offset="1" stop-color="#10372F" stop-opacity="0"/></radialGradient><radialGradient id="au3" cx="1.02" cy="1.05" r=".34"><stop offset="0" stop-color="#E86626" stop-opacity=".17"/><stop offset="1" stop-color="#E86626" stop-opacity="0"/></radialGradient><pattern id="geo" width="56" height="97" patternUnits="userSpaceOnUse"><path d="M28 1L55 16.5V48.5L28 64L1 48.5V16.5ZM28 64V97M1 16.5L-27 1M55 16.5L83 1" fill="none" stroke="#E9C88B" stroke-width="1"/></pattern><linearGradient id="side" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#10372F" stop-opacity=".55"/><stop offset=".5" stop-color="#0A0D0C" stop-opacity=".2"/><stop offset="1" stop-color="#0A0D0C" stop-opacity="0"/></linearGradient><linearGradient id="hl"><stop offset="0" stop-color="{ORANGE}"/><stop offset=".55" stop-color="{ORANGE}" stop-opacity=".12"/><stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/></linearGradient></defs>'
for k, p in P.items():
    pw, ph = p.size; svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {pw} {ph}" width="{pw}" height="{ph}">{HEAD}{"".join(p.svg)}</svg>'
    s = ASSETS / "Backgrounds" / f"bg_{k}.svg"; s.parent.mkdir(parents=True, exist_ok=True); s.write_text(svg, encoding="utf-8")
    png = Path("/tmp") / f"bg_{k}.png"; subprocess.run(["rsvg-convert", "--unlimited", "-w", str(int(pw * 1.5)), str(s), "-o", str(png)], check=True)
    from PIL import Image
    Image.open(png).convert("RGB").save(res / f"bg_{k}.jpg", quality=93, subsampling=0); items.append({"name": f"bg_{k}.jpg", "path": f"bg_{k}.jpg", "type": "Image"})
    w(rep / f"definition/pages/{p.key}/page.json", p.json(f"bg_{k}.jpg"))
    for v in p.visuals: w(rep / f"definition/pages/{p.key}/visuals/{v['name']}/visual.json", v)
import map_labels
map_labels.build(ASSETS / "Illustrations/india_outline.png", ASSETS.parent / "data/processed/dim_city.csv", res / "india_outline.png", Path(tempfile.gettempdir()) / "density_labels.png")
for n in ("india_outline.png",): items.append({"name": n, "path": n, "type": "Image"})
theme = json.loads((Path(__file__).parent.parent / "theme/Instamart360_Obsidian_Emerald.json").read_text(encoding="utf-8")); w(res / "Instamart360_Obsidian_Emerald.json", theme); items.append({"name": "Instamart360_Obsidian_Emerald.json", "path": "Instamart360_Obsidian_Emerald.json", "type": "CustomTheme"})
w(rep / "definition/pages/pages.json", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json", "pageOrder": [p.key for p in P.values()], "activePageName": P["overview"].key})
ver = {"visual": "1.8.91", "report": "2.0.91", "page": "1.3.91"}
w(rep / "definition/report.json", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.0.0/schema.json", "themeCollection": {"baseTheme": {"name": "CY24SU06", "reportVersionAtImport": ver, "type": "SharedResources"}, "customTheme": {"name": "Instamart360_Obsidian_Emerald.json", "reportVersionAtImport": ver, "type": "RegisteredResources"}},
  "objects": {"outspacePane": [ob(visible=False, expanded=False)]}, "resourcePackages": [{"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY24SU06", "path": "BaseThemes/CY24SU06.json", "type": "BaseTheme"}]}, {"name": "RegisteredResources", "type": "RegisteredResources", "items": items}],
  "settings": {"useStylableVisualContainerHeader": True, "useEnhancedTooltips": True, "exportDataMode": "AllowSummarized", "defaultDrillFilterOtherVisuals": True}})
w(rep / "definition/version.json", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
w(rep / "definition.pbir", {"version": "4.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}})
import uuid
guid = lambda n: str(uuid.uuid5(uuid.NAMESPACE_URL, ("instamart360live/" if LIVE else "instamart360premium/") + n))
for part_, typ in (("Report", "Report"), ("SemanticModel", "SemanticModel")): w(OUT / f"{NAME}.{part_}/.platform", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json", "metadata": {"type": typ, "displayName": NAME}, "config": {"version": "2.0", "logicalId": guid(typ)}})
w(OUT / f"{NAME}.SemanticModel/definition.pbism", {"version": "4.2", "settings": {}})
w(OUT / f"{NAME}.pbip", {"version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}], "settings": {"enableAutoRecovery": True}})
print({k: len(p.visuals) for k, p in P.items()}, "total", sum(len(p.visuals) for p in P.values()))
