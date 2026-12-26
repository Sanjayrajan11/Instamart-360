"""Generates the semantic model (model.bim) for Instamart 360 from one readable definition."""
import json, os, uuid, sys
from pathlib import Path
EDITION = os.environ.get("I360_EDITION", "portfolio")  # "live" reads weather from PostgreSQL with DirectQuery
LIVE = EDITION == "live"
NS = uuid.UUID("7c1f7a52-6f0e-4d4e-9d0a-360360360360")
tag = lambda *a: str(uuid.uuid5(NS, "|".join(a)))
TYPES = {"text": "string", "int": "int64", "num": "double", "date": "dateTime", "dt": "dateTime", "bool": "boolean"}
MT = {"text": "type text", "int": "Int64.Type", "num": "type number", "date": "type date", "dt": "type datetime"}

# table -> (csv, [(source column, model column, type, options)])
T = {
 "DimCompany": ("dim_company", [("company_key","Company Key","int","h"),("company","Company","text",""),("short_name","Brand","text","sort:Brand Order"),("order_value_basis","Order Value Basis","text",""),("basis_note","Basis Note","text",""),("colour","Colour","text","h"),("sort_order","Brand Order","int","h")]),
 "DimQuarter": ("dim_quarter", [("quarter_key","Quarter Key","int","h"),("quarter_label","Quarter","text","sort:Quarter Index"),("fiscal_year","Fiscal Year","text",""),("quarter_no","Quarter No","int","h"),("quarter_end","Quarter End","date",""),("days_in_quarter","Days","int","h"),("quarter_index","Quarter Index","int","h")]),
 "DimMetric": ("dim_metric", [("metric_key","Metric Key","int","h"),("metric","Metric","text",""),("display_name","Metric Name","text","sort:Metric Key"),("unit","Unit","text",""),("definition","Definition","text","")]),
 "DimSource": ("dim_source", [("source_id","Source ID","text",""),("publisher","Publisher","text",""),("title","Title","text",""),("source_type","Source Type","text",""),("published","Published","text",""),("url","URL","text","url"),("authority","Authority","text","")]),
 "DimCity": ("dim_city", [("city","City","text",""),("state","State","text",""),("latitude","Latitude","num","h"),("longitude","Longitude","num","h"),("ua_population_2011","Urban Population 2011","int",""),("ua_growth_pct_2001_2011","Population Growth %","num",""),("district_density_per_sqkm","Density per sq km","num",""),("area_basis","Area Basis","text",""),("internet_household_pct","Internet Households %","num",""),("car_household_pct","Car Households %","num",""),("urban_household_pct","Urban Households %","num",""),("state_nsdp_per_capita_2024_25","State Income per Person","num",""),("weather_city","Weather City","int","h")]),
 "FactCompanyQuarterly": ("fact_company_quarterly", [("company_key","Company Key","int","h"),("quarter_key","Quarter Key","int","h"),("metric_key","Metric Key","int","h"),("value","Value","num","h"),("classification","Classification","text",""),("source_ids","Source IDs","text","")]),
 "FactCostBenchmark": ("fact_cost_benchmark", [("benchmark_id","Benchmark ID","int","h"),("item","Benchmark","text",""),("value","Point Estimate","num","h"),("low","Low","num","h"),("high","High","num","h"),("unit","Unit","text",""),("basis_and_date","Basis","text",""),("source_ids","Source ID","text",""),("label","Evidence Type","text","")]),
 "FactMetricAudit": ("fact_metric_audit", [("company_key","Company Key","int","h"),("quarter_key","Quarter Key","int","h"),("metric_key","Metric Key","int","h"),("dataset_value","Dataset Value","num","h"),("check_value","Check Value","num","h"),("check_method","Check Method","text",""),("status","Audit Status","text",""),("page_ref","Page","text",""),("url","Document URL","text","url")]),
 "FactHoliday": ("fact_holiday", [("holiday_date","Date","date",""),("holiday","Holiday","text",""),("day_name","Day","text",""),("authority","Authority","text","")]),
 "WeatherHistory": ("fact_weather_hourly", [("city","City","text","h"),("observed_at","Observed At","text","h"),("temperature_c","Temperature C","num","h"),("precipitation_mm","Rain mm","num","h"),("fetched_at","Fetched At","text","h")]),
 "PipelineRun": ("etl_run", [("run_id","Run ID","text",""),("started_at","Started","ist",""),("duration_seconds","Seconds","num","h"),("status","Run Status","text",""),("host","Host","text",""),("database_kind","Database","text",""),("rows_written","Rows Written","int","h"),("failed_steps","Failed Steps","int","h"),("skipped_steps","Skipped Steps","int","h")]),
 "PipelineStep": ("etl_step", [("run_id","Run ID","text","h"),("step_no","Step No","int",""),("step","Step","text","sort:Step No"),("status","Step Status","text",""),("duration_seconds","Seconds","num","h"),("rows_written","Rows Written","int","h"),("attempts","Attempts","int","h"),("message","Message","text","")]),
 "DataQuality": ("dq_result", [("run_id","Run ID","text","h"),("check_id","Check ID","text",""),("dimension","Dimension","text",""),("description","Check","text",""),("records_checked","Records Checked","int","h"),("exceptions","Exceptions Found","int","h"),("status","Check Status","text","")]),
}
CITY = [("Chennai",13.083,80.27),("Bengaluru",12.972,77.594),("Hyderabad",17.385,78.487),("Mumbai",19.076,72.878),("Delhi",28.614,77.209),("Pune",18.52,73.857),("Kolkata",22.573,88.364)]
q = lambda s: '"' + s.replace('"', '""') + '"'

