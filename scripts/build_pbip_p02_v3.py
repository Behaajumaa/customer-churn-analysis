"""Generate the V3 Power BI Project for Project 02 - Customer Churn Analysis (V2 + one orange alert colour for churn).
V2 = English only (no Arabic page, button or measures), native Power BI charts (no SVG images), Ocean Blue palette 0D47A1 / 2196F3 / 90CAF9 / E3F2FD for structure and healthy values,
deep orange F4511E only where churn or loss is the message.  Usage: python build_pbip_p02_v3.py <out_dir> <background.png>"""
import json, shutil, sys
from pathlib import Path

OUT = Path(sys.argv[1]); BG = {"en": Path(sys.argv[2])}
CSV = r"D:\Desktop\Data Analysis Projects\02_Customer_Churn_Analysis\data\clean\customers_clean.csv"
NAME = "Customer Churn Analysis V3"
SM, RP = OUT / f"{NAME}.SemanticModel", OUT / f"{NAME}.Report"
for _p in (OUT / f"{NAME}.pbip", SM, RP):
    if _p.is_dir(): shutil.rmtree(_p)
SCH = "https://developer.microsoft.com/json-schemas/fabric"
# Ocean Blue palette (V2).  Roles kept from V1: DEEP = darkest, VIO = accent, ICE = light accent, PALE = page background
BLUE_DEEP, BLUE, BLUE_LIGHT, BLUE_PALE = "#0D47A1", "#2196F3", "#90CAF9", "#E3F2FD"
DEEP, VIO, ICE, PALE, WHITE, INK, MUTED, LINE = BLUE_DEEP, BLUE, BLUE_LIGHT, BLUE_PALE, "#FFFFFF", "#0B1F3A", "#5F6B7A", "#D6E6F5"
RED, CRIMSON, PLUM, NAVY = BLUE, "#1565C0", BLUE_DEEP, "#0A2F6B"   # names used further down
ORANGE, CORAL, PEACH = "#F4511E", "#FF8A65", "#FFAB91"   # alert colour: churn and loss only

def w(p, content):
    p.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(content, str): content = json.dumps(content, indent=2, ensure_ascii=False)
    p.write_text(content, encoding="utf-8")

w(OUT / f"{NAME}.pbip", {"$schema": f"{SCH}/pbip/pbipProperties/1.0.0/schema.json", "version": "1.0",
    "artifacts": [{"report": {"path": f"{NAME}.Report"}}], "settings": {"enableAutoRecovery": True}})

# ================================================================== semantic model (TMDL)
w(SM / "definition.pbism", {"$schema": f"{SCH}/item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.2", "settings": {}})
w(SM / "definition/database.tmdl", "database\n\tcompatibilityLevel: 1567\n")
w(SM / "definition/model.tmdl", """model Model
\tculture: en-US
\tdefaultPowerBIDataSourceVersion: powerBI_V3
\tdiscourageImplicitMeasures
\tsourceQueryCulture: en-US

ref table Customers
ref table 'Contract Filter'
ref table 'MRR Bridge'
""")

S = "summarizeBy: none"
cols = [  # name, dataType, M type, extra
    ("Customer ID", "string", "type text", S), ("Gender", "string", "type text", S), ("Age", "int64", "Int64.Type", S),
    ("Married", "string", "type text", S), ("Number of Dependents", "int64", "Int64.Type", S),
    ("City", "string", "type text", "dataCategory: City\n\t\t" + S), ("Zip Code", "int64", "Int64.Type", "dataCategory: PostalCode\n\t\tformatString: 0\n\t\t" + S),
    ("Latitude", "double", "type number", "dataCategory: Latitude\n\t\t" + S), ("Longitude", "double", "type number", "dataCategory: Longitude\n\t\t" + S),
    ("Number of Referrals", "int64", "Int64.Type", S), ("Tenure in Months", "int64", "Int64.Type", S), ("Offer", "string", "type text", S),
    ("Phone Service", "string", "type text", S), ("Multiple Lines", "string", "type text", S), ("Internet Service", "string", "type text", S),
    ("Internet Type", "string", "type text", S), ("Online Security", "string", "type text", S), ("Online Backup", "string", "type text", S),
    ("Device Protection Plan", "string", "type text", S), ("Premium Tech Support", "string", "type text", S),
    ("Streaming TV", "string", "type text", S), ("Streaming Movies", "string", "type text", S), ("Streaming Music", "string", "type text", S),
    ("Unlimited Data", "string", "type text", S), ("Contract", "string", "type text", S), ("Paperless Billing", "string", "type text", S),
    ("Payment Method", "string", "type text", S),
    ("Monthly Charge", "double", "type number", "formatString: \\$#,0.00\n\t\tsummarizeBy: sum"),
    ("Total Charges", "double", "type number", "formatString: \\$#,0.00\n\t\tsummarizeBy: sum"),
    ("Total Refunds", "double", "type number", "formatString: \\$#,0.00\n\t\tsummarizeBy: sum"),
    ("Total Revenue", "double", "type number", "formatString: \\$#,0.00\n\t\tsummarizeBy: sum"),
    ("Customer Status", "string", "type text", S), ("Churn Category", "string", "type text", S), ("Churn Reason", "string", "type text", S),
    ("Churned", "int64", "Int64.Type", S), ("Age Group", "string", "type text", S),
    ("Tenure Group", "string", "type text", "sortByColumn: 'Tenure Sort'\n\t\t" + S),
    ("Monthly Charge Band", "string", "type text", S), ("Referral Group", "string", "type text", S), ("Population", "int64", "Int64.Type", S),
]
# ---- translations used by the Arabic page (built as lookup columns in Power Query)
REGION_AR = {"San Diego area": "منطقة سان دييغو", "Sacramento area": "منطقة ساكرامنتو", "Bay Area": "منطقة الخليج", "Central Valley": "الوادي الأوسط",
             "Los Angeles area": "منطقة لوس أنجلوس", "Central Coast": "الساحل الأوسط", "Inland Empire": "الإمبراطورية الداخلية",
             "Northern CA": "شمال كاليفورنيا", "Orange County": "مقاطعة أورانج"}
