# -*- coding: utf-8 -*-
"""카카오 수집분 → DATA.places 항목(마트·운동·공원/키즈)."""
import json, re, sys
from urllib.parse import quote

ROOT = '/workspace/work/seoul-gangnam'
RAW = ROOT + '/raw'

MART_KEEP = {'대형마트', '편의점', '슈퍼마켓', '생활용품점', '시장', '식품판매'}
MART_BAD = ['화장실', '주차장', 'ATM', '부동산', '학원', '빌딩', '상가', '아파트', '충전소',
            '컨택센터', '고객관리', '본사', '사무소']
FIT_KEEP = {'스포츠시설', '요가,필라테스', '골프', '무예', '복싱,권투', '수영,수상', '문화센터'}
FIT_BAD = ['화장실', '주차장', '본사', '협회', '신문', '쇼핑몰', '의원', '성형외과']
PARK_PLAY_BAD = ['주차장', '화장실', '입출구', '교차로', '나들목', '축구장', '농구장', '테니스장',
                 '운동장', '배드민턴장', '대여소', '대피', '아파트', '상가', '기념관', '동상', '묘',
                 '경사로', '진출입로', '정류장', '광장분수']

SUBLABEL = {
    'mart_big': '대형마트·슈퍼', 'mart_small': '동네마트·식자재', 'mart_cvs': '편의점', 'mart_life': '생활·편의',
    'fit_public': '공공체육·수영', 'fit_gym': '헬스·PT', 'fit_yoga': '요가·필라테스',
    'fit_golf': '골프', 'fit_martial': '태권도·무예',
    'park_play': '근린공원·놀이터', 'park_kids': '키즈카페',
}


def q(s):
    return quote(s)


def base(v, g, sub, desc):
    name = v['n']
    return {
        'n': name, 'g': g, 'sub': sub, 'addr': '서울 강남구 ' + (v['road'] or v['addr'].split(' ', 2)[-1]),
        'jibun': v.get('dong') or '', 'tel': tel_ok(v.get('tel')), 'hours': None, 'hours_note': None,
        'desc': desc, 'tags': ' '.join([name, sub, v.get('dong') or '', '강남구', '서울']),
        'specs': [], 'badges': [], 'features': [],
        'naver': 'https://map.naver.com/p/search/' + q(name + ' 강남구'),
        'kakao': 'https://place.map.kakao.com/' + v['cid'],
        'lat': v.get('lat'), 'lng': v.get('lng'),
        'cat': 'mart' if g.startswith('mart') else ('fit' if g.startswith('fit') else 'park'),
        'kakao_id': int(v['cid']) if v['cid'].isdigit() else None, 'hx': '',
        'src_cat': [v.get('cat2'), v.get('cat3')], 'rev': v.get('rev'),
    }


def tel_ok(t):
    d = re.sub(r'\D', '', t or '')
    if not d or d.startswith('010') or len(d) < 8:
        return ''
    if len(d) == 10:
        return d[:3] + '-' + d[3:6] + '-' + d[6:]
    if len(d) == 11:
        return d[:3] + '-' + d[3:7] + '-' + d[7:]
    return t


def do_mart():
    d = json.load(open(RAW + '/kakao_mart.json', encoding='utf-8'))['places']
    out = []
    for v in d.values():
        c2, c3 = v.get('cat2'), v.get('cat3')
        nm = v['n']
        if c2 not in MART_KEEP:
            continue
        if any(b in nm for b in MART_BAD):
            continue
        if c2 == '대형마트':
            g = 'mart_big'
        elif c2 == '편의점':
            g = 'mart_cvs'
        elif c2 == '슈퍼마켓':
            g = 'mart_big' if c3 in ('대형슈퍼',) else 'mart_small'
        elif c2 == '시장':
            g = 'mart_big'
        elif c2 == '생활용품점':
            g = 'mart_life'
        elif c2 == '식품판매':
            if not any(k in nm for k in ('마트', '슈퍼', '정육', '청과', '식자재')):
                continue
            g = 'mart_small'
        else:
            continue
        sub = SUBLABEL[g]
        bits = []
        if c3:
            bits.append(f'{c3} 매장')
        if c2 == '시장':
            bits.append('전통시장')
        desc = f'{v["road"] or v["addr"]}, {v.get("dong") or "강남구"}의 {sub}.' + (' ' + ', '.join(bits) + '.' if bits else '')
        r = base(v, g, sub, desc)
        if g == 'mart_cvs':
            r['features'] = ['24시간 여부 매장 확인']
        out.append(r)
    return out


def do_fit():
    d = json.load(open(RAW + '/kakao_fit.json', encoding='utf-8'))['places']
    out = []
    for v in d.values():
        c2, c3 = v.get('cat2'), v.get('cat3')
        nm = v['n']
        if c2 not in FIT_KEEP:
            continue
        if any(b in nm for b in FIT_BAD):
            continue
        if c2 == '요가,필라테스':
            g = 'fit_yoga'
        elif c2 == '골프':
            g = 'fit_golf'
        elif c2 in ('무예', '복싱,권투'):
            g = 'fit_martial'
        elif c2 == '수영,수상' or c2 == '문화센터':
            g = 'fit_public'
        else:  # 스포츠시설
            if c3 == '헬스클럽' or '헬스' in nm or '피트니스' in nm or '짐' in nm:
                g = 'fit_gym'
            else:
                g = 'fit_public'
        sub = SUBLABEL[g]
        kind = c3 or c2
        desc = f'{v["road"] or v["addr"]}, {v.get("dong") or "강남구"}의 {sub}. ' + (f'{kind} 시설.' if kind else '')
        r = base(v, g, sub, desc.strip())
        out.append(r)
    return out


def do_park():
    d = json.load(open(RAW + '/kakao_park.json', encoding='utf-8'))['places']
    out = []
    for v in d.values():
        c2, c3, nm = v.get('cat2'), v.get('cat3'), v['n']
        if c2 == '공원':
            if any(b in nm for b in PARK_PLAY_BAD):
                continue
            if '공원' not in nm:
                continue
            g = 'park_play'
            desc = f'{v["road"] or v["addr"] or "강남구"}, {v.get("dong") or "강남구"}의 도시공원. 산책로와 쉼터를 갖춘 근린공원입니다.'
            r = base(v, g, SUBLABEL[g], desc)
            r['fee'] = '무료'
            r['hours'] = '24시간 개방'
            r['hx'] = 'always'
            out.append(r)
        elif c2 == '유아' and ('키즈카페' in nm or '놀이' in nm or c3 in ('놀이시설',)):
            g = 'park_kids'
            desc = f'{v["road"] or v["addr"]}, {v.get("dong") or "강남구"}의 키즈카페·실내놀이터.'
            r = base(v, g, SUBLABEL[g], desc)
            r['fee'] = '이용료 매장 문의'
            out.append(r)
    return out


def main():
    allp = do_mart() + do_fit() + do_park()
    # 중복(같은 카카오 id) 제거
    seen, out = set(), []
    for p in allp:
        k = p.get('kakao_id') or (p['n'], p['addr'])
        if k in seen:
            continue
        seen.add(k)
        if p.get('lat') is None or p.get('lng') is None:
            continue
        out.append(p)
    json.dump(out, open(RAW + '/places_extra.json', 'w', encoding='utf-8'), ensure_ascii=False)
    from collections import Counter
    print('saved', len(out), Counter(p['g'] for p in out))


if __name__ == '__main__':
    main()
