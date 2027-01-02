import csv
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
DOCS = ROOT / "docs"
OUTPUT = DOCS / "University_scoring.xlsx"

def read_csv(filename):
    with open(RESULTS / filename, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

universities = read_csv("university_scoring.csv")
evaluations = read_csv("final_evaluation.csv")
summary = read_csv("evaluation_summary.csv")

wb = Workbook()
wb.remove(wb.active)

navy = "17365D"
blue = "D9EAF7"
white = "FFFFFF"
green = "E2F0D9"
thin = Side(style="thin", color="D9E1F2")

def add_data_sheet(name, rows, preferred_widths=None):
    ws = wb.create_sheet(name)
    if not rows:
        ws.append(["No data available"])
        return ws

    headers = list(rows[0].keys())
    ws.append(headers)

    for row in rows:
        ws.append([row.get(h, "") for h in headers])

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    ws.row_dimensions[1].height = 32

    for cell in ws[1]:
        cell.font = Font(bold=True, color=white)
        cell.fill = PatternFill("solid", fgColor=navy)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = Border(bottom=thin)

    for col_idx, header in enumerate(headers, 1):
        if preferred_widths and header in preferred_widths:
            width = preferred_widths[header]
        else:
            width = min(max(len(str(header)) + 3, 14), 32)
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    if len(rows) > 0:
        safe_name = "T_" + "".join(c for c in name if c.isalnum())[:20]
        table = Table(displayName=safe_name, ref=ws.dimensions)
        table.tableStyleInfo = TableStyleInfo(
            name="TableStyleMedium2",
            showFirstColumn=False,
            showLastColumn=False,
            showRowStripes=True,
            showColumnStripes=False
        )
        ws.add_table(table)

    return ws

# 1. Complete university scoring sheet
university_widths = {
    "University": 48,
    "Location": 22,
    "Evidence_URLs_and_Notes": 75,
    "Total_Score_100": 16
}
add_data_sheet("University Scores", universities, university_widths)

# 2. Top five universities
ranked = sorted(
    universities,
    key=lambda r: float(r.get("Total_Score_100") or 0),
    reverse=True
)[:5]

top_five = []
for position, row in enumerate(ranked, start=1):
    top_five.append({
        "Rank": position,
        "University": row.get("University", ""),
        "Location": row.get("Location", ""),
        "NIRF 2025 Rank": row.get("NIRF_2025_University_Rank", ""),
        "Total Score": row.get("Total_Score_100", ""),
        "Evidence and Notes": row.get("Evidence_URLs_and_Notes", "")
    })

add_data_sheet("Top 5", top_five, {
    "University": 48,
    "Location": 22,
    "Evidence and Notes": 75
})

# 3. Final evaluation results
add_data_sheet("Evaluation Results", evaluations, {
    "question": 55,
    "actual_answer": 65,
    "answer": 65,
    "response": 65,
    "source_pages": 20,
    "sources": 35
})

# 4. Evaluation summary
add_data_sheet("Evaluation Summary", summary, {
    "metric": 38,
    "value": 28,
    "description": 65
})

# 5. Scoring methodology
methodology = DOCS / "scoring_methodology.md"
ws = wb.create_sheet("Scoring Methodology")
ws["A1"] = "UNIVERSITY SCORING METHODOLOGY"
ws["A1"].font = Font(size=16, bold=True, color=white)
ws["A1"].fill = PatternFill("solid", fgColor=navy)
ws.merge_cells("A1:B1")

if methodology.exists():
    lines = methodology.read_text(encoding="utf-8-sig").splitlines()
else:
    lines = ["Scoring methodology file was not found."]

for line in lines:
    ws.append([line])

ws.column_dimensions["A"].width = 110
ws.column_dimensions["B"].width = 25
for row in ws.iter_rows(min_row=2):
    for cell in row:
        cell.alignment = Alignment(vertical="top", wrap_text=True)
ws.freeze_panes = "A2"

# Workbook properties
wb.properties.title = "CampusTruthAI - Evaluation and University Scoring"
wb.properties.subject = "University scoring and local RAG evaluation"
wb.properties.creator = "CampusTruthAI"

wb.save(OUTPUT)
print(f"Workbook created: {OUTPUT}")
print(f"Universities: {len(universities)}")
print(f"Evaluation questions: {len(evaluations)}")
print(f"Summary rows: {len(summary)}")
print("Sheets:", ", ".join(wb.sheetnames))
