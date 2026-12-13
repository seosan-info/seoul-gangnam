# -*- coding: utf-8 -*-
"""기존 인접 지역 사이트의 나들이(KIDS) 풀에서 3시간권 후보를 모은다."""
import json, os, re, math, glob

ROOT = '/workspace/work/seoul-gangnam'
DIRS = ['work/seongnam', 'work/namyangju', 'work/icheon', 'work/hwaseong', 'work/anseong',
        'work/uijeongbu', 'work/gwacheon', 'work/gunpo', 'work/uiwang', 'work/dongducheon',
        'work/pocheon', 'work/yeoju', 'work/yangpyeong', 'work/bucheon', 'work/goyang',
        'suwon', 'incheon', 'hanam', 'paju', 'gimpo', 'osan', 'gwangmyeong', 'guri',
        'work/anyang', 'work/gwangmyeong-build', 'work/gapyeong-build', 'work/gapyeong',
        'work/jeju', 'work/pyeongtaek', 'hwasun']
pool = {}
O = (37.5172, 127.0473)


def hav(a, b, c, d):
    R = 6371; p = math.radians
    x = (d - b) * p(1) * math.cos(p((a + c) / 2)); y = (c - a) * p(1)
    return R * math.sqrt(x * x + y * y)


def data_of(f):
    s = open(f, encoding='utf-8', errors='ignore').read()
    i = s.find('const DATA = ')
    if i < 0:
        return None
    i += len('const DATA = ')
    dep = 0; j = i
    while j < len(s):
        ch = s[j]
        if ch == '{':
            dep += 1
        elif ch == '}':
            dep -= 1
            if dep == 0:
                break
        j += 1
    try:
        return json.loads(s[i:j + 1])
    except Exception:
        return None


for d in DIRS:
    f = os.path.join('/workspace', d, 'index.html')
    if not os.path.exists(f):
        continue
    D = data_of(f)
    if not D:
        continue
    kids = D.get('kids') or []
    n0 = len(pool)
    for k in kids if isinstance(kids, list) else []:
        try:
            lat = float(k.get('lat')); lng = float(k.get('lng'))
        except Exception:
            continue
        if not lat or not lng:
            continue
        if hav(O[0], O[1], lat, lng) > 130:
            continue
        key = (re.sub(r'\s+', '', k.get('n', '')), round(lat, 3), round(lng, 3))
        if key in pool:
            continue
        kk = {x: k.get(x) for x in ('n', 'region', 'age', 'fee', 'hours', 'desc', 'kakao', 'naver',
                                    'kt', 'lat', 'lng', 'addr', 'indoor', 'tags')}
        kk['_src'] = f
        pool[key] = kk
    print(d, len(kids), '+', len(pool) - n0, flush=True)

print('pool', len(pool))
json.dump(list(pool.values()), open(ROOT + '/raw/kids_pool.json', 'w', encoding='utf-8'), ensure_ascii=False)