CAT_AR = {"Competitor": "منافس", "Dissatisfaction": "عدم الرضا", "Attitude": "سلوك الموظفين", "Price": "السعر", "Other": "أخرى", "Not churned": "لم يغادر"}
CONTRACT_AR = {"Monthly": "شهري", "One Year": "سنة", "Two Year": "سنتان"}
NET_AR = {"Fiber": "ألياف", "Cable": "كابل", "DSL": "DSL", "None": "بدون"}
REASON = {  # source reason -> (short English, Arabic)
    "Competitor had better devices": ("Better devices", "أجهزة أفضل"), "Competitor made better offer": ("Better offer", "عرض أفضل"),
    "Attitude of support person": ("Support attitude", "سلوك موظف الدعم"), "Don't know": ("Don't know", "غير معروف"),
    "Competitor offered more data": ("More data", "بيانات أكثر"), "Competitor offered higher download speeds": ("Faster speeds", "سرعات أعلى"),
    "Attitude of service provider": ("Provider attitude", "سلوك مزود الخدمة"), "Price too high": ("Price too high", "السعر مرتفع"),
    "Product dissatisfaction": ("Product", "عدم الرضا عن المنتج"), "Network reliability": ("Network reliability", "موثوقية الشبكة"),
    "Long distance charges": ("Long distance charges", "رسوم المكالمات البعيدة"), "Service dissatisfaction": ("Service", "عدم الرضا عن الخدمة"),
    "Moved": ("Moved", "الانتقال"), "Extra data charges": ("Extra data charges", "رسوم بيانات إضافية"),
    "Limited range of services": ("Limited services", "خدمات محدودة"), "Poor expertise of online support": ("Online support", "ضعف الدعم الإلكتروني"),
    "Lack of affordable download/upload speed": ("Affordable speed", "سرعة غير ميسورة"), "Lack of self-service on Website": ("Self-service", "لا خدمة ذاتية"),
    "Poor expertise of phone support": ("Phone support", "ضعف الدعم الهاتفي"), "Deceased": ("Deceased", "وفاة"), "Not churned": ("Not churned", "لم يغادر"),
}
def mrec(d):  # M record literal for lookups
    return "[" + ", ".join(f'#"{k}" = "{v}"' for k, v in d.items()) + "]"
added = [  # name, dataType, extra (computed in Power Query)
    ("Tenure Sort", "int64", "isHidden\n\t\t" + S),
    ("Contract Short", "string", "sortByColumn: 'Contract Sort'\n\t\t" + S),
    ("Contract Sort", "int64", "isHidden\n\t\t" + S),
    ("Internet Short", "string", "sortByColumn: 'Internet Sort'\n\t\t" + S),
    ("Internet Sort", "int64", "isHidden\n\t\t" + S),
    ("Region", "string", S), ("Reason Short", "string", S),
]
types = ", ".join(f'{{"{c[0]}", {c[2]}}}' for c in cols)
region_m = ('let p = Number.IntegerDivide([Zip Code], 100) in if p >= 900 and p <= 918 then "Los Angeles area" else if p <= 921 then "San Diego area" '
            'else if p <= 925 then "Inland Empire" else if p <= 928 then "Orange County" else if p <= 935 then "Central Coast" '
            'else if p <= 937 then "Central Valley" else if p <= 939 then "Central Coast" else if p <= 951 then "Bay Area" '
            'else if p <= 953 then "Central Valley" else if p <= 955 then "Northern CA" else if p <= 958 then "Sacramento area" else "Northern CA"')
m = f'''let
    Source = Csv.Document(File.Contents("{CSV}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Selected = Table.SelectColumns(Promoted, {{{", ".join('"%s"' % c[0] for c in cols)}}}),
    Typed = Table.TransformColumnTypes(Selected, {{{types}}}, "en-US"),
    TenureSort = Table.AddColumn(Typed, "Tenure Sort", each Number.From(Text.BeforeDelimiter([Tenure Group], "-")), Int64.Type),
    ContractShort = Table.AddColumn(TenureSort, "Contract Short", each if [Contract] = "Month-to-Month" then "Monthly" else [Contract], type text),
    ContractSort = Table.AddColumn(ContractShort, "Contract Sort", each if [Contract] = "Month-to-Month" then 1 else if [Contract] = "One Year" then 2 else 3, Int64.Type),
    InternetShort = Table.AddColumn(ContractSort, "Internet Short", each if [Internet Type] = "Fiber Optic" then "Fiber" else if [Internet Type] = "No Internet" then "None" else [Internet Type], type text),
    InternetSort = Table.AddColumn(InternetShort, "Internet Sort", each if [Internet Type] = "Fiber Optic" then 1 else if [Internet Type] = "Cable" then 2 else if [Internet Type] = "DSL" then 3 else 4, Int64.Type),
    Region = Table.AddColumn(InternetSort, "Region", each {region_m}, type text),
    ReasonShort = Table.AddColumn(Region, "Reason Short", each Record.FieldOrDefault({mrec({k: v[0] for k, v in REASON.items()})}, [Churn Reason], [Churn Reason]), type text)
in
    ReasonShort'''

def money(v):  # adaptive $K / $M text
    return f'IF({v} >= 1000000, FORMAT({v} / 1000000, "$0.00") & "M", IF({v} >= 1000, FORMAT({v} / 1000, "$#,0") & "K", FORMAT({v}, "$#,0")))'
def q(s): return s.replace('"', '\\"') if False else s
def top1(col, metric="[Churn Rate]", where=None, minc=30):
    """DAX table of the single best member of `col` (by `metric`, members with >= minc customers)."""
    flt = f"[Customers] >= {minc}" + (f" && {where}" if where else "")
    return f'TOPN(1, ADDCOLUMNS(FILTER(VALUES({col}), {flt}), "@r", {metric}), [@r], DESC)'
def reason(rank, col):
    return (f'VAR t = ADDCOLUMNS(FILTER(VALUES(Customers[{col}]), Customers[{col}] <> "{'لم يغادر' if col.endswith('AR') else 'Not churned'}" && NOT ISBLANK([Churned Customers])), "@n", [Churned Customers]) '
            f'VAR t2 = TOPN({rank}, t, [@n], DESC) VAR r = TOPN(1, t2, [@n], ASC) '
            f'RETURN IF(COUNTROWS(t) >= {rank}, MAXX(r, Customers[{col}]) & " · " & FORMAT(MAXX(r, [@n]), "#,0"))')

