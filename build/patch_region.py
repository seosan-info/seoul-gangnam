# -*- coding: utf-8 -*-
"""성남 템플릿 → 강남구(seoul-gangnam) 지역 문구·버스·지하철 패치."""
import re, shutil, sys

P = '/workspace/work/seoul-gangnam/index.template.html'
shutil.copy(P, P + '.bak')
s = open(P, encoding='utf-8').read()
orig = s


def rep(a, b, cnt=1):
    global s
    if a not in s:
        print('MISS:', a[:80])
        return
    s = s.replace(a, b, cnt)


# ── head ──
s = re.sub(r'<title>.*?</title>',
           '<title>강남구 생활정보 | 병의원·약국·마트·놀이터 __NP__곳 · 축제·공연 __NE__건</title>', s, count=1)
s = re.sub(r'<meta name="description" content=".*?">',
           '<meta name="description" content="서울 강남구 생활 정보를 한 장에. 병의원·약국 __NC__, 마트·편의 __NM__, 운동·체육 __NF__, 놀이터·키즈카페 __NK__곳, 강남구청에서 차로 3시간 안 아이 나들이 __NJ__곳(__J1__·__J2__·__J3__), 축제·공연·전시 __NE__건, 12월 할인·이벤트 __ND__개 브랜드(__NS__개 지점), 강남구를 지나는 시내버스 __NB__개 노선까지 2026년 12월 13일 기준 공개 자료와 지도 교차확인으로 정리했습니다.">',
           s, count=1)
s = re.sub(r'<meta name="keywords" content=".*?">',
           '<meta name="keywords" content="강남구, 강남, 역삼동, 논현동, 삼성동, 청담동, 대치동, 신사동, 압구정동, 코엑스, 선릉, 강남 병원, 야간병원, 소아과, 아이랑 갈만한곳, 마트 휴무일, 축제, 강남문화재단, 시내버스 시간표, 지하철">',
           s, count=1)
s = re.sub(r'<meta property="og:title" content=".*?">',
           '<meta property="og:title" content="강남구 — 버스·야간병원·아이랑 갈만한곳·축제·할인 한눈에">', s, count=1)
s = re.sub(r'<meta property="og:description" content=".*?">',
           '<meta property="og:description" content="강남구를 지나는 시내버스·지하철 안내, 야간·휴일 병원·약국·소아과, 아이랑 갈 만한 곳·키즈카페, 축제·공연·전시, 마트 할인까지 한 페이지에.">',
           s, count=1)
s = s.replace('https://seosan-info.github.io/seongnam/', 'https://seosan-info.github.io/seoul-gangnam/')
s = re.sub(r'<meta property="og:site_name" content=".*?">',
           '<meta property="og:site_name" content="강남구 생활정보">', s, count=1)
s = re.sub(r'<meta property="og:image:alt" content=".*?">',
           '<meta property="og:image:alt" content="강남 도심 스카이라인 — 강남구 생활정보">', s, count=1)
s = re.sub(r'<meta name="twitter:title" content=".*?">',
           '<meta name="twitter:title" content="강남구 — 버스·야간병원·아이랑 갈만한곳·축제·할인 한눈에">', s, count=1)
s = re.sub(r'<meta name="twitter:description" content=".*?">',
           '<meta name="twitter:description" content="강남구를 지나는 시내버스·지하철 안내, 야간·휴일 병원·약국·소아과, 아이랑 갈 만한 곳·키즈카페, 축제·공연·전시, 마트 할인까지 한 페이지에.">',
           s, count=1)

# ── 허브·지역명 ──
s = s.replace('경기 통합생활정보', '서울 통합생활정보')
s = s.replace('/gyeonggi/?me=1', '/seoul/?me=1')
s = s.replace('https://seosan-info.github.io/gyeonggi/', 'https://seosan-info.github.io/seoul/')
s = s.replace('성남시', '강남구').replace('성남', '강남')
s = s.replace('2026.12.12', '2026.12.13').replace('2026. 12. 12.', '2026. 12. 13.')

# ── clinic 분리 블록 제거(단일 index.html로 배포) ──
s = s.replace("""/* 병의원·약국은 경기권 공통 구조에 맞춰 data-clinic.js 로 분리했다. 먼저 합쳐 화면에 쓴다. */
if (window.SEONGNAM_CLINIC && window.SEONGNAM_CLINIC.length){
  DATA.places = DATA.places.concat(window.SEONGNAM_CLINIC);
}
""", '')
s = s.replace("if (window.GANGNAM_CLINIC && window.GANGNAM_CLINIC.length){\n  DATA.places = DATA.places.concat(window.GANGNAM_CLINIC);\n}\n", '')

