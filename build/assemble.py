# -*- coding: utf-8 -*-
"""강남구 DATA 조립 — index.template.html → index.html"""
import json, re, sys
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from split_parts import write_parts  # noqa: E402  데이터 분할 저장(각 파일 2MB 이하)

ROOT = '/workspace/work/seoul-gangnam'
RAW = ROOT + '/raw'
TPL = ROOT + '/index.template.html'
OUT = ROOT + '/index.html'
SITE = 'https://seosan-info.github.io/seoul-gangnam/'


def load(p):
    return json.load(open(RAW + p, encoding='utf-8'))


def main():
    base = load('/clinic_base.json')
    panel = load('/clinic_panel.json')
    extra = load('/places_extra.json')
    epanel = load('/extra_panel.json')
    kids = load('/kids_sel.json')
    kpanel = load('/kids_panel.json') if __import__('os').path.exists(RAW + '/kids_panel.json') else {}
    events = load('/events.json')
    dmaster = load('/deals_master.json')
    bstores = load('/brand_stores.json')
    busraw = load('/bus_routes_raw.json')['routes']

    places = []
    for p in base:
        key = p['n'] + '|' + p['addr']
        pn = panel.get(key) or {}
        if pn:
            if pn.get('kakao_id'):
                p['kakao_id'] = pn['kakao_id']
                p['kakao'] = 'https://place.map.kakao.com/' + str(pn['kakao_id'])
            if not p.get('tel') and pn.get('kakao_tel'):
                p['tel'] = pn['kakao_tel']
            if not p.get('hours') and pn.get('hours'):
                p['hours'] = pn['hours']
                p['hx'] = pn.get('hx') or p.get('hx')
                p['night'] = bool(pn.get('night'))
                p['holiday'] = bool(pn.get('holiday'))
                p['hours_note'] = pn.get('hours_note') or p.get('hours_note')
                # 배지 다시 구성
                b = []
                if p['night']:
                    b.append({'k': 'night', 't': '야간진료', 's': ''})
                if p['holiday']:
                    b.append({'k': 'holiday', 't': '일·공휴일 진료', 's': ''})
                p['badges'] = b
                p['evidence'].append({'type': 'kakao', 'detail': '카카오맵 장소 영업·진료시간'})
        if not p.get('lat') or not p.get('lng'):
            continue
        p.pop('kind', None)
        p['town'] = _zone(p.get('jibun'))
        p['n'] = re.sub(r'^\((?:의|주|사)\)\s*', '', p['n'])
        places.append(p)

    for p in extra:
        pn = epanel.get(str(p.get('kakao_id'))) or {}
        if pn.get('hours'):
            p['hours'] = pn['hours']
            p['hx'] = pn.get('hx', '')
            p['hours_note'] = pn.get('hours_note')
            if pn.get('holiday'):
                p['badges'] = [{'k': 'holiday', 't': '일·공휴일 진료', 's': ''}]
        if not p.get('tel') and pn.get('tel'):
            p['tel'] = pn['tel']
        if p['g'] == 'mart_cvs':
            p['features'] = []
        if p['g'] == 'park_play':
            p['fee'] = p.get('fee') or '무료'
        if p['g'] == 'park_kids' and not p.get('fee'):
            p['fee'] = '이용료 매장 문의'
        p.pop('src_cat', None); p.pop('rev', None)
        p['town'] = _zone(p.get('jibun'))
        places.append(p)

    def clean_tel(t):
        d = re.sub(r'\D', '', t or '')
        if not d or len(d) < 8:
            return ''
        if d.startswith('010') or d.startswith('070') or d.startswith('060'):
            return ''
        if d.startswith('02') and len(d) in (9, 10):
            return '02-' + d[2:-4] + '-' + d[-4:]
        if len(d) == 10:
            return d[:3] + '-' + d[3:6] + '-' + d[6:]
        if len(d) == 11:
            return d[:3] + '-' + d[3:7] + '-' + d[7:]
        return t
    for p_ in places:
        p_['tel'] = clean_tel(p_.get('tel'))

    K = []
    for k in kids:
        band = k['_band']
        fee = (k.get('fee') or '').strip()
        if fee in ('확인 안내', '확인 필요', '확인', '요금 확인', '이용료 확인'):
            fee = '요금 확인 필요'
        fee = fee or '요금 확인 필요'
        fee = fee.replace('무료주차', '').strip()
        hours = (k.get('hours') or '').strip()
        if hours in ('확인 안내', '확인 필요', '확인', '운영시간 확인'):
            hours = '운영시간 확인 필요'
        hours = hours or '운영시간 확인 필요'
        age = (k.get('age') or '').strip()
        if not age:
            age = {'theme': '전체', 'museum': '초등 이상', 'nature': '전체', 'water': '전체',
                   'camp': '초등 이상', 'history': '전체', 'etc': '전체'}.get(k.get('kt'), '전체')
        desc = (k.get('desc') or '').strip() or f"{k.get('region') or '서울'}의 {k['n']}."
        kp = kpanel.get(str(k['n']) + str(round(k['lat'], 4))) or {}
        if kp.get('hours'):
            hours = kp['hours']
        K.append({
            'n': k['n'], 'region': k.get('region') or '서울', 'min': int(k['_min']),
            'km': round(_km(k['lat'], k['lng']), 1), 'band': band,
            'age': age, 'fee': fee, 'hours': hours, 'desc': desc,
            'tags': ' '.join([k['n'], k.get('region') or '서울', desc[:40], age, fee, '나들이', '아이', '키즈', '아이 나들이']),
            'kakao': k.get('kakao') or ('https://map.kakao.com/?q=' + quote(k['n'])),
            'naver': k.get('naver') or ('https://map.naver.com/p/search/' + quote(k['n'])),
            'cat': 'kids', 'kt': k.get('kt') or 'etc', 'g': band, 'lat': k['lat'], 'lng': k['lng'],
            'indoor': bool(k.get('indoor')), 'drive_from': '강남구청',
            'addr': k.get('addr') or '', 'src': '기존 지역 사이트 나들이 자료 교차확인(2026-12-13)',
            'origin': 'site',
            'note': f'거리·시간: 강남구청 기준 도로 경로(OSRM) ×1.03 보정값, 2026-12-13 계산. 실제 교통 상황에 따라 10분 안팎 차이가 날 수 있음.',
        })

    EV = []
    for e in events:
        m = [x for x in e['months'] if x >= '2026-12']
        r = {k: v for k, v in e.items() if k not in ('start', 'end')}
        r['months'] = m
        if r.get('kind') == 'festival':
            r['tlabel'] = '축제·행사'
        EV.append(r)

    # deals — 다른 지역(충남) 기준 제외 문구는 강남 기준으로 정리
    FIXES = [
        (' 서산점은 진행 매장 리스트에 포함됩니다.', ''),
        ('전국 25개 거점 매장 팝업은 12/6~30이고 서산·당진·예산·보령·홍성 지역 매장은 팝업 대상이 아니지만 매장 특가는 동일하게 적용됩니다.',
         '전국 25개 거점 매장 팝업은 12/6~30이며, 팝업 대상이 아닌 매장도 매장 특가는 동일하게 적용됩니다.'),
    ]
    for b in dmaster['brands']:
        for ev in b.get('events') or []:
            for k in ('t', 'd', 'w', 's'):
                if isinstance(ev.get(k), str):
                    for a, bb in FIXES:
                        ev[k] = ev[k].replace(a, bb)
    brands = []
    for b in dmaster['brands']:
        st = bstores.get(b['id']) or []
        if not st:
            continue
        ev = b.get('events') or []
        desc = f"강남구 {b['name']} {len(st)}곳. " + (f"{ev[0]['t']} 외 {len(ev)-1}건." if len(ev) > 1 else (ev[0]['t'] + '.' if ev else '진행 이벤트 확인 필요.'))
        brands.append({
            'id': b['id'], 'name': b['name'], 'cat': b['cat'], 'catLabel': b.get('catLabel'),
            'icon': b.get('icon'), 'desc': desc, 'events': ev, 'stores': st,
            'live': bool(ev),
        })
    for b in brands:
        for st in b['stores']:
            st['tel'] = clean_tel(st.get('tel'))
    deals = {'brands': brands, 'updated': '2026-12-13'}

    # bus
    KW = ['강남', '역삼', '논현', '삼성', '청담', '대치', '개포', '수서', '신사', '압구정', '도곡', '양재', '선릉', '세곡', '일원', '자곡']
    def _route_ok(r):
        if r['rgn'] == '서울':
            return True
        s = (r.get('start') or '') + '|' + (r.get('end') or '')
        return any(k in s for k in KW) or r['type'] == '광역'
    busraw = {k: v for k, v in busraw.items() if _route_ok(v)}
    rows = sorted(busraw.values(), key=lambda r: (r['type'] != '간선', r['type'], _natkey(r['no'])))
    city = []
    for r in rows:
        note = f"{r['type']}버스" + (f" · 배차 {r['interval']}" if r.get('interval') else '')
        city.append({'no': r['no'], 'dest': f"{r['start']} → {r['end']}", 'from': r['start'],
                     'to': r['end'], 'via': '강남구 경유', 'head': r.get('interval') or '',
                     'first': r['first'], 'last': r['last'], 'times': [], 'note': note})
    bus = {'city': city}

    DATA = {
        'places': places, 'kids': K, 'parks': [], 'events': EV, 'deals': deals, 'bus': bus,
        'meta': {
            'n_all': len(places) + len(K) + len(EV),
            'n_place': len(places), 'n_kid': len(K), 'n_park': 0,
            'n_event': len(EV), 'n_deal': len(brands),
            'months': ['2026-12', '2027-01', '2027-02'],
            'updated': '2026-12-13', 'events_updated': '2026-12-13',
            'dong_group': {
                '압구정동': '주민등록 인구 25,226명(2026-11) · 인구 3만 미만',
                '청담동': '주민등록 인구 26,390명(2026-11) · 인구 3만 미만',
                '수서동': '주민등록 인구 13,347명(2026-11) · 인구 3만 미만',
                '율현동': '세곡동 행정동 일부(약 3천 명) · 인구 3만 미만',
                '자곡동': '세곡동 행정동 일부(약 1만 명) · 인구 3만 미만',
            },
        },
    }
    # 데이터는 data/ 로 나눠 쓴다 — index.html 은 그 파일들을 불러 window.SITE_DATA 로 합친다.
    # (한 파일이 2MB 를 넘으면 검색로봇이 중간에서 끊어 읽어 뒤쪽 데이터를 못 본다)
    parts = write_parts(Path(ROOT + '/data'), DATA)

    tpl = open(TPL, encoding='utf-8').read()
    n_place = len(places)
    n_clinic = sum(1 for p in places if p['g'] == 'clinic') + sum(1 for p in places if p['g'] == 'pharm')
    n_mart = sum(1 for p in places if p['g'].startswith('mart'))
    n_fit = sum(1 for p in places if p['g'].startswith('fit'))
    n_park = sum(1 for p in places if p['g'].startswith('park'))
    band = {b: sum(1 for k in K if k['band'] == b) for b in ('1h', '2h', '3h')}
    n_store = sum(len(b['stores']) for b in brands)
    rep = {
        '__NP__': f'{n_place:,}', '__NC__': f'{n_clinic:,}', '__NM__': f'{n_mart:,}',
        '__NF__': f'{n_fit:,}', '__NK__': f'{n_park:,}', '__NJ__': f'{len(K):,}',
        '__J1__': f'{band["1h"]:,}', '__J2__': f'{band["2h"]:,}', '__J3__': f'{band["3h"]:,}',
        '__NE__': f'{len(EV):,}', '__ND__': str(len(brands)), '__NS__': f'{n_store:,}',
        '__NB__': f'{len(city):,}',
    }
    html = tpl
    for k, v in rep.items():
        html = html.replace(k, v)
    assert 'const DATA = window.SITE_DATA;' in html, 'index.template.html 의 DATA 줄이 바뀌었습니다'
    # BUS 주입
    html = re.sub(r'const BUS = \{.*?\};', 'const BUS = ' + json.dumps(bus, ensure_ascii=False, separators=(',', ':')) + ';', html, count=1, flags=re.S)
    html = html.replace('const TERM_ROUTES = [];', 'const TERM_ROUTES = [];', 1)
    open(OUT, 'w', encoding='utf-8').write(html)
    print('index.html', len(html), 'places', n_place, 'kids', len(K), 'events', len(EV), 'brands', len(brands), 'routes', len(city))
    for name, size, cnt in parts:
        print(f'data/{name:<12} {size:>9,} bytes  {cnt:>5,}건')


def _km(lat, lng):
    import math
    R = 6371; p = math.radians
    x = (lng - 127.0473) * p(1) * math.cos(p((lat + 37.5172) / 2)); y = (lat - 37.5172) * p(1)
    return R * math.sqrt(x * x + y * y)


ZONES = {
    '신사·논현·청담': ['신사동', '논현동', '압구정동', '청담동'],
    '삼성·대치·역삼': ['삼성동', '대치동', '역삼동', '도곡동'],
    '개포·일원·수서': ['개포동', '일원동', '수서동', '세곡동', '자곡동', '율현동'],
}


def _zone(dong):
    for z, arr in ZONES.items():
        if dong in arr:
            return z
    return '개포·일원·수서'


def _natkey(s):
    return [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', s)]


if __name__ == '__main__':
    main()
