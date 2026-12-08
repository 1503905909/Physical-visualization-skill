"""把两组原始数据按原顺序各减 4，做成 Excel 表格。"""
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

g1 = [47,42,45,40,44,48,46,49,51,53,50,54,52,60,55,58,57,60,59,54,69,64,63,66,65,57,69,70,68,88,
      73,78,74,76,77,68,65,70,72,41,43,83,49,54,64,68,71,72,67,60,53]
g2 = [40,29,34,42,40,44,39,47,45,41,50,43,49,52,46,53,51,48,54,50,55,52,56,59,60,57,61,81,66,69,
      70,67,72,65,64,68,71,42,47,58,36,39,41,62,63,64,66,69,78]

h1 = [x - 4 for x in g1]
h2 = [x - 4 for x in g2]

HEAD_FILL = PatternFill("solid", fgColor="1F6F78")
HEAD_FONT = Font(bold=True, color="FFFFFF", size=11)
THIN = Side(style="thin", color="BFC9D1")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

wb = Workbook()

# ---------- Sheet 1：减 4 后（原顺序） ----------
ws = wb.active
ws.title = "减4后"
ws.append(["序号", "第一组", "第二组"])
for i in range(max(len(h1), len(h2))):
    ws.append([i + 1,
               h1[i] if i < len(h1) else None,
               h2[i] if i < len(h2) else None])

# ---------- Sheet 2：原始数据 ----------
ws2 = wb.create_sheet("原始数据")
ws2.append(["序号", "第一组", "第二组"])
for i in range(max(len(g1), len(g2))):
    ws2.append([i + 1,
                g1[i] if i < len(g1) else None,
                g2[i] if i < len(g2) else None])

for sh, n in ((ws, max(len(h1), len(h2))), (ws2, max(len(g1), len(g2)))):
    # 表头
    for c in sh[1]:
        c.fill = HEAD_FILL
        c.font = HEAD_FONT
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = BORDER
    # 数据区
    for r in range(2, n + 2):
        for c in range(1, 4):
            cell = sh.cell(row=r, column=c)
            cell.alignment = Alignment(horizontal="center")
            cell.border = BORDER
    sh.column_dimensions["A"].width = 8
    sh.column_dimensions["B"].width = 10
    sh.column_dimensions["C"].width = 10
    sh.freeze_panes = "A2"
    sh.auto_filter.ref = f"A1:C{n + 1}"

# ---------- Sheet 3：汇总 ----------
ws3 = wb.create_sheet("汇总")
ws3.append(["", "个数", "最小值", "最大值", "合计", "平均"])
ws3.append(["第一组（减4后）", len(h1), min(h1), max(h1), sum(h1), round(sum(h1) / len(h1), 2)])
ws3.append(["第二组（减4后）", len(h2), min(h2), max(h2), sum(h2), round(sum(h2) / len(h2), 2)])
for c in ws3[1]:
    c.fill = HEAD_FILL
    c.font = HEAD_FONT
    c.alignment = Alignment(horizontal="center")
    c.border = BORDER
for r in range(2, 4):
    for c in range(1, 7):
        cell = ws3.cell(row=r, column=c)
        cell.alignment = Alignment(horizontal="center")
        cell.border = BORDER
ws3.column_dimensions["A"].width = 16
for col in "BCDEF":
    ws3.column_dimensions[col].width = 11

out = r"sorted_minus4_table.xlsx"
wb.save(out)
print("saved", out)

# ---------- 复核 ----------
from openpyxl import load_workbook
chk = load_workbook(out)
a = chk["减4后"]
vals1 = [a.cell(row=r, column=2).value for r in range(2, 2 + len(h1))]
vals2 = [a.cell(row=r, column=3).value for r in range(2, 2 + len(h2))]
assert vals1 == h1, "第一组写出不一致"
assert vals2 == h2, "第二组写出不一致"
b = chk["原始数据"]
assert [b.cell(row=r, column=2).value for r in range(2, 2 + len(g1))] == g1
print("复核通过：", len(vals1), len(vals2), "行；表头", [c.value for c in a[1]])
