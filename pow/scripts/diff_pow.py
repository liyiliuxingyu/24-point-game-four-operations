# -*- coding: utf-8 -*-
"""对比：四则可解 vs 含乘方可解，列出新增可解组合及其代表算式。"""
import json
from itertools import combinations_with_replacement
from solve24_pow import gen, eval_ast, ast_to_latex

data = json.load(open('all_data.json', encoding='utf-8'))
four = {tuple(sorted(x['numbers'])) for x in data if x['solvable']}
print('四则可解:', len(four))

combos = [tuple(sorted(c)) for c in combinations_with_replacement(range(1, 14), 4)]
pow_solvable = set()
new_groups = []

def has_pow(ast):
    if ast[0] == 'n': return False
    if ast[1] == '^': return True
    return any(has_pow(k) for k in ast[2])

for combo in combos:
    if combo in four:
        pow_solvable.add(combo)
        continue
    res = gen(list(combo))
    hits = {c: a for c, a in res.items() if eval_ast(a) == 24}
    if not hits: continue
    pow_solvable.add(combo)
    if combo not in four:
        asts = list(hits.values())
        pow_asts = [a for a in asts if has_pow(a)] or asts
        new_groups.append({
            'nums': list(combo),
            'count': len(hits),
            'solutions': [ast_to_latex(a) for a in pow_asts[:6]],
        })

print('含乘方可解:', len(pow_solvable))
print('新增可解:', len(new_groups))
json.dump(new_groups, open('pow_new.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for g in new_groups:
    print(g['nums'], '解数', g['count'], '; '.join(g['solutions'][:3]))
