"""Small helper layer that writes Power BI PBIR JSON."""
import hashlib, json
W, H = 1600, 900
VC = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.13.0/schema.json"
PG = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"
FONT, SEMI = "'Segoe UI', wf_segoe-ui_normal, helvetica, arial, sans-serif", "'Segoe UI Semibold', wf_segoe-ui_semibold, helvetica, arial, sans-serif"
BG, BG2, CARD, LINE, ORANGE, ORANGE2, GREEN, RED, BLUE, CYAN, PURPLE, YELLOW, TEXT, MUTED, GOLD, EMERALD, EDGE = "#0D100F", "#121614", "#1A211F", "#33433D", "#FF7816", "#FF9A4D", "#38D996", "#FF726F", "#5FB4D8", "#55D6A5", "#B79AE8", "#F2C14E", "#F7F8F5", "#B9C8C1", "#E9C88B", "#17483D", "#3E8F74"
uid = lambda *a: hashlib.sha1("|".join(map(str, a)).encode()).hexdigest()[:20]
def lit(v):
    if isinstance(v, dict): return v
    if isinstance(v, bool): s = "true" if v else "false"
    elif isinstance(v, int): s = f"{v}L"
    elif isinstance(v, float): s = f"{v:g}D"
    else: s = "'" + str(v).replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": s}}}
def color(c): return {"solid": {"color": c if isinstance(c, dict) else lit(c)}}
def meas(name, table="Metrics"): return {"Measure": {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}}
def col(ref): t, c = ref.split(".", 1); return {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}
def mx(name): return {"expr": meas(name)}
COLORKEYS = ("color", "Color", "fill", "Fill", "background", "foreground", "target")
def props(d):
    out = {}
    for k, v in d.items():
        is_col = (isinstance(v, str) and v.startswith("#")) or (isinstance(v, dict) and "expr" in v and (k.lower().endswith("color") or k in ("fill", "color", "increaseFill", "decreaseFill", "totalFill")))
        out[k] = color(v) if is_col else lit(v)
    return out
def ob(d=None, sel=None, **kw):
    e = {"properties": props({**(d or {}), **kw})}
    if sel: e["selector"] = sel
    return e
DEF = {"id": "default"}
EACH = {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}
def f(x, name=None):
    """'Table.Column' or '[Measure]' -> projection"""
    if x.startswith("["): m = x[1:-1]; p = {"field": meas(m), "queryRef": f"Metrics.{m}", "nativeQueryRef": m}
    else: t, c = x.split(".", 1); p = {"field": col(x), "queryRef": x, "nativeQueryRef": c, "active": True}
    if name: p["displayName"] = name
    return p
def inlist(ref, values, num=False):
    t, c = ref.split(".", 1)
    return {"Version": 2, "From": [{"Name": "x", "Entity": t, "Type": 0}], "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "x"}}, "Property": c}}],
            "Values": [[{"Literal": {"Value": (f"{v}L" if num else "'" + v.replace("'", "''") + "'")}}] for v in values]}}}]}
def vfilter(ref, values, num=False): return {"name": uid("flt", ref, *values), "field": col(ref), "type": "Categorical", "filter": inlist(ref, values, num)}

