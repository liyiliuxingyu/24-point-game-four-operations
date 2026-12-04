# -*- coding: utf-8 -*-
"""本地 AST（solve24_pow 结构）→ 小学脱式递等行，输出 LaTeX。"""
from fractions import Fraction

PRI = {'+': 1, '-': 1, '*': 2, '/': 2, '^': 3}

def ev(ast):
    if ast[0] == 'n':
        return Fraction(ast[1])
    op, ch = ast[1], ast[2]
    v = [ev(x) for x in ch]
    if op == '+': return sum(v[1:], v[0])
    if op == '*':
        p = Fraction(1)
        for x in v: p *= x
        return p
    if op == '-': return v[0] - v[1]
    if op == '/': return v[0] / v[1]
    if op == '^': return v[0] ** int(v[1])

def frac_latex(f):
    if f.denominator == 1:
        return str(f.numerator)
    return r'\frac{%d}{%d}' % (f.numerator, f.denominator)

def render(ast, parent_op=None, side=None):
    if ast[0] == 'n':
        return frac_latex(ev(ast))
    op, ch = ast[1], ast[2]
    if op in ('+', '*'):
        parts = [render(x, op) for x in ch]
        sym = '+' if op == '+' else r'\times'
        s = sym.join(parts)
    elif op == '^':
        l = render(ch[0], op, 'l')
        if ch[0][0] == 'op' and ch[0][1] == '^':
            l = f'({l})'
        r = render(ch[1], op, 'r')
        s = f'{l}^{{{r}}}'
    else:
        l = render(ch[0], op, 'l')
        r = render(ch[1], op, 'r')
        s = f'{l}-{r}' if op == '-' else f'{l}\\div {r}'
    if parent_op is not None and PRI[op] < PRI[parent_op]:
        return f'({s})'
    if parent_op == '-' and side == 'r' and op == '-':
        return f'({s})'
    if parent_op == '/' and side == 'r' and op in ('*', '/'):
        return f'({s})'
    return s

def find_foldable(node):
    if node[0] == 'n':
        return None
    for k in node[2]:
        sub = find_foldable(k)
        if sub:
            return sub
    if all(k[0] == 'n' for k in node[2]):
        return node
    return None

def replace(node, target, newleaf):
    if node is target:
        return newleaf
    if node[0] == 'n':
        return node
    return ('op', node[1], [replace(k, target, newleaf) for k in node[2]])

def deq_lines(ast):
    lines = [render(ast)]
    cur = ast
    while cur[0] == 'op':
        tgt = find_foldable(cur)
        if tgt is None:
            break
        val = ev(tgt)
        cur = replace(cur, tgt, ('n', val))
        lines.append(render(cur))
    return lines
