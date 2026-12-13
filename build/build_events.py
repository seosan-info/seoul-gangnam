# -*- coding: utf-8 -*-
"""강남구 축제·공연·전시 데이터(2026-12-13 기준, 강남구청 출발 2시간 이내)."""
import json
from datetime import date

ROOT = '/workspace/work/seoul-gangnam'
OUT = ROOT + '/raw/events.json'
TODAY = date(2026, 12, 13)
LIMIT = date(2027, 2, 28)
SAC = 'https://www.sac.or.kr/site/main/program/schedule_year'
GFAC = 'https://www.gangnam.go.kr/office/gfac/board/gfac_perform15/list.do?mid=gfac_perform0106'
GFAC2 = 'https://www.gangnam.go.kr/office/gfac/board/gfac_artcube_01/list.do?mid=gfac_artcube_01'
GNLIFE = 'https://gangnam.go.kr/gangnamlife/2026/html/vol376/sub02_03.html'
SEOUL = 'https://festival.seoul.go.kr'
HSM = 'https://haengsamaru.com/region/seoul/gangnam-gu'

E = [
    # ── 강남문화재단·강남구 공연/축제 ──
    dict(name='12월 토요콘텐츠 별빛문화공연 [문화가 빛나는 토요일]', kind='performance', tlabel='공연',
         region='강남구', venue='양재천수변문화쉼터', address='서울 강남구 양재천로 일대',
         start='2026-12-05', end='2026-12-26', period='2026-12-05(토)~12-26(토) 매주 토요일', time='19:00',
         age='전 연령 관람가', fee='전석 무료', desc='양재천 수변무대에서 매주 토요일 저녁에 여는 무료 공연. 12월 마지막 주까지 이어집니다.',
         link=GFAC, status='확정(강남문화재단)', lat=37.4708, lng=127.0390, drive=10),
    dict(name='2026 GSO Young Artists Concert', kind='performance', tlabel='공연',
         region='강남구', venue='광림아트센터 장천홀', address='서울 강남구 논현로 852',
         start='2026-12-16', end='2026-12-16', period='2026-12-16(수) 19:00', time='19:00',
         age='취학 아동 이상 관람가', fee='전석 무료', desc='강남심포니오케스트라가 젊은 협연자들과 함께하는 연말 무료 공연. 사전 신청으로 관람합니다.',
         link=GFAC, status='확정(강남문화재단)', lat=37.5179, lng=127.0355, drive=10),
    dict(name='2026 제6회 GSO 살롱음악회 [Salon de RAUM — 12월의 세레나데]', kind='performance', tlabel='공연',
         region='강남구', venue='라움아트센터', address='서울 강남구 언주로 133',
         start='2026-12-23', end='2026-12-23', period='2026-12-23(수) 18:30', time='18:30',
         age='취학 아동 이상 관람가', fee='전석 80,000원 (강남구민 50%)',
         desc='모차르트·차이콥스키·앨런 등으로 꾸미는 실내악 공연. 공연 전 디너가 포함된 살롱 형식입니다.',
         link=GFAC, status='확정(강남문화재단)', lat=37.5254, lng=127.0402, drive=10),
    dict(name='선릉아트홀 성탄풍류(聖誕風流): 성탄서사와 한국 전통음악', kind='performance', tlabel='공연',
         region='강남구', venue='POSCO센터 서관 4층 아트홀', address='서울 강남구 테헤란로 440',
         start='2026-12-17', end='2026-12-17', period='2026-12-17(목) 13:30', time='13:30',
         age='전 연령 관람가', fee='무료 (강남문화재단 안내)', desc='성탄 이야기를 한국 전통음악으로 풀어내는 선릉아트홀 기획 공연.',
         link=GFAC2, status='확정(강남문화재단)', lat=37.5058, lng=127.0551, drive=10),
    dict(name='2027 선릉아트홀 제9회 전통예술 기획공연 [불휘기픈소리]', kind='performance', tlabel='공연',
         region='강남구', venue='선릉아트홀', address='서울 강남구 테헤란로 440 일대',
         start='2027-01-07', end='2027-02-28', period='2027-01-07(목)~02-28(일)', time='회차별 상이',
         age='전 연령 관람가', fee='무료 (회차별 안내)', desc='겨울 동안 이어지는 전통예술 기획공연. 회차별 프로그램과 신청 방법은 강남문화재단 안내를 확인하세요.',
         link=GFAC2, status='확정(강남문화재단)', lat=37.5058, lng=127.0551, drive=10),
    dict(name='강남아이즈 미디어 윈터페스타', kind='festival', tlabel='축제',
         region='강남구', venue='강남구 일대', address='서울 강남구',
         start='2026-12-03', end='2026-12-27', period='2026-12-03(목)~12-27(일)', time='행사별 상이',
         age='전 연령', fee='무료 (프로그램별 상이)', desc='강남 일대 미디어아트와 겨울 조명으로 꾸미는 연말 페스타.',
         link=HSM, status='확정(공공데이터)', lat=37.5172, lng=127.0473, drive=5),
    dict(name='2026 소공인 페스타', kind='festival', tlabel='축제', region='강남구', venue='강남구 일대',
         address='서울 강남구', start='2026-12-22', end='2026-12-23', period='2026-12-22(화)~12-23(수)',
         time='행사별 상이', age='전 연령', fee='무료', desc='소공인 제품 전시·판매와 체험이 함께하는 이틀 행사.',
         link=HSM, status='확정(공공데이터)', lat=37.5172, lng=127.0473, drive=5),
    dict(name='2026 과학영재교육 페스티벌', kind='festival', tlabel='축제', region='강남구', venue='강남구 일대',
         address='서울 강남구', start='2026-12-23', end='2026-12-23', period='2026-12-23(수)', time='행사별 상이',
         age='초·중학생', fee='무료', desc='과학 체험 부스와 발표로 채운 하루 과학 축제.',
         link=HSM, status='확정(공공데이터)', lat=37.5172, lng=127.0473, drive=5),
    # ── 아이와 함께 ──
    dict(name='호두까기인형 [서울 강남]', kind='performance', tlabel='공연', region='강남구', venue='강남구민회관',
         address='서울 강남구 삼성로 212 일대', start='2026-12-26', end='2026-12-26', period='2026-12-26(토)',
         time='회차별 상이', age='유아·초등 동반 가족', fee='예매처 확인', desc='크리스마스 시즌 발레 명작을 아이 눈높이로 만나는 무대.',
         link=HSM, status='확정(공공데이터)', lat=37.5045, lng=127.0655, drive=10),
    dict(name='산타와 루돌프 [서울]', kind='performance', tlabel='공연', region='강남구', venue='예림당아트홀',
         address='서울 강남구 테헤란로 518', start='2026-12-25', end='2026-12-27', period='2026-12-25(금)~12-27(일)',
         time='회차별 상이', age='유아·초등', fee='예매처 확인', desc='산타와 루돌프가 들려주는 크리스마스 어린이 뮤지컬.',
         link=HSM, status='확정(공공데이터)', lat=37.5082, lng=127.0630, drive=10),
    dict(name='공룡 어드벤처 [서울 강남]', kind='performance', tlabel='공연', region='강남구', venue='KT&G 상상마당 대치아트홀',
         address='서울 강남구 삼성로 212', start='2027-01-16', end='2027-01-16', period='2027-01-16(토)',
         time='회차별 상이', age='유아·초등', fee='예매처 확인', desc='공룡을 주제로 한 어린이 공연. 겨울방학 주말 무대입니다.',
         link=HSM, status='확정(공공데이터)', lat=37.5045, lng=127.0655, drive=10),
    dict(name='우리 아이와 함께하는 첫 크리스마스 콘서트, 산타가 부탁한 음악회', kind='performance', tlabel='공연',
         region='강남구', venue='SC BRIGHT HALL', address='서울 강남구 테헤란로 일대',
         start='2026-12-19', end='2026-12-19', period='2026-12-19(토)', time='회차별 상이', age='전 연령 관람가',
         fee='예매처 확인', desc='아이와 함께 듣는 크리스마스 클래식 콘서트.',
         link=HSM, status='확정(공공데이터)', lat=37.5065, lng=127.0550, drive=10),
    dict(name='SC BRIGHT 크리스마스 비밀 콘서트: 온가족 콘서트', kind='performance', tlabel='공연',
         region='강남구', venue='SC BRIGHT HALL', address='서울 강남구 테헤란로 일대',
         start='2026-12-20', end='2026-12-20', period='2026-12-20(일)', time='회차별 상이', age='전 연령 관람가',
         fee='예매처 확인', desc='온 가족이 함께 즐기는 크리스마스 콘서트.',
         link=HSM, status='확정(공공데이터)', lat=37.5065, lng=127.0550, drive=10),
    dict(name='송년콘서트, 차이코프스키 발레: 백조의 호수 & 호두까기 인형', kind='performance', tlabel='공연',
         region='강남구', venue='건설회관', address='서울 강남구 언주로 711',
         start='2026-12-23', end='2026-12-23', period='2026-12-23(수)', time='회차별 상이', age='전 연령 관람가',
         fee='예매처 확인', desc='차이코프스키 발레 음악으로 보내는 송년 무대.',
         link=HSM, status='확정(공공데이터)', lat=37.5006, lng=127.0400, drive=10),
    dict(name='다이스 낭독공연', kind='performance', tlabel='공연', region='강남구', venue='KT&G 상상마당 대치아트홀',
         address='서울 강남구 삼성로 212', start='2026-12-31', end='2026-12-31', period='2026-12-31(목)',
         time='회차별 상이', age='만 12세 이상', fee='예매처 확인', desc='연말에 만나는 낭독 공연.',
         link=HSM, status='확정(공공데이터)', lat=37.5045, lng=127.0655, drive=10),
    # ── 뮤지컬·콘서트(장기) ──
    dict(name='뮤지컬 두 도시 이야기', kind='performance', tlabel='공연', region='강남구', venue='광림아트센터 BBCH홀',
         address='서울 강남구 논현로 852', start='2026-11-11', end='2027-02-08', period='2026-11-11(수)~2027-02-08(월)',
         time='회차별 상이', age='만 8세 이상', fee='예매처 확인', desc='디킨스 원작을 무대화한 뮤지컬. 겨울 시즌까지 공연합니다.',
         link=HSM, status='확정(공공데이터)', lat=37.5179, lng=127.0355, drive=10),
    dict(name='뮤지컬 미세스 다웃파이어', kind='performance', tlabel='공연', region='강남구', venue='GS아트센터',
         address='서울 강남구 논현로 508', start='2026-12-03', end='2027-02-21', period='2026-12-03(목)~2027-02-21(일)',
         time='회차별 상이', age='전 연령 관람가', fee='예매처 확인', desc='가족 코미디 뮤지컬의 겨울 시즌 공연.',
         link=HSM, status='확정(공공데이터)', lat=37.5049, lng=127.0247, drive=10),
    dict(name='데미안 라이스 내한공연 — O 25th Anniversary Tour', kind='performance', tlabel='공연', region='강남구',
         venue='GS아트센터', address='서울 강남구 논현로 508', start='2027-02-27', end='2027-02-28',
         period='2027-02-27(토)~02-28(일)', time='회차별 상이', age='만 7세 이상', fee='예매처 확인',
         desc='데미안 라이스의 데뷔 앨범 25주년 내한 공연.', link=HSM, status='확정(공공데이터)',
         lat=37.5049, lng=127.0247, drive=10),
    dict(name='월간연주자, 피아니스트 전재현 (1월)', kind='performance', tlabel='공연', region='강남구',
         venue='갤러리 디 아르테 청담', address='서울 강남구 도산대로 일대', start='2027-01-02', end='2027-01-02',
         period='2027-01-02(토)', time='회차별 상이', age='전 연령 관람가', fee='예매처 확인',
         desc='청담 갤러리에서 여는 소규모 피아노 연주회.', link=HSM, status='확정(공공데이터)',
         lat=37.5245, lng=127.0430, drive=10),
    dict(name='플라멩코 굿판', kind='performance', tlabel='공연', region='강남구', venue='민속극장 풍류',
         address='서울 강남구 삼성로 76길 일대', start='2027-01-07', end='2027-01-07', period='2027-01-07(목)',
         time='회차별 상이', age='전 연령 관람가', fee='예매처 확인', desc='플라멩코로 풀어내는 겨울 무대.',
         link=HSM, status='확정(공공데이터)', lat=37.5085, lng=127.0560, drive=10),
    # ── 전시 ──
    dict(name='이성수 : 진동하다 — LOGS in OSCILLATION', kind='exhibition', tlabel='전시', region='강남구',
         venue='유엠 갤러리', address='서울 강남구 일대', start='2026-12-15', end='2027-01-13',
         period='2026-12-15(화)~2027-01-13(수)', time='갤러리 운영시간', age='전 연령 관람가', fee='무료',
         desc='진동과 파형을 주제로 한 이성수 개인전.', link=HSM, status='확정(공공데이터)',
         lat=37.5172, lng=127.0473, drive=5, exh=True),
    dict(name='제51회 대한민국전승공예대전', kind='exhibition', tlabel='전시', region='강남구',
         venue='국가무형유산전수교육관 2·3층 전시장', address='서울 강남구 봉은사로 406',
         start='2026-12-16', end='2026-12-24', period='2026-12-16(수)~12-24(목)', time='10:00~18:00',
         age='전 연령 관람가', fee='무료', desc='전승 공예 작품을 모은 대한민국전승공예대전 수상작 전시.',
         link=HSM, status='확정(공공데이터)', lat=37.5067, lng=127.0470, drive=10, exh=True),
    dict(name='서울일러스트레이션페어 V.22', kind='exhibition', tlabel='전시', region='강남구', venue='코엑스 C홀',
         address='서울 강남구 영동대로 513', start='2026-12-24', end='2026-12-27', period='2026-12-24(목)~12-27(일)',
         time='10:00~18:00', age='전 연령 관람가', fee='유료 (예매처 확인)', desc='일러스트레이터 작품과 굿즈를 만나는 연말 페어.',
         link=HSM, status='확정(공공데이터)', lat=37.5115, lng=127.0595, drive=10, exh=True),
    dict(name='2026 티앤크래프트페어 시즌2', kind='exhibition', tlabel='전시', region='강남구', venue='세텍(SETEC)',
         address='서울 강남구 남부순환로 3104', start='2026-12-17', end='2026-12-20', period='2026-12-17(목)~12-20(일)',
         time='10:00~18:00', age='전 연령 관람가', fee='유료 (예매처 확인)', desc='차·커피·수제 공예를 모은 티앤크래프트페어.',
         link=HSM, status='확정(공공데이터)', lat=37.4826, lng=127.0376, drive=10, exh=True),
    dict(name='홈·테이블데코페어', kind='exhibition', tlabel='전시', region='강남구', venue='코엑스 C·D홀',
         address='서울 강남구 영동대로 513', start='2026-12-17', end='2026-12-20', period='2026-12-17(목)~12-20(일)',
         time='10:00~18:00', age='전 연령 관람가', fee='유료 (예매처 확인)', desc='집과 식탁을 꾸미는 소품·리빙 브랜드 전시.',
         link=HSM, status='확정(공공데이터)', lat=37.5115, lng=127.0595, drive=10, exh=True),
    dict(name='K-핸드메이드페어 2026', kind='exhibition', tlabel='전시', region='강남구', venue='코엑스 B홀',
         address='서울 강남구 영동대로 513', start='2026-12-17', end='2026-12-20', period='2026-12-17(목)~12-20(일)',
         time='10:00~18:00', age='전 연령 관람가', fee='유료 (예매처 확인)', desc='핸드메이드 작가와 공방을 한자리에서 만나는 페어.',
         link=HSM, status='확정(공공데이터)', lat=37.5115, lng=127.0595, drive=10, exh=True),
    # ── 근교(서초) 예술의전당 ──
    dict(name='2026 예술의전당 & 국립발레단 <호두까기인형>', kind='performance', tlabel='공연', region='서초(근교)',
         venue='예술의전당 오페라극장', address='서울 서초구 남부순환로 2406', start='2026-12-11', end='2026-12-27',
         period='2026-12-11(금)~12-27(일)', time='회차별 상이', age='취학 아동 이상', fee='R 12만·S 9만·A 6만원대',
         desc='국립발레단의 겨울 대표 레퍼토리. 강남구청에서 차로 20분 거리입니다.', link=SAC,
         status='확정(예술의전당)', lat=37.4784, lng=127.0119, drive=20),
    dict(name='2026 예술의전당 제야음악회', kind='performance', tlabel='공연', region='서초(근교)',
         venue='예술의전당 콘서트홀', address='서울 서초구 남부순환로 2406', start='2026-12-31', end='2026-12-31',
         period='2026-12-31(목) 22:00', time='22:00', age='만 7세 이상', fee='예매처 확인',
         desc='한 해를 마무리하는 제야 음악회. 자정을 넘겨 새해를 맞습니다.', link=SAC,
         status='확정(예술의전당)', lat=37.4784, lng=127.0119, drive=20),
    dict(name='김선욱 베토벤 피아노 소나타 전곡 시리즈 I', kind='performance', tlabel='공연', region='서초(근교)',
         venue='예술의전당 콘서트홀', address='서울 서초구 남부순환로 2406', start='2026-12-17', end='2026-12-17',
         period='2026-12-17(목) 19:30', time='19:30', age='만 7세 이상', fee='예매처 확인',
         desc='피아니스트 김선욱의 베토벤 소나타 전곡 시리즈 첫 무대.', link=SAC,
         status='확정(예술의전당)', lat=37.4784, lng=127.0119, drive=20),
    dict(name='낭만주의 거장 <차이코프스키 & 라흐마니노프>', kind='performance', tlabel='공연', region='서초(근교)',
         venue='예술의전당 콘서트홀', address='서울 서초구 남부순환로 2406', start='2027-01-10', end='2027-01-10',
         period='2027-01-10(일) 17:00', time='17:00', age='만 7세 이상', fee='예매처 확인',
         desc='차이코프스키와 라흐마니노프를 한 무대에 담은 오케스트라 공연.', link=SAC,
         status='확정(예술의전당)', lat=37.4784, lng=127.0119, drive=20),
    # ── 서울시 겨울 축제(근교) ──
    dict(name='2026 서울빛초롱축제', kind='festival', tlabel='축제', region='종로·중구(근교)', venue='광화문광장·청계천',
         address='서울 종로구 세종대로 172 일대', start='2026-12-11', end='2027-01-31', period='2026-12-11(금)~2027-01-31(일)',
         time='저녁 점등', age='전 연령', fee='무료', desc='광화문과 청계천을 등불로 채우는 서울 대표 겨울 축제. 강남구청에서 차로 35분.',
         link=SEOUL, status='확정(서울시 축제)', lat=37.5720, lng=126.9769, drive=35),
    dict(name='2026 광화문 마켓', kind='festival', tlabel='축제', region='종로(근교)', venue='광화문광장',
         address='서울 종로구 세종대로 172', start='2026-12-11', end='2027-01-10', period='2026-12-11(금)~2027-01-10(일)',
         time='운영시간 확인', age='전 연령', fee='무료 입장', desc='광화문광장 겨울 마켓. 먹거리와 소품을 함께 즐깁니다.',
         link=SEOUL, status='확정(서울시 축제)', lat=37.5720, lng=126.9769, drive=35),
    dict(name='서울윈터페스티벌', kind='festival', tlabel='축제', region='서울 곳곳(근교)', venue='서울시 일대',
         address='서울', start='2026-12-11', end='2027-01-31', period='2026-12-11(금)~2027-01-31(일)', time='행사별 상이',
         age='전 연령', fee='무료 (프로그램별 상이)', desc='겨울철 서울 곳곳에서 열리는 시즌 축제 묶음.',
         link=SEOUL, status='확정(서울시 축제)', lat=37.5665, lng=126.9780, drive=35),
    dict(name='2026 서울라이트 광화문', kind='exhibition', tlabel='전시', region='종로(근교)', venue='광화문광장',
         address='서울 종로구 세종대로 172', start='2026-12-11', end='2027-01-10', period='2026-12-11(금)~2027-01-10(일)',
         time='저녁 점등', age='전 연령', fee='무료', desc='광화문 일대를 미디어아트 조명으로 채우는 야외 전시.',
         link=SEOUL, status='확정(서울시 축제)', lat=37.5720, lng=126.9769, drive=35, exh=True),
    dict(name='서울라이트 DDP 2026 겨울', kind='exhibition', tlabel='전시', region='중구(근교)', venue='동대문디자인플라자',
         address='서울 중구 을지로 281', start='2026-12-17', end='2026-12-31', period='2026-12-17(목)~12-31(목)',
         time='저녁 점등', age='전 연령', fee='무료', desc='DDP 외벽을 감싸는 겨울 미디어아트.',
         link=SEOUL, status='확정(서울시 축제)', lat=37.5665, lng=127.0092, drive=40, exh=True),
    dict(name='서울광장 스케이트장', kind='festival', tlabel='축제', region='중구(근교)', venue='서울광장',
         address='서울 중구 세종대로 110', start='2026-12-18', end='2027-02-09', period='2026-12-18(금)~2027-02-09(화)',
         time='회차별 상이', age='전 연령', fee='유료 (시간권)', desc='서울광장에 마련되는 겨울 야외 스케이트장.',
         link=SEOUL, status='확정(서울시 축제)', lat=37.5657, lng=126.9779, drive=35),
    dict(name='2026 한강 페스티벌 — 겨울', kind='festival', tlabel='축제', region='서울 한강(근교)', venue='한강공원 일대',
         address='서울 한강공원', start='2026-12-19', end='2026-12-27', period='2026-12-19(토)~12-27(일)', time='행사별 상이',
         age='전 연령', fee='무료 (프로그램별 상이)', desc='겨울 한강공원에서 열리는 문화·체험 행사.',
         link=SEOUL, status='확정(서울시 축제)', lat=37.5285, lng=126.9330, drive=25),
    dict(name='2026 로맨틱한강 크리스마스 마켓', kind='festival', tlabel='축제', region='서울 한강(근교)', venue='한강공원 일대',
         address='서울 한강공원', start='2026-12-24', end='2026-12-27', period='2026-12-24(목)~12-27(일)', time='행사별 상이',
         age='전 연령', fee='무료 입장', desc='크리스마스 주말 한강에서 여는 마켓.',
         link=SEOUL, status='확정(서울시 축제)', lat=37.5285, lng=126.9330, drive=25),
    dict(name='서울콘 2026', kind='festival', tlabel='축제', region='서울(근교)', venue='서울시 일대',
         address='서울', start='2026-12-29', end='2027-01-01', period='2026-12-29(화)~2027-01-01(금)', time='행사별 상이',
         age='전 연령', fee='프로그램별 상이', desc='연말 서울에서 열리는 K-컬처 축제.',
         link=SEOUL, status='확정(서울시 축제)', lat=37.5665, lng=126.9780, drive=35),
    dict(name='제야의 종 타종행사', kind='festival', tlabel='축제', region='종로(근교)', venue='보신각',
         address='서울 종로구 종로 54', start='2026-12-31', end='2026-12-31', period='2026-12-31(목) 자정', time='23:30~00:10',
         age='전 연령', fee='무료', desc='새해를 여는 보신각 타종 행사.',
         link=SEOUL, status='확정(서울시 축제)', lat=37.5700, lng=126.9830, drive=40),
]


