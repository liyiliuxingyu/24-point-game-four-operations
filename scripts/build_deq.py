# -*- coding: utf-8 -*-
"""全量生成脱式递等数据 all_deq.json；记录解析失败与末行非 24 的条目。"""
import json
from fractions import Fraction
import deq

data = json.load(open('all_data.json', encoding='utf-8'))
out, fail, not24 = [], [], []
total = 0
for e in data:
    entry = {'numbers': e['numbers'], 'solvable': e['solvable'],
             'count': e['count'], 'difficulty': e['difficulty'], 'solutions': []}
    if e['solvable']:
        for s in e['solutions']:
            total += 1
            try:
                ast = deq.parse(s['expression'])
                val = deq.ev(ast)
                lines = deq.deq_lines(s['expression'])
                if val != 24:
                    not24.append((e['numbers'], s['expression'], str(val)))
                entry['solutions'].append({'expr': deq.render(ast), 'deq': lines})
            except Exception as ex:
                fail.append((e['numbers'], s['expression'], str(ex)))
                entry['solutions'].append({'expr': s['expression'], 'deq': [], 'fallback': True})
    out.append(entry)

json.dump(out, open('all_deq.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('算式总数', total, '解析失败', len(fail), '末行非24', len(not24))
for x in fail[:10]: print('FAIL', x)
for x in not24[:10]: print('NOT24', x)
