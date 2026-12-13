# -*- coding: utf-8 -*-
"""나들이 후보 → 강남구청 출발 차로 1h/2h/3h 밴드 (OSRM table)."""
import json, math, re, subprocess, sys, time

ROOT = '/workspace/work/seoul-gangnam'
P = json.load(open(ROOT + '/raw/kids_pool.json', encoding='utf-8'))
W = ['테마파크', '놀이공원', '아쿠아리움', '수족관', '동물원', '수목원', '식물원', '과학관', '천문대',
     '박물관', '미술관', '전시관', '체험관', '체험마을', '농장', '목장', '랜드', '월드', '파크', '타워',
     '전망대', '케이블카', '레일바이크', '캠핑', '워터', '온천', '숲', '생태', '호수', '한강', '계곡',
     '해수욕장', '유원지', '아일랜드', '동굴', '궁', '서원', '향교', '민속촌', '정원', '공방', '키즈',
     '어린이', '청소년', '도서관', '공예', '도자기', '유리', '목공', '직업', '클라이밍', '눈썰매',
     '스케이트', '빙상', '승마', '곤충', '나비', '열대', '조류', '산림', '휴양림', '국립', '시립',
     '구립', '문화', '예술', '공연장', '극장', '아트', '농원']
B = ['사찰', '교회', '성당', '묘', '동상', '기념비', '정자', '약수터', '고분', '장승', '비석']
ORIGIN = (37.5172, 127.0473)   # 강남구청
CAP = {'1h': 420, '2h': 260, '3h': 110}


def ok(n):
    return not any(b in n for b in B) and any(w in n for w in W)


def hav(lat, lng):
    R = 6371; p = math.radians
    x = (lng - ORIGIN[1]) * p(1) * math.cos(p((lat + ORIGIN[0]) / 2)); y = (lat - ORIGIN[0]) * p(1)
    return R * math.sqrt(x * x + y * y)


def main():
    best = {}
    for p in P:
        n = p['n']
        if not ok(n):
            continue
        d = hav(p['lat'], p['lng'])
        if d > 125:
            continue
        k = re.sub(r'\s+', '', n)
        sc = sum(1 for f in ('fee', 'age', 'hours', 'desc') if p.get(f)) + (1 if p.get('indoor') is not None else 0)
        if sc < 2 or (not p.get('desc') and not p.get('fee') and not p.get('age')):
            continue
        if k not in best or sc > best[k][0]:
            best[k] = (sc, p, d)
    cand = sorted(best.values(), key=lambda t: t[2])
    print('candidates', len(cand))
    # OSRM table 배치
    coord_sets = []
    for i in range(0, len(cand), 90):
        chunk = cand[i:i + 90]
        coords = f'{ORIGIN[1]},{ORIGIN[0]};' + ';'.join(f'{p["lng"]},{p["lat"]}' for _, p, _ in chunk)
        u = f'https://router.project-osrm.org/table/v1/driving/{coords}?sources=0&annotations=duration'
        dur = None
        for _ in range(3):
            r = subprocess.run(['curl', '-s', '-m', '45', u], capture_output=True, text=True)
            try:
                j = json.loads(r.stdout)
                if j.get('code') == 'Ok':
                    dur = j['durations'][0][1:]
                    break
            except Exception:
                time.sleep(2)
        if not dur:
            print('table fail at', i, flush=True)
            continue
        for (sc, p, d), sec in zip(chunk, dur):
            p['_min'] = round((sec or 0) / 60 * 1.03)
        print('table', i, 'ok', flush=True)
    out = []
    for sc, p, d in cand:
        m = p.get('_min')
        if not m or m > 180:
            continue
        band = '1h' if m <= 60 else ('2h' if m <= 120 else '3h')
        if band != '1h' and any(x in p['n'] for x in ('어린이공원', '근린공원', '놀이터', '키즈카페', '소공원')):
            continue
        p['_band'] = band
        out.append(p)
    # 밴드별 상한 (가까운 순)
    kept = []
    for b, cap in CAP.items():
        arr = [p for p in out if p['_band'] == b]
        arr.sort(key=lambda p: p['_min'])
        kept += arr[:cap]
    print('kept', len(kept), {b: sum(1 for p in kept if p['_band'] == b) for b in CAP})
    json.dump(kept, open(ROOT + '/raw/kids_sel.json', 'w', encoding='utf-8'), ensure_ascii=False)


if __name__ == '__main__':
    main()
