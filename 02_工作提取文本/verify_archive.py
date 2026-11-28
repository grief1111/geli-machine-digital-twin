# -*- coding: utf-8 -*-
import os, hashlib

def stat(p):
    if not os.path.exists(p): return None, 0, 0
    n = 0; s = 0
    for root, _, files in os.walk(p):
        for f in files:
            fp = os.path.join(root, f)
            n += 1; s += os.path.getsize(fp)
    return p, n, s

desk = r"C:\Users\gyf07\Desktop"
root = r"D:\蛤蜊机数字孪生项目\01_原始资料"

pairs = [
    (os.path.join(desk, "关于启动第十二届全国大学生机械创新设计大赛2027年数字孪生设计挑战赛季的通知（第5号通知）.pdf"),
     os.path.join(root, "赛事通知", "关于启动第十二届全国大学生机械创新设计大赛2027年数字孪生设计挑战赛季的通知（第5号通知）.pdf")),
    (os.path.join(desk, "数字孪生-仿生青蛙-山东大学.pdf"), os.path.join(root, "范例报告", "数字孪生-仿生青蛙-山东大学.pdf")),
    (os.path.join(desk, "第二阶段报告(改1)_20250315113705.pdf"), os.path.join(root, "范例报告", "第二阶段报告(改1)_20250315113705.pdf")),
    (os.path.join(desk, "广州大学-数字孪生.pdf"), os.path.join(root, "范例报告", "广州大学-数字孪生.pdf")),
    (os.path.join(desk, "说明书2.docx"), os.path.join(root, "本机说明书与报名表", "说明书2.docx")),
    (os.path.join(desk, "蓝鲜智解-项目说明书.docx"), os.path.join(root, "本机说明书与报名表", "蓝鲜智解-项目说明书.docx")),
    (os.path.join(desk, "机电产品创新设计-报名表.docx"), os.path.join(root, "本机说明书与报名表", "机电产品创新设计-报名表.docx")),
    (os.path.join(desk, "机电产品创新设计-作品简介.docx"), os.path.join(root, "本机说明书与报名表", "机电产品创新设计-作品简介.docx")),
    (os.path.join(desk, "NX零件数据清单.xlsx"), os.path.join(root, "零件清单与数据库", "NX零件数据清单.xlsx")),
    (os.path.join(desk, "NxPartDB数据库_20261126.zip"), os.path.join(root, "零件清单与数据库", "NxPartDB数据库_20261126.zip")),
    (os.path.join(desk, "装配体(1).zip"), os.path.join(root, "SW模型", "装配体(1).zip")),
]
dirs = [
    (os.path.join(desk, "蛤蜊机PLC项目_20261127"), os.path.join(root, "PLC工程文档", "蛤蜊机PLC项目_20261127")),
    (os.path.join(desk, "装配体(1)"), os.path.join(root, "SW模型", "装配体(1)-改进前整机")),
    (os.path.join(desk, "暂存箱+水箱装配体"), os.path.join(root, "SW模型", "暂存箱+水箱装配体-下料改进")),
    (r"C:\Users\gyf07\Documents\Automation\项目1", os.path.join(root, "PLC工程文档", "博途V18工程", "项目1_1214C")),
    (r"C:\Users\gyf07\Documents\Automation\项目2", os.path.join(root, "PLC工程文档", "博途V18工程", "项目2_S71500仿真")),
]

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

ok = True
for s, d in pairs:
    if not (os.path.exists(s) and os.path.exists(d)):
        print("MISSING", os.path.basename(s)); ok = False; continue
    same = os.path.getsize(s) == os.path.getsize(d) and md5(s) == md5(d)
    print(("OK  " if same else "DIFF"), os.path.basename(s), os.path.getsize(s))
    ok &= same
for s, d in dirs:
    _, ns, ss = stat(s); _, nd, sd = stat(d)
    same = ns == nd and ss == sd
    print(("OK  " if same else "DIFF"), os.path.basename(s), f"{ns}/{nd} 文件, {ss}/{sd} B")
    ok &= same
print("\n全部一致" if ok else "\n存在差异，需处理")