def m_csv(csv, cols):
    L = ["let", f'    Source = Csv.Document(File.Contents(ProjectRoot & "\\data\\processed\\{csv}.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
         "    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),",
         "    Kept = Table.SelectColumns(Headers, {" + ", ".join(q(c[0]) for c in cols) + "}),"]
    ist = [c for c in cols if c[2] == "ist"]; prev = "Kept"
    for c in ist:
        L.append(f"    Local = Table.TransformColumns({prev}, {{{{{q(c[0])}, each try DateTimeZone.RemoveZone(DateTimeZone.SwitchZone(DateTimeZone.FromText(_), 5, 30)) otherwise null, type nullable datetime}}}}),"); prev = "Local"
    L.append(f"    Typed = Table.TransformColumnTypes({prev}, {{" + ", ".join("{" + q(c[0]) + ", " + MT[c[2]] + "}" for c in cols if c[2] != "ist") + '}, "en-US"),')
    L.append("    Named = Table.RenameColumns(Typed, {" + ", ".join("{" + q(c[0]) + ", " + q(c[1]) + "}" for c in cols if c[0] != c[1]) + "})")
    return L + ["in", "    Named"]

lat, lon = ",".join(str(c[1]) for c in CITY), ",".join(str(c[2]) for c in CITY)
names = "{" + ", ".join(q(c[0]) for c in CITY) + "}"
API = f'''Reply = Json.Document(Binary.Buffer(Web.Contents("https://api.open-meteo.com", [RelativePath = "v1/forecast", Timeout = #duration(0, 0, 0, 30), Headers = [#"Accept-Encoding" = "identity"], Query = [latitude = "{lat}", longitude = "{lon}", %s, timezone = "Asia/Kolkata"]]))),'''
CUR = ["let", f"    Cities = {names},", "    // Real fetch time, taken when the refresh runs", "    Fetched = DateTimeZone.RemoveZone(DateTimeZone.SwitchZone(DateTimeZone.UtcNow(), 5, 30)),",
 "    Shape = type table [#\"City\" = text, #\"Observed At\" = datetime, #\"Temperature C\" = number, #\"Feels Like C\" = number, #\"Humidity Pct\" = number, #\"Rain Now mm\" = number, #\"Weather Code\" = Int64.Type, #\"Wind kmh\" = number, #\"Fetched At\" = datetime],",
 "    Attempt = try let", "        " + API % 'current = "temperature_2m,apparent_temperature,relative_humidity_2m,precipitation,weather_code,wind_speed_10m"',
 "        Rows = List.Transform({0 .. List.Count(Cities) - 1}, (i) => let c = Reply{i}[current] in {Cities{i}, DateTime.FromText(c[time]), c[temperature_2m], c[apparent_temperature], c[relative_humidity_2m], c[precipitation], c[weather_code], c[wind_speed_10m], Fetched}),",
 "        Built = Table.Buffer(#table(Shape, Rows)),", "        // Reading every cell here keeps a failed call inside the try. Counting rows alone does not, because Power Query reads cells late", "        Whole = Table.RowCount(Table.RemoveRowsWithErrors(Built))", "    in", "        if Whole > 0 and Whole = Table.RowCount(Built) then Built else error \"Incomplete weather answer\",", "    // An empty table means the API did not answer. The report then shows Not connected.", "    Result = if Attempt[HasError] then #table(Shape, {}) else Attempt[Value]", "in", "    Result"]