measures = [
    ("Customers", "COUNTROWS(Customers)", "#,0", "Core"),
    ("Churned Customers", "CALCULATE(COUNTROWS(Customers), Customers[Churned] = 1)", "#,0", "Core"),
    ("Retained Customers", "[Customers] - [Churned Customers]", "#,0", "Core"),
    ("Churn Rate", "DIVIDE([Churned Customers], [Customers])", "0.0%", "Core"),
    ("Joined", "CALCULATE(COUNTROWS(Customers), Customers[Customer Status] = \"Joined\")", "#,0", "Core"),
    ("MRR Lost", "CALCULATE(SUM(Customers[Monthly Charge]), Customers[Churned] = 1)", "\\$#,0", "Revenue"),
    ("MRR Start", "CALCULATE(SUM(Customers[Monthly Charge]), Customers[Customer Status] <> \"Joined\")", "\\$#,0", "Revenue"),
    ("MRR Joined", "CALCULATE(SUM(Customers[Monthly Charge]), Customers[Customer Status] = \"Joined\")", "\\$#,0", "Revenue"),
    ("MRR Lost %", "DIVIDE([MRR Lost], [MRR Start])", "0.0%", "Revenue"),
    ("Revenue Lost", "CALCULATE(SUM(Customers[Total Revenue]), Customers[Churned] = 1)", "\\$#,0", "Revenue"),
    ("Revenue Lost %", "DIVIDE([Revenue Lost], SUM(Customers[Total Revenue]))", "0.0%", "Revenue"),
    ("Avg Tenure Churned", "CALCULATE(AVERAGE(Customers[Tenure in Months]), Customers[Churned] = 1)", "0.0", "Core"),
    ("Avg Tenure Stayed", "CALCULATE(AVERAGE(Customers[Tenure in Months]), Customers[Customer Status] = \"Stayed\")", "0.0", "Core"),
    ("High Risk Active", "CALCULATE(COUNTROWS(Customers), Customers[Contract] = \"Month-to-Month\", Customers[Internet Type] = \"Fiber Optic\", Customers[Premium Tech Support] = \"No\", Customers[Churned] = 0)", "#,0", "Risk"),
    ("High Risk MRR", "CALCULATE(SUM(Customers[Monthly Charge]), Customers[Contract] = \"Month-to-Month\", Customers[Internet Type] = \"Fiber Optic\", Customers[Premium Tech Support] = \"No\", Customers[Churned] = 0)", "\\$#,0", "Risk"),
    ("Churn Rate City", "IF([Customers] >= 30, [Churn Rate])", "0%", "Where"),
    ("Churn Rate Offer", "IF(NOT SELECTEDVALUE(Customers[Offer]) IN {\"No Offer\"}, [Churn Rate])", "0%", "Fix"),
    ("Churn Rate Top 5 Cities", "VAR r = [Churn Rate City] VAR rk = RANKX(FILTER(ALLSELECTED(Customers[City]), [Customers] >= 30), [Churn Rate City], r, DESC, Dense) RETURN IF(NOT ISBLANK(r) && rk <= 5, r)", "0%", "Where"),
    ("Bridge Value", "SWITCH(SELECTEDVALUE('MRR Bridge'[Sort]), 1, [MRR Start], 2, -[MRR Lost], 3, [MRR Joined])", "\\$#,0", "Revenue"),
    ("KPI Churn Rate", "FORMAT([Churn Rate], \"0.0%\")", "", "Text"),
    ("KPI MRR Lost", money("[MRR Lost]"), "", "Text"),
    ("KPI Revenue Lost", money("[Revenue Lost]"), "", "Text"),
    ("KPI Joined", "\"+\" & FORMAT([Joined], \"#,0\")", "", "Text"),
    ("Top City", f"MAXX({top1('Customers[City]')}, Customers[City])", "", "Text"),
    ("Top City Rate", "VAR c = [Top City] RETURN IF(NOT ISBLANK(c), FORMAT(CALCULATE([Churn Rate], Customers[City] = c), \"0%\"))", "", "Text"),
]
def bi(name, en, ar, folder):  # V2: English measure only (Arabic version dropped)
    measures.append((name, en, "", folder)); return
    measures.append((name + " AR", f"UNICHAR(8207) & ({ar}) & UNICHAR(8207)", "", folder))  # RLM marks: numbers at either end stay inside the right-to-left run
def city_note(catcol, txt_of, txt_left, txt_mostly):
    nc = "لم يغادر" if catcol.endswith("AR") else "Not churned"
    return (f'VAR c = [Top City] VAR cat = MAXX(TOPN(1, ADDCOLUMNS(FILTER(CALCULATETABLE(VALUES(Customers[{catcol}]), Customers[City] = c), '
            f'Customers[{catcol}] <> "{nc}"), "@n", CALCULATE([Churned Customers], Customers[City] = c)), [@n], DESC), Customers[{catcol}]) '
            f'RETURN IF(NOT ISBLANK(c), FORMAT(CALCULATE([Churned Customers], Customers[City] = c), "#,0") & "{txt_of}" & '
            f'FORMAT(CALCULATE([Customers], Customers[City] = c), "#,0") & "{txt_left}" & {txt_mostly}cat)')
bi("Text Customers Left", 'FORMAT([Churned Customers], "#,0") & " of " & FORMAT([Customers], "#,0") & " customers left"',
   'FORMAT([Churned Customers], "#,0") & " من " & FORMAT([Customers], "#,0") & " عميل غادروا"', "Text")
bi("Note MRR Lost", 'FORMAT([MRR Lost %], "0%") & " of starting MRR"', 'FORMAT([MRR Lost %], "0%") & " من الإيراد الشهري في البداية"', "Text")
bi("Note Revenue Lost", 'FORMAT([Revenue Lost %], "0.0%") & " of all revenue"', 'FORMAT([Revenue Lost %], "0.0%") & " من إجمالي الإيراد"', "Text")
bi("KPI Tenure", 'FORMAT([Avg Tenure Churned], "0") & " months"', 'FORMAT([Avg Tenure Churned], "0") & " شهراً"', "Text")
bi("Note Tenure", '"vs " & FORMAT([Avg Tenure Stayed], "0") & " for loyal customers"', '"مقابل " & FORMAT([Avg Tenure Stayed], "0") & " شهراً للعملاء الدائمين"', "Text")
bi("Note Joined", '"joined this quarter"', '"انضموا هذا الربع"', "Text")
bi("CTA Title", 'FORMAT([High Risk Active], "#,0") & " active high-risk customers"', 'FORMAT([High Risk Active], "#,0") & " عميلاً نشطاً عالي المخاطر"', "Text")
bi("CTA Note", '"Monthly · Fiber · no tech support · " & ' + money("[High Risk MRR]") + ' & "/mo"',
   '"شهري · ألياف · بلا دعم فني · " & ' + money("[High Risk MRR]") + ' & " شهرياً"', "Text")
