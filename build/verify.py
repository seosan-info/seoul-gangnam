# -*- coding: utf-8 -*-
"""강남구 사이트 로컬 검증(Playwright) — 384/390px 넘침·콘솔오류·9탭·가이드·위치 팝업."""
import json, os, re, threading, http.server, socketserver, functools
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/seoul-gangnam'
PORT = int(os.environ.get('VPORT', '8813'))
OUT = ROOT + '/out'
os.makedirs(OUT, exist_ok=True)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT), functools.partial(Q, directory=ROOT))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


TABS = ['clinic', 'mart', 'fitness', 'park', 'kids', 'events', 'deal', 'bus', 'hotdeal']
GUIDES = ['guide/', 'guide/dong/', 'guide/hospital/', 'guide/trip/', 'guide/event/', 'guide/bus/', 'guide/deal/', 'guide/mart/', 'guide/kids/', 'guide/sports/']


def run():
    httpd = serve()
    rep = {'console': [], 'pageerror': [], 'tabs': {}, 'widths': {}, 'guide': {}, 'req404': []}
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox'])
        for w in (384, 390):
            ctx = br.new_context(viewport={'width': w, 'height': 900}, device_scale_factor=1,
                                 user_agent='Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/131 Mobile Safari/537.36',
                                 locale='ko-KR')
            pg = ctx.new_page()
            pg.on('console', lambda m, w=w: rep['console'].append({'w': w, 'type': m.type, 'text': m.text[:300]})
                  if m.type == 'error' else None)
            pg.on('pageerror', lambda e, w=w: rep['pageerror'].append({'w': w, 'text': str(e)[:300]}))
            pg.on('response', lambda r: rep['req404'].append([r.status, r.url[:100]]) if r.status >= 400 else None)
            pg.goto(f'http://127.0.0.1:{PORT}/index.html?notrack=1', wait_until='load', timeout=120000)
            pg.wait_for_timeout(2500)
            rep['widths'][w] = pg.evaluate('({sw: document.documentElement.scrollWidth, iw: innerWidth, bw: document.body.scrollWidth})')
            pg.screenshot(path=f'{OUT}/home-{w}.png')
            for t in TABS:
                try:
                    pg.click(f'button[data-tier="{t}"]', timeout=8000)
                    pg.wait_for_timeout(5000 if t == 'hotdeal' else 900)
                    info = pg.evaluate('''() => {
                      const l = document.getElementById('list');
                      return {cards: l ? l.querySelectorAll('.card,.hd-card').length : -1,
                              count: (document.getElementById('count')||{}).innerText||'',
                              txt: l ? l.innerText.slice(0, 3000) : '',
                              sw: document.documentElement.scrollWidth};
                    }''')
                    bad = [x for x in ('undefined', 'NaN') if x in info['txt']]
                    rep['tabs'][f'{w}:{t}'] = {'cards': info['cards'], 'count': info['count'][:60], 'bad': bad, 'sw': info['sw']}
                    pg.screenshot(path=f'{OUT}/tab-{w}-{t}.png')
                except Exception as e:
                    rep['tabs'][f'{w}:{t}'] = {'error': str(e)[:200]}
            # 검색(병의원 탭에서)
            try:
                pg.click('button[data-tier="clinic"]', timeout=5000)
                pg.wait_for_timeout(700)
                pg.fill('#q', '약국')
                pg.wait_for_timeout(1000)
                rep[f'q_{w}'] = {'cards': pg.evaluate("document.querySelectorAll('#list .card').length"),
                                 'sw': pg.evaluate('document.documentElement.scrollWidth')}
                pg.screenshot(path=f'{OUT}/search-{w}.png')
            except Exception as e:
                rep[f'q_{w}'] = 'ERR ' + str(e)[:200]
            # 위치 버튼(권한 차단 상태)
            try:
                vis = pg.evaluate("()=>{const b=document.getElementById('geobtn');if(!b)return null;const r=b.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height}}")
                pg.click('#geobtn', timeout=6000)
                pg.wait_for_timeout(2500)
                rep[f'geo_{w}'] = {
                    'box': vis,
                    'msg': pg.evaluate("()=>{const m=document.querySelector('.geomsg');return m?m.innerText:''}"),
                    'msgscroll': pg.evaluate("()=>{const m=document.querySelector('.geomsg');return m?{sw:m.scrollWidth,cw:m.clientWidth,h:m.clientHeight}:null}"),
                    'sw': pg.evaluate('document.documentElement.scrollWidth'),
                }
                pg.screenshot(path=f'{OUT}/geo-{w}.png')
            except Exception as e:
                rep[f'geo_{w}'] = 'ERR ' + str(e)[:300]
            body = pg.evaluate('document.body.innerText')
            rep[f'body_{w}'] = {'undefined': body.count('undefined'), 'NaN': body.count('NaN'),
                                'tel010': len(re.findall(r'010-', body))}
            for path in GUIDES:
                try:
                    r = pg.goto(f'http://127.0.0.1:{PORT}/{path}', wait_until='load', timeout=45000)
                    rep['guide'][f'{w}:{path}'] = {
                        'status': r.status if r else None,
                        'h1': pg.evaluate("document.querySelector('h1')?.innerText.slice(0,80)||''"),
                        'sw': pg.evaluate('document.documentElement.scrollWidth'),
                        'txt': pg.evaluate("document.body.innerText.slice(0,300)"),
                    }
                except Exception as e:
                    rep['guide'][f'{w}:{path}'] = {'error': str(e)[:150]}
            ctx.close()
        br.close()
    httpd.shutdown()
    json.dump(rep, open(OUT + '/verify.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=False)[:5000])


if __name__ == '__main__':
    run()