HR = ["let", f"    Cities = {names},", "    Now = DateTimeZone.RemoveZone(DateTimeZone.SwitchZone(DateTimeZone.UtcNow(), 5, 30)),",
 "    Shape = type table [#\"City\" = text, #\"Hour\" = datetime, #\"Date\" = date, #\"Temperature C\" = number, #\"Rain mm\" = number, #\"Humidity Pct\" = number, #\"Wind kmh\" = number, #\"Period\" = text],",
 "    Attempt = try let", "        " + API % 'hourly = "temperature_2m,precipitation,relative_humidity_2m,wind_speed_10m", past_days = "7", forecast_days = "3"',
 "        Rows = List.Combine(List.Transform({0 .. List.Count(Cities) - 1}, (i) => let h = Reply{i}[hourly] in List.Transform(List.Zip({h[time], h[temperature_2m], h[precipitation], h[relative_humidity_2m], h[wind_speed_10m]}), (r) => let t = DateTime.FromText(r{0}) in {Cities{i}, t, DateTime.Date(t), r{1}, r{2}, r{3}, r{4}, if t <= Now then \"Past\" else \"Forecast\"}))),",
 "        Built = Table.Buffer(#table(Shape, Rows)),", "        // Reading every cell here keeps a failed call inside the try. Counting rows alone does not, because Power Query reads cells late", "        Whole = Table.RowCount(Table.RemoveRowsWithErrors(Built))", "    in", "        if Whole > 0 and Whole = Table.RowCount(Built) then Built else error \"Incomplete weather answer\",", "    Result = if Attempt[HasError] then #table(Shape, {}) else Attempt[Value]", "in", "    Result"]

def lit(cols, rows):
    """A static lookup table as a DAX calculated table. It needs no Power Query evaluation, so a refresh has fewer queries that can fail or wait."""
    f = lambda v: "BLANK()" if v is None else (q(v) if isinstance(v, str) else repr(v))
    names_ = ", ".join(f"{q(c[0])}, {({'text':'STRING','int':'INTEGER','num':'DOUBLE'})[c[1]]}" for c in cols)
    return [f"DATATABLE({names_}, {{"] + [",\n".join("    {" + ", ".join(f(v) for v in r) + "}" for r in rows)] + ["})"]

