# -*- coding: utf-8 -*-
"""강남구 마트·운동·공원/키즈 카카오맵 수집.

사용: python3 build/cat_harvest.py mart|fit|park [최대페이지] [예산초]
raw/kakao_{cat}.json 에 이어서 저장.
"""
import json, os, re, subprocess, sys, time, urllib.parse

ROOT = '/workspace/work/seoul-gangnam'
RAW = ROOT + '/raw'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/131.0.0.0 Safari/537.36')

KWS = {
    'mart': ['대형마트', '이마트', '홈플러스', '롯데마트', '코스트코', '하나로마트', '노브랜드',
             '편의점', 'GS25', 'CU편의점', '세븐일레븐', '이마트24',
             '마트', '슈퍼', '식자재마트', '전통시장', '생활용품', '다이소'],
    'fit': ['수영장', '국민체육센터', '체육관', '스포츠센터', '헬스장', '피트니스', '요가', '필라테스',
            '골프연습장', '스크린골프', '태권도', '합기도', '유도', '검도', '주짓수', '복싱'],
    'park': ['공원', '근린공원', '어린이공원', '수변공원', '키즈카페', '실내놀이터', '어린이체험'],
}
DONGS = ['신사동', '논현동', '압구정동', '청담동', '삼성동', '대치동', '역삼동',
         '도곡동', '개포동', '일원동', '수서동', '세곡동', '자곡동', '율현동']
DONG_KWS = {'mart': ['마트', '편의점', '슈퍼'], 'fit': ['헬스장', '태권도', '요가'],
            'park': ['공원', '놀이터', '키즈카페']}


def search(q, page=1):
    u = ('https://search.map.kakao.com/mapsearch/map.daum?q=' + urllib.parse.quote(q)
         + f'&msFlag=A&sort=0&page={page}')
    for _ in range(3):
        s = subprocess.run(['curl', '-s', '-m', '25', '-H', f'User-Agent: {UA}',
                            '-H', 'Referer: https://map.kakao.com/', u],
                           capture_output=True, text=True).stdout
        try:
            return json.loads(s)
        except Exception:
            time.sleep(1.2)
    return {}


def main():
    cat = sys.argv[1]
    maxpg = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    budget = int(sys.argv[3]) if len(sys.argv) > 3 else 240
    path = RAW + f'/kakao_{cat}.json'
    data = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {'places': {}, 'done': []}
    places, done = data['places'], set(data['done'])
    jobs = [(f'{kw} 강남구', kw, pg) for kw in KWS[cat] for pg in range(1, maxpg + 1)]
    for d in DONGS:
        for kw in DONG_KWS[cat]:
            for pg in range(1, 4):
                jobs.append((f'{d} {kw}', kw, pg))
    t0 = time.time()
    n = 0
    for q, kw, pg in jobs:
        key = f'{q}|{pg}'
        if key in done:
            continue
        if time.time() - t0 > budget:
            print('budget stop', flush=True)
            break
        d = search(q, pg)
        pl = d.get('place') or []
        if not pl:
            done.add(key)
            continue
        for p in pl:
            addr = p.get('address') or ''
            if '강남구' not in addr:
                continue
            cid = str(p.get('confirmid') or '')
            if not cid or cid in places:
                continue
            places[cid] = {
                'cid': cid, 'n': p.get('name'), 'addr': addr,
                'road': p.get('new_address') or '',
                'dong': (p.get('address_disp') or '').split('|')[2] if p.get('address_disp') else '',
                'tel': p.get('tel') or '', 'lat': p.get('lat'), 'lng': p.get('lon'),
                'cat2': p.get('cate_name_depth2') or '', 'cat3': p.get('cate_name_depth3') or '',
                'brand': p.get('brandName') or '', 'kw': kw, 'rev': p.get('reviewCount') or 0,
                'rating': p.get('rating_average'), 'open': p.get('openoff_status'),
                'home': p.get('homepage') or '',
            }
        done.add(key)
        n += len(pl)
        if n % 60 == 0:
            print(q, pg, 'places', len(places), flush=True)
            json.dump({'places': places, 'done': sorted(done)}, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump({'places': places, 'done': sorted(done)}, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
    print('DONE', cat, len(places), 'queries', len(done), 'sec', round(time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
