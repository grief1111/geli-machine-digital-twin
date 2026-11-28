#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
梯形图（LAD）SVG 生成器 · 全覆盖版
==================================
覆盖 `梯形图设计.md` 的**全部 18 个网络**（原 render_ladder.py 只覆盖 2/12/13）。

原语（在 chain 的 items 里用）：
    ('NO',   'xStart')             常开触点
    ('NC',   'M0.6')               常闭（标签不写 /，斜线自动画）
    ('P',    'xStart')             上升沿触点（触点内加 ↑）
    ('COIL', 'xConv1')             普通线圈
    ('SET',  'M10.1')              置位线圈 (S)
    ('RST',  'M10.1')              复位线圈 (R)
    ('CMP',  'MD34 >= 90.0')       比较触点（方框，内写表达式）
    ('TON',  'T1|30s')             定时器块，格式 名称|预设值

并联用 par(a, b, ...)，返回合并点 x。

用法：
    python _tools/render_all.py 6 --svg out.svg      # 单张预览
    python _tools/render_all.py --all --outdir svg   # 全部导出
    python _tools/render_all.py --embed ../梯形图设计.md
    python _tools/render_all.py --check ../梯形图设计.md
"""
import argparse
import base64
import re
import sys
from pathlib import Path

W = 680
RAIL_L, RAIL_R = 36, 612
IMG_RE = re.compile(r'!\[svg\]\(data:image/svg\+xml;base64,([A-Za-z0-9+/=]+)\)')


def _esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def _pitch(kind, label):
    if kind in ('SET', 'RST'):
        return 40.0
    if kind == 'COIL':
        return 32.0
    if kind == 'TON':
        return 112.0
    if kind == 'CMP':
        return max(78.0, 7.4 * len(label) + 30.0)
    return max(60.0, 7.6 * len(label) + 26.0)


def _elem(kind, label, x, y, L, T):
    """画一个元件，返回它右侧的 x（下一段的起点）。"""
    if kind in ('COIL', 'SET', 'RST'):
        # 线圈：双弧 + 外框方框；SET/RST 在方框内写 S/R
        L.append(f'<path d="M{x:g} {y - 12} C{x - 10:g} {y - 6} {x - 10:g} {y + 6} {x:g} {y + 12}"/>')
        L.append(f'<path d="M{x + 12:g} {y - 12} C{x + 22:g} {y - 6} {x + 22:g} {y + 6} {x + 12:g} {y + 12}"/>')
        if kind in ('SET', 'RST'):
            L.append(f'<rect x="{x + 1:g}" y="{y - 15:g}" width="22" height="30" rx="2"/>')
            T.append(f'<text x="{x + 12:g}" y="{y + 5}" font-size="13">{"S" if kind == "SET" else "R"}</text>')
        T.append(f'<text x="{x + 6:g}" y="{y - 22}">{_esc(label)}</text>')
        return x + 24.0

    if kind == 'TON':
        name, pt = label.split('|')
        w, h = 74.0, 46.0
        L.append(f'<rect x="{x:g}" y="{y - h / 2:g}" width="{w:g}" height="{h:g}" rx="2"/>')
        # 左侧两个输入引脚
        L.append(f'<line x1="{x - 10:g}" y1="{y - 10:g}" x2="{x:g}" y2="{y - 10:g}"/>')
        L.append(f'<line x1="{x - 10:g}" y1="{y + 12:g}" x2="{x:g}" y2="{y + 12:g}"/>')
        # 右侧 Q 输出
        L.append(f'<line x1="{x + w:g}" y1="{y:g}" x2="{x + w + 10:g}" y2="{y:g}"/>')
        T.append(f'<text x="{x + w / 2:g}" y="{y - 2}" font-size="12">TON</text>')
        T.append(f'<text x="{x + w / 2:g}" y="{y + 14}" font-size="10">{_esc(name)}</text>')
        T.append(f'<text x="{x + w / 2:g}" y="{y + h / 2 + 14:g}" font-size="10">{_esc(pt)}</text>')
        T.append(f'<text x="{x - 14:g}" y="{y - 14:g}" font-size="10" text-anchor="end">IN</text>')
        T.append(f'<text x="{x + w + 14:g}" y="{y - 6:g}" font-size="10" text-anchor="start">Q</text>')
        return x + w + 20.0

    if kind == 'CMP':
        w = max(64.0, 7.2 * len(label) + 20.0)
        L.append(f'<rect x="{x:g}" y="{y - 12:g}" width="{w:g}" height="24" rx="2"/>')
        T.append(f'<text x="{x + w / 2:g}" y="{y + 4}" font-size="11">{_esc(label)}</text>')
        return x + w + 8.0

    # NO / NC / P
    L.append(f'<line x1="{x:g}" y1="{y - 10}" x2="{x:g}" y2="{y + 10}"/>')
    L.append(f'<line x1="{x + 12:g}" y1="{y - 10}" x2="{x + 12:g}" y2="{y + 10}"/>')
    if kind == 'NC':
        L.append(f'<line x1="{x - 4:g}" y1="{y + 10}" x2="{x + 16:g}" y2="{y - 10}"/>')
    if kind == 'P':
        T.append(f'<text x="{x + 6:g}" y="{y + 4}" font-size="11">&#8593;</text>')
    T.append(f'<text x="{x + 6:g}" y="{y - 16}">{_esc(label)}</text>')
    return x + 12.0


def chain(items, x0, y, L, T, lead_from=RAIL_L, end_at=RAIL_R, draw_tail=True):
    prev = float(lead_from)
    for kind, label in items:
        if x0 - prev > 0.5 and prev == float(lead_from):
            L.append(f'<line x1="{prev:g}" y1="{y}" x2="{x0:g}" y2="{y}"/>')
            prev = float(x0)
        if x0 - prev > 0.5:
            L.append(f'<line x1="{prev:g}" y1="{y}" x2="{x0:g}" y2="{y}"/>')
        prev = _elem(kind, label, float(x0), y, L, T)
        x0 = prev + 0.0
        x0 = x0 + _pitch(kind, label) - (24.0 if kind in ('COIL', 'SET', 'RST') else 0.0)
    if draw_tail and end_at - prev > 0.5:
        L.append(f'<line x1="{prev:g}" y1="{y}" x2="{end_at:g}" y2="{y}"/>')
    return prev


def chain2(items, x0, y, L, T, lead_from=RAIL_L, end_at=RAIL_R, draw_tail=True):
    """干净的串联：先算每个元件的左边界，再逐个画。"""
    xs, x = [], float(x0)
    for kind, label in items:
        xs.append(x)
        x += _pitch(kind, label)
    prev = float(lead_from)
    for (kind, label), xx in zip(items, xs):
        if xx - prev > 0.5:
            L.append(f'<line x1="{prev:g}" y1="{y}" x2="{xx:g}" y2="{y}"/>')
        prev = _elem(kind, label, xx, y, L, T)
    if draw_tail and end_at - prev > 0.5:
        L.append(f'<line x1="{prev:g}" y1="{y}" x2="{end_at:g}" y2="{y}"/>')
    return prev


def par(items_a, items_b, x_split, y_top, y_bot, L, T,
        lead_from=RAIL_L, branch_x=None, merge_x=None):
    if x_split - lead_from > 0.5:
        L.append(f'<line x1="{lead_from:g}" y1="{y_top}" x2="{x_split:g}" y2="{y_top}"/>')
    L.append(f'<line x1="{x_split:g}" y1="{y_top}" x2="{x_split:g}" y2="{y_bot}"/>')
    bx = branch_x if branch_x is not None else x_split + 18
    end_a = chain2(items_a, bx, y_top, L, T, lead_from=x_split, draw_tail=False)
    end_b = chain2(items_b, bx, y_bot, L, T, lead_from=x_split, draw_tail=False)
    m = merge_x if merge_x is not None else max(end_a, end_b) + 30
    L.append(f'<line x1="{end_a:g}" y1="{y_top}" x2="{m:g}" y2="{y_top}"/>')
    L.append(f'<line x1="{end_b:g}" y1="{y_bot}" x2="{m:g}" y2="{y_bot}"/>')
    L.append(f'<line x1="{m:g}" y1="{y_top}" x2="{m:g}" y2="{y_bot}"/>')
    return m


def build(height, L, T, w=W, rail_r=RAIL_R):
    out = [f'<svg viewBox="0 0 {w} {height}" width="100%" xmlns="http://www.w3.org/2000/svg" height="{height}">',
           '<g stroke="#b4b2a9" stroke-width="1.4" fill="none" stroke-linecap="round">',
           f'<line x1="{RAIL_L}" y1="10" x2="{RAIL_L}" y2="{height - 10}"/>',
           f'<line x1="{rail_r}" y1="10" x2="{rail_r}" y2="{height - 10}"/>']
    out += L
    out.append('</g>')
    out.append('<g fill="#8b897f" font-family="ui-monospace,Consolas,monospace" font-size="12" text-anchor="middle">')
    out += T
    out.append('</g>')
    out.append('</svg>')
    return '\n'.join(out)


X0 = 92


# --------------------------------------------------------------------------- #
# 18 个网络
# --------------------------------------------------------------------------- #
def net1():
    """M0.0 = (xStart + M0.0) · /xStop · xEStop"""
    L, T = [], []
    m = par([('NO', 'xStart')], [('NO', 'M0.0')], 76, 52, 104, L, T,
            branch_x=96, merge_x=176)
    chain2([('NC', 'xStop'), ('NO', 'xEStop'), ('COIL', 'M0.0')], 206, 52, L, T, lead_from=176)
    return build(150, L, T)


def net2():
    """M0.2 = M0.0 · xDoorClosed ；M0.3 = xEStop · xDoorClosed"""
    L, T = [], []
    chain2([('NO', 'M0.0'), ('NO', 'xDoorClosed'), ('COIL', 'M0.2')], X0, 48, L, T)
    chain2([('NO', 'xEStop'), ('NO', 'xDoorClosed'), ('COIL', 'M0.3')], X0, 124, L, T)
    return build(176, L, T)


def net3():
    """M0.1 = 10 支路并联"""
    L, T = [], []
    rows = [
        [('NC', 'xEStop')],
        [('NO', 'xWaterHigh')],
        [('NC', 'xDoorClosed')],
        [('NO', 'M0.0'), ('NC', 'xWaterLow')],
        [('NO', 'M0.5')],
        [('NO', 'M0.6')],
        [('NO', 'M1.0')],
        [('NO', 'M14.0'), ('NO', 'M14.1')],
        [('NO', 'M15.0'), ('NO', 'M15.1')],
        [('NO', 'M16.0'), ('NO', 'M16.1')],
    ]
    y0, dy = 46, 46
    ys = [y0 + i * dy for i in range(len(rows))]
    xs = 96
    L.append(f'<line x1="{RAIL_L}" y1="{ys[0]}" x2="{xs}" y2="{ys[0]}"/>')
    L.append(f'<line x1="{xs}" y1="{ys[0]}" x2="{xs}" y2="{ys[-1]}"/>')
    ends = [chain2(r, xs + 16, y, L, T, lead_from=xs, draw_tail=False) for r, y in zip(rows, ys)]
    m = max(ends) + 26
    for e, y in zip(ends, ys):
        L.append(f'<line x1="{e:g}" y1="{y}" x2="{m:g}" y2="{y}"/>')
    L.append(f'<line x1="{m:g}" y1="{ys[0]}" x2="{m:g}" y2="{ys[-1]}"/>')
    chain2([('COIL', 'M0.1')], m, ys[0], L, T, lead_from=m)
    return build(ys[-1] + 42, L, T)


def net4():
    """xStart↑·M0.0·xDoorClosed·M10.0·xLiftUpLim·/xWaterLow → (S) M10.1, (R) M10.0"""
    L, T = [], []
    chain2([('P', 'xStart'), ('NO', 'M0.0'), ('NO', 'xDoorClosed'), ('NO', 'M10.0'),
            ('NO', 'xLiftUpLim'), ('NC', 'xWaterLow'),
            ('SET', 'M10.1'), ('RST', 'M10.0')], X0 - 6, 52, L, T)
    return build(110, L, T)


def net5():
    """步进复位 + 无步自愈"""
    L, T = [], []
    y, dy = 46, 76
    targets = ['M10.1', 'M10.2', 'M10.3', 'M10.4']
    nexts = ['M10.2', 'M10.3', 'M10.4', 'M10.0']
    for tgt, nxt in zip(targets, nexts):
        m = par([('NO', nxt)], [('NC', 'M0.0')], 88, y, y + 40, L, T, branch_x=108, merge_x=210)
        chain2([('RST', tgt)], m + 6, y, L, T, lead_from=m)
        y += dy
    # R M12.0 = /M10.2
    chain2([('NC', 'M10.2'), ('RST', 'M12.0')], X0 - 6, y, L, T)
    y += 58
    # R M12.1 = xPushFwdLim + /M10.2   （一个线圈，两条并联支路）
    m = par([('NO', 'xPushFwdLim')], [('NC', 'M10.2')], 88, y, y + 40, L, T, branch_x=108, merge_x=290)
    chain2([('RST', 'M12.1')], m + 6, y, L, T, lead_from=m)
    y += 96
    # R M13.0 = /M10.3
    chain2([('NC', 'M10.3'), ('RST', 'M13.0')], X0 - 6, y, L, T)
    y += 56
    # 无步自愈：所有步都为 0 → S M10.0
    chain2([('NC', 'M10.0'), ('NC', 'M10.1'), ('NC', 'M10.2'), ('NC', 'M10.3'), ('NC', 'M10.4'),
            ('SET', 'M10.0')], X0 - 26, y, L, T)
    return build(y + 46, L, T)


def net6():
    """步1 清洗：M10.1 · /xWaterLow · [TON T1 30s] → (S) M10.2"""
    L, T = [], []
    chain2([('NO', 'M10.1'), ('NC', 'xWaterLow'), ('TON', 'T1|30s'), ('SET', 'M10.2')], X0 - 8, 66, L, T)
    return build(120, L, T)


def net7():
    """步2 进料：三条"""
    L, T = [], []
    chain2([('NO', 'M10.2'), ('NO', 'xPushBackLim'), ('NO', 'xMaterial'), ('NC', 'M12.0'),
            ('SET', 'M12.1')], X0 - 8, 48, L, T)
    chain2([('NO', 'M10.2'), ('NO', 'xPushFwdLim'), ('SET', 'M12.0')], X0 - 8, 112, L, T)
    chain2([('NO', 'M10.2'), ('NO', 'M12.0'), ('NO', 'xPushBackLim'), ('SET', 'M10.3')], X0 - 8, 176, L, T)
    return build(216, L, T)


def net8():
    """步3 加热：上端 + 到温 + T2 20s → M13.0；M13.0 + 下限位 → M10.4"""
    L, T = [], []
    chain2([('NO', 'M10.3'), ('NO', 'xLiftUpLim'), ('NO', 'M0.4'), ('TON', 'T2|20s'),
            ('SET', 'M13.0')], X0 - 8, 66, L, T)
    chain2([('NO', 'M10.3'), ('NO', 'M13.0'), ('NO', 'xLiftDownLim'), ('SET', 'M10.4')], X0 - 8, 148, L, T)
    return build(196, L, T)


def net9():
    """步4 分离：M10.4 · [TON T3 45s] → (S) M10.0"""
    L, T = [], []
    chain2([('NO', 'M10.4'), ('TON', 'T3|45s'), ('SET', 'M10.0')], X0, 66, L, T)
    return build(120, L, T)


def net10():
    """传送带：M0.2·M10.1·/xWaterLow·/M0.6"""
    L, T = [], []
    for i, c in enumerate(['xConv1', 'xConv2']):
        chain2([('NO', 'M0.2'), ('NO', 'M10.1'), ('NC', 'xWaterLow'), ('NC', 'M0.6'),
                ('COIL', c)], X0 - 6, 48 + i * 74, L, T)
    return build(158, L, T)


def net11():
    """喷淋：M0.2·M10.1·/xWaterLow·/M0.6"""
    L, T = [], []
    chain2([('NO', 'M0.2'), ('NO', 'M10.1'), ('NC', 'xWaterLow'), ('NC', 'M0.6'),
            ('COIL', 'xSprayValve')], X0 - 6, 48, L, T)
    return build(106, L, T)


def net12():
    """毛刷：M14.0 = (M0.2·M10.1)+(M0.3·xManBrushFwd)；M14.1 = M0.3·xManBrushRev·/M10.1"""
    L, T = [], []
    m = par([('NO', 'M0.2'), ('NO', 'M10.1')],
            [('NO', 'M0.3'), ('NO', 'xManBrushFwd')],
            84, 52, 104, L, T, branch_x=104, merge_x=296)
    chain2([('COIL', 'M14.0')], m + 6, 52, L, T, lead_from=m)
    chain2([('NO', 'M0.3'), ('NO', 'xManBrushRev'), ('NC', 'M10.1'), ('COIL', 'M14.1')], X0 - 6, 178, L, T)
    chain2([('NO', 'M14.0'), ('NC', 'M0.6'), ('NC', 'M14.1'), ('COIL', 'xBrushFwd')], X0 - 6, 248, L, T)
    chain2([('NO', 'M14.1'), ('NC', 'M0.6'), ('NC', 'M14.0'), ('COIL', 'xBrushRev')], X0 - 6, 318, L, T)
    return build(358, L, T)


def net13():
    """进料：M15.0 = M0.2·M12.1；M15.1 = /xPushBackLim·((M0.2·M10.2·M12.0)+(M0.3·xManFeedRev))"""
    L, T = [], []
    chain2([('NO', 'M0.2'), ('NO', 'M12.1'), ('COIL', 'M15.0')], X0 - 6, 48, L, T)
    e = chain2([('NC', 'xPushBackLim')], X0 - 6, 118, L, T, draw_tail=False)
    m = par([('NO', 'M0.2'), ('NO', 'M10.2'), ('NO', 'M12.0')],
            [('NO', 'M0.3'), ('NO', 'xManFeedRev')],
            e + 74, 118, 170, L, T, lead_from=e + 74, branch_x=e + 94, merge_x=e + 320)
    chain2([('COIL', 'M15.1')], m + 6, 118, L, T, lead_from=m)
    chain2([('NO', 'M15.0'), ('NC', 'M15.1'), ('NC', 'xPushFwdLim'), ('NC', 'M0.6'),
            ('COIL', 'xFeedFwd')], X0 - 6, 254, L, T)
    chain2([('NO', 'M15.1'), ('NC', 'M15.0'), ('NC', 'M0.6'), ('COIL', 'xFeedRev')], X0 - 6, 324, L, T)
    return build(364, L, T)


def net14():
    """升降：M16.0 = M0.2·/M13.0·/M10.4；M16.1 = M0.2·M10.3·M13.0"""
    L, T = [], []
    chain2([('NO', 'M0.2'), ('NC', 'M13.0'), ('NC', 'M10.4'), ('COIL', 'M16.0')], X0 - 6, 48, L, T)
    chain2([('NO', 'M0.2'), ('NO', 'M10.3'), ('NO', 'M13.0'), ('COIL', 'M16.1')], X0 - 6, 112, L, T)
    chain2([('NO', 'M16.0'), ('NC', 'M16.1'), ('NC', 'xLiftUpLim'), ('NC', 'M0.6'),
            ('COIL', 'xLiftUp')], X0 - 6, 182, L, T)
    chain2([('NO', 'M16.1'), ('NC', 'M16.0'), ('NC', 'xLiftDownLim'), ('NC', 'M0.6'),
            ('COIL', 'xLiftDown')], X0 - 6, 248, L, T)
    return build(288, L, T)


def net15():
    """滚筒筛：M0.2·M10.4·/M0.6"""
    L, T = [], []
    chain2([('NO', 'M0.2'), ('NO', 'M10.4'), ('NC', 'M0.6'), ('COIL', 'xCentrifuge')], X0 - 6, 48, L, T)
    return build(106, L, T)


def net16():
    """水温搬运：两条 MOVE"""
    L, T = [], []
    chain2([('CMP', 'MOVE rTemp → MD34')], X0, 48, L, T)
    chain2([('CMP', 'MOVE MD34 → rTempPV')], X0, 112, L, T)
    return build(154, L, T)


def net17():
    """加热棒：10 触点（标签缩写以适配画布）+ M0.4/M0.5 回差自锁"""
    L, T = [], []
    W17, R17 = 880, 818
    chain2([('NO', 'M0.0'), ('NO', 'xDoor'), ('NO', 'M10.3'), ('NO', 'xUpLim'),
            ('NC', 'xWaterL'), ('NC', 'xWaterH'), ('NC', 'M0.5'), ('NC', 'M0.4'),
            ('NC', 'M0.6'), ('NC', 'M1.0'), ('COIL', 'xHeater')], 84, 48, L, T, end_at=R17)
    m = par([('CMP', 'MD34>=90')], [('NO', 'M0.4'), ('CMP', 'MD34>85')], 96, 134, 188, L, T,
            branch_x=112, merge_x=300)
    chain2([('COIL', 'M0.4')], m + 6, 134, L, T, lead_from=m)
    m2 = par([('CMP', 'MD34>=98')], [('NO', 'M0.5'), ('CMP', 'MD34>95')], 96, 248, 302, L, T,
             branch_x=112, merge_x=300)
    chain2([('COIL', 'M0.5')], m2 + 6, 248, L, T, lead_from=m2)
    return build(346, L, T, w=W17, rail_r=R17)


def net18():
    """超时：T4/T5 → S M0.6；T6 → S M1.0；/M0.0 → R"""
    L, T = [], []
    m = par([('NO', 'xFeedFwd')], [('NO', 'xFeedRev')], 96, 46, 98, L, T, branch_x=112, merge_x=250)
    chain2([('TON', 'T4|5s'), ('SET', 'M0.6')], m + 8, 46, L, T, lead_from=m)
    m2 = par([('NO', 'xLiftUp')], [('NO', 'xLiftDown')], 96, 156, 208, L, T, branch_x=112, merge_x=250)
    chain2([('TON', 'T5|8s'), ('SET', 'M0.6')], m2 + 8, 156, L, T, lead_from=m2)
    chain2([('NO', 'M10.3'), ('NO', 'M0.4'), ('TON', 'T6|15min'), ('SET', 'M1.0')], X0 - 8, 276, L, T)
    chain2([('NC', 'M0.0'), ('RST', 'M0.6')], X0, 344, L, T)
    chain2([('NC', 'M0.0'), ('RST', 'M1.0')], X0, 396, L, T)
    return build(436, L, T)


NETWORKS = {
    1: net1, 2: net2, 3: net3, 4: net4, 5: net5, 6: net6,
    7: net7, 8: net8, 9: net9, 10: net10, 11: net11, 12: net12,
    13: net13, 14: net14, 15: net15, 16: net16, 17: net17, 18: net18,
}


def _read_md(path):
    p = Path(path)
    if not p.exists():
        sys.exit(f'找不到文件：{path}')
    return p, p.read_text(encoding='utf-8')


def _all_svg():
    return {n: f() for n, f in NETWORKS.items()}


def cmd_embed(md, write):
    p, text = _read_md(md)
    imgs = IMG_RE.findall(text)
    if len(imgs) != 18:
        sys.exit(f'文档里有 {len(imgs)} 张图，不是 18 张；结构已变，先核对再替换')
    svgs = _all_svg()
    changed = []
    for n in sorted(NETWORKS):
        old = base64.b64decode(imgs[n - 1]).decode('utf-8')
        if old != svgs[n]:
            changed.append(n)
            if write:
                new = base64.b64encode(svgs[n].encode('utf-8')).decode('ascii')
                text = text.replace(imgs[n - 1], new, 1)
    print('不一致的网络：', changed if changed else '无')
    if write and changed:
        p.write_text(text, encoding='utf-8', newline='')
        print(f'已写回 {p}，替换 {len(changed)} 张')
    elif write:
        print('全部一致，未改动')
    return changed


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('net', nargs='*', type=int)
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--outdir', default='.')
    ap.add_argument('--stdout', action='store_true')
    ap.add_argument('--embed', metavar='MD')
    ap.add_argument('--check', metavar='MD')
    a = ap.parse_args(argv)

    if a.check:
        bad = cmd_embed(a.check, False)
        sys.exit(1 if bad else 0)
    if a.embed:
        cmd_embed(a.embed, True)
        return 0

    nums = sorted(NETWORKS) if a.all else a.net
    if not nums:
        print('用法：render_all.py 6 [--stdout] | --all --outdir dir | --embed x.md')
        return 1
    for n in nums:
        if n not in NETWORKS:
            sys.exit(f'没有网络 {n}')
        svg = NETWORKS[n]()
        if a.stdout:
            print(svg)
        else:
            f = Path(a.outdir) / f'net{n:02d}.svg'
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(svg, encoding='utf-8')
            print(f'{f}  {len(svg)} 字符')
    return 0


if __name__ == '__main__':
    sys.exit(main())