L = {  # small lookup tables without a source file
 "ScenarioPreset": ([("Scenario","text","sort:Scenario Order"),("Scenario Order","int","h"),("Basket Change","num","h"),("Delivery Change Pct","num","h"),("Orders Fixed","num","h"),("Orders Factor","num","h"),("Scenario Note","text","")], [
   ["Base case",1,0,0,None,1,"Latest reported basket, volume and realisation with 2024 cost benchmarks."],["Best case",2,50,-0.1,1400,1,"Basket +₹50, delivery cost -10% and 1,400 orders a day together."],
   ["Worst case",3,-50,0.1,None,0.9,"Basket -₹50, delivery cost +10% and 10% fewer orders."],["Delivery -10%",4,0,-0.1,None,1,"Batching lowers delivery cost per order by 10%."],["Basket +₹50",5,50,0,None,1,"Basket value rises by ₹50 with no loss of orders."],
   ["Volume 1,400",6,0,0,1400,1,"Volume reaches 1,400 orders a day."],["Combined",7,50,-0.1,None,1,"Basket +₹50 and delivery cost -10% at current volume."],["Basket -₹50",8,-50,0,None,1,"Stress test: basket value falls by ₹50."],["Custom",9,0,0,None,1,"Starts from the base case. Move the sliders to build your own case."]]),
 "BridgeStep": ([("Step","text","sort:Step Order"),("Step Order","int","h")], [["Base",0],["Basket",1],["Rate",2],["Delivery",3],["Other var.",4],["Volume",5],["Fixed",6]]),
 "CostComponent": ([("Component","text","sort:Component Order"),("Component Order","int","h"),("Behaviour","text",""),("Zone","text",""),("Evidence","text",""),("Scene Key","text","h"),("Short name","text","sort:Component Order")], [
   ["Last-mile delivery",1,"Variable","Dispatch","Estimate: JM Financial, Blinkit Oct-Dec 2023","delivery","Delivery"],["Supply chain",2,"Variable","Inbound and racks","Estimate: JM Financial, Blinkit Oct-Dec 2023","supply","Supply chain"],["Packaging and support",3,"Variable","Packing","Estimate: JM Financial, includes wastage and payment fees","packaging","Packaging"],
   ["Store staff",4,"Fixed","Packing","Estimate: 25 staff at ₹17,500 a month","staff","Staff"],["Rent",5,"Fixed","Whole footprint","Estimate: ₹95 per sq ft a month","rent","Rent"],["Utilities",6,"Fixed","Cold storage","Estimate: ₹40 per sq ft a month","utilities","Utilities"]]),
 "Cost Choice": ([("Cost view","text","sort:Cost Order"),("Cost Order","int","h"),("Cost Key","text","h")], [["Delivery",1,"delivery"],["Inventory",2,"supply"],["Packaging",3,"packaging"],["Staff",4,"staff"],["Rent",5,"rent"],["Utilities",6,"utilities"]]),
 "UnitBridge": ([("Line","text","sort:Line Order"),("Line Order","int","h")], [["Revenue",1],["Delivery",2],["Supply",3],["Packaging",4],["Staff",5],["Rent",6],["Utilities",7]]),
 "EbitdaBridge": ([("Driver","text","sort:Driver Order"),("Driver Order","int","h")], [["Previous quarter",1],["Contribution",2],["Below contribution",3]]),
 "GrowthMode": ([("Growth View","text","sort:Growth Order"),("Growth Order","int","h")], [["QoQ",1],["YoY",2]]),
 "BenchmarkRow": ([("Measure","text","sort:Measure Order"),("Measure Order","int","h"),("Row Key","text","h")], [
   ["Orders (million)",1,"orders"],["Net order value (₹ Cr)",2,"net"],["Active dark stores",3,"dark_stores_end"],["Orders per store per day",4,"orders_per_store_per_day"],["Net basket (₹)",5,"aov_net"],["Adj. EBITDA (₹ Cr)",6,"adj_ebitda"],["Adj. EBITDA per order (₹)",7,"adj_ebitda_per_order"],["Adj. EBITDA % of net value",8,"margin"],["GOV (₹ Cr)",9,"order_value_gov"]]),
 "Store View": ([("Camera","text","sort:Camera Order"),("Camera Order","int","h"),("Camera Key","text","h")], [["Isometric",1,"iso"],["Top",2,"top"],["Dispatch",3,"dispatch"],["Storage",4,"storage"]]),
 "City Zone": ([("City part","text","sort:Part Order"),("Part Order","int","h"),("Part Key","text","h")], [["Dark store",1,"warehouse"],["Homes",2,"residential"],["Offices and shops",3,"commercial"],["Delivery routes",4,"routes"],["New site",5,"expansion"]]),
 "City Scope": ([("Cities shown","text","sort:Scope Order"),("Scope Order","int","h"),("Top N","int","h")], [["All 30 cities",1,30],["Top 10",2,10],["Top 5",3,5]]),
 "Audit Class": ([("Audit class","text","sort:Class Order"),("Class Order","int","h"),("Class Code","text","h")], [["Officially verified",1,"VERIFIED"],["Derived and reconciled",2,"RECALCULATED"],["Secondary source only",3,"SECONDARY ONLY"],["Not verified",4,"NOT VERIFIED"],["Mismatch",5,"MISMATCH"]]),
 "City Label": ([("City Name","text","h"),("Dx","num","h"),("Dy","num","h"),("Anchor","text","h")], json.loads(Path(__file__).with_name("city_labels.json").read_text(encoding="utf-8"))),
 "Indicator": ([("Indicator","text","sort:Indicator Order"),("Indicator Order","int","h")], [["Population",1],["Density",2],["Internet homes",3],["Growth",4],["State income",5]]),
 "Weather Pick": ([("Weather city","text","")], [["Bengaluru"],["Chennai"],["Delhi"],["Hyderabad"],["Kolkata"],["Mumbai"],["Pune"]]),
 "Compare 1": ([("First comparison","text","")], [["Bengaluru"],["Chennai"],["Delhi"],["Hyderabad"],["Kolkata"],["Mumbai"],["Pune"]]),
 "Compare 2": ([("Second comparison","text","")], [["Bengaluru"],["Chennai"],["Delhi"],["Hyderabad"],["Kolkata"],["Mumbai"],["Pune"]]),
 "Time Range": ([("Time range","text","sort:Range Order"),("Range Order","int","h"),("From Day","num","h"),("To Day","num","h")], [["Recent and next",1,-2.0,2.0],["Last 24 hours",2,-1.0,0.0],["Last 3 days",3,-3.0,0.0],["Last 7 days",4,-7.0,0.0],["Next 48 hours",5,0.0,2.0]]),
 "Pipeline Stage": ([("Stage","text","sort:Stage Order"),("Stage Order","int","h"),("Stage Key","text","h")], [["Data sources",1,"src"],["Python",2,"py"],["SQL database",3,"sql"],["Power Query",4,"pq"],["Power BI",5,"bi"]]),
 "Stage Line": ([("Line Stage","int","h"),("Line","int","h"),("Detail","text","sort:Line Key"),("Line Key","int","h")], [
   [0,1,"Data sources",1],[0,2,"Python",2],[0,3,"SQL database",3],[0,4,"Power Query",4],[0,5,"Power BI",5],
   [1,1,"Files read",11],[1,2,"Registered sources",12],[1,3,"API source",13],[1,4,"Latest API response",14],[1,5,"API rows received",15],
   [2,1,"Latest run",21],[2,2,"Run status",22],[2,3,"Records written",23],[2,4,"Validation checks",24],[2,5,"Weather API step",25],
   [3,1,"Database",31],[3,2,"Company facts",32],[3,3,"Audited values",33],[3,4,"Weather last stored" if LIVE else "Latest update",34],[3,5,"Weather history rows",35],
   [4,1,"Latest refresh",41],[4,2,"Company rows loaded",42],[4,3,"Hourly weather rows",43],[4,4,"Weather freshness" if LIVE else "API connection",44],[4,5,"Tables transformed",45],
   [5,1,"Imported data refreshed" if LIVE else "Latest model refresh",51],[5,2,"Newest quarter",52],[5,3,"Refresh type",53],[5,4,"Weather last queried" if LIVE else "Cloud schedule",54],[5,5,"Company figures to" if LIVE else "Cloud gateway",55]]),
 "Insight": ([("Page","text","h"),("Slot","int","h"),("Type","text","sort:Slot"),("Kind","text","h"),("Key","text","h")], [
   ["Overview",1,"1  FACT","FACT","OV1"],["Overview",2,"2  DRIVER","DRIVER","OV2"],["Overview",3,"3  STORES","STORES","OV3"],["Overview",4,"4  MODEL","MODEL","OV4"],
   ["Finance",1,"1  FACT","FACT","FN1"],["Finance",2,"2  DRIVER","DRIVER","FN2"],["Finance",3,"3  FACT","FACT","FN3"],
   ["Economics",1,"1  MODEL","MODEL","UE1"],["Economics",2,"2  MODEL","MODEL","UE2"],["Economics",3,"3  CAUTION","CAUTION","UE3"],
   ["Simulator",1,"1  RESULT","RESULT","SM1"],["Simulator",2,"2  LEVER","LEVER","SM2"],["Simulator",3,"3  CAUTION","CAUTION","SM3"],
   ["Peers",1,"1  FACT","FACT","CP1"],["Peers",2,"2  FACT","FACT","CP2"],["Peers",3,"3  CAUTION","CAUTION","CP3"],
   ["Expansion",1,"1  SCORE","SCORE","EX1"],["Expansion",2,"2  RULE","RULE","EX2"],["Expansion",3,"3  CAUTION","CAUTION","EX3"],
   ["Matrix",1,"1  FACT","FACT","MX1"],["Matrix",2,"2  RULE","RULE","MX2"],["Matrix",3,"3  CAUTION","CAUTION","MX3"],
   ["City",1,"1  SCORE","SCORE","CT1"],["City",2,"2  CAUTION","CAUTION","CT2"],
   ["Live",1,"1  STATUS","LIVE","LV1"],["Live",2,"2  CAUTION","CAUTION","LV2"]]),
}
P = {  # What-if parameters: table -> (column, start, end, step, format)
 "Set Basket": ("Basket value (₹)",300,1200,1,"#,0"),"Set Orders": ("Daily orders",200,4000,1,"#,0"),"Set Delivery": ("Delivery cost (₹)",15,90,0.1,"0.0"),"Set Area": ("Store area (sq ft)",1500,8000,1,"#,0"),
 "Set Rent": ("Rent (₹ per sq ft)",20,250,1,"#,0"),"Set Staff": ("Employees",5,80,1,"#,0"),"Set Salary": ("Salary (₹ a month)",10000,45000,250,"#,0"),"Set Realisation": ("Realisation rate (%)",5,30,0.1,"0.0"),
 "Set Packaging": ("Packaging and support (₹)",0,40,0.5,"0.0"),"Set Supply": ("Supply chain (₹)",0,50,0.5,"0.0"),"Set Wastage": ("Extra wastage (% basket)",0,10,0.1,"0.0"),"Set Utilities": ("Utilities (₹ per sq ft)",5,120,1,"#,0"),
 "Weight Size": ("Market size",0,100,5,"0"),"Weight Growth": ("Population growth",0,100,5,"0"),"Weight Density": ("Density",0,100,5,"0"),"Weight Digital": ("Internet homes",0,100,5,"0"),"Weight Income": ("State income",0,100,5,"0"),
 "Axis Orders": ("Orders a day",0,3000,50,"#,0"),"Grid Basket": ("Basket",550,900,50,"\"₹\"0"),"Grid Delivery": ("Delivery",32,56,4,"\"₹\"0"),
}
exec(Path(__file__).with_name("measures.py").read_text(encoding="utf-8").replace("%%TABLES%%", f"{len(T) + 3} from files, 2 from the API" if not LIVE else f"{len(T) + 3} imported, 3 by DirectQuery"))

