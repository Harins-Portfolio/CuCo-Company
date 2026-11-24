"""Build the CuCo Business Hub workbook (CRM + Projects + Tasks + Money + Dashboard)."""
import sys
from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter as L

OUT = sys.argv[1]
FIRST, LAST = 5, 504  # data rows
FONT = "Arial"

# ---------- palette ----------
NAVY = "1F2A44"
ACCENT = "E4572E"   # CuCo-ish warm accent
INPUT_FILL = PatternFill("solid", fgColor="FFFFFF")
CALC_FILL = PatternFill("solid", fgColor="EEF1F5")
HEAD_FILL = PatternFill("solid", fgColor=NAVY)
CARD_FILL = PatternFill("solid", fgColor="F7F8FA")
RED = PatternFill("solid", fgColor="F8D7DA")
AMBER = PatternFill("solid", fgColor="FFF3CD")
GREEN = PatternFill("solid", fgColor="D4EDDA")
GREY = PatternFill("solid", fgColor="E2E3E5")
thin = Side(style="thin", color="D0D5DD")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)

CUR = '$#,##0;($#,##0);"-"'
DATE = "mmm d, yyyy"
PCT = "0%"

wb = Workbook()


def f(size=10, bold=False, color="000000", italic=False):
    return Font(name=FONT, size=size, bold=bold, color=color, italic=italic)


def title(ws, text, sub):
    ws["A1"] = text
    ws["A1"].font = f(16, True, NAVY)
    ws["A2"] = sub
    ws["A2"].font = f(10, False, "555555", italic=True)
    ws.row_dimensions[1].height = 26


def table(ws, cols, examples=()):
    """cols: list of (header, width, kind, fmt) kind: 'in' | 'calc'."""
    for i, (h, w, kind, fmt) in enumerate(cols, 1):
        c = ws.cell(row=4, column=i, value=h)
        c.font = f(10, True, "FFFFFF")
        c.fill = HEAD_FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
        c.border = BOX
        ws.column_dimensions[L(i)].width = w
    ws.row_dimensions[4].height = 32
    for r in range(FIRST, LAST + 1):
        for i, (h, w, kind, fmt) in enumerate(cols, 1):
            c = ws.cell(row=r, column=i)
            c.font = f()
            c.border = BOX
            c.fill = CALC_FILL if kind == "calc" else INPUT_FILL
            if fmt:
                c.number_format = fmt
    for r_off, row in enumerate(examples):
        for i, v in enumerate(row, 1):
            if v is not None:
                ws.cell(row=FIRST + r_off, column=i, value=v)
    ws.freeze_panes = "B5"
    ws.auto_filter.ref = f"A4:{L(len(cols))}{LAST}"


def formula_col(ws, col, template):
    for r in range(FIRST, LAST + 1):
        ws[f"{col}{r}"] = template.replace("{r}", str(r))


def dropdown(ws, col, source):
    dv = DataValidation(type="list", formula1=source, allow_blank=True, showDropDown=False)
    dv.error = "Please pick a value from the list (edit the list on the Lists tab)."
    dv.errorTitle = "Pick from the list"
    dv.errorStyle = "warning"
    ws.add_data_validation(dv)
    dv.add(f"{col}{FIRST}:{col}{LAST}")


def flag_colors(ws, col, rules):
    rng = f"{col}{FIRST}:{col}{LAST}"
    for text, fill in rules:
        ws.conditional_formatting.add(
            rng, FormulaRule(formula=[f'${col}{FIRST}="{text}"'], fill=fill, font=Font(name=FONT, bold=True)))


# ======================================================================
# Lists
# ======================================================================
lists = wb.active
lists.title = "Lists"
LISTS = {
    "A": ("Services", ["Branding", "Website development", "Digital experiences", "Marketing strategy",
                       "Social media", "Content & creative", "Paid advertising", "SEO", "Government contract", "Other"]),
    "B": ("Client status", ["Active", "Paused", "Past"]),
    "C": ("Lead source", ["Referral", "Website", "Instagram", "LinkedIn", "Event / networking",
                          "Government bid", "Existing client", "Cold outreach", "Other"]),
    "D": ("Project status", ["Not started", "In progress", "Waiting on client", "In review", "On hold", "Done"]),
    "E": ("Task status", ["To do", "Doing", "Waiting", "Done"]),
    "F": ("Priority", ["High", "Medium", "Low"]),
    "G": ("Lead stage", ["New", "Contacted", "Meeting", "Proposal sent", "Negotiation", "Won", "Lost"]),
    "H": ("Win chance", [0.10, 0.20, 0.40, 0.60, 0.80, 1.00, 0.00]),
    "I": ("Task category", ["Client work", "Sales & follow-up", "Admin", "Finance", "Marketing CuCo", "Personal"]),
    "J": ("Team", ["Owner", "Team member A", "Team member B", "Freelancer A", "Freelancer B", "Intern"]),
    "K": ("Expense category", ["Software & subscriptions", "Freelancers", "Advertising", "Office & rent",
                               "Equipment", "Travel & meals", "Taxes & fees", "Other"]),
}
for col, (head, items) in LISTS.items():
    c = lists[f"{col}1"]
    c.value = head
    c.font = f(10, True, "FFFFFF")
    c.fill = HEAD_FILL
    lists.column_dimensions[col].width = 24
    for i, v in enumerate(items, 2):
        cell = lists[f"{col}{i}"]
        cell.value = v
        cell.font = f(color="0000FF")
        if col == "H":
            cell.number_format = PCT
lists["M1"] = "How to edit"
lists["M1"].font = f(10, True, NAVY)
lists["M2"] = ("Rename the Team names to real people, and change any list item to match how CuCo works. "
               "Keep each list the same length or add items directly below the last one (dropdowns read up to row 20). "
               "Win chance (column H) sets how much each lead stage counts in the weighted pipeline.")