bi("Top City Note", city_note("Churn Category", " of ", " left · mostly ", "LOWER("[:0] + ""), city_note("Churn Category AR", " من ", " غادروا · غالباً ", ""), "Text")
bi("Top City Label", '"Worst city: " & [Top City]', '"أسوأ مدينة: " & [Top City]', "Text")
bi("Title Where", f'VAR tp = {top1("Customers[Region]")} RETURN IF(COUNTROWS(tp) = 0, "Churn by region", MAXX(tp, Customers[Region]) & ": " & FORMAT(MAXX(tp, [@r]), "0%") & " churn")',
   f'VAR tp = {top1("Customers[Region AR]")} RETURN IF(COUNTROWS(tp) = 0, "الفقدان حسب المنطقة", FORMAT(MAXX(tp, [@r]), "0%") & " في " & MAXX(tp, Customers[Region AR]))', "Titles")
bi("Title When", 'FORMAT(CALCULATE([Churn Rate], Customers[Tenure Group] = "0-6"), "0%") & " of new customers leave within 6 months"',
   'FORMAT(CALCULATE([Churn Rate], Customers[Tenure Group] = "0-6"), "0%") & " من الجدد يغادرون خلال 6 أشهر"', "Titles")
bi("Note When", 'FORMAT(DIVIDE(CALCULATE([Churned Customers], Customers[Tenure in Months] <= 12), [Churned Customers]), "0%") & " of churners left in year 1"',
   'FORMAT(DIVIDE(CALCULATE([Churned Customers], Customers[Tenure in Months] <= 12), [Churned Customers]), "0%") & " من المغادرين غادروا في السنة الأولى"', "Titles")
why = ('VAR t = ADDCOLUMNS(FILTER(VALUES(Customers[Churn Category]), Customers[Churn Category] <> "Not churned"), "@n", [Churned Customers]) '
       'VAR tp = TOPN(1, t, [@n], DESC) VAR cat = MAXX(tp, Customers[Churn Category]) VAR pct = FORMAT(DIVIDE(MAXX(tp, [@n]), [Churned Customers]), "0%") ')
bi("Title Why", why + 'RETURN IF(ISBLANK(cat), "Why customers leave", pct & SWITCH(cat, "Competitor", " switch to a competitor", "Dissatisfaction", " leave dissatisfied", "Attitude", " cite staff attitude", "Price", " leave over price", " leave for other reasons"))',
   why + 'RETURN IF(ISBLANK(cat), "لماذا يغادر العملاء", pct & SWITCH(cat, "Competitor", " انتقلوا إلى منافس", "Dissatisfaction", " غادروا لعدم الرضا", "Attitude", " بسبب سلوك الموظفين", "Price", " بسبب السعر", " لأسباب أخرى"))', "Titles")
bi("Reason 1", reason(1, "Reason Short"), reason(1, "Reason AR"), "Titles")
bi("Reason 2", reason(2, "Reason Short"), reason(2, "Reason AR"), "Titles")
who = lambda c, n, txt, empty: (f'VAR t = ADDCOLUMNS(FILTER(SUMMARIZE(Customers, Customers[{c}], Customers[{n}]), [Customers] >= 30), "@r", [Churn Rate]) VAR tp = TOPN(1, t, [@r], DESC) ' +
                               (f'RETURN IF(COUNTROWS(t) = 0, "{empty}", MAXX(tp, Customers[{c}]) & " + " & MAXX(tp, Customers[{n}]) & {txt})' if c[-2:] != "AR" else
                                f'RETURN IF(COUNTROWS(t) = 0, "{empty}", FORMAT(MAXX(tp, [@r]), "0%") & " فقدان لدى " & MAXX(tp, Customers[{c}]) & " + " & MAXX(tp, Customers[{n}]))'))
bi("Title Who", who("Contract Short", "Internet Short", '": " & FORMAT(MAXX(tp, [@r]), "0%") & " churn"', "Churn by contract and internet"),
   who("Contract Short AR", "Internet Short AR", '""', "الفقدان حسب العقد والإنترنت"), "Titles")
bi("Title Cost", '"Churn erased " & FORMAT([MRR Lost %], "0%") & " of MRR"', '"الفقدان محا " & FORMAT([MRR Lost %], "0%") & " من الإيراد الشهري"', "Titles")
fix = lambda c: (f'VAR t = ADDCOLUMNS(FILTER(VALUES(Customers[{c}]), Customers[{c}] <> "{'بلا عرض' if c.endswith('AR') else 'No Offer'}" && [Customers] >= 20), "@r", [Churn Rate]) '
                 'VAR hi = TOPN(1, t, [@r], DESC) VAR lo = TOPN(1, t, [@r], ASC) ')
bi("Title Fix", fix("Offer") + 'RETURN IF(COUNTROWS(t) < 2, "Churn by last accepted offer", "Retire " & MAXX(hi, Customers[Offer]) & " (" & FORMAT(MAXX(hi, [@r]), "0%") & "), copy " & SUBSTITUTE(MAXX(lo, Customers[Offer]), "Offer ", "") & " (" & FORMAT(MAXX(lo, [@r]), "0%") & ")")',
   fix("Offer AR") + 'RETURN IF(COUNTROWS(t) < 2, "الفقدان حسب آخر عرض", FORMAT(MAXX(hi, [@r]), "0%") & " مع " & MAXX(hi, Customers[Offer AR]) & " مقابل " & FORMAT(MAXX(lo, [@r]), "0%") & " مع " & MAXX(lo, Customers[Offer AR]))', "Titles")
# fix the English city note helper (LOWER around the category)
for i, (n, e, f_, d) in enumerate(measures):
    if n == "Top City Note": measures[i] = (n, e.replace(' & cat)', ' & LOWER(cat))'), f_, d)