def ym(d):
    return d.strftime('%Y-%m')


def months_of(a, b):
    y, m = a.year, a.month
    out = []
    while (y, m) <= (b.year, b.month):
        out.append(f'{y:04d}-{m:02d}')
        m += 1
        if m > 12:
            y += 1; m = 1
    return out


def main():
    out = []
    for e in E:
        a = date.fromisoformat(e['start']); b = date.fromisoformat(e['end'])
        if b < TODAY or b > LIMIT:
            continue
        r = {
            'tlabel': e['tlabel'], 'kind': e['kind'], 'name': e['name'], 'region': e['region'],
            'venue': e['venue'], 'address': e['address'], 'period': e['period'], 'time': e.get('time', ''),
            'age': e.get('age', '전 연령 관람가'), 'fee': e.get('fee', '요금 확인 필요'),
            'desc': e['desc'], 'link': e['link'], 'status': e['status'],
            'months': months_of(a, b), 'exh': bool(e.get('exh')),
            'lat': e.get('lat'), 'lng': e.get('lng'), 'drive_min': e.get('drive'),
            'start': e['start'], 'end': e['end'],
        }
        out.append(r)
    out.sort(key=lambda r: (r['start'], r['name']))
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
    from collections import Counter
    print('events', len(out), Counter(e['kind'] for e in out), Counter(m for e in out for m in e['months']))


if __name__ == '__main__':
    main()