lists["M2"].font = f()
lists["M2"].alignment = Alignment(wrap_text=True, vertical="top")
lists.column_dimensions["M"].width = 60
lists.row_dimensions[2].height = 75


def src(col, n=20):
    return f"=Lists!${col}$2:${col}${n}"


# exact-length sources so dropdowns don't show empty choices
def src_exact(col):
    return f"=Lists!${col}$2:${col}${len(LISTS[col][1]) + 1}"


# ======================================================================
# Clients
# ======================================================================
cl = wb.create_sheet("Clients")
title(cl, "Clients", "One row per client company. White cells: type here. Grey cells: calculated automatically.")
table(cl, [
    ("Company", 28, "in", None),
    ("Contact name", 20, "in", None),
    ("Email", 26, "in", None),
    ("Phone", 15, "in", None),
    ("Main service", 20, "in", None),
    ("Status", 11, "in", None),
    ("Client since", 14, "in", DATE),
    ("Total invoiced ($)", 14, "calc", CUR),
    ("Paid ($)", 13, "calc", CUR),
    ("Owed to CuCo ($)", 14, "calc", CUR),
    ("Open projects", 10, "calc", "0"),
    ("Notes", 40, "in", None),
], examples=[
    ("EXAMPLE Sunrise Bakery", "Ana Example", "ana@example.com", "305-000-0001", "Branding", "Active",
     date(2025, 3, 10), None, None, None, None, "EXAMPLE row - delete when you add real clients"),
    ("EXAMPLE Bayside Dental", "Luis Example", "luis@example.com", "305-000-0002", "Website development", "Active",
     date(2026, 6, 2), None, None, None, None, "EXAMPLE row - delete"),
    ("EXAMPLE Coral Tennis Club", "Kim Example", "kim@example.com", "305-000-0003", "Social media", "Paused",
     date(2024, 9, 15), None, None, None, None, "EXAMPLE row - delete"),
])
dropdown(cl, "E", src_exact("A"))
dropdown(cl, "F", src_exact("B"))
formula_col(cl, "H", '=IF($A{r}="","",SUMIFS(Invoices!$D$5:$D$504,Invoices!$B$5:$B$504,$A{r}))')
formula_col(cl, "I", '=IF($A{r}="","",SUMIFS(Invoices!$D$5:$D$504,Invoices!$B$5:$B$504,$A{r},Invoices!$H$5:$H$504,"Paid"))')
formula_col(cl, "J", '=IF($A{r}="","",H{r}-I{r})')
formula_col(cl, "K", '=IF($A{r}="","",COUNTIFS(Projects!$B$5:$B$504,$A{r},Projects!$G$5:$G$504,"<>Done"))')
flag_colors(cl, "F", [("Active", GREEN), ("Paused", AMBER), ("Past", GREY)])

# ======================================================================
# Leads (sales pipeline)
# ======================================================================
ld = wb.create_sheet("Leads")
title(ld, "Leads & Sales Pipeline",
      "Every potential client or bid. Set a Next follow-up date so nothing is forgotten. Move the Stage as it progresses.")
table(ld, [
    ("Lead (company or person)", 28, "in", None),
    ("Contact name", 18, "in", None),
    ("Email / phone", 24, "in", None),
    ("Source", 16, "in", None),
    ("Service wanted", 20, "in", None),
    ("Estimated value ($)", 13, "in", CUR),
    ("Stage", 15, "in", None),
    ("Win chance", 9, "calc", PCT),
    ("Weighted value ($)", 13, "calc", CUR),
    ("Next follow-up", 14, "in", DATE),
    ("Follow-up alert", 13, "calc", None),
    ("Who follows up", 15, "in", None),
    ("Date added", 13, "in", DATE),
    ("Notes", 40, "in", None),
], examples=[
    ("EXAMPLE Palm Realty Group", "Sam Example", "sam@example.com", "Referral", "Website development", 12000,
     "Proposal sent", None, None, date(2026, 11, 19), None, "Owner", date(2026, 10, 28), "EXAMPLE row - delete"),
    ("EXAMPLE City Library RFQ", "", "", "Government bid", "Marketing strategy", 30000,
     "New", None, None, date(2026, 11, 24), None, "Owner", date(2026, 11, 15), "EXAMPLE row - delete"),
    ("EXAMPLE Fresh Eats Cafe", "Jo Example", "305-000-0004", "Instagram", "Social media", 3600,
     "Meeting", None, None, date(2026, 12, 3), None, "Team member A", date(2026, 11, 10), "EXAMPLE row - delete"),
    ("EXAMPLE Harbor Law", "Pat Example", "pat@example.com", "Website", "Branding", 8000,
     "Won", None, None, None, None, "Owner", date(2026, 9, 1), "EXAMPLE row - delete"),
    ("EXAMPLE Gym Nine", "Lee Example", "lee@example.com", "Cold outreach", "Paid advertising", 5000,
     "Lost", None, None, None, None, "Owner", date(2026, 8, 20), "EXAMPLE row - delete"),
])
dropdown(ld, "D", src_exact("C"))
dropdown(ld, "E", src_exact("A"))
dropdown(ld, "G", src_exact("G"))
dropdown(ld, "L", src_exact("J"))
formula_col(ld, "H", '=IF(OR($A{r}="",$G{r}=""),"",IFERROR(INDEX(Lists!$H$2:$H$8,MATCH($G{r},Lists!$G$2:$G$8,0)),""))')
formula_col(ld, "I", '=IF(OR($H{r}="",$F{r}=""),"",$F{r}*$H{r})')
formula_col(ld, "K", '=IF(OR($A{r}="",$G{r}="Won",$G{r}="Lost"),"",IF($J{r}="","No date set",'
                     'IF($J{r}<TODAY(),"Overdue",IF($J{r}=TODAY(),"Today",IF($J{r}<=TODAY()+7,"This week","Later")))))')