def col(table, name, typ, opt="", source=None, calc=False):
    c = {"name": name, "dataType": TYPES["dt" if typ == "ist" else typ], "lineageTag": tag(table, name), "summarizeBy": "none", "sourceColumn": source or name}
    if calc: c = {"type": "calculatedTableColumn", **c, "isNameInferred": False, "isDataTypeInferred": True}
    for o in filter(None, opt.split(",")):
        if o == "h": c["isHidden"] = True
        if o == "url": c["dataCategory"] = "WebUrl"
        if o.startswith("sort:"): c["sortByColumn"] = o[5:]
    if typ == "date": c["formatString"] = "dd MMM yyyy"
    if typ in ("dt", "ist"): c["formatString"] = "dd MMM yyyy, HH:mm"
    if typ == "int": c["formatString"] = "0"
    return c
part = lambda n, lines: [{"name": n, "mode": "import", "source": {"type": "m", "expression": lines}}]
note = [{"name": "PBI_ResultType", "value": "Table"}]
tables = []
def with_aggregation(lines):
    """Marks flows, which may be added over time. Levels, rates and ratios may not."""
    return lines[:-3] + [lines[-3] + ",", '    // Only flows may be added over several quarters', "    Flows = {" + ", ".join(q(m) for m in sorted(ADDITIVE)) + "},", '    Marked = Table.AddColumn(Named, "Aggregation", each if List.Contains(Flows, [Metric]) then "Sum" else "Not additive", type text)', "in", "    Marked"]
