# -*- coding: utf-8 -*-
import openpyxl, zipfile, os, sys

xlsx = r"C:\Users\gyf07\Desktop\NX零件数据清单.xlsx"
wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
print("=== XLSX sheets:", wb.sheetnames)
for name in wb.sheetnames:
    ws = wb[name]
    print(f"\n----- sheet: {name}  dims={ws.dimensions} -----")
    rows = list(ws.iter_rows(values_only=True))
    for i, row in enumerate(rows[:80], 1):
        vals = [("" if v is None else str(v)) for v in row]
        if any(vals):
            print(i, " | ".join(vals))
    if len(rows) > 80:
        print(f"... total {len(rows)} rows, truncated")
wb.close()

zp = r"C:\Users\gyf07\Desktop\NxPartDB数据库_20261126.zip"
print("\n=== ZIP contents ===")
with zipfile.ZipFile(zp) as z:
    for info in z.infolist():
        print(f"{info.file_size:>10}  {info.filename}")