flag_colors(ld, "K", [("Overdue", RED), ("Today", AMBER), ("No date set", AMBER), ("This week", GREEN)])
flag_colors(ld, "G", [("Won", GREEN), ("Lost", GREY)])

# ======================================================================
# Projects
# ======================================================================
pj = wb.create_sheet("Projects")
title(pj, "Projects", "Every client job. Give each project a unique name - Tasks and Invoices link to it.")
table(pj, [
    ("Project name (unique)", 30, "in", None),
    ("Client", 26, "in", None),
    ("Service", 20, "in", None),
    ("Lead person", 15, "in", None),
    ("Start date", 13, "in", DATE),
    ("Deadline", 13, "in", DATE),
    ("Status", 16, "in", None),
    ("Fee ($)", 12, "in", CUR),
    ("Days left", 9, "calc", "0"),
    ("Health", 12, "calc", None),
    ("Open tasks", 9, "calc", "0"),
    ("Notes", 40, "in", None),
], examples=[
    ("EXAMPLE Sunrise rebrand", "EXAMPLE Sunrise Bakery", "Branding", "Owner", date(2026, 10, 1),
     date(2026, 11, 28), "In progress", 6500, None, None, None, "EXAMPLE row - delete"),
    ("EXAMPLE Bayside new website", "EXAMPLE Bayside Dental", "Website development", "Team member A",
     date(2026, 9, 15), date(2026, 11, 18), "Waiting on client", 9800, None, None, None, "EXAMPLE row - delete"),
    ("EXAMPLE Bayside SEO setup", "EXAMPLE Bayside Dental", "SEO", "Team member B",
     date(2026, 11, 20), date(2027, 1, 15), "Not started", 2400, None, None, None, "EXAMPLE row - delete"),
])
dropdown(pj, "B", "=Clients!$A$5:$A$504")
dropdown(pj, "C", src_exact("A"))
dropdown(pj, "D", src_exact("J"))
dropdown(pj, "G", src_exact("D"))
formula_col(pj, "I", '=IF(OR($A{r}="",$F{r}="",$G{r}="Done"),"",$F{r}-TODAY())')
formula_col(pj, "J", '=IF($A{r}="","",IF($G{r}="Done","Done",IF($G{r}="On hold","On hold",IF($F{r}="","No deadline",'
                     'IF($F{r}<TODAY(),"Overdue",IF($F{r}-TODAY()<=7,"Due soon","On track"))))))')
formula_col(pj, "K", '=IF($A{r}="","",COUNTIFS(Tasks!$B$5:$B$504,$A{r},Tasks!$H$5:$H$504,"<>Done"))')
flag_colors(pj, "J", [("Overdue", RED), ("Due soon", AMBER), ("On track", GREEN), ("Done", GREY), ("On hold", GREY)])

# ======================================================================
# Tasks
# ======================================================================
tk = wb.create_sheet("Tasks")
title(tk, "Tasks", "Everything that needs doing - client work, sales, admin. Filter by 'Due alert' or 'Assigned to' using the header arrows.")
table(tk, [
    ("Task", 40, "in", None),
    ("Project (optional)", 28, "in", None),
    ("Client", 24, "calc", None),
    ("Category", 18, "in", None),
    ("Assigned to", 15, "in", None),
    ("Priority", 10, "in", None),
    ("Due date", 13, "in", DATE),
    ("Status", 11, "in", None),
    ("Est. hours", 9, "in", "0.0"),
    ("Due alert", 12, "calc", None),
    ("Notes", 36, "in", None),
], examples=[
    ("EXAMPLE Send logo concepts to client", "EXAMPLE Sunrise rebrand", None, "Client work", "Owner", "High",
     date(2026, 11, 20), "Doing", 3, None, "EXAMPLE row - delete"),
    ("EXAMPLE Chase website copy from client", "EXAMPLE Bayside new website", None, "Client work", "Team member A",
     "High", date(2026, 11, 21), "Waiting", 0.5, None, "EXAMPLE row - delete"),
    ("EXAMPLE Follow up on Palm Realty proposal", "", None, "Sales & follow-up", "Owner", "High",
     date(2026, 11, 24), "To do", 0.5, None, "EXAMPLE row - delete"),
    ("EXAMPLE Send November invoices", "", None, "Finance", "Owner", "Medium",
     date(2026, 11, 30), "To do", 1, None, "EXAMPLE row - delete"),
    ("EXAMPLE Keyword research", "EXAMPLE Bayside SEO setup", None, "Client work", "Team member B", "Medium",
     date(2026, 12, 5), "To do", 4, None, "EXAMPLE row - delete"),
    ("EXAMPLE Post CuCo case study on LinkedIn", "", None, "Marketing CuCo", "Intern", "Low",
     date(2026, 12, 10), "To do", 2, None, "EXAMPLE row - delete"),
    ("EXAMPLE Final brand guidelines PDF", "EXAMPLE Sunrise rebrand", None, "Client work", "Owner", "Medium",
     date(2026, 11, 14), "Done", 4, None, "EXAMPLE row - delete"),
])
dropdown(tk, "B", "=Projects!$A$5:$A$504")
dropdown(tk, "D", src_exact("I"))
dropdown(tk, "E", src_exact("J"))
dropdown(tk, "F", src_exact("F"))
dropdown(tk, "H", src_exact("E"))
formula_col(tk, "C", '=IF($B{r}="","",IFERROR(INDEX(Projects!$B$5:$B$504,MATCH($B{r},Projects!$A$5:$A$504,0)),""))')
formula_col(tk, "J", '=IF(OR($A{r}="",$H{r}="Done"),"",IF($G{r}="","No date",IF($G{r}<TODAY(),"Overdue",'
                     'IF($G{r}=TODAY(),"Today",IF($G{r}<=TODAY()+7,"This week","Later")))))')
