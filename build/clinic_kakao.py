# -*- coding: utf-8 -*-
"""강남구 병의원·약국 카카오맵 보강 — confirmid·place id·영업/진료시간·전화.

사용: python3 build/clinic_kakao.py [배치수] [동시요청]
raw/clinic_base.json → raw/clinic_panel.json (진행분 이어서)
"""
import json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

ROOT = '/workspace/work/seoul-gangnam'
BASE = ROOT + '/raw/clinic_base.json'
OUT = ROOT + '/raw/clinic_panel.json'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/131.0.0.0 Safari/537.36')
WD = {'일': 0, '월': 1, '화': 2, '수': 3, '목': 4, '금': 5, '토': 6}


def curl(url, ref='https://map.kakao.com/', t=20):
    r = subprocess.run(['curl', '-s', '-m', str(t), '-H', f'User-Agent: {UA}',
                        '-H', f'Referer: {ref}', url], capture_output=True, text=True)
    return r.stdout


def search(q):
    from urllib.parse import quote
    u = f'https://search.map.kakao.com/mapsearch/map.daum?q={quote(q)}&msFlag=A&sort=0&page=1'
    for _ in range(2):
        s = curl(u)
        try:
            return json.loads(s)
        except Exception:
            time.sleep(1.2)
    return {}


def nrm(s):
    return re.sub(r'[^가-힣a-zA-Z0-9]', '', s or '')


def panel(cid):
    return json.loads(curl(f'https://place-api.map.kakao.com/places/panel3/{cid}',
                           ref='https://place.map.kakao.com/') or '{}')


def parse_panel(p):
    """panel3 open_hours → (hours, hx, night, holiday, note)"""
    oh = p.get('open_hours') or {}
    per, holiday, note = {}, False, None
    for pr in ((oh.get('all') or {}).get('periods') or []):
        title = pr.get('period_title') or ''
        if '공휴일' in title:
            for d in pr.get('days') or []:
                if str((d.get('on_days') or {}).get('start_end_time_desc') or '').strip():
                    holiday = True
            continue
        for d in (pr.get('days') or []):
            nm = (d.get('day_of_the_week') or '')[:1]
            if nm not in WD:
                continue
            on = d.get('on_days') or {}
            t = str(on.get('start_end_time_desc') or '').replace(' ', '').replace('~', '-')
            mm = re.match(r'(\d{1,2}:\d{2})-(\d{1,2}:\d{2})', t)
            if mm:
                a = mm.group(1).zfill(5); b = mm.group(2).zfill(5)
                per[nm] = (a, b)
                br = on.get('break_times_desc') or []
                if br and not note:
                    note = '휴게 ' + re.sub(r'\s*휴게시간\s*$', '', str(br[0]).replace(' ~ ', '~'))
            else:
                per[nm] = None
    per = {k: v for k, v in per.items() if v}
    if not per:
        return '', '', False, False, None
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
        parts.append(f'{lab} {v[0]}~{v[1]}' if v else f'{lab} 휴무')
    # 주말 미기재 요일은 '휴무'로 단정하지 않고 생략
    hours = ' · '.join(parts)
    from collections import defaultdict
    buckets = defaultdict(list)
    for nm, v in per.items():
        buckets[v].append(WD[nm])
    hx = '; '.join(','.join(_rng(sorted(ds))) + ' ' + a + '-' + b for (a, b), ds in buckets.items())
    night = any(e >= '20:00' for s, e in per.values())
    hol = str(((oh.get('holiday') or {}).get('on_days') or {}).get('start_end_time_desc') or '')
    holiday = bool(hol) or '일' in per
    note = None
    st = oh.get('week_from_today') or {}
    if st.get('holiday_desc'):
        note = None
    return hours, hx, night, holiday, note


def _rng(ds):
    out, i = [], 0
    while i < len(ds):
        j = i
        while j + 1 < len(ds) and ds[j + 1] == ds[j] + 1:
            j += 1
        out.append(str(ds[i]) if i == j else f'{ds[i]}-{ds[j]}')
        i = j + 1
    return out


def work(rec):
    name, dong = rec['n'], rec.get('jibun') or ''
    clean = re.sub(r'^\([^)]*\)\s*', '', name)
    if ' ' in clean:
        clean = clean.split()[-1]
    best = None
    for q in (clean, f'{clean} {dong}', name):
        d = search(q)
        for p in (d.get('place') or []):
            addr = p.get('address') or ''
            if '강남구' not in addr:
                continue
            if nrm(p.get('name')) == nrm(clean) or nrm(p.get('name')) == nrm(name):
                best = p
                break
            if best is None and (nrm(clean) in nrm(p.get('name')) or nrm(p.get('name')) in nrm(clean)):
                best = p
        if best:
            break
    if not best:
        return None
    cid = str(best.get('confirmid') or '')
    out = {'kakao_id': int(cid) if cid.isdigit() else None,
           'kakao_addr': best.get('address'),
           'kakao_tel': best.get('tel') or best.get('phone') or '',
           'kakao_cat': best.get('category_name') or ''}
    if cid:
        try:
            pn = panel(cid)
        except Exception:
            pn = {}
        hours, hx, night, holiday, note = parse_panel(pn)
        if hours:
            out.update({'hours': hours, 'hx': hx, 'night': night, 'holiday': holiday})
        ph = pn.get('place') or {}
        if ph.get('tel') and not rec.get('tel'):
            out['kakao_tel'] = ph.get('tel')
        out['panel_ok'] = bool(hours)
    return out


def main():
    batch = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    base = json.load(open(BASE, encoding='utf-8'))
    done = {}
    if os.path.exists(OUT):
        done = json.load(open(OUT, encoding='utf-8'))
    key_of = lambda r: r['n'] + '|' + r['addr']
    todo = [r for r in base if key_of(r) not in done]
    todo.sort(key=lambda r: 0 if not r.get('hours') else 1)
    todo = todo[:batch]
    print('todo batch', len(todo), 'done', len(done), flush=True)
    t0 = time.time()
    fails = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for r, res in zip(todo, ex.map(lambda r: safe(work, r), todo)):
            key = key_of(r)
            done[key] = res or {}
            if res is None:
                fails += 1
            if time.time() - t0 > 235:
                break
    json.dump(done, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
    hit = sum(1 for v in done.values() if v.get('panel_ok'))
    print('saved done', len(done), 'panel_ok', hit, 'fails', fails, 'sec', round(time.time() - t0))


def safe(f, r):
    try:
        return f(r)
    except Exception as e:
        return None


if __name__ == '__main__':
    main()