for n, (csv, cols) in T.items():
    tables.append({"name": n, "lineageTag": tag(n), "columns": [col(n, c[1], c[2], c[3]) for c in cols], "partitions": part(n, with_aggregation(m_csv(csv, cols)) if n == "DimMetric" else m_csv(csv, cols)), "annotations": note})
    if n == "DimMetric": tables[-1]["columns"].append(col(n, "Aggregation", "text", "h"))
for n, (cols, rows) in L.items():
    tables.append({"name": n, "lineageTag": tag(n), "columns": [col(n, c[0], c[1], c[2], f"[{c[0]}]", True) for c in cols], "partitions": [{"name": n, "mode": "import", "source": {"type": "calculated", "expression": "\n".join(lit(cols, rows)).split("\n")}}]})
live = {"LiveCurrent": ([("City","text",""),("Observed At","dt",""),("Temperature C","num","h"),("Feels Like C","num","h"),("Humidity Pct","num","h"),("Rain Now mm","num","h"),("Weather Code","int","h"),("Wind kmh","num","h"),("Fetched At","dt","h")], CUR),
        "LiveHourly": ([("City","text","h"),("Hour","dt",""),("Date","date","h"),("Temperature C","num","h"),("Rain mm","num","h"),("Humidity Pct","num","h"),("Wind kmh","num","h"),("Period","text","")], HR)}
if LIVE:
    live["PipelineStatus"] = ([("Status Key","int","h"),("Observed At","dt","h"),("Ingested At","dt","h"),("Database Updated At","dt","h"),("Queried At","dt","h"),("Last Attempt At","dt","h"),("Last Attempt Status","text","h"),("Failures Since Success","int","h"),("Failures 24h","int","h"),("Successes 24h","int","h"),("Cities","int","h"),("History Rows","int","h"),("Age Minutes","num","h"),("Freshness","text","h")], None)
VIEW = {"LiveCurrent": "vw_live_current", "LiveHourly": "vw_live_hourly", "PipelineStatus": "vw_pipeline_status"}
for n, (cols, m) in live.items():
    if LIVE: m = ["let", "    // The address is written here and not in a parameter. A shared parameter once stopped a refresh with a false cyclic reference", '    Source = PostgreSQL.Database("127.0.0.1", "instamart_360"),', f'    View = Source{{[Schema = "instamart", Item = "{VIEW[n]}"]}}[Data]', "in", "    View"]
    tables.append({"name": n, "lineageTag": tag(n), "columns": [col(n, c[0], c[1], c[2]) for c in cols], "partitions": part(n, m), "annotations": note})
    if LIVE: tables[-1]["partitions"][0]["mode"] = "directQuery"
tables.append({"name": "QuarterPick", "lineageTag": tag("QuarterPick"), "columns": [col("QuarterPick","Reporting quarter","text","sort:Pick Order"), col("QuarterPick","Pick Index","int","h"), col("QuarterPick","Pick Order","int","h")],
  "partitions": part("QuarterPick", ["let", '    Source = Csv.Document(File.Contents(ProjectRoot & "\\data\\processed\\dim_quarter.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),', "    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),",
    '    Facts = Table.PromoteHeaders(Csv.Document(File.Contents(ProjectRoot & "\\data\\processed\\fact_company_quarterly.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]), [PromoteAllScalars = true]),',
    '    // Offer only quarters that hold Instamart figures. Company key 1 is Instamart', '    Held = List.Buffer(List.Distinct(Table.SelectRows(Facts, each [company_key] = "1")[quarter_key])),', '    Kept = Table.SelectRows(Headers, each List.Contains(Held, [quarter_key])),',
    '    Rows = List.Transform(Table.ToRecords(Kept), each {[quarter_label], Number.FromText([quarter_index]), 1000 - Number.FromText([quarter_index])}),', '    // "Latest" always follows the newest loaded quarter', '    Result = #table(type table [#"Reporting quarter" = text, #"Pick Index" = Int64.Type, #"Pick Order" = Int64.Type], {{"Latest", 9999, 0}} & Rows)', "in", "    Result"]), "annotations": note})