flag_colors(tk, "J", [("Overdue", RED), ("Today", AMBER), ("This week", GREEN)])
flag_colors(tk, "F", [("High", RED)])
# grey out finished tasks
tk.conditional_formatting.add(f"A{FIRST}:K{LAST}", FormulaRule(
    formula=[f'$H{FIRST}="Done"'], font=Font(name=FONT, color="999999", strike=True)))

# ======================================================================
# Invoices
# ======================================================================
iv = wb.create_sheet("Invoices")
title(iv, "Invoices", "Every invoice sent. Fill in 'Paid date' when the money arrives - status updates itself.")
table(iv, [
    ("Invoice #", 12, "in", None),
    ("Client", 26, "in", None),
    ("Project (optional)", 28, "in", None),
    ("Amount ($)", 13, "in", CUR),
    ("Issue date", 13, "in", DATE),
    ("Due date", 13, "in", DATE),
    ("Paid date", 13, "in", DATE),
    ("Status", 11, "calc", None),
    ("Days overdue", 10, "calc", "0"),
    ("Notes", 36, "in", None),
], examples=[
    ("EX-1001", "EXAMPLE Sunrise Bakery", "EXAMPLE Sunrise rebrand", 3250, date(2026, 10, 1),
     date(2026, 10, 31), date(2026, 10, 25), None, None, "EXAMPLE row - delete (50% deposit)"),
    ("EX-1002", "EXAMPLE Bayside Dental", "EXAMPLE Bayside new website", 4900, date(2026, 9, 15),
     date(2026, 10, 15), date(2026, 10, 20), None, None, "EXAMPLE row - delete"),
    ("EX-1003", "EXAMPLE Bayside Dental", "EXAMPLE Bayside new website", 4900, date(2026, 10, 20),
     date(2026, 11, 19), None, None, None, "EXAMPLE row - delete"),
    ("EX-1004", "EXAMPLE Sunrise Bakery", "EXAMPLE Sunrise rebrand", 3250, date(2026, 11, 15),
     date(2026, 12, 15), None, None, None, "EXAMPLE row - delete"),
    ("EX-1005", "EXAMPLE Harbor Law", "", 8000, date(2026, 11, 2),
     date(2026, 11, 16), date(2026, 11, 12), None, None, "EXAMPLE row - delete"),
])
dropdown(iv, "B", "=Clients!$A$5:$A$504")
dropdown(iv, "C", "=Projects!$A$5:$A$504")
formula_col(iv, "H", '=IF($D{r}="","",IF($G{r}<>"","Paid",IF($F{r}="","Unpaid",IF($F{r}<TODAY(),"Overdue","Unpaid"))))')
formula_col(iv, "I", '=IF($H{r}="Overdue",TODAY()-$F{r},"")')
flag_colors(iv, "H", [("Overdue", RED), ("Unpaid", AMBER), ("Paid", GREEN)])

# ======================================================================
# Expenses
# ======================================================================
ex = wb.create_sheet("Expenses")
title(ex, "Expenses", "Business costs - subscriptions, freelancers, ads. Used for monthly profit on the Dashboard.")
table(ex, [
    ("Date", 13, "in", DATE),
    ("Category", 24, "in", None),
    ("Description", 34, "in", None),
    ("Amount ($)", 13, "in", CUR),
    ("Monthly recurring?", 11, "in", None),
    ("Notes", 36, "in", None),
], examples=[
    (date(2026, 11, 1), "Software & subscriptions", "EXAMPLE Design software", 60, "Yes", "EXAMPLE row - delete"),
    (date(2026, 11, 5), "Freelancers", "EXAMPLE Copywriter - Sunrise", 450, "No", "EXAMPLE row - delete"),
    (date(2026, 10, 3), "Advertising", "EXAMPLE CuCo Instagram ads", 200, "No", "EXAMPLE row - delete"),
])
lists["L1"] = "Yes/No"
lists["L1"].font = f(10, True, "FFFFFF")
lists["L1"].fill = HEAD_FILL
lists["L2"], lists["L3"] = "Yes", "No"
dropdown(ex, "B", src_exact("K"))
dropdown(ex, "E", "=Lists!$L$2:$L$3")

# ======================================================================
# Dashboard
# ======================================================================
db = wb.create_sheet("Dashboard", 0)
db.sheet_view.showGridLines = False
db.column_dimensions["A"].width = 2
for col, w in zip("BCDEFGHIJK", [30, 15, 3, 30, 15, 3, 24, 13, 13, 13]):
    db.column_dimensions[col].width = w

db["B1"] = "CuCo Business Dashboard"
db["B1"].font = f(20, True, NAVY)
db.row_dimensions[1].height = 32
db["B2"] = "Everything on this page updates by itself from the other tabs. Nothing to type here."
db["B2"].font = f(10, False, "555555", italic=True)
db["H2"] = "Today:"
db["H2"].font = f(10, True)
db["H2"].alignment = Alignment(horizontal="right")
db["I2"] = "=TODAY()"
db["I2"].number_format = DATE
db["I2"].font = f(10, True)

# Headline
db["B4"] = "Things that need attention now"
db["B4"].font = f(12, True, "FFFFFF")
db["B4"].fill = PatternFill("solid", fgColor=ACCENT)
db.merge_cells("B4:E4")
db["F4"] = ('=COUNTIF(Tasks!$J$5:$J$504,"Overdue")+COUNTIF(Leads!$K$5:$K$504,"Overdue")'
            '+COUNTIF(Invoices!$H$5:$H$504,"Overdue")+COUNTIF(Projects!$J$5:$J$504,"Overdue")')
db["F4"].font = f(16, True, "FFFFFF")
db["F4"].fill = PatternFill("solid", fgColor=ACCENT)
db["F4"].alignment = Alignment(horizontal="center", vertical="center")
db.row_dimensions[4].height = 28
db["H4"] = "Counts overdue tasks + overdue follow-ups + overdue invoices + overdue projects"
db["H4"].font = f(9, False, "555555", italic=True)

