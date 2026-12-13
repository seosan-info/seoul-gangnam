# -*- coding: utf-8 -*-
"""마트·키즈카페 영업시간 — 카카오 panel3 조회(진행분 이어서)."""
import json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

ROOT = '/workspace/work/seoul-gangnam'
RAW = ROOT + '/raw'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/131.0.0.0 Safari/537.36')
WD = {'일': 0, '월': 1, '화': 2, '수': 3, '목': 4, '금': 5, '토': 6}
TARGET = {'mart_big', 'mart_small', 'mart_life', 'mart_cvs', 'park_kids', 'fit_public'}


def panel(cid):
    r = subprocess.run(['curl', '-s', '-m', '20', '-H', f'User-Agent: {UA}',
                        '-H', 'Referer: https://place.map.kakao.com/',
                        f'https://place-api.map.kakao.com/places/panel3/{cid}'],
                       capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except Exception:
        return {}


def parse(p):
    oh = p.get('open_hours') or {}
    per, holiday, note = {}, False, None
    for pr in ((oh.get('all') or {}).get('periods') or []):
        title = pr.get('period_title') or ''
        if '공휴일' in title or '휴무' in title:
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
                per[nm] = (mm.group(1).zfill(5), mm.group(2).zfill(5))
                br = on.get('break_times_desc') or []
                if br and not note:
                    note = '휴게 ' + re.sub(r'\s*휴게시간\s*$', '', str(br[0]).replace(' ~ ', '~'))
            else:
                per[nm] = None
    if not per:
        return None
    if len(per) == 7 and len(set(per.values())) == 1 and list(per.values())[0] == ('00:00', '24:00'):
        return {'hours': '매일 00:00~24:00', 'hx': 'always', 'night': False, 'holiday': holiday, 'hours_note': note}
    per = {k: v for k, v in per.items() if v}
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
        elif len(days) >= 1 and len([x for x in per]) == 7:
            parts.append(f'{lab} 휴무')
    from collections import defaultdict
    buckets = defaultdict(list)
    for nm, v in per.items():
        buckets[v].append(WD[nm])
    hx = '; '.join(','.join(_rng(sorted(ds))) + ' ' + a + '-' + b for (a, b), ds in buckets.items())
    night = any(e >= '22:00' for s, e in per.values())
    return {'hours': ' · '.join(parts), 'hx': hx, 'night': night, 'holiday': holiday, 'hours_note': note}


def _rng(ds):
    out, i = [], 0
    while i < len(ds):
        j = i
        while j + 1 < len(ds) and ds[j + 1] == ds[j] + 1:
            j += 1
        out.append(str(ds[i]) if i == j else f'{ds[i]}-{ds[j]}')
        i = j + 1
    return out


def main():
    budget = int(sys.argv[1]) if len(sys.argv) > 1 else 235
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    places = json.load(open(RAW + '/places_extra.json', encoding='utf-8'))
    path = RAW + '/extra_panel.json'
    done = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
    todo = [p for p in places if p['g'] in TARGET and str(p.get('kakao_id')) not in done]
    print('todo', len(todo), flush=True)
    t0 = time.time()

    def work(p):
        cid = str(p.get('kakao_id'))
        pn = panel(cid)
        res = parse(pn)
        ph = pn.get('place') or {}
        out = res or {}
        if ph.get('tel'):
            out['tel'] = ph['tel']
        if pn.get('summary'):
            out['open_status'] = pn['summary']
        return out

    def safe(p):
        try:
            return work(p)
        except Exception:
            return {}

    with ThreadPoolExecutor(max_workers=workers) as ex:
        for p, res in zip(todo, ex.map(safe, todo)):
            done[str(p.get('kakao_id'))] = res or {}
            if time.time() - t0 > budget:
                break
    json.dump(done, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
    print('done', len(done), 'hours', sum(1 for v in done.values() if v.get('hours')), 'sec', round(time.time() - t0))


if __name__ == '__main__':
    main()
