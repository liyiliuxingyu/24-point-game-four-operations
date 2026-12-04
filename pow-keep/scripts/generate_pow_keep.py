# -*- coding: utf-8 -*-
"""读取 all_deq_pow_keep.json，脱式竖排双栏排版，生成 24point_pow_keep.tex。"""
import json
from collections import defaultdict

data = json.load(open('all_deq_pow_keep.json', encoding='utf-8'))
groups = defaultdict(list)
for e in data:
    groups[e['numbers'][0]].append(e)

n_total = len(data)
n_solv = sum(e['solvable'] for e in data)
n_unsol = n_total - n_solv
n_expr = sum(len(e['solutions']) for e in data)

HEAD = r"""\documentclass[10pt,a4paper,oneside]{ctexbook}
\usepackage{geometry}
\geometry{left=1.8cm,right=1.8cm,top=2cm,bottom=2cm}
\usepackage{amsmath}
\usepackage{longtable}
\usepackage{booktabs}
\setlength{\tabcolsep}{5pt}
\setlength{\arraycolsep}{4pt}
\renewcommand{\arraystretch}{1.2}

\title{\bfseries 24 点游戏：1$\sim$13 全部组合全解手册（加减乘除与乘方 · 保留平凡幂 · 脱式计算版）}
\author{四则运算 + 乘方（含 $1^n$、$a^1$） · 每组全部本质算式 · 递等式竖排}
\date{}

\begin{document}
\maketitle

\chapter*{说明}
\addcontentsline{toc}{chapter}{说明}

\section*{规则}
\begin{itemize}
  \item 数字范围 $1\sim 13$，四个数字可重复，不计顺序；使用加、减、乘、除与乘方 $a^b$，每数恰用一次，可加括号，除数不为零。
  \item 乘方指数须为正整数；本版\textbf{保留}平凡幂 $1^n$、$a^1$ 写法；不允许分数、负、零指数。
  \item 中间结果按精确有理数计算，绝对值超过 $100000$ 的分支不予保留；允许分数中间值。
\end{itemize}

\section*{统计}
\begin{itemize}
  \item 不重复四元组合总数：""" + f"{n_total}" + r"""。
  \item 可解组合：""" + f"{n_solv}" + r"""；无解组合：""" + f"{n_unsol}" + r"""。
  \item 全部本质算式条数：""" + f"{n_expr}" + r"""。
\end{itemize}

\section*{口径说明}
本版保留 $1^n$、$a^1$ 这类等价于乘 $1$ 的平凡幂簿记，可解组合与算式条数较剔除平凡幂口径偏多；其中部分新增组合仅由平凡幂构成，并无真实幂构造。

\section*{排版说明}
每条算式按小学脱式（递等式）书写：第一行为原式，以下每行以“$=$”对齐递进，逐步代入中间结果，末行等于 $24$。无解组标注“无解”。

\tableofcontents

\twocolumn
"""

lines = [HEAD]

for k in sorted(groups):
    items = groups[k]
    solv = sum(e['solvable'] for e in items)
    lines.append(rf'\chapter{{首数字为 {k}（共 {len(items)} 组，可解 {solv} 组）}}' + '\n')
    for e in items:
        nums = ', '.join(str(n) for n in e['numbers'])
        if not e['solvable']:
            lines.append(r'\noindent\textbf{' + nums + r'}　\textsl{（无解）}\par\smallskip')
            continue
        sols = e['solutions']
        lines.append(r'\noindent\textbf{' + nums + r'}　（' + str(len(sols)) + r' 种算式）\par')
        for sol in sols:
            deq = sol['deq']
            if not deq:
                lines.append(r'\noindent 算式：$' + sol['expr'] + r'$\par\smallskip')
                continue
            rows = [r'\bullet & ' + deq[0]]
            for ln in deq[1:]:
                rows.append(r'= & ' + ln)
            block = r'$\begin{array}{ll}' + r' \\ '.join(rows) + r'\end{array}$'
            lines.append(r'\noindent ' + block + r'\par\smallskip')

lines.append(r'\end{document}')
open('24point_pow_keep.tex', 'w', encoding='utf-8').write('\n'.join(lines))
print('tex 生成完成；算式条数', n_expr, '；章节', {k: len(v) for k, v in sorted(groups.items())})