MONTH_START = "DATE(YEAR(TODAY()),MONTH(TODAY()),1)"
NEXT_MONTH = "DATE(YEAR(TODAY()),MONTH(TODAY())+1,1)"
YEAR_START = "DATE(YEAR(TODAY()),1,1)"
NEXT_YEAR = "DATE(YEAR(TODAY())+1,1,1)"


def card(col_label, col_val, start_row, heading, rows):
    h = db[f"{col_label}{start_row}"]
    h.value = heading
    h.font = f(11, True, "FFFFFF")
    h.fill = HEAD_FILL
    db[f"{col_val}{start_row}"].fill = HEAD_FILL
    for i, (label, formula, fmt) in enumerate(rows, start_row + 1):
        a = db[f"{col_label}{i}"]
        b = db[f"{col_val}{i}"]
        a.value, b.value = label, formula
        a.font, b.font = f(10), f(11, True, NAVY)
        a.fill = b.fill = CARD_FILL
        a.border = b.border = Border(bottom=thin)
        b.number_format = fmt
        b.alignment = Alignment(horizontal="right")


card("B", "C", 6, "MONEY", [
    ("Cash collected this month", f'=SUMIFS(Invoices!$D$5:$D$504,Invoices!$G$5:$G$504,">="&{MONTH_START},Invoices!$G$5:$G$504,"<"&{NEXT_MONTH})', CUR),
    ("Expenses this month", f'=SUMIFS(Expenses!$D$5:$D$504,Expenses!$A$5:$A$504,">="&{MONTH_START},Expenses!$A$5:$A$504,"<"&{NEXT_MONTH})', CUR),
    ("Profit this month", "=C7-C8", CUR),
    ("Cash collected this year", f'=SUMIFS(Invoices!$D$5:$D$504,Invoices!$G$5:$G$504,">="&{YEAR_START},Invoices!$G$5:$G$504,"<"&{NEXT_YEAR})', CUR),
    ("Owed to CuCo (all unpaid)", '=SUMIFS(Invoices!$D$5:$D$504,Invoices!$H$5:$H$504,"Unpaid")+SUMIFS(Invoices!$D$5:$D$504,Invoices!$H$5:$H$504,"Overdue")', CUR),
    ("…of which overdue", '=SUMIFS(Invoices!$D$5:$D$504,Invoices!$H$5:$H$504,"Overdue")', CUR),
    ("Overdue invoices (count)", '=COUNTIF(Invoices!$H$5:$H$504,"Overdue")', "0"),
])

card("E", "F", 6, "SALES PIPELINE", [
    ("Open leads", '=COUNTIFS(Leads!$A$5:$A$504,"<>",Leads!$G$5:$G$504,"<>Won",Leads!$G$5:$G$504,"<>Lost")', "0"),
    ("Open pipeline value", '=SUMIFS(Leads!$F$5:$F$504,Leads!$A$5:$A$504,"<>",Leads!$G$5:$G$504,"<>Won",Leads!$G$5:$G$504,"<>Lost")', CUR),
    ("Weighted pipeline (likely $)", '=SUMIFS(Leads!$I$5:$I$504,Leads!$G$5:$G$504,"<>Won",Leads!$G$5:$G$504,"<>Lost")', CUR),
    ("Win rate (won ÷ decided)", '=IF(COUNTIF(Leads!$G$5:$G$504,"Won")+COUNTIF(Leads!$G$5:$G$504,"Lost")=0,"-",COUNTIF(Leads!$G$5:$G$504,"Won")/(COUNTIF(Leads!$G$5:$G$504,"Won")+COUNTIF(Leads!$G$5:$G$504,"Lost")))', PCT),
    ("Follow-ups overdue", '=COUNTIF(Leads!$K$5:$K$504,"Overdue")', "0"),
    ("Follow-ups due within 7 days", '=COUNTIF(Leads!$K$5:$K$504,"Today")+COUNTIF(Leads!$K$5:$K$504,"This week")', "0"),
    ("Leads with no follow-up date", '=COUNTIF(Leads!$K$5:$K$504,"No date set")', "0"),
])

card("B", "C", 15, "CLIENTS & PROJECTS", [
    ("Active clients", '=COUNTIF(Clients!$F$5:$F$504,"Active")', "0"),
    ("Active projects", '=COUNTIFS(Projects!$A$5:$A$504,"<>",Projects!$G$5:$G$504,"<>Done",Projects!$G$5:$G$504,"<>On hold")', "0"),
    ("Projects past deadline", '=COUNTIF(Projects!$J$5:$J$504,"Overdue")', "0"),
    ("Projects due within 7 days", '=COUNTIF(Projects!$J$5:$J$504,"Due soon")', "0"),
    ("Waiting on client", '=COUNTIF(Projects!$G$5:$G$504,"Waiting on client")', "0"),
    ("Fees of active projects", '=SUMIFS(Projects!$H$5:$H$504,Projects!$A$5:$A$504,"<>",Projects!$G$5:$G$504,"<>Done",Projects!$G$5:$G$504,"<>On hold")', CUR),
])

card("E", "F", 15, "TASKS", [
    ("Open tasks", '=COUNTIFS(Tasks!$A$5:$A$504,"<>",Tasks!$H$5:$H$504,"<>Done")', "0"),
    ("Overdue", '=COUNTIF(Tasks!$J$5:$J$504,"Overdue")', "0"),
    ("Due today", '=COUNTIF(Tasks!$J$5:$J$504,"Today")', "0"),
    ("Due in the next 7 days", '=COUNTIF(Tasks!$J$5:$J$504,"This week")', "0"),
    ("High-priority open", '=COUNTIFS(Tasks!$A$5:$A$504,"<>",Tasks!$H$5:$H$504,"<>Done",Tasks!$F$5:$F$504,"High")', "0"),
    ("Hours of open work planned", '=SUMIFS(Tasks!$I$5:$I$504,Tasks!$A$5:$A$504,"<>",Tasks!$H$5:$H$504,"<>Done")', "0.0"),
])

