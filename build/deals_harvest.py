# -*- coding: utf-8 -*-
"""내주변할인 브랜드별 강남구 매장 수집(카카오맵)."""
import json, os, re, subprocess, sys, time, urllib.parse

ROOT = '/workspace/work/seoul-gangnam'
RAW = ROOT + '/raw'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/131.0.0.0 Safari/537.36')
ALIAS = {
    '파리바게뜨': ['파리바게'], '배스킨라빈스': ['배스킨'], '투썸플레이스': ['투썸'],
    '컴포즈커피': ['컴포즈'], '이삭토스트': ['이삭'], '빽다방': ['빽다방'], '더벤티': ['더벤티'],
    '신전떡볶이': ['신전'], '두끼': ['두끼'], '처갓집양념치킨': ['처갓집'], '60계치킨': ['60계'],
    '노랑통닭': ['노랑통닭'], '피자알볼로': ['알볼로'], '반올림피자': ['반올림'], '푸라닭치킨': ['푸라닭'],
    '자담치킨': ['자담'], '롯데하이마트': ['하이마트'], '전자랜드': ['전자랜드'],
    '롯데시네마': ['롯데시네마', '롯데시네마'], 'CGV': ['CGV'], 'ABC마트': ['ABC마트'],
    '메가MGC커피': ['메가MGC', '메가엠지씨'], '커피빈': ['커피빈'],
    'BBQ치킨': ['BBQ'], 'BHC치킨': ['BHC'], '네네치킨': ['네네'], '써브웨이': ['써브웨이', '서브웨이'],
    '교촌치킨': ['교촌'], '굽네치킨': ['굽네'], '멕시카나치킨': ['멕시카나'],
}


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
    brands = json.load(open(RAW + '/deals_master.json', encoding='utf-8'))['brands']
    path = RAW + '/brand_stores.json'
    out = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
    t0 = time.time()
    for b in brands:
        if b['id'] in out:
            continue
        if time.time() - t0 > 250:
            break
        keys = ALIAS.get(b['name'], [b['name']])
        stores = {}
        for pg in range(1, 7):
            d = search(f"{b['name']} 강남구", pg)
            pl = d.get('place') or []
            if not pl:
                break
            for p in pl:
                addr = p.get('address') or ''
                nm = p.get('name') or ''
                if '강남구' not in addr:
                    continue
                if '본사' in nm or '사무소' in nm:
                    continue
                if not any(k.lower() in nm.lower() for k in keys):
                    continue
                cid = str(p.get('confirmid') or '')
                if not cid:
                    continue
                stores[cid] = {
                    'n': nm,
                    'addr': p.get('new_address') or addr,
                    'full': addr,
                    'hours': '매장 문의',
                    'tel': (p.get('tel') or '') if not (p.get('tel') or '').startswith('010') else '',
                    'lat': p.get('lat'), 'lng': p.get('lon'),
                    'kakao': 'https://place.map.kakao.com/' + cid,
                    'naver': 'https://map.naver.com/p/search/' + urllib.parse.quote(nm),
                }
            if len(pl) < 15:
                break
        out[b['id']] = list(stores.values())
        print(b['name'], len(stores), flush=True)
        json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
    print('brands done', len(out), 'stores', sum(len(v) for v in out.values()), 'sec', round(time.time() - t0))


if __name__ == '__main__':
    main()
