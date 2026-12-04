# -*- coding: utf-8 -*-
"""合并元数据与 API 全解，输出 all_data.json；校验解数一致性，列出缺口。"""
import json, os

def load_raw():
    raw = {}
    if os.path.exists('raw.jsonl'):
        for line in open('raw.jsonl', encoding='utf-8'):
            line = line.strip()
            if line:
                o = json.loads(line)
                raw[tuple(o['numbers'])] = o['solutions']
    return raw

def main():
    meta = json.load(open('solutions.json', encoding='utf-8'))['combos']
    raw = load_raw()
    out, missing, mismatch = [], [], []
    total_solutions = 0
    for x in meta:
        nums = x['numbers']
        key = tuple(nums)
        entry = {'numbers': nums, 'solvable': x['solvable'],
                  'count': x['count'], 'difficulty': x['difficulty']}
        if x['solvable']:
            if key not in raw:
                missing.append(nums)
                entry['solutions'] = []
            else:
                sols = raw[key]
                entry['solutions'] = sols
                if len(sols) != x['count']:
                    mismatch.append((nums, x['count'], len(sols)))
                total_solutions += len(sols)
        else:
            entry['solutions'] = []
        out.append(entry)
    json.dump(out, open('all_data.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'总组合 {len(out)}；可解 {sum(e["solvable"] for e in out)}；无解 {sum(not e["solvable"] for e in out)}')
    print(f'解的总条数 {total_solutions}')
    print(f'API 缺口（可解但未拉到）: {len(missing)}')
    for m in missing[:20]: print('  缺', m)
    print(f'解数不一致: {len(mismatch)}')
    for m in mismatch[:20]: print('  不符', m)

if __name__ == '__main__':
    main()
