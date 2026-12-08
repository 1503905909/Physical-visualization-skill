"""把第一张图的名字（从上到下）与第二张图的乱序数值（从上到下）一一配对。"""
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

names = ["李佳胜","曾文博","余涂豪","程林凤","张卿","邢锐","潘思杜","蔡晨阳","徐畅","汪宇",
         "夏博","魏鑫涵","叶清松","马伊好","邓紫阳","郭方馨","任博","董道诚","余鑫成","蔡燚浩",
         "侯益博","徐洪洁","吕庆","夏琳菲","周家懿","邓思彤","谢睿妍","李子璇","宋璟杰","李萱宜",
         "邓雨菲","袁泓祎","何子轩","蔡苗苗","李梓族","周紫涵","吴煜航","夏永彬","黄嘉乐","李心宇",
         "周慧云","钱焱","鲁晨溪","陈曦","程桂莹","熊诚诚","王蜜","徐乐","邓慕逸","程嘉慧","李明杰"]

# 第二张图（乱序）从上到下的数值
vals = [43,38,41,36,40,44,42,45,47,49,46,50,48,56,51,54,53,56,55,50,65,60,59,62,61,53,65,66,64,84,
        69,74,70,72,73,64,61,66,68,37,39,79,45,50,60,64,67,68,63,56,49]

print("names", len(names), "vals", len(vals))
assert len(names) == len(vals) == 51

HEAD = PatternFill("solid", fgColor="1F6F78")
HF = Font(bold=True, color="FFFFFF", size=11)
THIN = Side(style="thin", color="BFC9D1")
BD = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

wb = Workbook()
ws = wb.active
ws.title = "姓名-分数"
ws.append(["序号", "姓名", "分数"])
for i, (n, v) in enumerate(zip(names, vals)):
    ws.append([i + 1, n, v])

for c in ws[1]:
    c.fill = HEAD; c.font = HF
    c.alignment = Alignment(horizontal="center", vertical="center")
    c.border = BD
for r in range(2, 53):
    for c in range(1, 4):
        cell = ws.cell(row=r, column=c)
        cell.border = BD
        cell.alignment = Alignment(horizontal="center" if c != 2 else "left")
ws.column_dimensions["A"].width = 7
ws.column_dimensions["B"].width = 14
ws.column_dimensions["C"].width = 10
ws.freeze_panes = "A2"
ws.auto_filter.ref = "A1:C52"

# 参考：与第一组原始值、第二组乱序并列（第一组原始 = 分数 + 4）
g1 = [v + 4 for v in vals]
g2 = [40,29,34,42,40,44,39,47,45,41,50,43,49,52,46,53,51,48,54,50,55,52,56,59,60,57,61,81,66,69,
      70,67,72,65,64,68,71,42,47,58,36,39,41,62,63,64,66,69,78]
ws2 = wb.create_sheet("参考-两组原始数据")
ws2.append(["序号", "姓名", "第一组(原始)", "分数(第一组减4)", "第二组(乱序)", "差值(减4后)"])
for i, n in enumerate(names):
    b = g2[i] if i < len(g2) else None
    ws2.append([i + 1, n, g1[i], vals[i], b,
                (vals[i] - (b - 4)) if b is not None else None])
for c in ws2[1]:
    c.fill = HEAD; c.font = HF; c.alignment = Alignment(horizontal="center"); c.border = BD
for r in range(2, 53):
    for c in range(1, 7):
        ws2.cell(row=r, column=c).border = BD
        ws2.cell(row=r, column=c).alignment = Alignment(horizontal="center" if c != 2 else "left")

out = "姓名-分数配对.xlsx"
wb.save(out)

chk = load_workbook(out)
a = chk["姓名-分数"]
rows = list(a.iter_rows(min_row=2, max_row=52, values_only=True))
assert [r[1] for r in rows] == names
assert [r[2] for r in rows] == vals
print("复核通过：51 行，姓名与数值一一对应")
print("前 5 行:", rows[:5])
print("后 3 行:", rows[-3:])