# red highlight when overdue counters > 0
for cell in ("C12", "C13", "F11", "C18", "F17"):
    db.conditional_formatting.add(cell, FormulaRule(formula=[f"{cell}>0"], fill=RED))


def small_table(top, left_col, headers, rows, fmts):
    cols = [chr(ord(left_col) + i) for i in range(len(headers))]
    for c, h in zip(cols, headers):
        cell = db[f"{c}{top}"]
        cell.value = h
        cell.font = f(10, True, "FFFFFF")
        cell.fill = HEAD_FILL
        cell.alignment = Alignment(wrap_text=True, horizontal="center" if c != left_col else "left")
    for i, row in enumerate(rows, top + 1):
        for c, v, fm in zip(cols, row, fmts):
            cell = db[f"{c}{i}"]
            cell.value = v
            cell.font = f()
            cell.border = Border(bottom=thin)
            if fm:
                cell.number_format = fm
    return cols


# Pipeline by stage  (H6)
stages = LISTS["G"][1]
small_table(6, "H", ["Pipeline by stage", "Leads", "Value ($)"], [
    (f"=Lists!$G${i + 2}", f"=COUNTIF(Leads!$G$5:$G$504,H{7 + i})", f"=SUMIFS(Leads!$F$5:$F$504,Leads!$G$5:$G$504,H{7 + i})")
    for i in range(len(stages))
], [None, "0", CUR])

# Workload by person (H15)
team_n = len(LISTS["J"][1])
small_table(15, "H", ["Workload by person", "Open tasks", "Overdue", "Open hours"], [
    (f"=Lists!$J${i + 2}",
     f'=COUNTIFS(Tasks!$E$5:$E$504,H{16 + i},Tasks!$H$5:$H$504,"<>Done",Tasks!$A$5:$A$504,"<>")',
     f'=COUNTIFS(Tasks!$E$5:$E$504,H{16 + i},Tasks!$J$5:$J$504,"Overdue")',
     f'=SUMIFS(Tasks!$I$5:$I$504,Tasks!$E$5:$E$504,H{16 + i},Tasks!$H$5:$H$504,"<>Done",Tasks!$A$5:$A$504,"<>")')
    for i in range(team_n)
], [None, "0", "0", "0.0"])

# Where open hours go, by category (B24)
cats = LISTS["I"][1]
small_table(24, "B", ["Where the open work hours go", "Open hours"], [
    (f"=Lists!$I${i + 2}", f'=SUMIFS(Tasks!$I$5:$I$504,Tasks!$D$5:$D$504,B{25 + i},Tasks!$H$5:$H$504,"<>Done",Tasks!$A$5:$A$504,"<>")')
    for i in range(len(cats))
], [None, "0.0"])

# Monthly money this year (E24)
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
small_table(24, "H", ["Month (this year)", "Cash in ($)", "Costs ($)", "Profit ($)"], [
    (m,
     f'=SUMIFS(Invoices!$D$5:$D$504,Invoices!$G$5:$G$504,">="&DATE(YEAR(TODAY()),{i + 1},1),Invoices!$G$5:$G$504,"<"&DATE(YEAR(TODAY()),{i + 2},1))',
     f'=SUMIFS(Expenses!$D$5:$D$504,Expenses!$A$5:$A$504,">="&DATE(YEAR(TODAY()),{i + 1},1),Expenses!$A$5:$A$504,"<"&DATE(YEAR(TODAY()),{i + 2},1))',
     f"=I{25 + i}-J{25 + i}")
    for i, m in enumerate(months)
], [None, CUR, CUR, CUR])
# the 4-col table starting at E spills into F,G,H: fix widths are fine.


def style_chart(ch):
    ch.roundedCorners = False
    if ch.legend is not None:
        ch.legend.overlay = False
    ch.x_axis.delete = False
    ch.y_axis.delete = False


# Chart: cash in vs costs by month
ch1 = BarChart()
ch1.type = "col"
ch1.title = "Cash in vs costs this year"
ch1.title.overlay = False
ch1.add_data(Reference(db, min_col=9, max_col=10, min_row=24, max_row=36), titles_from_data=True)
ch1.set_categories(Reference(db, min_col=8, min_row=25, max_row=36))
ch1.y_axis.numFmt = "$#,##0"
ch1.y_axis.majorGridlines = None
ch1.height, ch1.width = 7.5, 16
style_chart(ch1)
ch1.legend.position = "b"
ch1.series[0].graphicalProperties.solidFill = NAVY
ch1.series[1].graphicalProperties.solidFill = ACCENT
db.add_chart(ch1, "B39")

# Chart: pipeline value by stage
ch2 = BarChart()
ch2.type = "bar"
ch2.title = "Pipeline value by stage"
ch2.title.overlay = False
ch2.add_data(Reference(db, min_col=10, min_row=6, max_row=13), titles_from_data=True)
ch2.set_categories(Reference(db, min_col=8, min_row=7, max_row=13))
ch2.legend = None
ch2.varyColors = False
ch2.series[0].graphicalProperties.solidFill = NAVY
ch2.series[0].graphicalProperties.line.solidFill = NAVY
ch2.x_axis.numFmt = "General"
ch2.y_axis.numFmt = "$#,##0"
ch2.height, ch2.width = 7.5, 14
style_chart(ch2)
db.add_chart(ch2, "H39")

# ======================================================================
# Weekly Plan
# ======================================================================
wp = wb.create_sheet("Weekly Plan", 1)
wp.sheet_view.showGridLines = False
wp.column_dimensions["A"].width = 2
wp.column_dimensions["B"].width = 22
for c in "CDEFG":
    wp.column_dimensions[c].width = 26
