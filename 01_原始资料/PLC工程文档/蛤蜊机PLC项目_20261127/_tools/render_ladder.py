#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
梯形图（LAD）SVG 生成器 —— 只覆盖 `梯形图设计.md` 里的 3 个网络
================================================================

覆盖范围（重要，别指望它能画出别的东西）：
  * 网络 2  ：M0.2 电机总使能 / M0.3 手动允许（2 个线圈、2 行）
  * 网络 12 ：毛刷命令级互锁（含一个两分支并联）
  * 网络 13 ：进料命令级互锁 + 限位（含一个两分支并联）
  文档里其余 15 张图是原始内嵌 SVG（base64），来源已不可考、**不可再生**。
  要改那 15 个网络的逻辑，只能手画，或者接受"图与布尔式不一致、以布尔式为准"。

只依赖标准库（re / base64 / argparse / pathlib），Python 3.8+ 即可。

用法
----
  python _tools/render_ladder.py --all                   # 生成 net02/12/13.svg 到当前目录
  python _tools/render_ladder.py 12                      # 只生成网络 12
  python _tools/render_ladder.py 12 --stdout             # 直接打印 SVG 源码
  python _tools/render_ladder.py --embed ../梯形图设计.md  # 生成并写回文档（按图片序号替换）
  python _tools/render_ladder.py --check ../梯形图设计.md  # 只比对：文档里的图与本脚本产物是否一致

`--embed` 的工作方式：把文档里第 i 个 `![svg](data:image/svg+xml;base64,...)` 换成
本脚本对应网络的产物。i 是**硬编码的图片序号**（网络 2 → 第 2 张，即 index 1），
所以**在文档里增删图之后必须改 NETWORKS 里的 img_index**，否则会把错误的图替换掉。
`--embed` 前后都会断言图片总数仍为 18，数量不对直接报错退出，不会写坏文件。

改逻辑的流程
------------
  1. 改下面 net2 / net12 / net13 里的元件序列（看得懂就行，见下面的"元件写法"）
  2. `python _tools/render_ladder.py 12 --stdout` 先看形状对不对
  3. `--embed 梯形图设计.md` 写回，再 `--check` 确认一致
  4. **别忘了同步改文档里该网络的布尔式与地址说明**——图和式不一致比图丑严重得多

元件写法
--------
  一行 = 一个 chain(items, x0, y, ...)，items 是串联元件的列表，元素是二元组：
      ('NO',  'M0.2')      常开触点（双竖线）
      ('NC',  'M0.6')      常闭触点（双竖线 + 斜线）。**标签只写变量名，不要写 '/'**，
                           斜线由 kind='NC' 负责画
      ('COIL','xConv1')    输出线圈（双弧），必须放在一行最后
  并联用 par(上支路items, 下支路items, x_split, y_top, y_bot, ...)，返回合并点 x，
  后面接 chain([('COIL', ...)], 合并点x, y_top, ..., lead_from=合并点x)。

坐标约定（与文档里原图一致）
----------------------------
  viewBox 宽 680；左轨道 x=36、右轨道 x=612，轨道从 y=10 画到 H-10；
  标签在触点正上方 16px、水平居中（x+6）；线色 #b4b2a9、线宽 1.4；字色 #8b897f、12px 等宽。
  行距自己定（y 是元素中心线的纵坐标），并联的上下支路建议差 50~52px。
