# -*- coding: utf-8 -*-
"""
24点穷举：数字 1..13，四则运算，每数恰用一次，可加括号。
精确有理数求值；规范化去重（交换律对称、结合律扁平、相同数字不区分身份）。
输出：可解组合数、唯一本质解组合数，及唯一解清单 JSON。
"""
from fractions import Fraction
from itertools import combinations_with_replacement
import json, sys

OPS = ('+', '-', '*', '/')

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

def canon(ast):
    """返回可哈希的规范化元组。"""
    if ast[0] == 'n':
        return ('n', ast[1])
    op, ch = ast[1], ast[2]
    if op in ('+', '*'):
        kids = sorted(canon(x) for x in ch)
        return (op, tuple(kids))
    return (op, canon(ch[0]), canon(ch[1]))

def flatten(op, kids):
    """对 +、* 做结合律扁平化。"""
    out = []
    for k in kids:
        if k[0] == 'op' and k[1] == op:
            out.extend(k[2])
        else:
            out.append(k)
    return out

def make(op, l, r):
    if op in ('+', '*'):
        kids = flatten(op, [l, r])
        return ('op', op, kids)
    return ('op', op, [l, r])

def gen(nums):
    """返回 dict: canonical -> ast（叶子值已含）。"""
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
        LA = gen(A)
        LB = gen(B)
        for ca, aa in LA.items():
            va = eval_ast(aa)
            for cb, bb in LB.items():
                vb = eval_ast(bb)
                for op in OPS:
                    try:
                        if op == '+': v = va + vb
                        elif op == '-': v = va - vb
                        elif op == '*': v = va * vb
                        else:
                            if vb == 0: continue
                            v = va / vb
                    except ZeroDivisionError:
                        continue
                    ast = make(op, aa, bb)
                    res.setdefault(canon(ast), ast)
    return res

# ---- 表达式转 LaTeX ----
PRIORITY = {'+': 1, '-': 1, '*': 2, '/': 2}

def ast_to_latex(ast, parent_op=None, side=None):
    if ast[0] == 'n':
        return str(ast[1])
    op, ch = ast[1], ast[2]
    if op in ('+', '*'):
        parts = [ast_to_latex(x, op) for x in ch]
        sym = '+' if op == '+' else '\\times'
        s = sym.join(parts)
    else:
        l = ast_to_latex(ch[0], op, 'l')
        r = ast_to_latex(ch[1], op, 'r')
        if op == '-':
            s = f'{l}-{r}'
        else:
            s = f'{l}\\div {r}'
    # 括号：子表达式优先级低于父运算
    if parent_op is not None and PRIORITY[op] < PRIORITY[parent_op]:
        return f'({s})'
    # 减法右侧遇减/除需括号：a-(b-c), a/(b/c)
    if parent_op == '-' and side == 'r' and op in ('-',):
        return f'({s})'
    if parent_op == '/' and side == 'r' and op in ('*', '/'):
        return f'({s})'
    return s

def main():
    combos = list(combinations_with_replacement(range(1, 14), 4))
    total = len(combos)
    solvable = 0
    unique = []
    multi = 0
    for combo in combos:
        res = gen(list(combo))
        hits = {c: a for c, a in res.items() if eval_ast(a) == 24}
        if not hits:
            continue
        solvable += 1
        if len(hits) == 1:
            c, a = next(iter(hits.items()))
            latex = ast_to_latex(a)
            unique.append({'nums': list(combo), 'latex': latex})
        else:
            multi += 1
    print(f'总组合数: {total}')
    print(f'可解组合: {solvable}')
    print(f'多解组合: {multi}')
    print(f'唯一本质解: {len(unique)}')
    with open('unique.json', 'w', encoding='utf-8') as f:
        json.dump(unique, f, ensure_ascii=False, indent=1)
    # 抽查经典难题
    for probe in [(1,3,4,6),(1,5,5,5),(3,3,8,8),(4,4,7,7),(3,3,7,7),(2,2,11,11)]:
        res = gen(list(probe))
        hits = {c: a for c, a in res.items() if eval_ast(a) == 24}
        print(probe, '解数=', len(hits),
              [ast_to_latex(a) for a in list(hits.values())[:3]])

if __name__ == '__main__':
    main()
