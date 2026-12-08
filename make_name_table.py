"""姓名（按截图从上到下的原始顺序）与第一组/第二组原始乱序数值配对，做成表格。"""
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

names = ["李佳胜","曾文博","余涂豪","程林凤","张卿","邢锐","潘思杜","蔡晨阳","徐畅","汪宇",
         "夏博","魏鑫涵","叶清松","马伊好","邓紫阳","郭方馨","任博","董道诚","余鑫成","蔡燚浩",
         "侯益博","徐洪洁","吕庆","夏琳菲","周家懿","邓思彤","谢睿妍","李子璇","宋璟杰","李萱宜",
         "邓雨菲","袁泓祎","何子轩","蔡苗苗","李梓族","周紫涵","吴煜航","夏永彬","黄嘉乐","李心宇",
         "周慧云","钱焱","鲁晨溪","陈曦","程桂莹","熊诚诚","王蜜","徐乐","邓慕逸","程嘉慧","李明杰"]

g1 = [47,42,45,40,44,48,46,49,51,53,50,54,52,60,55,58,57,60,59,54,69,64,63,66,65,57,69,70,68,88,
      73,78,74,76,77,68,65,70,72,41,43,83,49,54,64,68,71,72,67,60,53]
g2 = [40,29,34,42,40,44,39,47,45,41,50,43,49,52,46,53,51,48,54,50,55,52,56,59,60,57,61,81,66,69,
      70,67,72,65,64,68,71,42,47,58,36,39,41,62,63,64,66,69,78]

assert len(names) == 51, len(names)
assert len(g1) == 51 and len(g2) == 49

HEAD = PatternFill("solid", fgColor="1F6F78")
HF = Font(bold=True, color="FFFFFF", size=11)
THIN = Side(style="thin", color="BFC9D1")
BD = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

wb = Workbook()
ws = wb.active
ws.title = "姓名配对"
ws.append(["序号", "姓名", "第一组（原始）", "第一组（减4）", "第二组（原始）", "第二组（减4）", "差值（减4后）"])
for i, name in enumerate(names):
    a = g1[i]
    b = g2[i] if i < len(g2) else None
    ws.append([i + 1, name, a, a - 4,
               b, (b - 4) if b is not None else None,
               ((a - 4) - (b - 4)) if b is not None else None])

for c in ws[1]:
    c.fill = HEAD; c.font = HF
    c.alignment = Alignment(horizontal="center", vertical="center")
    c.border = BD
for r in range(2, 52 + 1):
    for c in range(1, 8):
        cell = ws.cell(row=r, column=c)
        cell.border = BD
        cell.alignment = Alignment(horizontal="center" if c != 2 else "left")
widths = [6, 12, 13, 13, 13, 13, 14]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[chr(64 + i)].width = w
ws.freeze_panes = "A2"
ws.auto_filter.ref = "A1:G52"

# 汇总
ws2 = wb.create_sheet("汇总")
n2 = len(g2)
ws2.append(["", "人数", "平均分（减4后）", "最高", "最低"])
ws2.append(["第一组", 51, round(sum(x - 4 for x in g1) / 51, 2), max(x - 4 for x in g1), min(x - 4 for x in g1)])
ws2.append(["第二组", n2, round(sum(x - 4 for x in g2) / n2, 2), max(x - 4 for x in g2), min(x - 4 for x in g2)])
for c in ws2[1]:
    c.fill = HEAD; c.font = HF; c.alignment = Alignment(horizontal="center"); c.border = BD
for r in (2, 3):
    for c in range(1, 6):
        ws2.cell(row=r, column=c).border = BD
        ws2.cell(row=r, column=c).alignment = Alignment(horizontal="center")
ws2.column_dimensions["A"].width = 12
for col in "BCDE":
    ws2.column_dimensions[col].width = 16

out = "姓名成绩配对表.xlsx"
wb.save(out)
print("saved", out)

# 复核
chk = load_workbook(out)["姓名配对"]
rows = list(chk.iter_rows(min_row=2, max_row=52, values_only=True))
assert [r[1] for r in rows] == names
assert [r[2] for r in rows] == g1
assert [r[4] for r in rows[:49]] == g2
assert rows[49][4] is None and rows[50][4] is None
print("复核通过：51 行；前 49 行有第二组，后 2 行（%s、%s）只有第一组" % (rows[49][1], rows[50][1]))
