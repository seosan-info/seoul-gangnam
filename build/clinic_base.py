# -*- coding: utf-8 -*-
"""강남구 병의원·약국 기본 데이터 — 건강보험심사평가원 공개자료(2026.9.) 기준.

입력: raw/hira/*.csv  (병원정보, 약국정보, 세부정보, 진료과목정보)
출력: raw/clinic_base.json
"""
import csv, json, re, os, sys
from collections import defaultdict

ROOT = '/workspace/work/seoul-gangnam'
H = ROOT + '/raw/hira'
OUT = ROOT + '/raw/clinic_base.json'

DONGS = ['신사동', '논현동', '압구정동', '청담동', '삼성동', '대치동', '역삼동',
         '도곡동', '개포동', '일원동', '수서동', '세곡동', '자곡동', '율현동']


def rd(fn):
    with open(os.path.join(H, fn), encoding='cp949', newline='') as f:
        for row in csv.DictReader(f):
            yield row


def txt(s):
    return (s or '').strip()


def t2hm(v):
    """'900' · '0930' · '9:00' → '09:00'"""
    v = txt(v).replace(':', '')
    if not v or not v.isdigit():
        return ''
    v = v.zfill(4)
    return v[:2] + ':' + v[2:]


def phone_ok(t):
    t = txt(t)
    if not t:
        return ''
    d = re.sub(r'\D', '', t)
    if not d:
        return ''
    if d.startswith('010') or len(d) < 8:   # 개인 휴대전화·불완전 번호 제외
        return ''
    if d.startswith('02') and len(d) in (9, 10):
        return ('02-' + d[2:5] + '-' + d[5:]) if len(d) == 10 else ('02-' + d[2:5] + '-' + d[5:])
    if len(d) == 10:
        return d[:3] + '-' + d[3:6] + '-' + d[6:]
    if len(d) == 11:
        return d[:3] + '-' + d[3:7] + '-' + d[7:]
    return t


SUBS = [
    ('소아청소년과', ['소아청소년과']),
    ('내과·가정의학과', ['내과', '가정의학과']),
    ('이비인후과', ['이비인후과']),
    ('정형외과·외과', ['정형외과', '외과', '신경외과', '성형외과']),
    ('산부인과', ['산부인과']),
    ('피부과·비뇨기과·신경과', ['피부과', '비뇨기과', '신경과', '정신건강의학과']),
    ('안과·기타 전문과', ['안과', '재활의학과', '마취통증의학과', '영상의학과', '방사선종양학과',
                       '병리과', '진단검사의학과', '핵의학과', '결핵과', '응급의학과', '직업환경의학과',
                       '예방의학과', '가정의학과']),
]


def classify(kind, specs):
    if kind == '약국':
        return 'pharm', '약국'
    if '치과' in kind:
        return 'clinic', '치과'
    if '한의' in kind or '한방' in kind:
        return 'clinic', '한의원·한방'
    if kind in ('종합병원', '상급종합', '병원', '요양병원', '보건소', '보건지소', '보건진료소'):
        return 'clinic', '종합병원·응급'
    for sub, keys in SUBS:
        if any(k in specs for k in keys):
            if sub == '안과·기타 전문과' and not any(k in specs for k in ('안과', '재활의학과', '마취통증의학과', '영상의학과')):
                continue
            return 'clinic', sub
    return 'clinic', '일반의원'


DAYS = [('월', '진료시작시간_월요일', '진료종료시간_월요일'),
        ('화', '진료시작시간_화요일', '진료종료시간_화요일'),
        ('수', '진료시작시간_수요일', '진료종료시간_수요일'),
        ('목', '진료시작시간_목요일', '진료종료시간_목요일'),
        ('금', '진료시작시간_금요일', '진료종료시간_금요일'),
        ('토', '진료시작시간_토요일', '진료종료시간_토요일'),
        ('일', '진료시작시간_일요일', '진료종료시간_일요일')]
IDX = {'일': 0, '월': 1, '화': 2, '수': 3, '목': 4, '금': 5, '토': 6}


def hours_of(d):
    """세부정보 row → (hours 문자열, hx, night, holiday, hours_note)"""
    per = {}
    for name, ks, ke in DAYS:
        s, e = t2hm(d.get(ks, '')), t2hm(d.get(ke, ''))
        if s and e and s != e:
            per[name] = (s, e)
    if not per:
        return '', '', False, False, None
    # 요일 묶음
    order = ['월', '화', '수', '목', '금', '토', '일']
    groups = []
    for nm in order:
        v = per.get(nm)
        if groups and groups[-1][1] == v and order.index(nm) == order.index(groups[-1][2][-1]) + 1:
            groups[-1][2].append(nm)
        else:
            groups.append([nm, v, [nm]])
    parts = []
    for _, v, days in groups:
        lab = days[0] if len(days) == 1 else (days[0] + '~' + days[-1] if len(days) > 2 else days[0] + '·' + days[-1])
        if v:
            parts.append(f'{lab} {v[0]}~{v[1]}')
        else:
            parts.append(f'{lab} 휴무')
    # 없는 요일(진료시간 미기재)은 표기하지 않음
    hours = ' · '.join(parts)
    # hx
    buckets = defaultdict(list)
    for nm, v in per.items():
        buckets[v].append(IDX[nm])
    hx = '; '.join(
        ','.join(_rng(sorted(ds))) + ' ' + a + '-' + b for (a, b), ds in buckets.items())
    night = any(e >= '20:00' for s, e in per.values())
    holiday = '일' in per or txt(d.get('휴진안내_공휴일', '')).startswith('일부')
    note = txt(d.get('점심시간_평일', ''))
    if note:
        note = re.sub(r'^점심시간\s*:?\s*', '', note).strip()
        note = '휴게 ' + note if not note.startswith('휴게') else note
    return hours, hx, night, holiday, (note or None)