# ── 버스 기준점·정류장 ──
s = re.sub(r"const NS_DEF = \{[^}]*\};[^\n]*",
           "const NS_DEF = { lat: 37.5172, lng: 127.0473 };   /* 강남구청 — 위치를 못 받을 때 */", s, count=1)
s = re.sub(r'const NS_CITY = "[^"]*";[^\n]*',
           'const NS_CITY = "1000";                          /* 서울시 코드(국토부 TAGO 서울 시내버스 미제공 — 정류장 도착정보는 카카오맵·서울시 버스정보로 안내) */',
           s, count=1)
s = s.replace("const NS_DEF_LABEL = '강남 시내 중심(강남구청)';", "const NS_DEF_LABEL = '강남구청';")
s = s.replace("const NS_DEF_LABEL = '성남 시내 중심(성남시청)';", "const NS_DEF_LABEL = '강남구청';")
s = re.sub(r"const NS_HUBS = \[.*?\];",
           """const NS_HUBS = [
  { t:'강남역', ns:['강남역','강남역서초현대타워앞'] },
  { t:'강남구청역', ns:['강남구청역','강남구청'] },
  { t:'역삼역', ns:['역삼역','역삼역.포스코센터'] },
  { t:'선릉역', ns:['선릉역','선릉역.테헤란로'] },
  { t:'삼성역', ns:['삼성역','삼성역.코엑스'] },
  { t:'청담역', ns:['청담역','청담역.삼성로'] },
  { t:'압구정역', ns:['압구정역','압구정역.현대백화점'] },
  { t:'신사역', ns:['신사역','신사역.가로수길'] },
  { t:'논현역', ns:['논현역','논현역.학동로'] },
  { t:'수서역', ns:['수서역','수서역.에스에이치공사'] },
  { t:'양재역', ns:['양재역','양재역.서초구청'] },
  { t:'도곡역', ns:['도곡역','도곡역.한티역'] }
];""", s, count=1, flags=re.S)

# ── 터미널(시외·고속·공항) — 강남에는 시외버스터미널이 없어 공항버스 안내로 대체 ──
s = re.sub(r'const TERM_INFO = \{[^\n]*\};',
           'const TERM_INFO = {"name": "강남 공항버스", "addr": "서울 강남구 강남대로 일대", "tel": "", "date": "2026. 12. 13."};', s, count=1)
s = re.sub(r'const TERM_ROUTES = \[\];',
           'const TERM_ROUTES = [];   /* 강남구는 시외·고속터미널이 없어 공항버스·터미널 안내는 카카오맵으로 연결 */', s, count=1)

# ── 버스 안내 문구 ──
s = re.sub(r'const B_NOTE_CITY = "[^"]*";',
           'const B_NOTE_CITY = "카카오맵 버스노선 정보(2026-12-13 조회)에 등록된 서울 시내버스 가운데 강남구를 지나는 노선입니다. 노선별 첫차·막차는 기점 출발 시각이고, 정류장별 도착 시각과 실시간 위치는 카카오맵·서울시 버스정보(bus.seoul.go.kr)에서 확인할 수 있습니다. 서울 시내버스는 국토교통부 TAGO에 등록되지 않아 TAGO 실시간 도착정보는 제공되지 않습니다.";',
           s, count=1)
s = re.sub(r'const B_SRC_CITY = "[^"]*";',
           'const B_SRC_CITY = "카카오맵 버스노선(서울시 버스운행정보 기반, 2026-12-13 조회) · 서울시 버스정보 · 서울교통공사 지하철 안내";',
           s, count=1)

# ── 카카오 버스맵 좌표(강남역) ──
s = re.sub(r"const kakaoBusUrl = no => '[^']*' \+ encodeURIComponent\([^)]*\);",
           "const kakaoBusUrl = no => 'https://map.kakao.com/?map_type=TYPE_MAP&mode=bus&urlLevel=10&urlX=506616&urlY=1110844&q=' + encodeURIComponent('서울 ' + no + '번버스');",
           s, count=1)

# ── 버스 서브칩: 시내버스·지하철, 0건 칩 숨김 ──
s = s.replace("subs:[['city','시내버스'],['inter','시외·고속·공항']]", "subs:[['city','시내버스·지하철'],['inter','공항버스·터미널']]")
s = s.replace("""    el.subs.innerHTML = chipRow(null, TIERS.find(x => x.id === 'bus').subs
      .map(([id, label]) => [id, label, busCount(id), state.sub === id]), 'sub', 'split2');""",
              """    el.subs.innerHTML = chipRow(null, TIERS.find(x => x.id === 'bus').subs
      .map(([id, label]) => [id, label, busCount(id), state.sub === id])
      .filter(([id, , n]) => n > 0 || state.sub === id), 'sub', 'split2');""")