class Page:
    def __init__(s, key, name, title="", sub="", hidden=False, size=(W, H), kind=None):
        s.key, s.name, s.title, s.sub, s.hidden, s.size, s.kind = uid("page", key), name, title, sub, hidden, size, kind
        s.id, s.visuals, s.svg, s.inter, s.extra, s.n = key, [], [], [], {}, 0
    def panel(s, x, y, w, h, accent=None, fill=CARD):
        s.svg.append(f'<rect x="{x}" y="{y+4}" width="{w}" height="{h}" rx="12" fill="#000" opacity=".22"/><rect x="{x+1}" y="{y+2}" width="{w-2}" height="{h}" rx="12" fill="#000" opacity=".18"/><rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="12" fill="{fill}" stroke="{LINE}"/><path d="M{x+13} {y+1.2}H{x+w-13}" stroke="#F7F8F5" stroke-opacity=".07"/>')
        if accent: s.svg.append(f'<rect x="{x+14}" y="{y}" width="34" height="3" rx="1.5" fill="{accent if accent in (ORANGE, RED) else EDGE}"/>')  # two accents only: orange for the main story, emerald for the rest
    def add(s, vtype, x, y, w, h, roles=None, objects=None, title=None, sub=None, vco=None, sort=None, filters=None, name=None, link=None, sync=None, tsize=10.5, alt=None, tcol=TEXT, tip=None, extra=None):
        s.n += 1; nm = uid(s.id, name or s.n, vtype)
        v = {"visualType": vtype}
        if roles:
            v["query"] = {"queryState": {r: (p if isinstance(p, dict) else {"projections": [f(*i) if isinstance(i, tuple) else (f(i) if isinstance(i, str) else i) for i in p]}) for r, p in roles.items()}}
            if vtype == "tableEx":
                for pr in v["query"]["queryState"]["Values"]["projections"]: pr.pop("active", None)  # an active flag hides the other columns
            if sort: v["query"]["sortDefinition"] = {"sort": [{"field": meas(sort[0][1:-1]) if sort[0].startswith("[") else col(sort[0]), "direction": sort[1]}], "isDefaultSort": False}
        if objects: v["objects"] = objects
        c = {"background": [ob(show=False)], "border": [ob(show=False)], "dropShadow": [ob(show=False)], "visualHeader": [ob(show=vtype not in ("actionButton", "textbox", "image", "slicer", "advancedSlicerVisual", "cardVisual", "shape"))]}
        c["title"] = [ob({"show": True, "text": title, "fontColor": tcol, "fontSize": float(tsize), "fontFamily": SEMI, "titleWrap": False}) if title else ob(show=False)]
        c["subTitle"] = [ob({"show": True, "text": sub[0] if isinstance(sub, tuple) else sub, "fontColor": sub[1] if isinstance(sub, tuple) else MUTED, "fontSize": 9.0, "fontFamily": FONT, "titleWrap": False}) if sub else ob(show=False)]
        if alt or title: c["general"] = [ob(altText=alt or (title if isinstance(title, str) else s.title))]
        if link: c["visualLink"] = [ob({"show": True, **link})]
        if tip: c["visualTooltip"] = [ob({"show": True, "type": "Canvas", "section": tip})]
        if vco:
            for k, val in vco.items(): c[k] = val
        v["visualContainerObjects"] = c
        if sync: v["syncGroup"] = {"groupName": sync, "fieldChanges": True, "filterChanges": True}
        v["drillFilterOtherVisuals"] = True
        d = {"$schema": VC, "name": nm, "position": {"x": x, "y": y, "z": s.n * 1000, "height": h, "width": w, "tabOrder": s.n * 1000}, "visual": v}
        if filters: d["filterConfig"] = {"filters": filters}
        if extra: d.update(extra)
        s.visuals.append(d); return nm
    def off(s, a, *targets): s.inter += [{"source": a, "target": t, "type": "NoFilter"} for t in targets]
    def json(s, bg=None):
        d = {"$schema": PG, "name": s.key, "displayName": s.name, "displayOption": "FitToPage", "height": s.size[1], "width": s.size[0]}
        o = {"background": [ob({"color": BG, "transparency": 0.0})], "outspace": [ob({"color": BG, "transparency": 0.0})]}
        if bg: o["background"][0]["properties"]["image"] = {"image": {"name": lit(bg), "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": bg}}}, "scaling": lit("Fit")}}
        if getattr(s, "refresh", None): o["pageRefresh"] = [ob(show=True, duration=s.refresh)]
        d["objects"] = o
        if s.hidden: d["visibility"] = "HiddenInViewMode"
        if s.kind: d["type"] = s.kind
        if s.inter: d["visualInteractions"] = s.inter
        d.update(s.extra); return d
