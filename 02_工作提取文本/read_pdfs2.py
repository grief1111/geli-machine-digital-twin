# -*- coding: utf-8 -*-
import pymupdf, os
out = r"C:\Users\gyf07\DoubaoWork\chats\2026-11-27\new-chat\work"
files = {
    "gz": r"C:\Users\gyf07\Desktop\广州大学-数字孪生.pdf",
    "stage2": r"C:\Users\gyf07\Desktop\第二阶段报告(改1)_20250315113705.pdf",
}
for k, f in files.items():
    if not os.path.exists(f):
        print(k, "missing"); continue
    doc = pymupdf.open(f)
    parts = []
    for i, p in enumerate(doc, 1):
        parts.append(f"===== PAGE {i} =====\n" + p.get_text("text", sort=True))
    txt = "\n".join(parts)
    open(os.path.join(out, k + ".txt"), "w", encoding="utf-8").write(txt)
    print(k, doc.page_count, "pages,", len(txt), "chars")
