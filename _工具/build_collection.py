# -*- coding: utf-8 -*-
"""
蛤蜊机数字孪生项目 · MD 文档合集生成脚本（存放在 _工具 子目录）
运行：由同目录 bat 启动；重读上级目录所有 Markdown → 渲染成单文件 HTML → 打开浏览器。
左侧目录为分层树：分组 → 文档 → 文档内 h2/h3/h4 标题（可折叠、点击跳转锚点）。
后期 MD 的修改由助手（豆包）完成；本脚本一般不需要手动改动。
"""
import os, re, html, sys, webbrowser

try:
    import markdown
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "markdown", "-q"])
    import markdown

# 脚本在 _工具 子目录，项目根目录为上一级
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "MD文档合集.html")

# 大类划分：目录前缀 -> 合集分组名（新增模块文档后放入对应目录即可自动归入）
GROUP_DIRS = [
    ("思路文档", ["06_思路文档"]),
    ("PLC 程序", ["01_PLC程序"]),
    ("SW 机械模型", ["02_SW机械模型"]),
    ("NX 数字孪生仿真", ["03_NX数字孪生仿真"]),
    ("数据库", ["04_数据库"]),
    ("项目资料", ["05_项目资料"]),
]
# 根目录单列说明文档
ROOT_DOCS = [
    ("归档说明", os.path.join(ROOT, "归档说明.md")),
    ("更新日志", os.path.join(ROOT, "更新日志.md")),
]

# 不纳入合集的文件（各目录占位 README、根目录说明等）
EXCLUDE_FILES = {"README.md", "归档说明.md", "更新日志.md"}


def md_title(path, fallback):
    """取 MD 一级标题作为文档名，取不到用文件名。"""
    try:
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line.startswith("# "):
                return line[2:].strip() or fallback
    except OSError:
        pass
    return fallback


def scan_group(dirs):
    """扫描给定目录下的所有 .md，返回 [(标题, 路径), ...]，按文件名排序。"""
    out = []
    for d in dirs:
        base = os.path.join(ROOT, d)
        if not os.path.isdir(base):
            continue
        for dirpath, _, files in os.walk(base):
            for fn in sorted(files):
                if not fn.lower().endswith(".md") or fn in EXCLUDE_FILES:
                    continue
                full = os.path.join(dirpath, fn)
                out.append((md_title(full, os.path.splitext(fn)[0]), full))
    out.sort(key=lambda x: x[0])
    return out


groups = []
for gname, dirs in GROUP_DIRS:
    docs = scan_group(dirs)
    if docs:
        groups.append((gname, docs))
groups.append(("归档说明", ROOT_DOCS))

md = markdown.Markdown(extensions=["tables", "fenced_code", "toc"])

HEAD_RE = re.compile(r'<h([234]) id="([^"]+)">(.*?)</h\1>', re.S)


def plain(text):
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(text).strip()


def extract_headings(body):
    """返回 [(level, id, 文本), ...]，按文档流顺序。"""
    out = []
    for m in HEAD_RE.finditer(body):
        lvl, hid, raw = int(m.group(1)), m.group(2), m.group(3)
        txt = plain(raw)
        if txt:
            out.append((lvl, hid, txt))
    return out


sections, nav, idx = [], [], 0
for gname, docs in groups:
    nav.append(f'<div class="nav-group">{html.escape(gname)}</div>')
    for title, path in docs:
        if not os.path.exists(path):
            continue
        text = open(path, encoding="utf-8").read()
        md.reset()
        body = md.convert(text)
        sid = f"doc{idx}"
        rel = os.path.relpath(path, ROOT)
        headings = extract_headings(body)

        # 子标题树
        sub_items = []
        for lvl, hid, htxt in headings:
            sub_items.append(
                f'<li class="lv{lvl}">'
                f'<a href="#{hid}" data-doc="{sid}" data-anchor="{hid}">{html.escape(htxt)}</a></li>'
            )
        sub_html = "\n".join(sub_items)
        no_sub = " no-sub" if not headings else ""

        nav.append(
            f'<div class="nav-item collapsed{no_sub}" data-doc="{sid}">'
            f'<div class="nav-row"><span class="arrow"></span>'
            f'<a class="nav-doc" href="#{sid}" data-target="{sid}">{html.escape(title)}</a>'
            f'</div>'
            f'<ul class="sub">{sub_html}</ul>'
            f'</div>'
        )
        sections.append(
            f'<section id="{sid}" class="doc" data-title="{html.escape(title)}">'
            f'<div class="doc-meta">{html.escape(rel)}</div>{body}</section>'
        )
        idx += 1

nav_html = "\n".join(nav)
body_html = "\n".join(sections)

page = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>蛤蜊机数字孪生项目 · MD 文档合集</title>
<style>
:root{{--bg:#f5f6f8;--panel:#fff;--ink:#1f2329;--sub:#646a73;--line:#e5e6eb;--accent:#2563e8;--code:#f2f3f5}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:"Microsoft YaHei","Segoe UI",sans-serif;color:var(--ink);background:var(--bg)}}
header{{padding:14px 22px;background:var(--panel);border-bottom:1px solid var(--line);font-size:17px;font-weight:600}}
header small{{color:var(--sub);font-weight:400;margin-left:10px}}
.wrap{{display:flex;min-height:calc(100vh - 51px)}}
nav{{width:300px;flex:none;border-right:1px solid var(--line);background:var(--panel);padding:10px 0;overflow-y:auto;position:sticky;top:0;height:calc(100vh - 51px)}}
.nav-group{{padding:14px 20px 6px;font-size:12px;color:var(--sub)}}
.nav-row{{display:flex;align-items:center;gap:4px}}
.nav-doc{{display:flex;flex:1;gap:8px;align-items:center;padding:7px 12px 7px 4px;color:var(--ink);text-decoration:none;font-size:14px;border-left:3px solid transparent}}
.nav-doc:hover{{background:var(--bg)}}
.nav-doc.active{{color:var(--accent);border-left-color:var(--accent);background:#f0f5ff}}
.nav-doc .dot{{width:6px;height:6px;border-radius:50%;background:#c9cdd4;flex:none}}
.nav-doc.active .dot{{background:var(--accent)}}
.arrow{{display:inline-block;width:16px;flex:none;cursor:pointer;color:var(--sub);font-size:11px;user-select:none;text-align:center;padding-left:8px}}
.arrow::before{{content:'▾'}}
.nav-item.collapsed .arrow::before{{content:'▸'}}
.nav-item.no-sub .arrow{{visibility:hidden}}
.nav-item.collapsed .sub{{display:none}}
.sub{{list-style:none;margin:0;padding:0}}
.sub li a{{display:block;padding:6px 12px 6px 38px;font-size:13px;color:var(--sub);text-decoration:none;border-left:3px solid transparent}}
.sub li.lv3 a{{padding-left:50px}}
.sub li.lv4 a{{padding-left:62px}}
.sub li a:hover{{background:var(--bg);color:var(--ink)}}
.sub li a.active{{color:var(--accent);background:#f0f5ff;border-left-color:var(--accent)}}
main{{flex:1;padding:28px 36px;overflow-x:auto}}
.doc{{display:none;max-width:980px;margin:0 auto;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:30px 38px}}
.doc.show{{display:block}}
.doc-meta{{font-size:12px;color:var(--sub);margin-bottom:18px;padding-bottom:10px;border-bottom:1px dashed var(--line)}}
h1{{font-size:24px;margin:.2em 0 .6em}} h2{{font-size:19px;margin:1.4em 0 .6em;border-bottom:1px solid var(--line);padding-bottom:6px}}
h3{{font-size:16px;margin:1.2em 0 .5em}} h4{{font-size:14px}}
p{{line-height:1.75;margin:.6em 0}}
table{{border-collapse:collapse;width:100%;margin:1em 0;font-size:13.5px}}
th,td{{border:1px solid var(--line);padding:7px 10px;text-align:left;vertical-align:top}}
th{{background:var(--bg)}} tr:nth-child(even) td{{background:#fafbfc}}
code{{background:var(--code);padding:1px 5px;border-radius:4px;font-size:12.5px;font-family:Consolas,monospace}}
pre{{background:#1f2329;color:#e6e8eb;padding:14px;border-radius:8px;overflow-x:auto}}
pre code{{background:none;color:inherit;padding:0}}
blockquote{{margin:1em 0;padding:6px 14px;border-left:3px solid var(--accent);background:#f0f5ff;color:var(--sub)}}
ul,ol{{padding-left:1.6em}} li{{margin:.3em 0}}
a{{color:var(--accent)}}
strong{{font-weight:600}}
</style></head>
<body>
<header>蛤蜊机数字孪生项目 · MD 文档合集<small>共 {idx} 份，离线本地浏览</small></header>
<div class="wrap">
<nav>{nav_html}</nav>
<main>{body_html}</main>
</div>
<script>
const docs=[...document.querySelectorAll('.doc')];
const docLinks=[...document.querySelectorAll('.nav-doc')];
const subLinks=[...document.querySelectorAll('.sub a')];
let observer=null;

function observeHeadings(docId){{
  if(observer){{observer.disconnect();observer=null;}}
  const doc=document.getElementById(docId);
  if(!doc)return;
  const heads=[...doc.querySelectorAll('h2,h3,h4')];
  observer=new IntersectionObserver(entries=>{{
    entries.forEach(en=>{{
      if(en.isIntersecting){{
        const link=document.querySelector(`.sub a[data-anchor="${{en.target.id}}"]`);
        if(link)subLinks.forEach(x=>x.classList.toggle('active',x===link));
      }}
    }});
  }},{{root:null,rootMargin:'-80px 0px -70% 0px'}});
  heads.forEach(h=>observer.observe(h));
}}

function show(docId, expand){{
  docs.forEach(d=>d.classList.toggle('show',d.id===docId));
  docLinks.forEach(a=>a.classList.toggle('active',a.dataset.target===docId));
  const item=document.querySelector(`.nav-item[data-doc="${{docId}}"]`);
  if(expand && item)item.classList.remove('collapsed');
  observeHeadings(docId);
  history.replaceState(null,'','#'+docId);
}}

docLinks.forEach(a=>a.addEventListener('click',e=>{{e.preventDefault();show(a.dataset.target,true);}}));

document.querySelectorAll('.arrow').forEach(ar=>{{
  ar.addEventListener('click',e=>{{
    e.preventDefault();e.stopPropagation();
    ar.closest('.nav-item').classList.toggle('collapsed');
  }});
}});

subLinks.forEach(a=>a.addEventListener('click',e=>{{
  e.preventDefault();
  const docId=a.dataset.doc, anc=a.dataset.anchor;
  show(docId,true);
  const el=document.getElementById(anc);
  if(el)setTimeout(()=>el.scrollIntoView({{behavior:'smooth',block:'start'}}),60);
  subLinks.forEach(x=>x.classList.toggle('active',x===a));
}}));

const hash=location.hash.slice(1);
show(docs.some(d=>d.id===hash)?hash:docs[0].id);
</script>
</body></html>"""

open(OUT, "w", encoding="utf-8").write(page)
print(f"已生成 {idx} 份文档 → {OUT}")
webbrowser.open("file:///" + OUT.replace("\\", "/"))