# ── 노선 카드: 노선도 라우트 데이터가 없으므로 카카오맵 링크로 대체 ──
s = s.replace("""    <div class="acts"><button class="btn solid" type="button" data-route="${r.no}">${svg('pin')}노선도</button>${liveBtn(r.no, 'btn')}</div>""",
              """    <div class="acts"><a class="btn solid" href="${kakaoBusUrl(r.no)}" target="_blank" rel="noopener">${svg('pin')}노선·정류장 보기</a><a class="btn" href="https://bus.seoul.go.kr" target="_blank" rel="noopener">서울시 버스정보</a></div>""")
s = s.replace('<span class="chip">버스 · 강남</span>', '<span class="chip">버스 · 서울</span>')

# ── 지하철 안내 카드 추가 ──
SUBWAY_JS = """
const SUBWAY = [
  { s:'강남역', lines:['2호선','신분당선'], ex:'10번 출구(2호선) · 신분당선 환승' },
  { s:'역삼역', lines:['2호선'], ex:'1~4번 출구(테헤란로)' },
  { s:'선릉역', lines:['2호선','수인분당선'], ex:'1~10번 출구 · 환승 통로' },
  { s:'삼성역', lines:['2호선'], ex:'1~6번 출구(코엑스 방면)' },
  { s:'신사역', lines:['3호선','신분당선'], ex:'1~8번 출구 · 가로수길 방면' },
  { s:'압구정역', lines:['3호선'], ex:'1~6번 출구(압구정로데오 방면)' },
  { s:'논현역', lines:['7호선','신분당선'], ex:'1~7번 출구' },
  { s:'청담역', lines:['7호선'], ex:'1~14번 출구(청담사거리)' },
  { s:'강남구청역', lines:['7호선','수인분당선'], ex:'1~4번 출구 · 환승' },
  { s:'학동역', lines:['7호선'], ex:'1~10번 출구' },
  { s:'도곡역', lines:['3호선','수인분당선'], ex:'1~4번 출구 · 환승' },
  { s:'한티역', lines:['수인분당선'], ex:'1~3번 출구' },
  { s:'구룡역', lines:['수인분당선'], ex:'1~2번 출구' },
  { s:'개포동역', lines:['수인분당선'], ex:'1~2번 출구' },
  { s:'대모산입구역', lines:['수인분당선'], ex:'1~2번 출구' },
  { s:'수서역', lines:['3호선','수인분당선','SRT'], ex:'1~7번 출구 · SRT·KTX 환승' },
  { s:'양재역', lines:['3호선','신분당선'], ex:'1~12번 출구' },
  { s:'신논현역', lines:['9호선','신분당선'], ex:'1~9번 출구' },
  { s:'언주역', lines:['9호선'], ex:'1~8번 출구' },
  { s:'선정릉역', lines:['9호선','수인분당선'], ex:'1~6번 출구' }
];
function subwayCard(){
  return `<section class="xcard"><div class="xh2" role="heading" aria-level="2">🚇 강남구 지하철역 ${SUBWAY.length}곳</div>
    <div class="xtbox"><table class="xtab"><thead><tr><th>역</th><th>노선</th><th>출구·환승</th></tr></thead><tbody>`
    + SUBWAY.map(x => `<tr><td><b>${x.s}</b></td><td>${x.lines.join(' · ')}</td><td>${x.ex}</td></tr>`).join('')
    + `</tbody></table></div>
    <p class="nstop-guide" style="margin:10px 0 0">첫차·막차와 실시간 도착은 카카오맵 역 시간표와 서울교통공사 안내에서 확인하세요. 역별 출구·환승 정보는 2026-12-13 기준입니다.</p>
  </section>`;
}
"""
s = s.replace("function renderCity(){", SUBWAY_JS + "\nfunction renderCity(){", 1)
s = s.replace("""    + `<div class="grid">${cards}</div>`
    + `<p class="nstop-upd" style="margin-top:14px">출처 · ${B_SRC_CITY}</p>`;""",
              """    + `<div class="grid">${cards}</div>`
    + subwayCard()
    + `<p class="nstop-upd" style="margin-top:14px">출처 · ${B_SRC_CITY}</p>`;""")

open(P, 'w', encoding='utf-8').write(s)
print('patched', len(orig), '→', len(s))
left = [l for l in s.split('\n') if '성남' in l]
print('남은 성남 줄', len(left))
for l in left[:10]:
    print('  ', l[:120])
