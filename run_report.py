"""Run every query in queries.sql and save the results to report.xlsx."""
import re, sqlite3
from openpyxl import Workbook
from openpyxl.styles import Font

db = sqlite3.connect("factory.db")
wb = Workbook(); wb.remove(wb.active)
for block in re.split(r"^-- name: ", open("queries.sql").read(), flags=re.M)[1:]:
    name, sql = block.split("\n", 1)
    cur = db.execute(sql); rows = cur.fetchall()
    ws = wb.create_sheet(name[:31])
    ws.append([c[0] for c in cur.description])
    for r in rows: ws.append(r)
    for c in ws[1]: c.font = Font(bold=True)
    for col in ws.columns: ws.column_dimensions[col[0].column_letter].width = 18
    ws.freeze_panes = "A2"
    print(name, len(rows), rows[:4])
wb.save("report.xlsx")
for t in ["devices", "test_results", "tickets"]:
    print(t, db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])