if False:
    measures.append(("SVG Test", '"data:image/svg+xml;utf8,<svg xmlns=\'http://www.w3.org/2000/svg\' width=\'276\' height=\'136\' viewBox=\'0 0 276 136\'><rect x=\'0\' y=\'0\' width=\'276\' height=\'136\' rx=\'20\' fill=\'%239400FF\'/><text x=\'20\' y=\'70\' font-family=\'Segoe UI\' font-size=\'20\' fill=\'white\'>41%25 test</text></svg>"', "", "SVG"))
t = ["table Customers", ""]
for name, expr, fmt, folder in measures:
    t += [f"\tmeasure '{name}' = {expr}"] + ([f"\t\tformatString: {fmt}"] if fmt else []) + [f"\t\tdisplayFolder: {folder}"] + (["\t\tdataCategory: ImageUrl"] if folder == "SVG" else []) + [""]
for name, dt, _, extra in cols:
    t += [f"\tcolumn '{name}'", f"\t\tdataType: {dt}", f"\t\t{extra}", f"\t\tsourceColumn: {name}", ""]
for name, dt, extra in added:
    t += [f"\tcolumn '{name}'", f"\t\tdataType: {dt}", f"\t\t{extra}", f"\t\tsourceColumn: {name}", ""]
t += ["\tpartition Customers = m", "\t\tmode: import", "\t\tsource ="] + ["\t\t\t\t" + l for l in m.split("\n")] + [""]
w(SM / "definition/tables/Customers.tmdl", "\n".join(t))

# Contract pills: an "All" bridge table (All row maps to every contract), English and Arabic labels
opts = [("Monthly", "شهري", "Month-to-Month"), ("1 yr", "سنة", "One Year"), ("2 yr", "سنتان", "Two Year")]
rows = [("All", "الكل", v, 0) for _, _, v in opts] + [(e, a, v, i + 1) for i, (e, a, v) in enumerate(opts)]
dax = ('DATATABLE("Option", STRING, "Contract", STRING, "Sort", INTEGER, {'
       + ", ".join("{" + f'"{e}", "{v}", {n}' + "}" for e, a, v, n in rows) + "})")
w(SM / "definition/tables/Contract Filter.tmdl", "\n".join(["table 'Contract Filter'", "",
    "\tcolumn Option", "\t\tdataType: string", "\t\tsummarizeBy: none", "\t\tsortByColumn: Sort", "\t\tsourceColumn: [Option]", "",
    "\tcolumn Contract", "\t\tdataType: string", "\t\tisHidden", "\t\tsummarizeBy: none", "\t\tsourceColumn: [Contract]", "",
    "\tcolumn Sort", "\t\tdataType: int64", "\t\tisHidden", "\t\tsummarizeBy: none", "\t\tsourceColumn: [Sort]", "",
    "\tpartition 'Contract Filter' = calculated", "\t\tmode: import", f"\t\tsource = {dax}", ""]))
w(SM / "definition/tables/MRR Bridge.tmdl", "\n".join(["table 'MRR Bridge'", "",
    "\tcolumn Step", "\t\tdataType: string", "\t\tsummarizeBy: none", "\t\tsortByColumn: Sort", "\t\tsourceColumn: [Step]", "",
    "\tcolumn Sort", "\t\tdataType: int64", "\t\tisHidden", "\t\tsummarizeBy: none", "\t\tsourceColumn: [Sort]", "",
    "\tpartition 'MRR Bridge' = calculated", "\t\tmode: import",
    '\t\tsource = DATATABLE("Step", STRING, "Sort", INTEGER, {{"Start", 1}, {"Churned", 2}, {"Joined", 3}})', ""]))
w(SM / "definition/relationships.tmdl",
  "relationship Customers_ContractFilter\n\tfromCardinality: many\n\ttoCardinality: many\n\tfromColumn: Customers.Contract\n\ttoColumn: 'Contract Filter'.Contract\n")

# ================================================================== report (PBIR)
D = RP / "definition"
w(RP / "definition.pbir", {"$schema": f"{SCH}/item/report/definitionProperties/1.0.0/schema.json",
                           "version": "4.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}})
theme = {
    "name": "Blue Orange Alert v3",
    "dataColors": [BLUE, ORANGE, BLUE_DEEP, "#64B5F6", BLUE_LIGHT, CORAL, BLUE_PALE, MUTED],
    "foreground": INK, "foregroundNeutralSecondary": MUTED, "background": WHITE,
    "backgroundLight": PALE, "tableAccent": VIO, "good": DEEP, "bad": ORANGE, "neutral": ICE,
    "textClasses": {"callout": {"fontSize": 20, "fontFace": "Segoe UI Semibold", "color": WHITE},
                    "title": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": INK},
                    "label": {"fontSize": 9, "fontFace": "Segoe UI", "color": MUTED}},
    "visualStyles": {"*": {"*": {"background": [{"show": False}], "border": [{"show": False}],
                                 "dropShadow": [{"show": False}], "visualHeader": [{"show": False}],
                                 "title": [{"show": False}]}}},
}
theme_name = "BlueOrangeV3.json"
BGN = {"en": "churn_background_v3_blue_orange.png"}
w(RP / f"StaticResources/RegisteredResources/{theme_name}", theme)
for k in BGN: shutil.copy(BG[k], RP / f"StaticResources/RegisteredResources/{BGN[k]}")
w(D / "version.json", {"$schema": f"{SCH}/item/report/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
w(D / "report.json", {
    "$schema": f"{SCH}/item/report/definition/report/1.2.0/schema.json",
    "themeCollection": {"customTheme": {"name": theme_name, "reportVersionAtImport": "5.61", "type": "RegisteredResources"}},
    "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources", "items":
        [{"name": theme_name, "path": theme_name, "type": "CustomTheme"}] + [{"name": n, "path": n, "type": "Image"} for n in BGN.values()]}],
    "layoutOptimization": "None",
    "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized"}})
PAGES = {"en": "overview"}
w(D / "pages/pages.json", {"$schema": f"{SCH}/item/report/definition/pagesMetadata/1.0.0/schema.json",
                           "pageOrder": [PAGES["en"]], "activePageName": PAGES["en"]})
L = lambda v: {"expr": {"Literal": {"Value": v}}}
LV = lambda v: {"Literal": {"Value": v}}
for lang, page in PAGES.items():
    w(D / f"pages/{page}/page.json", {
        "$schema": f"{SCH}/item/report/definition/page/1.3.0/schema.json",
        "name": page, "displayName": "Overview", "displayOption": "FitToPage", "height": 720, "width": 1280,
        "objects": {
            "background": [{"properties": {"image": {"image": {"name": L(f"'{BGN[lang]}'"),
                "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": BGN[lang]}}},
                "scaling": L("'Fit'")}}, "transparency": L("0D")}}],
            "outspace": [{"properties": {"color": {"solid": {"color": L(f"'{PALE}'")}}}}]}})

