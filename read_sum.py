from openpyxl import load_workbook
wb = load_workbook(r"sorted_minus4_table.xlsx")
ws = wb["汇总"]
for row in ws.iter_rows(values_only=True):
    print(row)