wp["B1"] = "Weekly Plan  (15 minutes every Monday)"
wp["B1"].font = f(16, True, NAVY)
wp["B2"] = "Look at the Dashboard first, then fill this in. Overwrite it every week."
wp["B2"].font = f(10, False, "555555", italic=True)
wp["B4"] = "Week starting"
wp["B4"].font = f(10, True)
wp["C4"] = "=TODAY()-WEEKDAY(TODAY(),3)"
wp["C4"].number_format = DATE
wp["C4"].font = f(10, True, NAVY)

blocks = [
    (6, "1. Three MONEY moves this week", "Actions that bring cash in: send a proposal, follow up a lead, chase an invoice, ask for a referral.", 3),
    (11, "2. Three DELIVERY must-dos", "Client work that must not slip this week (check 'Projects due within 7 days').", 3),
    (16, "3. What I will NOT do / will hand off", "Tasks to delegate, delay or drop so the list above gets done.", 3),
]
for top, head, hint, n in blocks:
    wp[f"B{top}"] = head
    wp[f"B{top}"].font = f(11, True, "FFFFFF")
    wp[f"B{top}"].fill = HEAD_FILL
    wp.merge_cells(f"B{top}:G{top}")
    wp[f"B{top + 1}"] = hint
    wp[f"B{top + 1}"].font = f(9, False, "555555", italic=True)
    wp.merge_cells(f"B{top + 1}:G{top + 1}")
    for i in range(n):
        r = top + 2 + i
        wp[f"B{r}"] = f"{i + 1}."
        wp[f"B{r}"].font = f(10, True)
        wp.merge_cells(f"C{r}:G{r}")
        for c in "CDEFG":
            wp[f"{c}{r}"].border = Border(bottom=thin)

wp["B21"] = "4. Protected time blocks"
wp["B21"].font = f(11, True, "FFFFFF")
wp["B21"].fill = HEAD_FILL
wp.merge_cells("B21:G21")
wp["B22"] = "Block time for selling, not just for client work. Suggested: Mon & Thu mornings = sales/follow-ups; Fri afternoon = invoices & admin."
wp["B22"].font = f(9, False, "555555", italic=True)
wp.merge_cells("B22:G22")
for c, d in zip("CDEFG", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]):
    wp[f"{c}23"] = d
    wp[f"{c}23"].font = f(10, True)
    wp[f"{c}23"].fill = CARD_FILL
    wp[f"{c}23"].alignment = Alignment(horizontal="center")
suggest = {
    "Morning": ["Sales: follow-ups", "Client work", "Client work", "Sales: proposals", "Client work"],
    "Afternoon": ["Client work", "Client work", "Meetings", "Client work", "Invoices & admin"],
}
for i, (slot, vals) in enumerate(suggest.items(), 24):
    wp[f"B{i}"] = slot
    wp[f"B{i}"].font = f(10, True)
    for c, v in zip("CDEFG", vals):
        cell = wp[f"{c}{i}"]
        cell.value = v
        cell.font = f(color="0000FF")
        cell.border = BOX
        cell.alignment = Alignment(horizontal="center")
    wp.row_dimensions[i].height = 26

wp["B27"] = "5. Friday 5-minute check"
wp["B27"].font = f(11, True, "FFFFFF")
wp["B27"].fill = HEAD_FILL
wp.merge_cells("B27:G27")
for i, q in enumerate([
    "Did my 3 money moves happen? If not, what got in the way?",
    "Is 'Things that need attention now' on the Dashboard lower than last Friday?",
    "Which task this week should someone else (or a template) do next time?",
], 28):
    wp[f"B{i}"] = "☐"
    wp[f"C{i}"] = q
    wp[f"C{i}"].font = f()
    wp.merge_cells(f"C{i}:G{i}")

# ======================================================================
# Email templates
# ======================================================================
et = wb.create_sheet("Email Templates")
et.sheet_view.showGridLines = False
et.column_dimensions["A"].width = 2
et.column_dimensions["B"].width = 26
et.column_dimensions["C"].width = 95
et["B1"] = "Ready-to-use Email Templates"
et["B1"].font = f(16, True, NAVY)
et["B2"] = "Copy, replace the [brackets], send. Saves writing the same emails from scratch."
et["B2"].font = f(10, False, "555555", italic=True)
templates = [
    ("Lead follow-up (after first chat)",
     "Subject: Great speaking with you, [Name]\n\nHi [Name],\n\nThank you for taking the time to talk about [their goal]. "
     "Based on what you shared, I think the best next step is [short recommendation].\n\n"
     "Would [day] or [day] work for a 20-minute call to walk you through how we would approach it?\n\nBest regards,\n[Your name]\nCuCo Company"),
    ("Proposal follow-up (no reply after 5 days)",
     "Subject: Any questions on the proposal?\n\nHi [Name],\n\nI wanted to check whether you had a chance to review the proposal for [project]. "
     "Happy to adjust scope or timing if that helps it fit your plans.\n\n"
     "If it's easier, reply with a good time and I'll give you a quick call.\n\nBest,\n[Your name]"),
    ("Proposal follow-up (final, after 2 weeks)",
     "Subject: Should I close this out?\n\nHi [Name],\n\nI haven't heard back about [project], so I'll assume the timing isn't right and close the file for now. "
     "If anything changes, just reply to this email and we'll pick it up.\n\nWishing you a great [season],\n[Your name]"),
    ("Invoice reminder (friendly, due soon)",
     "Subject: Invoice [number] - due [date]\n\nHi [Name],\n\nA quick reminder that invoice [number] for [amount] is due on [date]. "
     "I've attached a copy for convenience.\n\nThank you!\n[Your name]"),
    ("Invoice overdue (firm)",
     "Subject: Overdue: invoice [number]\n\nHi [Name],\n\nOur records show invoice [number] for [amount] was due on [date] and is now [X] days overdue. "
     "Could you let me know when we can expect payment?\n\nIf it has already been sent, please ignore this message and thank you.\n\nKind regards,\n[Your name]"),
    ("New client welcome",
     "Subject: Welcome to CuCo, [Name]!\n\nHi [Name],\n\nWe're excited to start on [project]. Here's what happens next:\n"
     "1. Kick-off call on [date] - we'll confirm goals and timeline.\n2. Please send us [logo files / brand assets / access details] by [date].\n"
     "3. First draft by [date].\n\nYour main contact is [person] ([email]).\n\nWelcome aboard,\n[Your name]"),
    ("Referral / testimonial request (after a happy project)",
     "Subject: A small favour?\n\nHi [Name],\n\nIt was a pleasure working on [project]. If you were happy with the result, would you be willing to:\n"
     "- write two or three sentences we could share as a testimonial, or\n- introduce us to one business that could use similar help?\n\n"
     "Referrals are how most of our best clients find us. Thank you!\n[Your name]"),
    ("Re-engage a past client",
     "Subject: Ideas for [their business] in [season/year]\n\nHi [Name],\n\nIt's been a while since we worked on [past project], and I had a couple of ideas "
     "that could help [their business] with [goal] this [season]. Would you be open to a short call?\n\nBest,\n[Your name]"),
]
r = 4
for name, body in templates:
    et[f"B{r}"] = name
    et[f"B{r}"].font = f(10, True, NAVY)
    et[f"B{r}"].alignment = Alignment(vertical="top", wrap_text=True)
    et[f"C{r}"] = body
    et[f"C{r}"].font = f()
    et[f"C{r}"].alignment = Alignment(wrap_text=True, vertical="top")
    et[f"C{r}"].border = BOX
    et.row_dimensions[r].height = 15 * (body.count("\n") + 2)
    r += 2