E = "Customers"
BLANK_HEADERS = {"Contract Short", "Internet Short", "Contract Short AR", "Internet Short AR"}
def col(prop, entity=E): return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}
def mea(prop): return {"Measure": {"Expression": {"SourceRef": {"Entity": E}}, "Property": prop}}
def proj(f):
    e = list(f.values())[0]; ent = e["Expression"]["SourceRef"]["Entity"]; p = e["Property"]
    d = {"field": f, "queryRef": f"{ent}.{p}", "nativeQueryRef": p}
    if p in BLANK_HEADERS: d["displayName"] = " "
    return d
color = lambda h: {"solid": {"color": L(f"'{h}'")}}
off = lambda: [{"properties": {"show": L("false")}}]
def sel(d): return {"selector": {"id": "default"}, **d}
FONT = {False: "'''Segoe UI'', wf_segoe-ui_normal, helvetica, arial, sans-serif'",
        True: "'''Segoe UI Bold'', wf_segoe-ui_bold, helvetica, arial, sans-serif'"}
def ramp_rule(measure, stops):  # conditional colour along churn rate; stops = [(value, hex), x3]
    (v0, c0), (v1, c1), (v2, c2) = stops
    return {"solid": {"color": {"expr": {"FillRule": {"Input": mea(measure), "FillRule": {"linearGradient3": {
        "min": {"color": LV(f"'{c0}'"), "value": LV(f"{v0}D")}, "mid": {"color": LV(f"'{c1}'"), "value": LV(f"{v1}D")},
        "max": {"color": LV(f"'{c2}'"), "value": LV(f"{v2}D")},
        "nullColoringStrategy": {"strategy": LV("'asZero'")}}}}}}}}
