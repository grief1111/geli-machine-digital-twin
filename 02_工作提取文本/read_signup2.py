# -*- coding: utf-8 -*-
import docx
for p in [r"C:\Users\gyf07\Desktop\机电产品创新设计-报名表.docx",
          r"C:\Users\gyf07\Desktop\机电产品创新设计-作品简介.docx"]:
    print("="*20, p.split("\\")[-1], "="*20)
    d = docx.Document(p)
    for t in d.tables:
        for row in t.rows:
            cells = [c.text.strip().replace("\n", " ") for c in row.cells]
            line = " | ".join([x for x in cells if x])
            if line:
                print(line)
    for para in d.paragraphs:
        if para.text.strip():
            print(para.text.strip())