def _rng(ds):
    out, i = [], 0
    while i < len(ds):
        j = i
        while j + 1 < len(ds) and ds[j + 1] == ds[j] + 1:
            j += 1
        out.append(str(ds[i]) if i == j else f'{ds[i]}-{ds[j]}')
        i = j + 1
    return out


def clean_addr(a):
    a = txt(a)
    a = re.sub(r'\s*\([^)]*\)\s*$', '', a)   # 끝 (동) 제거
    return a


def main():
    keys = {}
    rows = []
    for row in rd('1.병원정보서비스(2026.9.).csv'):
        if row['시군구코드명'] == '강남구' and row['시도코드명'] == '서울':
            rows.append(row); keys[row['암호화요양기호']] = row
    for row in rd('2.약국정보서비스(2026.9.).csv'):
        if row['시군구코드명'] == '강남구' and row['시도코드명'] == '서울':
            rows.append(row); keys[row['암호화요양기호']] = row
    det = {}
    for row in rd('4.의료기관별상세정보서비스_02_세부정보(2026.9.).csv'):
        if row['암호화요양기호'] in keys:
            det[row['암호화요양기호']] = row
    specs = defaultdict(list)
    for row in rd('5.의료기관별상세정보서비스_03_진료과목정보(2026.9.).csv'):
        k = row['암호화요양기호']
        if k in keys:
            nm = txt(row['진료과목코드명'])
            if nm and nm not in specs[k]:
                specs[k].append(nm)

    out = []
    for row in rows:
        key = row['암호화요양기호']
        kind = txt(row['종별코드명'])
        name = txt(row['요양기관명'])
        if not name:
            continue
        sp = specs.get(key, [])
        g, sub = classify(kind, sp)
        d = det.get(key, {})
        hours, hx, night, holiday, note = hours_of(d)
        addr = clean_addr(row['주소'])
        dong = txt(row['읍면동'])
        if dong not in DONGS:
            m = re.search(r'([가-힣]{1,6}동)', row['주소'] or '')
            dong = m.group(1) if m else dong
        tel = phone_ok(row['전화번호'])
        try:
            lat = float(row['좌표(Y)']); lng = float(row['좌표(X)'])
        except Exception:
            lat = lng = 0
        feats = []
        pk = txt(d.get('주차_가능대수', ''))
        if pk and pk.isdigit() and int(pk) > 0:
            free = txt(d.get('주차_비용 부담여부', '')).upper() == 'N'
            feats.append(f'주차 {pk}대' + ('(무료)' if free else '(유료)'))
        if g == 'clinic' and kind in ('종합병원', '상급종합', '병원'):
            feats.append(kind)
        # 진료과목 표시: 최대 4개
        show_specs = []
        if g == 'pharm':
            show_specs = []
        elif '치과' in kind:
            show_specs = ['치과']
        elif '한의' in kind or '한방' in kind:
            show_specs = [s for s in sp if '한방' in s or '사상' in s][:3] or ['한방']
        else:
            show_specs = sp[:4]
        road = re.sub(r'^서울(특별시)?\s*강남구\s*', '', addr)
        what = '약국' if g == 'pharm' else (kind if kind != '의원' else '의원')
        desc_bits = [f'{road.split(",")[0].strip()}, {dong}의 {sub}.']
        if show_specs:
            desc_bits.append('진료과목은 ' + '·'.join(show_specs) + '.')
        if feats:
            desc_bits.append(' '.join(feats) + '.')
        desc = ' '.join(desc_bits)
        badges = []
        if night:
            badges.append({'k': 'night', 't': '야간진료', 's': ''})
        if holiday:
            badges.append({'k': 'holiday', 't': '일·공휴일 진료', 's': ''})
        tags = ' '.join([name, sub, dong, '강남구', '서울'] + sp[:3])
        ev = [{'type': 'public', 'detail': '건강보험심사평가원 병원·약국 정보서비스(2026.9. 기준)'
               + (' · 의료기관 상세정보(진료시간)' if hours else '')}]
        out.append({
            'n': name, 'g': g, 'sub': sub, 'addr': addr, 'jibun': dong, 'tel': tel,
            'hours': hours or None, 'hours_note': note, 'desc': desc, 'tags': tags,
            'specs': show_specs, 'badges': badges, 'features': feats,
            'naver': 'https://map.naver.com/p/search/' + _q(name + ' 강남구'),
            'kakao': 'https://map.kakao.com/?q=' + _q(name),
            'lat': lat, 'lng': lng, 'cat': 'pharm' if g == 'pharm' else 'clinic',
            'kakao_id': None, 'night': night, 'holiday': holiday, 'hx': hx,
            'kind': kind, 'evidence': ev,
        })
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
    from collections import Counter
    print('saved', len(out), Counter(p['g'] for p in out))
    print(Counter(p['sub'] for p in out))
    print('hours', sum(1 for p in out if p['hours']), 'night', sum(1 for p in out if p['night']),
          'holiday', sum(1 for p in out if p['holiday']))


def _q(s):
    from urllib.parse import quote
    return quote(s)


if __name__ == '__main__':
    main()