"""

import argparse
import base64
import re
import sys
from pathlib import Path

W = 680
RAIL_L, RAIL_R = 36, 612
IMG_RE = re.compile(r'!\[svg\]\(data:image/svg\+xml;base64,([A-Za-z0-9+/=]+)\)')
EXPECTED_IMAGES = 18


# --------------------------------------------------------------------------- #
# 绘图原语
# --------------------------------------------------------------------------- #
def _esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def _pitch(label):
    """两个相邻触点左竖线之间的距离：字越长留得越宽，最短 56。"""
    return max(56.0, 6.6 * len(label) + 24.0)


def chain(items, x0, y, L, T, lead_from=RAIL_L, end_at=RAIL_R, draw_tail=True):
    """一行串联元件，返回末端 x。L/T 是线与文字的收集列表。"""
    xs, x = [], float(x0)
    for kind, label in items:
        xs.append(x)
        x += 12.0 if kind == 'COIL' else _pitch(label)

    prev = float(lead_from)
    for (kind, label), xx in zip(items, xs):
        if xx - prev > 0.5:
            L.append(f'<line x1="{prev:g}" y1="{y}" x2="{xx:g}" y2="{y}"/>')
        if kind == 'COIL':
            L.append(f'<path d="M{xx:g} {y - 12} C{xx - 10:g} {y - 6} {xx - 10:g} {y + 6} {xx:g} {y + 12}"/>')
            L.append(f'<path d="M{xx + 12:g} {y - 12} C{xx + 22:g} {y - 6} {xx + 22:g} {y + 6} {xx + 12:g} {y + 12}"/>')
            prev = xx + 12.0
        else:
            L.append(f'<line x1="{xx:g}" y1="{y - 10}" x2="{xx:g}" y2="{y + 10}"/>')
            L.append(f'<line x1="{xx + 12:g}" y1="{y - 10}" x2="{xx + 12:g}" y2="{y + 10}"/>')
            if kind == 'NC':
                L.append(f'<line x1="{xx - 4:g}" y1="{y + 10}" x2="{xx + 16:g}" y2="{y - 10}"/>')
            prev = xx + 12.0
        T.append(f'<text x="{xx + 6:g}" y="{y - 16}">{_esc(label)}</text>')

    if draw_tail and end_at - prev > 0.5:
        L.append(f'<line x1="{prev:g}" y1="{y}" x2="{end_at:g}" y2="{y}"/>')
    return prev


def par(items_a, items_b, x_split, y_top, y_bot, L, T,
        lead_from=RAIL_L, branch_x=None, merge_x=None):
    """两分支并联：x_split 分叉 → 上下各一串 → merge_x 合并，返回合并点 x。"""
    if x_split - lead_from > 0.5:
        L.append(f'<line x1="{lead_from:g}" y1="{y_top}" x2="{x_split:g}" y2="{y_top}"/>')
    L.append(f'<line x1="{x_split:g}" y1="{y_top}" x2="{x_split:g}" y2="{y_bot}"/>')

    bx = branch_x if branch_x is not None else x_split + 18
    end_a = chain(items_a, bx, y_top, L, T, lead_from=x_split, draw_tail=False)
    end_b = chain(items_b, bx, y_bot, L, T, lead_from=x_split, draw_tail=False)

    m = merge_x if merge_x is not None else max(end_a, end_b) + 32
    L.append(f'<line x1="{end_a:g}" y1="{y_top}" x2="{m:g}" y2="{y_top}"/>')
    L.append(f'<line x1="{end_b:g}" y1="{y_bot}" x2="{m:g}" y2="{y_bot}"/>')
    L.append(f'<line x1="{m:g}" y1="{y_top}" x2="{m:g}" y2="{y_bot}"/>')
    return m


def build(height, L, T):
    out = [f'<svg viewBox="0 0 {W} {height}" width="100%" xmlns="http://www.w3.org/2000/svg" height="{height}">',
           '<g stroke="#b4b2a9" stroke-width="1.4" fill="none" stroke-linecap="round">',
           f'<line x1="{RAIL_L}" y1="10" x2="{RAIL_L}" y2="{height - 10}"/>',
           f'<line x1="{RAIL_R}" y1="10" x2="{RAIL_R}" y2="{height - 10}"/>']
    out += L
    out.append('</g>')
    out.append('<g fill="#8b897f" font-family="ui-monospace,Consolas,monospace" font-size="12" text-anchor="middle">')
    out += T
    out.append('</g>')
    out.append('</svg>')
    return '\n'.join(out)


# --------------------------------------------------------------------------- #
# 三个网络的图（与文档布尔式一一对应，改逻辑时两边一起改）
# --------------------------------------------------------------------------- #
def net2():
    """网络 2：M0.2 = M0.0 · xDoorClosed ／ M0.3 = xEStop · xDoorClosed"""
    L, T = [], []
    chain([('NO', 'M0.0'), ('NO', 'xDoor'), ('COIL', 'M0.2')], 90, 48, L, T)
    chain([('NO', 'xEStop'), ('NO', 'xDoor'), ('COIL', 'M0.3')], 90, 124, L, T)
    return build(176, L, T)


def net12():
    """网络 12：M14.0 = (M0.2·M10.2) + (M0.3·xManBrushFwd)；M14.1 = M0.3·xManBrushRev·/M10.2"""
    L, T = [], []
    # 行1：两条并列支路 —— 自动（M0.2·M10.2）∥ 手动（M0.3·xManBFwd）→ M14.0
    m = par([('NO', 'M0.2'), ('NO', 'M10.2')],
            [('NO', 'M0.3'), ('NO', 'xManBFwd')],
            72, 52, 104, L, T, branch_x=96, merge_x=320)
    chain([('COIL', 'M14.0')], m, 52, L, T, lead_from=m)
    # 行2：反转命令
    chain([('NO', 'M0.3'), ('NO', 'xManBRev'), ('NC', 'M10.2'), ('COIL', 'M14.1')], 90, 178, L, T)
    # 行3/4：输出 + 命令级互锁 + 动作超时
    chain([('NO', 'M14.0'), ('NC', 'M0.6'), ('NC', 'M14.1'), ('COIL', 'xBrushFwd')], 90, 248, L, T)
    chain([('NO', 'M14.1'), ('NC', 'M0.6'), ('NC', 'M14.0'), ('COIL', 'xBrushRev')], 90, 318, L, T)
    return build(358, L, T)


def net13():
    """网络 13：M15.0 = M0.2·M12.1；M15.1 = /xBackLim·((M0.2·M10.1·M12.0)+(M0.3·xManFeedR))"""
    L, T = [], []
    # 行1：正转命令
    chain([('NO', 'M0.2'), ('NO', 'M12.1'), ('COIL', 'M15.0')], 90, 48, L, T)
    # 行2：/xBackLim 提到括号外 → 两支并联（自动退回 ∥ 手动后退）
    e = chain([('NC', 'xBackLim')], 90, 118, L, T, draw_tail=False)
    m = par([('NO', 'M0.2'), ('NO', 'M10.1'), ('NO', 'M12.0')],
            [('NO', 'M0.3'), ('NO', 'xManFeedR')],
            e + 20, 118, 170, L, T, lead_from=e + 20, branch_x=e + 40, merge_x=e + 250)
    chain([('COIL', 'M15.1')], m, 118, L, T, lead_from=m)
    # 行3/4：输出 + 互锁 + 前限位 + 超时
    chain([('NO', 'M15.0'), ('NC', 'M15.1'), ('NC', 'xFwdLim'), ('NC', 'M0.6'), ('COIL', 'xFeedFwd')], 90, 254, L, T)
    chain([('NO', 'M15.1'), ('NC', 'M15.0'), ('NC', 'M0.6'), ('COIL', 'xFeedRev')], 90, 324, L, T)
    return build(364, L, T)


# img_index 是"在 .md 里第几张图"，从 0 数。文档增删图后必须改这里。
NETWORKS = {
    2:  dict(img_index=1,  build=net2,  title='网络 2  安全门联锁 M0.2 / 手动允许 M0.3'),
    12: dict(img_index=11, build=net12, title='网络 12 毛刷正反转命令级互锁'),
    13: dict(img_index=12, build=net13, title='网络 13 进料正反转命令级互锁 + 限位'),
}


# --------------------------------------------------------------------------- #
# 命令行
# --------------------------------------------------------------------------- #
def _read_md(path):
    p = Path(path)
    if not p.exists():
        sys.exit(f'找不到文件：{path}')
    return p, p.read_text(encoding='utf-8')


def cmd_render(nums, outdir, to_stdout):
    for n in nums:
        svg = NETWORKS[n]['build']()
        if to_stdout:
            print(f'<!-- {NETWORKS[n]["title"]} -->')
            print(svg)
        else:
            f = Path(outdir) / f'net{n:02d}.svg'
            f.write_text(svg, encoding='utf-8')
            print(f'写出 {f}  ({len(svg)} 字符)')


def _do_embed(md, write):
    p, text = _read_md(md)
    imgs = IMG_RE.findall(text)
    if len(imgs) != EXPECTED_IMAGES:
        sys.exit(f'图片数不是 {EXPECTED_IMAGES}，而是 {len(imgs)}；文档结构已变，'
                 f'先核对 NETWORKS 里的 img_index，不要直接替换')
    bad = []
    for n, meta in NETWORKS.items():
        svg = meta['build']()
        old = base64.b64decode(imgs[meta['img_index']]).decode('utf-8')
        same = (old == svg)
        tag = '一致' if same else '不一致'
        print(f'网络 {n:>2}  img_index={meta["img_index"]:<2} {tag}')
        if not same:
            bad.append(n)
            if write:
                new = base64.b64encode(svg.encode('utf-8')).decode('ascii')
                text = text.replace(imgs[meta['img_index']], new, 1)
    if write and bad:
        p.write_text(text, encoding='utf-8', newline='')
        print(f'已写回 {p}（替换了 {len(bad)} 张：网络 {bad}）')
    elif write:
        print('全部一致，未改动文件')
    return bad


def main(argv=None):
    ap = argparse.ArgumentParser(description='梯形图 SVG 生成器（只覆盖网络 2/12/13）')
    ap.add_argument('net', nargs='*', type=int, help='网络号，可多个；省略则配合 --all')
    ap.add_argument('--all', action='store_true', help='生成全部 3 张')
    ap.add_argument('--outdir', default='.', help='svg 输出目录，默认当前目录')
    ap.add_argument('--stdout', action='store_true', help='打印 SVG 源码而不写文件')
    ap.add_argument('--embed', metavar='MD', help='生成并写回文档（按图片序号替换）')
    ap.add_argument('--check', metavar='MD', help='只比对文档里的图与本脚本产物')
    a = ap.parse_args(argv)

    if a.check:
        bad = _do_embed(a.check, write=False)
        sys.exit(1 if bad else 0)
    if a.embed:
        _do_embed(a.embed, write=True)
        return 0

    nums = sorted(NETWORKS) if a.all else a.net
    if not nums:
        ap.print_help()
        print('\n可用的网络号：', sorted(NETWORKS))
        return 1
    unknown = [n for n in nums if n not in NETWORKS]
    if unknown:
        sys.exit(f'本脚本没有网络 {unknown} 的画法（只覆盖 {sorted(NETWORKS)}）；'
                 f'其余网络请手画，或以文档里的布尔式为准')
    cmd_render(nums, a.outdir, a.stdout)
    return 0


if __name__ == '__main__':
    sys.exit(main())