tables.append({"name": "Scene Image", "lineageTag": tag("Scene Image"), "isHidden": True, "columns": [col("Scene Image","Scene","text","h"), col("Scene Image","Part","int","h"), col("Scene Image","Chunk","text","h")],
  "partitions": part("Scene Image", ["let", "    // Pre-rendered 3D pictures, stored as text parts because one cell holds at most 32,766 characters", '    Source = Csv.Document(File.Contents(ProjectRoot & "\\assets\\3d\\optimised\\scene_images.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.None]),', "    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),", '    Typed = Table.TransformColumnTypes(Headers, {{"Scene", type text}, {"Part", Int64.Type}, {"Chunk", type text}}, "en-US")', "in", "    Typed"]), "annotations": note})
tables.append({"name": "City Focus", "lineageTag": tag("City Focus"), "columns": [col("City Focus","Choose a city","text","")],
  "partitions": part("City Focus", ["let", '    Source = Csv.Document(File.Contents(ProjectRoot & "\\data\\processed\\dim_city.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),', "    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),", '    Kept = Table.SelectColumns(Headers, {"city"}),', '    Named = Table.RenameColumns(Kept, {{"city", "Choose a city"}}),', '    Typed = Table.TransformColumnTypes(Named, {{"Choose a city", type text}})', "in", "    Typed"]), "annotations": note})
tables.append({"name": "RefreshInfo", "lineageTag": tag("RefreshInfo"), "isHidden": True, "columns": [col("RefreshInfo","Refreshed At","dt","h")],
  "partitions": part("RefreshInfo", ["let", "    Source = #table(type table [#\"Refreshed At\" = datetime], {{DateTimeZone.RemoveZone(DateTimeZone.SwitchZone(DateTimeZone.UtcNow(), 5, 30))}})", "in", "    Source"]), "annotations": note})
tables.append({"name": "DimDate", "lineageTag": tag("DimDate"), "dataCategory": "Time", "columns": [{**col("DimDate","Date","date"), "isKey": True, "formatString": "d MMM"}, col("DimDate","Year","int"), col("DimDate","Month","text","sort:Month No"), col("DimDate","Month No","int","h"), col("DimDate","Weekday","text")],
  "partitions": part("DimDate", ["let", "    First = #date(2026, 12, 1),", "    Days = List.Dates(First, Duration.Days(#date(2027, 12, 31) - First) + 1, #duration(1, 0, 0, 0)),", "    Source = #table(type table [#\"Date\" = date, #\"Year\" = Int64.Type, #\"Month\" = text, #\"Month No\" = Int64.Type, #\"Weekday\" = text], List.Transform(Days, each {_, Date.Year(_), Date.ToText(_, \"MMM yyyy\", \"en-US\"), Date.Year(_) * 100 + Date.Month(_), Date.ToText(_, \"ddd\", \"en-US\")}))", "in", "    Source"]), "annotations": note})
for n, (c, a, b, s, f) in P.items():
    k = col(n, c, "num", "", "[Value]", True); k["formatString"] = f
    if n.startswith(("Set ", "Weight ")): k["extendedProperties"] = [{"type": "json", "name": "ParameterMetadata", "value": {"version": 0}}]
    tables.append({"name": n, "lineageTag": tag(n), "columns": [k], "partitions": [{"name": n, "mode": "import", "source": {"type": "calculated", "expression": f"GENERATESERIES({a}, {b}, {s})"}}]})
FP = [("Orders", "Orders Trend"), ("GOV", "GOV Trend"), ("Revenue", "Revenue Trend"), ("Adjusted EBITDA", "EBITDA Trend"), ("Orders per store a day", "Productivity Trend"), ("Active stores", "Stores Trend"), ("Contribution margin", "Contribution Margin Trend")]
tables.append({"name": "Explore", "lineageTag": tag("Explore"), "columns": [
   {**col("Explore","Explore Metric","text","sort:Explore Order","[Value1]",True), "relatedColumnDetails": {"groupByColumns": [{"groupingColumn": "Explore Fields"}]}},
   {**col("Explore","Explore Fields","text","h,sort:Explore Order","[Value2]",True), "extendedProperties": [{"type": "json", "name": "ParameterMetadata", "value": {"version": 3, "kind": 2}}]},
   col("Explore","Explore Order","int","h","[Value3]",True)],
   "partitions": [{"name": "Explore", "mode": "import", "source": {"type": "calculated", "expression": "{\n" + ",\n".join(f"    (\"{a}\", NAMEOF('Metrics'[{b}]), {i})" for i, (a, b) in enumerate(FP)) + "\n}"}}]})
