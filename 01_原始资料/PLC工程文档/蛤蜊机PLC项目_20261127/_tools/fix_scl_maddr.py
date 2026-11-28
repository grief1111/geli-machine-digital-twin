# -*- coding: utf-8 -*-
"""把 SCL 代码块里的裸 M 地址（M0.0 / M10.1）改成带百分号的 %M0.0。
SCL 里裸写 M10.1 会被当成符号名，编译报"变量未声明"；LAD 不受影响。
只在 ``` 代码块内替换，正文说明文字不动。
"""
import io
import re
import sys

FENCE = "`" * 3
PAT = re.compile(r'(?<![\w%"])(M\d+\.\d+)')


def main(path):
    lines = io.open(path, encoding="utf-8").read().split("\n")
    out, inblock, cnt = [], False, 0
    for ln in lines:
        if ln.strip().startswith(FENCE):
            inblock = not inblock
            out.append(ln)
            continue
        if inblock:
            new, n = PAT.subn(r"%\1", ln)
            cnt += n
            out.append(new)
        else:
            out.append(ln)
    io.open(path, "w", encoding="utf-8").write("\n".join(out))
    print("代码块内替换处数:", cnt)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "PLC编程架构与接线指南.md")
