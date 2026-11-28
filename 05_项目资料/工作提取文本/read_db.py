# -*- coding: utf-8 -*-
import zipfile, re
zp = r"C:\Users\gyf07\Desktop\NxPartDB数据库_20261126.zip"
z = zipfile.ZipFile(zp)
print("===== 还原说明.txt =====")
print(z.read("还原说明.txt").decode("utf-8"))
sql = z.read("NxPartDB_full.sql").decode("utf-8", errors="replace")
print("\n===== SQL 头部 120 行 =====")
print("\n".join(sql.splitlines()[:120]))
print("\n===== SQL 中的表名/CREATE =====")
for m in re.findall(r"(?im)^\s*(CREATE\s+TABLE\s+\S+|CREATE\s+DATABASE\s+\S+)", sql):
    print(m)
print("\n===== SQL 行数 / 字符数 =====", len(sql.splitlines()), len(sql))
