# -*- coding: utf-8 -*-
import re, sys

def strings(path, minlen=3):
    data = open(path, "rb").read()
    out = set()
    # UTF-16LE
    for enc in ("utf-16-le", "utf-8"):
        try:
            t = data.decode(enc, errors="ignore")
            for m in re.findall(r"[\u4e00-\u9fa5A-Za-z0-9_]{3,}", t):
                out.add(m)
        except Exception:
            pass
    return out

for proj in ["项目1", "项目2"]:
    plf = rf"C:\Users\gyf07\Documents\Automation\{proj}\System\PEData.plf"
    s = strings(plf)
    kw = [x for x in s if re.search(r"DB_|x[A-Z]|Conv|Brush|Feed|Lift|Heater|Push|Water|Material|Gel|蛤蜊|筛|毛刷|升降|加热|传送|推板|1214|1500|CPU", x)]
    print("="*15, proj, f"({len(s)} 个标识符)", "="*15)
    for x in sorted(kw)[:80]:
        print(x)
