# -*- coding: utf-8 -*-
"""解析官方 24 点算式，生成小学脱式（递等式）竖排行，输出 LaTeX。"""
from fractions import Fraction

OPS = {'+', '-', '*', '/'}
PRI = {'+': 1, '-': 1, '*': 2, '/': 2}

def tokenize(s):
    s = s.replace('−', '-').replace('×', '*').replace('÷', '/')
    toks, i, n = [], 0, len(s)
    while i < n:
        c = s[i]
        if c.isspace():
            i += 1
        elif c.isdigit():
            j = i
            while j < n and s[j].isdigit():
                j += 1
            toks.append(('num', Fraction(int(s[i:j]))))
            i = j
        else:
            toks.append(('op', c))
            i += 1
    return toks

class Parser:
    def __init__(self, toks):
        self.t = toks
        self.i = 0
    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None
    def expr(self):
        node = self.term()
        while self.peek() and self.peek() == ('op', '+') or self.peek() and self.peek() == ('op', '-'):
            op = self.t[self.i][1]; self.i += 1
            rhs = self.term()
            node = ('N', op, [node, rhs])
        return node
    def term(self):
        node = self.factor()
        while self.peek() and self.peek() in (('op', '*'), ('op', '/')):
            op = self.t[self.i][1]; self.i += 1
            rhs = self.factor()
            node = ('N', op, [node, rhs])
        return node
    def factor(self):
        tk = self.peek()
        if tk == ('op', '('):
            self.i += 1
            node = self.expr()
            self.i += 1  # ')'
            return node
        self.i += 1
        return ('L', tk[1])

def parse(s):
    p = Parser(tokenize(s))
    return p.expr()

def ev(ast):
    if ast[0] == 'L':
        return ast[1]
    op, ch = ast[1], ast[2]
    v = [ev(x) for x in ch]
    if op == '+': return v[0] + v[1]
    if op == '-': return v[0] - v[1]
    if op == '*': return v[0] * v[1]
    return v[0] / v[1]

def frac_latex(f):
    if f.denominator == 1:
        return str(f.numerator)
    return r'\frac{%d}{%d}' % (f.numerator, f.denominator)

def render(ast, parent_op=None, side=None):
    if ast[0] == 'L':
        return frac_latex(ast[1])
    op, ch = ast[1], ast[2]
    sym = {'+': '+', '-': '-', '*': r'\times', '/': r'\div'}[op]
    l = render(ch[0], op, 'l')
    r = render(ch[1], op, 'r')
    s = f'{l}{sym}{r}'
    if parent_op and PRI[op] < PRI[parent_op]:
        return f'({s})'
    if parent_op == '-' and side == 'r' and op == '-':
        return f'({s})'
    if parent_op == '/' and side == 'r' and op in ('*', '/'):
        return f'({s})'
    return s

def find_foldable(node):
    """后序返回第一个子节点全为字面量的内部节点。"""
    if node[0] == 'L':
        return None
    for k in node[2]:
        sub = find_foldable(k)
        if sub:
            return sub
    if all(k[0] == 'L' for k in node[2]):
        return node
    return None

def replace(node, target, newleaf):
    if node is target:
        return newleaf
    if node[0] == 'L':
        return node
    return ('N', node[1], [replace(k, target, newleaf) for k in node[2]])

def deq_lines(s):
    """返回脱式 LaTeX 行列表：首行原式，其后每行 = 递等，末行 24。"""
    ast = parse(s)
    lines = [render(ast)]
    cur = ast
    while cur[0] == 'N':
        tgt = find_foldable(cur)
        if tgt is None:
            break
        val = ev(tgt)
        cur = replace(cur, tgt, ('L', val))
        lines.append(render(cur))
    return lines

if __name__ == '__main__':
    tests = ['8 × (1 + 1 + 1)', '(1 + 1) × (1 + 11)', '8 ÷ (3 − 8 ÷ 3)',
             '6 ÷ (1 − 6 ÷ 8)', '5 × (5 − 1 ÷ 5)', '(12 + 12) ÷ (13 − 12)']
    for t in tests:
        print(t)
        for i, ln in enumerate(deq_lines(t)):
            print(('  = ' if i else '  ') + ln)
        print()