# ======================================================================
# Start Here
# ======================================================================
sh = wb.create_sheet("Start Here", 0)
sh.sheet_view.showGridLines = False
sh.column_dimensions["A"].width = 2
sh.column_dimensions["B"].width = 26
sh.column_dimensions["C"].width = 90
sh["B1"] = "CuCo Business Hub"
sh["B1"].font = f(22, True, NAVY)
sh["B2"] = "Clients, sales, projects, tasks and money in one free file. No software to buy, nothing to install."
sh["B2"].font = f(11, False, "555555", italic=True)

rows = [
    ("HOW TO USE IT", None, True),
    ("Every morning (2 min)", "Open the Dashboard. Deal with the red numbers first (overdue tasks, follow-ups, invoices).", False),
    ("When something happens", "New lead → Leads tab. New job → Projects. Something to do → Tasks. Invoice sent → Invoices. Money received → type the Paid date.", False),
    ("Every Monday (15 min)", "Fill in the Weekly Plan: three money moves, three delivery must-dos, what to drop.", False),
    ("First time", "Delete the rows marked EXAMPLE on each tab, then rename the Team names on the Lists tab.", False),
    ("", None, False),
    ("COLOUR KEY", None, True),
    ("White cells", "Type here. Many have dropdown arrows.", False),
    ("Grey cells", "Calculated automatically - don't type in them.", False),
    ("Red / amber / green", "Red = overdue or needs action now. Amber = due soon or waiting. Green = on track / paid / won.", False),
    ("", None, False),
    ("THE TABS", None, True),
    ("Dashboard", "One-page view of money, sales pipeline, projects, tasks and team workload.", False),
    ("Weekly Plan", "A 15-minute Monday routine to put time into the work that makes money.", False),
    ("Clients", "Contact details plus automatic totals: invoiced, paid, owed, open projects.", False),
    ("Leads", "Sales pipeline with stages, value, win chance and follow-up alerts.", False),
    ("Projects", "Every job with deadline, status and an automatic health flag.", False),
    ("Tasks", "To-do list for everyone, linked to projects. Use the header arrows to filter by person or due date.", False),
    ("Invoices", "What's been billed, what's paid, what's overdue.", False),
    ("Expenses", "Business costs, so the Dashboard can show real monthly profit.", False),
    ("Email Templates", "Copy-and-paste emails for follow-ups, invoice reminders, welcomes and referrals.", False),
    ("Lists", "The dropdown choices. Edit them to match how CuCo works.", False),
    ("", None, False),
    ("USE IT FOR FREE ONLINE", None, True),
    ("Google Sheets", "Upload to Google Drive → right-click → Open with → Google Sheets. Works on phone and can be shared with the team.", False),
    ("Excel", "Works as-is in Excel (desktop, web or mobile).", False),
    ("Rules that keep it working", "Give every project a unique name. Pick clients and projects from the dropdowns so the links match. Up to 500 rows per tab.", False),
]
r = 4
for a, b, is_head in rows:
    if is_head:
        sh[f"B{r}"] = a
        sh[f"B{r}"].font = f(11, True, "FFFFFF")
        sh[f"B{r}"].fill = HEAD_FILL
        sh[f"C{r}"].fill = HEAD_FILL
    else:
        sh[f"B{r}"] = a or None
        sh[f"B{r}"].font = f(10, True)
        sh[f"C{r}"] = b
        sh[f"C{r}"].font = f()
        sh[f"C{r}"].alignment = Alignment(wrap_text=True, vertical="top")
        sh[f"B{r}"].alignment = Alignment(vertical="top")
    r += 1
sh["B11"].fill = INPUT_FILL
sh["B11"].border = BOX
sh["B12"].fill = CALC_FILL
sh["B12"].border = BOX
sh["B13"].fill = RED

# sheet order + tab colours
order = ["Start Here", "Dashboard", "Weekly Plan", "Clients", "Leads", "Projects", "Tasks",
         "Invoices", "Expenses", "Email Templates", "Lists"]
wb._sheets = [wb[n] for n in order]
colours = {"Start Here": ACCENT, "Dashboard": ACCENT, "Weekly Plan": ACCENT, "Lists": "999999",
           "Email Templates": "6C8EBF"}
for ws in wb.worksheets:
    ws.sheet_properties.tabColor = colours.get(ws.title, NAVY)
wb.active = 0
wb.save(OUT)
print("saved", OUT)
