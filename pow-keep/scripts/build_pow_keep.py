# -*- coding: utf-8 -*-
"""含乘方（保留平凡幂口径）全量枚举：生成 all_deq_pow_keep.json，校验末行=24。"""
import json
from itertools import combinations_with_replacement
import solve24_pow as S
from solve24_pow import gen, eval_ast
import ast_deq

S.KEEP_TRIVIAL = True  # 保留 1^n、a^1 平凡幂

out, not24 = [], []
total = 0
for combo in combinations_with_replacement(range(1, 14), 4):
    nums = list(combo)
    res = gen(list(combo))
    hits = [a for a in res.values() if eval_ast(a) == 24]
    entry = {'numbers': nums, 'solvable': bool(hits), 'count': len(hits), 'solutions': []}
    if hits:
        hits.sort(key=lambda a: ast_deq.render(a))
        for a in hits:
            total += 1
            lines = ast_deq.deq_lines(a)
            if ast_deq.ev(a) != 24:
                not24.append((nums, ast_deq.render(a)))
            entry['solutions'].append({'expr': ast_deq.render(a), 'deq': lines})
    out.append(entry)

json.dump(out, open('all_deq_pow_keep.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
nsol = sum(e['solvable'] for e in out)
print('总组合', len(out), '可解', nsol, '无解', len(out) - nsol,
      '算式条数', total, '非24', len(not24))
for x in not24[:10]:
    print('NOT24', x)
