# 강남구 생활정보 — `seoul-gangnam`

서울특별시 강남구(14개 법정동) 생활정보를 한 장에 모은 정적 사이트입니다.
`seosan-info` 지역 생활정보 공통 구조(9개 탭 · 2026-12-13 슬림 UI · 쿠팡 `intent://` 제거본)를 따릅니다.

- 주소(개통 후): `https://seosan-info.github.io/seoul-gangnam/`
- 상단 허브: `/seoul/?me=1` (서울 통합생활정보)
- 맨 위 띠배너: `https://seosan-info.github.io/hotdeal/` (`data-hotdeal-topbar="1"`)

## 탭과 수록량 (2026-12-13 기준)

| 탭 | 수량 | 출처 |
|---|---|---|
| 🏥 병의원·약국 | 3,755곳 (의원 2,198 · 치과 537 · 한의원·한방 406 · 약국 570 · 병원·종합 44) | 건강보험심사평가원 병원·약국 정보서비스(2026.9) + 의료기관 상세정보(진료시간) + 카카오맵 영업시간 교차 |
| 🛒 마트·편의 | 1,010곳 (대형마트·시장 54 · 동네마트 172 · 편의점 632 · 생활용품 152) | 카카오맵 |
| 💪 운동·체육 | 1,122곳 (헬스 406 · 요가·필라테스 254 · 골프 173 · 무예 163 · 공공체육 126) | 카카오맵 |
| 🛝 놀이터·키즈 | 176곳 (도시공원 147 · 키즈카페 29) | 카카오맵 |
| 🚗 아이 나들이 | 753곳 (1h 420 · 2h 260 · 3h 73) | 인접 지역 사이트 나들이 자료 + OSRM 실제 도로 소요시간(강남구청 출발, ×1.03) |
| 🎉 축제·공연 | 40건 (축제·행사 11 · 공연 21 · 전시 8) | 강남문화재단·강남구청·예술의전당·서울시 축제·행사마루 공공데이터 |
| 🎁 내주변할인 | 49개 브랜드 · 841개 지점 · 이벤트 118건 | 브랜드 공식 2026년 12월 이벤트 + 카카오맵 강남구 매장 |
| 🚌 버스노선표 | 111개 노선 + 지하철 20개 역 | 카카오맵 버스노선(서울시 운행정보 기반) · 서울교통공사 안내 |
| 🔥 실시간핫딜 | 12카드 | `hotdeal/deals.json` 실시간 연동 |

## 파일

- `index.html` — 빌드 산출물(약 365KB, 데이터는 `data/`에서 불러 쓴다)
- `index.template.html` — 템플릿(`const DATA = window.SITE_DATA;`, `const BUS = …`)
- `data/site.js` — kids·parks·events·deals·bus·meta (약 1.28MB, `window.SITE_DATA`)
- `data/places-1.js` … `data/places-4.js` — 병의원·약국·마트·운동·놀이터 6,063곳을 나눈 파일(각 1.4MB, `window.SITE_PLACES_N`). 한 파일이 2MB를 넘으면 검색로봇이 중간에서 끊어 읽어(2026-12-14) 나눴고, `build/split_parts.py`가 다시 만든다
- `guide/` — 정적 SEO 페이지 19개(`/guide/` 9쪽 + 동별 9쪽 + `/guide/dong/` 통합 현황 5개 동), `sitemap.xml`
- `banner.jpg` · `og.jpg` — 강남 도심(코엑스·봉은사·한강) 수채화풍 일러스트(생성 이미지)
- `sw.js` · `manifest.json` · 아이콘 — 홈 화면 추가용
- `tools/gen_guide.py` — `index.html`의 `DATA`를 읽어 `guide/`와 `sitemap.xml`을 다시 만든다
- `build/` — 수집·조립·검증 스크립트(입력 원본은 `raw/`, 저장소에 넣지 않는다)

## 빌드

```bash
python3 build/clinic_base.py                 # 심평원 CSV → raw/clinic_base.json
python3 build/clinic_kakao.py 5000 5         # 카카오맵 영업·진료시간 보강(이어서)
python3 build/cat_harvest.py mart 10 250     # 마트·편의
python3 build/cat_harvest.py fit 10 250      # 운동·체육
python3 build/cat_harvest.py park 8 235      # 공원·키즈카페
python3 build/build_places.py                # → raw/places_extra.json
python3 build/panel_extra.py 235 5           # 마트·키즈카페 영업시간
python3 build/kids_pool.py && python3 build/kids_build.py   # 나들이 3시간권(OSRM)
python3 build/build_events.py                # 축제·공연·전시
python3 build/deals_harvest.py               # 할인 브랜드 강남구 매장
python3 build/bus_harvest.py                 # 강남구 경유 버스노선
python3 build/assemble.py                    # → index.html + data/site.js · data/places-N.js
python3 tools/gen_guide.py                   # → guide/ · sitemap.xml
LD_LIBRARY_PATH=/workspace/work/libs2:/workspace/work/_libs/usr/lib/x86_64-linux-gnu \
  python3 build/verify.py                    # 384/390px · 9탭 · 가이드 · 위치 팝업
```

## 동별 페이지 기준

인구 3만 미만이거나 병의원·약국이 5곳 미만인 동네(압구정동·청담동·수서동·율현동·자곡동)는 개별 페이지를 만들지 않고
`/guide/dong/`의 **통합 현황**에 수록 내용을 함께 보여줍니다. 인구는 행정안전부 주민등록 인구통계 2026년 11월 기준입니다.

## 원칙

- 개인 휴대전화(010)·개인 이메일·API 키는 페이지에 넣지 않는다(빌드 단계에서 제거).
- 나들이 탭에는 `무료주차` 필터·태그·문구를 넣지 않는다. 확인되지 않은 요금은 `요금 확인 필요`.
- 축제·공연은 강남구청 기준 차로 2시간 이내, 종료일 2027-03-01 이후 일정은 넣지 않는다.
- 지난 일정은 자동으로 숨긴다(종료일 < 오늘).
- 쿠팡 앱 핸드오프(`coupangIntent`/`coupangAppHandoff` `intent://`) 코드는 넣지 않는다(2026-12-13 전 사이트 제거 지시).
- 이 저장소는 로컬 1차 검증본이다. GitHub 저장소 생성·푸시·Pages·루트 사이트맵·GSC 제출은 지시 전까지 하지 않는다.