# below ~29% churn stays light blue (calm); from 30% the bar turns warm and reaches full orange at 50%
CHURN_STOPS = [(0.29, BLUE_LIGHT), (0.3, PEACH), (0.5, ORANGE)]
fill_by = lambda measure, stops=CHURN_STOPS: [{"properties": {"fill": ramp_rule(measure, stops)},
                                              "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}}]
labels = lambda fg=INK, size=8: [{"properties": {"show": L("true"), "color": color(fg), "fontSize": L(f"{size}D"), "labelPrecision": L("0D")}}]
cat_axis = lambda: [{"properties": {"show": L("true"), "showAxisTitle": L("false"), "gridlineShow": L("false"), "innerPadding": L("25L"),
                                    "preferredCategoryWidth": L("14D"), "labelColor": color(MUTED), "fontSize": L("8D")}}]
val_off = lambda: [{"properties": {"show": L("false"), "start": L("0D"), "gridlineShow": L("false")}}]


REPLACED = {"language_button"}   # V2: English only, native charts

def build_page(lang):
    ar = lang == "ar"; page = PAGES[lang]; z = [0]
    A = (lambda n: n + " AR") if ar else (lambda n: n)          # bilingual measure / column name
    def X(x, wd): return 1280 - x - wd if ar else x            # mirror boxes for right-to-left
    def visual(name, vtype, x, y, wd, ht, roles=None, objects=None, sort=None, container=None, link=None):
        if name in REPLACED: return
        z[0] += 1000
        v = {"visualType": vtype, "drillFilterOtherVisuals": True}
        if roles: v["query"] = {"queryState": {r: {"projections": [proj(f) for f in fs]} for r, fs in roles.items()}}
        if sort: v["query"]["sortDefinition"] = {"sort": [{"field": sort[0], "direction": sort[1]}], "isDefaultSort": False}
        if objects: v["objects"] = objects
        if container: v["visualContainerObjects"] = container
        w(D / f"pages/{page}/visuals/{name}/visual.json", {
            "$schema": f"{SCH}/item/report/definition/visualContainer/1.3.0/schema.json",
            "name": name, "position": {"x": X(x, wd), "y": y, "z": z[0], "height": ht, "width": wd, "tabOrder": z[0]}, "visual": v})
    def text(name, measure, x, y, wd, ht, size, fg, align="left", bold=False):
        if ar:   # Arabic glyphs are taller and wider: slightly smaller type, taller box
            align = {"left": "right", "right": "left"}.get(align, align)
            if size < 13: size = round(size * 0.94, 1); y -= 2; ht += 4
        visual(name, "cardVisual", x, y, wd, ht, {"Data": [mea(measure)]},
               objects={"outline": [sel({"properties": {"show": L("false")}})],
                        "divider": [sel({"properties": {"show": L("false")}})],
                        "fillCustom": [{"properties": {"show": L("false")}}],
                        "label": [sel({"properties": {"show": L("false")}})],
                        "padding": [sel({"properties": {"paddingIndividual": L("true"), "topMargin": L("0D"), "bottomMargin": L("0D"),
                                                        "leftMargin": L("0D"), "rightMargin": L("0D")}})],
                        "value": [sel({"properties": {"fontSize": L(f"{size}D"), "fontColor": color(fg), "fontFamily": L(FONT[bold]),
                                                      "horizontalAlignment": L(f"'{align}'"), "labelDisplayUnits": L("1D")}})]},
               container={"padding": [{"properties": {"top": L("0D"), "bottom": L("0D"), "left": L("0D"), "right": L("0D")}}]})

    # ---------------- header: contract pills, city dropdown, language button
    opt = "Option AR" if ar else "Option"
    visual("slicer_contract", "advancedSlicerVisual", 712, 15, 250, 34, {"Values": [col(opt, "Contract Filter")]},
           objects={"general": [{"properties": {"filter": {"filter": {"Version": 2, "From": [{"Name": "f", "Entity": "Contract Filter", "Type": 0}],
                        "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "f"}}, "Property": opt}}],
                                                        "Values": [[LV("'الكل'" if ar else "'All'")]]}}}]}}}}],
                    "selection": [{"properties": {"singleSelect": L("true"), "selectAllCheckboxEnabled": L("false"), "strictSingleSelect": L("true")}}],
                    "layout": [{"properties": {"rowCount": L("1L"), "columnCount": L("4L"), "cellPadding": L("3L")}}],
                    "shapeCustomRectangle": [sel({"properties": {"tileShape": L("'rectangleRoundedByPixel'"), "rectangleRoundedCurve": L("13L")}})],
                    "outline": [sel({"properties": {"show": L("true"), "lineColor": color(LINE)}}),
                                {"selector": {"id": "selection:selected"}, "properties": {"show": L("false")}}],
                    "fillCustom": [sel({"properties": {"show": L("true"), "fillColor": color(WHITE), "transparency": L("0D")}}),
                                   {"selector": {"id": "selection:selected"}, "properties": {"fillColor": color(VIO)}}],
                    "value": [sel({"properties": {"horizontalAlignment": L("'center'"), "fontSize": L("8D"), "fontColor": color(INK),
                                                  "fontFamily": L(FONT[True]), "labelDisplayUnits": L("1D")}}),
                              {"selector": {"id": "selection:selected"}, "properties": {"fontColor": color(WHITE)}}],
                    "padding": [sel({"properties": {"paddingSelection": L("'Custom'")}})]},
           sort=(col(opt, "Contract Filter"), "Descending" if ar else "Ascending"))
    visual("slicer_city", "slicer", 1172, 20, 80, 26, {"Values": [col("City")]},
           objects={"data": [{"properties": {"mode": L("'Dropdown'")}}], "header": off(),
                    "items": [{"properties": {"fontColor": color(INK), "textSize": L("8D"), "background": color(WHITE), "outline": L("'None'"),
                                              "fontFamily": L(FONT[True])}}],
                    "selection": [{"properties": {"selectAllCheckboxEnabled": L("true"), "singleSelect": L("false")}}]},
           container={"background": [{"properties": {"show": L("false")}}], "border": [{"properties": {"show": L("false")}}],
                      "padding": [{"properties": {"top": L("0D"), "bottom": L("0D"), "left": L("0D"), "right": L("0D")}}]})
    # transparent button over the inactive half of the English | العربية switch -> the other page
    bx = 1143 if ar else 1198
    visual("language_button", "actionButton", bx, 20, 56, 26,
           objects={"icon": [{"selector": {"id": st}, "properties": {"shapeType": L("'blank'")}} for st in ("default", "hover", "press", "selected")],
                    "fill": [{"selector": {"id": st}, "properties": {"show": L("false")}} for st in ("default", "hover", "press", "selected")],
                    "outline": [{"selector": {"id": st}, "properties": {"show": L("true"), "lineColor": color(PALE), "transparency": L("100D"), "weight": L("0D")}} for st in ("default", "hover", "press", "selected")],
                    "text": [{"selector": {"id": st}, "properties": {"show": L("false")}} for st in ("default", "hover", "press", "selected")]},
           container={"visualLink": [{"properties": {"show": L("true"), "type": L("'PageNavigation'"),
                                                     "navigationSection": L("'overview'"),
                                                     "tooltip": L("'English'" if ar else "'العربية'")}}],
                      "border": [{"properties": {"show": L("false")}}], "background": [{"properties": {"show": L("false")}}]})

    # ---------------- story panel
    visual("hero_ring", "donutChart", 84, 134, 192, 192, {"Y": [mea("Churned Customers"), mea("Retained Customers")]},
           objects={"legend": off(), "labels": off(),
                    "slices": [{"properties": {"innerRadiusRatio": L("80L")}}],
                    "dataPoint": [{"properties": {"fill": color(ORANGE)}, "selector": {"metadata": "Customers.Churned Customers"}},
                                  {"properties": {"fill": color("#2F5FA8")}, "selector": {"metadata": "Customers.Retained Customers"}}]})
    text("hero_rate", "KPI Churn Rate", 100, 202, 160, 40, 24, WHITE, "center", True)
    text("hero_left", A("Text Customers Left"), 36, 324, 288, 22, 9, WHITE, "center", True)
    stats = [("KPI MRR Lost", A("Note MRR Lost")), ("KPI Revenue Lost", A("Note Revenue Lost")),
             (A("KPI Tenure"), A("Note Tenure")), ("KPI Joined", A("Note Joined"))]
    for i, (k, n) in enumerate(stats):
        y = 366 + i * 58
        text(f"hero_stat_{i+1}", k, 168, y + 6, 144, 26, 13.5, WHITE, "right", True)
        text(f"hero_note_{i+1}", n, 52, y + 29, 260, 18, 7, "#BBD9F7")
    text("hero_cta_title", A("CTA Title"), 52, 640, 268, 20, 9, WHITE, bold=True)
    text("hero_cta_note", A("CTA Note"), 52, 659, 268, 18, 7, "#CFE3F8")

    # ---------------- 01 WHERE: churn by region + highest-churn cities + top-city callout
    text("where_title", A("Title Where"), 402, 111, 214, 20, 9.5, INK, bold=True)
    region = "Region AR" if ar else "Region"
    wide_axis = [{"properties": {**cat_axis()[0]["properties"], "maxMarginFactor": L("45L")}}]
    visual("where_regions", "clusteredBarChart", 360, 156, 256, 284, {"Category": [col(region)], "Y": [mea("Churn Rate")]},
           objects={"dataPoint": fill_by("Churn Rate", [(0.3, BLUE_LIGHT), (0.31, PEACH), (0.4, ORANGE)]), "labels": labels(INK, 8),
                    "valueAxis": val_off(), "categoryAxis": wide_axis},
           sort=(mea("Churn Rate"), "Descending"))
    visual("where_cities", "clusteredBarChart", 360, 468, 256, 154, {"Category": [col("City")], "Y": [mea("Churn Rate Top 5 Cities")]},
           objects={"dataPoint": fill_by("Churn Rate Top 5 Cities"), "labels": labels(INK, 8), "valueAxis": val_off(), "categoryAxis": wide_axis},
           sort=(mea("Churn Rate Top 5 Cities"), "Descending"))
    text("where_city_name", A("Top City Label"), 380, 636, 170, 20, 9, DEEP, bold=True)
    text("where_city_note", A("Top City Note"), 380, 655, 180, 18, 7, MUTED)
    text("where_city_rate", "Top City Rate", 520, 638, 80, 30, 15, ORANGE, "right", True)

    # ---------------- bento cards
    def card_title(name, measure, b, wd=None):
        text(name, measure, b[0] + 50, b[1] + 30, wd or b[2] - 58, 23, 9.5, INK, bold=True)
    TEN, WHY, WHO, COST, FIX = (640, 80, 616, 196), (640, 292, 300, 196), (956, 292, 300, 196), (640, 504, 300, 192), (956, 504, 300, 192)
    card_title("when_title", A("Title When"), TEN, 380)
    text("when_note", A("Note When"), 1000, 114, 236, 18, 8, ORANGE, "right", True)
    visual("when_columns", "clusteredColumnChart", 652, 134, 592, 138, {"Category": [col("Tenure Group")], "Y": [mea("Churn Rate")]},
           objects={"dataPoint": fill_by("Churn Rate"), "labels": labels(INK, 8), "valueAxis": val_off(), "categoryAxis": cat_axis()},
           sort=(col("Tenure Group"), "Descending" if ar else "Ascending"))   # Arabic reads right-to-left: newest customers on the right

    card_title("why_title", A("Title Why"), WHY)
    catc = "Churn Category AR" if ar else "Churn Category"
    cat_colors = {"Competitor": ORANGE, "Dissatisfaction": BLUE_DEEP, "Attitude": "#1565C0", "Price": BLUE, "Other": "#64B5F6"}
    visual("why_treemap", "treemap", 654, 342, 272, 136, {"Group": [col(catc)], "Values": [mea("Churned Customers")]},
           objects={"legend": off(),
                    "labels": [{"properties": {"show": L("true"), "color": color(WHITE), "fontSize": L("8D")}}],
                    "categoryLabels": [{"properties": {"show": L("true"), "color": color(WHITE), "fontSize": L("9D")}}],
                    "dataPoint": [{"properties": {"fill": color(c)}, "selector": {"data": [{"scopeId": {"Comparison": {
                        "ComparisonKind": 0, "Left": col(catc), "Right": LV(f"'{CAT_AR[k] if ar else k}'")}}}]}} for k, c in cat_colors.items()]},
           sort=(mea("Churned Customers"), "Descending"))
    # top two reasons, written inside the largest (competitor) block as in the design
    rx = 802 if ar else 660   # treemap keeps its largest block on the left in both languages
    text("why_reason_1", A("Reason 1"), rx, 380, 118, 14, 6.5, WHITE)
    text("why_reason_2", A("Reason 2"), rx, 393, 118, 14, 6.5, WHITE)

    card_title("who_title", A("Title Who"), WHO)
    cs, ns = ("Contract Short AR", "Internet Short AR") if ar else ("Contract Short", "Internet Short")
    visual("who_heatmap", "pivotTable", 966, 342, 280, 136, {"Rows": [col(cs)], "Columns": [col(ns)], "Values": [mea("Churn Rate")]},
           objects={"values": [{"properties": {"backColor": ramp_rule("Churn Rate", [(0.29, BLUE_PALE), (0.3, PEACH), (0.5, ORANGE)]),
                                               "fontColor": ramp_rule("Churn Rate", [(0, DEEP), (0.39, DEEP), (0.4, WHITE)])},
                                "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": "Customers.Churn Rate"}},
                               {"properties": {"fontSize": L("8D"), "fontFamily": L(FONT[True])}}],
                    "columnHeaders": [{"properties": {"fontColor": color(MUTED), "fontSize": L("8D"), "backColor": color(WHITE), "alignment": L("'Center'")}}],
                    "rowHeaders": [{"properties": {"fontColor": color(INK), "fontSize": L("8D"), "backColor": color(WHITE)}}],
                    "columnWidth": [{"properties": {"value": L("44D")}, "selector": {"metadata": "Customers.Churn Rate"}}],
                    "general": [{"properties": {"layout": L("'Compact'")}}],
                    "subTotals": [{"properties": {"rowSubtotals": L("false"), "columnSubtotals": L("false")}}],
                    "grid": [{"properties": {"gridVertical": L("true"), "gridVerticalColor": color(WHITE), "gridVerticalWeight": L("3D"),
                                             "gridHorizontal": L("true"), "gridHorizontalColor": color(WHITE), "gridHorizontalWeight": L("3D"),
                                             "rowPadding": L("4D"), "outlineColor": color(WHITE)}}],
                    "columnFormatting": [{"properties": {"alignment": L("'Center'")}, "selector": {"metadata": "Customers.Churn Rate"}}]})

    card_title("cost_title", A("Title Cost"), COST)
    step = "Step AR" if ar else "Step"
    visual("cost_waterfall", "waterfallChart", 652, 552, 276, 136, {"Category": [col(step, "MRR Bridge")], "Y": [mea("Bridge Value")]},
           objects={"sentimentColors": [{"properties": {"increaseFill": color(BLUE_LIGHT), "decreaseFill": color(ORANGE), "totalFill": color(DEEP)}}],
                    "labels": [{"properties": {"show": L("true"), "color": color(INK), "fontSize": L("8D"), "labelDisplayUnits": L("1000D"), "labelPrecision": L("0D")}}],
                    "valueAxis": [{"properties": {"show": L("false"), "gridlineShow": L("false")}}],
                    "categoryAxis": cat_axis(), "legend": off()},
           sort=(col(step, "MRR Bridge"), "Ascending"))

    card_title("fix_title", A("Title Fix"), FIX)
    visual("fix_offers", "clusteredBarChart", 966, 540, 280, 154, {"Category": [col("Offer AR" if ar else "Offer")], "Y": [mea("Churn Rate Offer")]},
           objects={"dataPoint": fill_by("Churn Rate Offer"), "labels": labels(INK, 8), "valueAxis": val_off(),
                    "categoryAxis": [{"properties": {**{k: v for k, v in cat_axis()[0]["properties"].items() if k != "preferredCategoryWidth"},
                                                     "innerPadding": L("30L"), "fontSize": L("7D")}}]},   # 6 thin bars, close to the lollipop in the design
           sort=(mea("Churn Rate Offer"), "Descending"))



for lang in PAGES: build_page(lang)
print("PBIP written to", OUT)