tables.append({"name": "Period View", "lineageTag": tag("Period View"), "calculationGroup": {"precedence": 10, "calculationItems": CALC}, "columns": [
   {"name": "View", "dataType": "string", "lineageTag": tag("PV", "View"), "summarizeBy": "none", "sourceColumn": "Name", "sortByColumn": "View Order"},
   {"name": "View Order", "dataType": "int64", "isHidden": True, "lineageTag": tag("PV", "Order"), "summarizeBy": "none", "sourceColumn": "Ordinal"}], "partitions": [{"name": "Period View", "mode": "import", "source": {"type": "calculationGroup"}}]})
ms = []
DROP = {"Rain Total", "Last Run Seconds", "Run Seconds", "Run Colour", "View Tier Colour", "City Heading"}  # not used by any visual or measure
for name, expr, fmt, folder, desc, extra in MEASURES:
    if name in DROP: continue
    m = {"name": name, "description": desc, "expression": expr.strip("\n").split("\n") if "\n" in expr.strip("\n") else expr.strip(), "lineageTag": tag("m", name), "displayFolder": folder}
    if fmt: m["formatString"] = fmt
    m.update(extra); ms.append(m)
tables.insert(0, {"name": "Metrics", "lineageTag": tag("Metrics"), "description": "All report measures. The table holds no data.", "columns": [col("Metrics", "Placeholder", "text", "h")], "measures": ms, "partitions": part("Metrics", ["let", "    Source = #table(type table [Placeholder = text], {})", "in", "    Source"]), "annotations": note})
rel = [("FactCompanyQuarterly","Company Key","DimCompany","Company Key"),("FactCompanyQuarterly","Quarter Key","DimQuarter","Quarter Key"),("FactCompanyQuarterly","Metric Key","DimMetric","Metric Key"),
 ("FactMetricAudit","Company Key","DimCompany","Company Key"),("FactMetricAudit","Quarter Key","DimQuarter","Quarter Key"),("FactMetricAudit","Metric Key","DimMetric","Metric Key"),
 ("LiveCurrent","City","DimCity","City"),("LiveHourly","City","DimCity","City"),("LiveHourly","Date","DimDate","Date"),("FactHoliday","Date","DimDate","Date"),("WeatherHistory","City","DimCity","City"),
 ("PipelineStep","Run ID","PipelineRun","Run ID"),("DataQuality","Run ID","PipelineRun","Run ID"),("FactCostBenchmark","Source ID","DimSource","Source ID")]
rel = [r for r in rel if r[0] != "FactCostBenchmark"]  # some benchmarks cite two sources, so this link stays descriptive
relationships = [{"name": tag("rel", *r), "fromTable": r[0], "fromColumn": r[1], "toTable": r[2], "toColumn": r[3]} for r in rel]
exprs = [{"name": "ProjectRoot", "kind": "m", "lineageTag": tag("ProjectRoot"), "description": "The only path in the model. Change it here if the project folder moves.", "expression": '"C:\\Instamart-360" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]', "annotations": [{"name": "PBI_ResultType", "value": "Text"}]}]
order = [t["name"] for t in tables if t["partitions"][0]["source"]["type"] == "m"]
# One table at a time. Loading tables side by side now and then stopped a refresh with a false "cyclic reference" error
bim = {"compatibilityLevel": 1606, "model": {"culture": "en-US", "sourceQueryCulture": "en-IN", "defaultPowerBIDataSourceVersion": "powerBI_V3", "discourageImplicitMeasures": True, "maxParallelismPerRefresh": 1,
  "dataAccessOptions": {"legacyRedirects": True, "returnErrorValuesAsNull": True}, "tables": tables, "relationships": relationships, "expressions": exprs,
  "annotations": [{"name": "PBI_QueryOrder", "value": json.dumps([e["name"] for e in exprs] + order)}, {"name": "__PBI_TimeIntelligenceEnabled", "value": "0"}, {"name": "PBI_ProTooling", "value": '["DevMode"]'}]}}
if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    q = Path(__file__).resolve().parents[2] / "tests/dax/Validate_All_Measures.dax"
    if q.exists():  # opens as a tab in DAX query view, so anyone can rerun the checks
        d = out / "DAXQueries"; (d / ".pbi").mkdir(parents=True, exist_ok=True)
        (d / "Validate all measures.dax").write_text(q.read_text(encoding="utf-8"), encoding="utf-8")
        (d / ".pbi/daxQueries.json").write_text(json.dumps({"version": "1.0.0", "tabOrder": ["Validate all measures"], "defaultTab": "Validate all measures"}, indent=2), encoding="utf-8")
    (out / "model.bim").write_text(json.dumps(bim, ensure_ascii=False, indent=2), encoding="utf-8")
    print("tables", len(tables), "measures", len(ms), "relationships", len(relationships))
