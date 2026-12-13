# -*- coding: utf-8 -*-
"""나들이 장소 운영시간 — 카카오맵 panel3 조회(진행분 이어서)."""
import json, os, re, sys, time, importlib.util
from concurrent.futures import ThreadPoolExecutor

ROOT = '/workspace/work/seoul-gangnam'


def load_mod(name):
    spec = importlib.util.spec_from_file_location(name, ROOT + f'/build/{name}.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


PE = load_mod('panel_extra')
CK = load_mod('clinic_kakao')


def main():
    budget = int(sys.argv[1]) if len(sys.argv) > 1 else 235
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    kids = json.load(open(ROOT + '/raw/kids_sel.json', encoding='utf-8'))
    path = ROOT + '/raw/kids_panel.json'
    done = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
    todo = [k for k in kids if str(k['n']) + str(round(k['lat'], 4)) not in done]
    print('todo', len(todo), flush=True)
    t0 = time.time()

    def work(k):
        key = str(k['n']) + str(round(k['lat'], 4))
        cid = None
        m = re.search(r'place\.map\.kakao\.com/(\d+)', k.get('kakao') or '')
        if m:
            cid = m.group(1)
        if not cid:
            d = CK.search(k['n'])
            for p in (d.get('place') or []):
                if CK.nrm(p.get('name')) == CK.nrm(k['n']):
                    cid = str(p.get('confirmid') or '')
                    break
        if not cid:
            return key, {}
        pn = PE.panel(cid)
        res = PE.parse(pn) or {}
        return key, res

    def safe(k):
        try:
            return work(k)
        except Exception:
            return str(k['n']) + str(round(k['lat'], 4)), {}

    with ThreadPoolExecutor(max_workers=workers) as ex:
        for key, res in ex.map(safe, todo):
            done[key] = res
            if time.time() - t0 > budget:
                break
    json.dump(done, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
    print('done', len(done), 'hours', sum(1 for v in done.values() if v.get('hours')), 'sec', round(time.time() - t0))


if __name__ == '__main__':
    main()
