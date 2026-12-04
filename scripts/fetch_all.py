# -*- coding: utf-8 -*-
"""逐组调用官方 API，拉取 1362 组可解组合的全部本质解与步骤。断点续传，带 cookie 防风控。"""
import json, time, urllib.request, http.cookiejar, os

BASE = 'https://24pointgame.com/api/solve?cards='
HOME = 'https://24pointgame.com/dataset'
RAW = 'raw.jsonl'
FAILED = 'failed.txt'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'

cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
opener.addheaders = [('User-Agent', UA), ('Referer', HOME), ('Accept', 'application/json')]

def init_cookies():
    try:
        opener.open(HOME, timeout=30).read()
        print('cookie 初始化完成', flush=True)
    except Exception as e:
        print(f'cookie 初始化失败: {e}', flush=True)

def load_done():
    done = {}
    if os.path.exists(RAW):
        for line in open(RAW, encoding='utf-8'):
            line = line.strip()
            if line:
                obj = json.loads(line)
                done[tuple(obj['numbers'])] = obj['solutions']
    return done

def fetch(nums, retries=4):
    url = BASE + ','.join(str(n) for n in nums)
    for attempt in range(retries):
        try:
            with opener.open(url, timeout=30) as r:
                data = json.loads(r.read().decode('utf-8'))
            if data.get('code') == 0:
                return data['data']['solutions']
        except Exception as e:
            wait = 8 * (attempt + 1)
            print(f'  retry {attempt+1} {nums}: {e}，等待 {wait}s', flush=True)
            time.sleep(wait)
            try:  # 刷新 cookie
                opener.open(HOME, timeout=30).read()
            except Exception:
                pass
    return None

def main():
    init_cookies()
    official = json.load(open('solutions.json', encoding='utf-8'))
    solvable = [x['numbers'] for x in official['combos'] if x['solvable']]
    done = load_done()
    print(f'可解 {len(solvable)}，已完成 {len(done)}', flush=True)
    out = open(RAW, 'a', encoding='utf-8')
    fail = open(FAILED, 'a', encoding='utf-8')
    for i, nums in enumerate(solvable):
        key = tuple(nums)
        if key in done:
            continue
        sols = fetch(nums)
        if sols is None:
            fail.write(json.dumps(nums) + '\n')
            fail.flush()
            print(f'FAILED {nums}', flush=True)
            continue
        out.write(json.dumps({'numbers': nums, 'solutions': sols}, ensure_ascii=False) + '\n')
        out.flush()
        done[key] = sols
        if (i + 1) % 20 == 0:
            print(f'进度 {i+1}/{len(solvable)}，累计 {len(done)}', flush=True)
        time.sleep(2.0)
    out.close(); fail.close()
    print('DONE', len(done), flush=True)

if __name__ == '__main__':
    main()
