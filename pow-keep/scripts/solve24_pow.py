# -*- coding: utf-8 -*-
"""
24 点穷举（含乘方）：数字 1..13，运算 + - × ÷ ^，每数恰用一次，可加括号。
精确有理数求值；规范化去重（交换律对称、结合律扁平、相同数字不区分身份）。

口径：
- 乘方 a^b：指数 b 必须为正整数（整数且 >=1）；不允许分数指数、负指数、0 指数。
- 中间结果绝对值超过 LIMIT 即丢弃该分支，避免天文数字。
"""
from fractions import Fraction
from itertools import combinations_with_replacement
import json

OPS = ('+', '-', '*', '/', '^')
LIMIT = 100000
KEEP_TRIVIAL = False  # True 时保留平凡幂 1^n、a^1

def eval_ast(ast):
    tag = ast[0]
    if tag == 'n':
        return Fraction(ast[1])
    op, ch = ast[1], ast[2]
    vals = [eval_ast(x) for x in ch]
    if op == '+': return sum(vals[1:], vals[0])
    if op == '*':
        p = Fraction(1)
        for v in vals: p *= v
        return p
    if op == '-': return vals[0] - vals[1]
    if op == '/':
        if vals[1] == 0: raise ZeroDivisionError
        return vals[0] / vals[1]
    if op == '^':
        return vals[0] ** int(vals[1])

def canon(ast):
    if ast[0] == 'n':
        return ('n', ast[1])
    op, ch = ast[1], ast[2]
    if op in ('+', '*'):
        kids = sorted(canon(x) for x in ch)
        return (op, tuple(kids))
    return (op, canon(ch[0]), canon(ch[1]))

def flatten(op, kids):
    out = []
    for k in kids:
        if k[0] == 'op' and k[1] == op:
            out.extend(k[2])
        else:
            out.append(k)
    return out

def make(op, l, r):
    if op in ('+', '*'):
        return ('op', op, flatten(op, [l, r]))
    return ('op', op, [l, r])

def _valid_pow(exp):
    return exp.denominator == 1 and exp.numerator >= 1

def gen(nums):
    if len(nums) == 1:
        ast = ('n', nums[0])
        return {canon(ast): ast}
    res = {}
    n = len(nums)
    for mask in range(1, (1 << n) - 1):
        A, B = [], []
        for i in range(n):
            (A if mask >> i & 1 else B).append(nums[i])
        if not A or not B:
            continue
        LA, LB = gen(A), gen(B)
        for ca, aa in LA.items():
            va = eval_ast(aa)
            for cb, bb in LB.items():
                vb = eval_ast(bb)
                for op in OPS:
                    try:
                        if op == '+': v = va + vb
                        elif op == '-': v = va - vb
                        elif op == '*': v = va * vb
                        elif op == '/':
                            if vb == 0: continue
                            v = va / vb
                        else:
                            if not _valid_pow(vb): continue
                            if not KEEP_TRIVIAL and (va == 1 or vb == 1): continue
                            v = va ** int(vb)
                    except ZeroDivisionError:
                        continue
                    except (OverflowError, ValueError, ZeroDivisionError):
                        continue
                    if abs(v) > LIMIT:
                        continue
                    res.setdefault(canon(make(op, aa, bb)), make(op, aa, bb))
    return res

PRIORITY = {'+': 1, '-': 1, '*': 2, '/': 2, '^': 3}

def ast_to_latex(ast, parent_op=None, side=None):
    if ast[0] == 'n':
        return str(ast[1])
    op, ch = ast[1], ast[2]
    if op in ('+', '*'):
        parts = [ast_to_latex(x, op) for x in ch]
        sym = '+' if op == '+' else '\\times'
        s = sym.join(parts)
    elif op == '^':
        l = ast_to_latex(ch[0], op, 'l')
        r = ast_to_latex(ch[1], op, 'r')
        s = f'{l}^{{{r}}}'
    else:
        l = ast_to_latex(ch[0], op, 'l')
        r = ast_to_latex(ch[1], op, 'r')
        s = f'{l}-{r}' if op == '-' else f'{l}\\div {r}'
    if parent_op is not None and PRIORITY[op] < PRIORITY[parent_op]:
        return f'({s})'
    if parent_op == '-' and side == 'r' and op == '-':
        return f'({s})'
    if parent_op == '/' and side == 'r' and op in ('*', '/'):
        return f'({s})'
    return s

def main():
    combos = list(combinations_with_replacement(range(1, 14), 4))
    solvable, unique, multi = 0, [], 0
    pow_new = []
    for combo in combos:
        res = gen(list(combo))
        hits = {c: a for c, a in res.items() if eval_ast(a) == 24}
        if not hits: continue
        solvable += 1
        if len(hits) == 1:
            unique.append({'nums': list(combo), 'latex': ast_to_latex(next(iter(hits.values())))})
        else:
            multi += 1
    print(f'总组合 {len(combos)}；可解 {solvable}；多解 {multi}；唯一解 {len(unique)}')

if __name__ == '__main__':
    main()
