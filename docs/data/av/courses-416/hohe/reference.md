# 쥐트슐라이페 · 1968년 들판과 숲의 경계

[기존 7.747 km](../sued/README.md) · [뮐렌바흐 저점](../muellenbach/README.md) · [사진 27장과 지도·조회 위치](sources.csv) · [표고 14장](tiles.csv) · [FH6 관찰](../../78a/observations.md)

![현행 게임 선형을 기준으로 해석한 농경지와 산림, 현대 표고와 게임 도로의 차이](plan.svg)

## 지도의 판본부터 확인했다

주정부의 [HKTK25 시계열 지도](https://geo4.service24.rlp.de/wms/hktk25.fcgi?service=WMS&request=Getcapabilities&VERSION=1.3.0)에서 [1968년을 지정](https://geo4.service24.rlp.de/wms/hktk25.fcgi?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=rp_hktk25&STYLES=&CRS=EPSG:25832&BBOX=351200,5575400,354800,5579000&TIME=1968&WIDTH=1800&HEIGHT=1800&FORMAT=image/png)했다. **출발선·아셴슐라크·복스베르크·뮐렌바흐·라스뤼크 다섯 지점의 응답은 모두 5607번 도엽, 1960년판**이다. [아셴슐라크의 응답](https://geo4.service24.rlp.de/wms/hktk25.fcgi?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetFeatureInfo&LAYERS=rp_hktk25_metadaten&STYLES=&CRS=EPSG:25832&BBOX=351200,5575400,354800,5579000&TIME=1968&WIDTH=1800&HEIGHT=1800&FORMAT=image/png&I=1110&J=1305&QUERY_LAYERS=rp_hktk25_metadaten&INFO_FORMAT=text/plain)에서 선택 연도는 `jahr`, 도엽 연도는 `jahrgang`이다. 1968년의 경기 사진과 구별해 썼다.

- 1:25,000 지도에서 바깥 산과 위쪽 직선은 숲이 둘러싸고, 남서쪽 마을은 두 주로 사이의 들판과 이어진다. 밭 안쪽으로 작은 물길과 농로가 서로 떨어져 있다. 가운데 낮은 언덕에는 수목 기호가 남는다. 지도 기호만으로 나무 한 그루의 자리, 당시 노면, 현장 배수구를 정할 수 없다.
- 위 도판의 빨간 선은 [기존 게임 중앙선](../../../../../tools/circuits/south.csv)이다. 황토색 면과 파란 선, 점선은 1960년판을 보고 손으로 단순화한 개활지와 골짜기, 통행 흔적이다. 네모난 음영은 60 m 평균 높이다. 두 빈 모서리는 표고를 받지 않은 영역이다. 하천을 만들거나 게임 주행선을 옮기는 설계가 아니다.
- [DGM1](https://geoshop.rlp.de/opendata-dgm1.html)은 라인란트팔츠주의 2025년 1 m 지면 격자다. 중앙선에서 약 650 m 이내에 걸친 1 km 격자 14장의 파일 크기와 SHA-256을 대조했다. 좌표계 EPSG 25832에서 동쪽 좌표는 354000 m를 빼고 북쪽 좌표는 5578000 m에서 뺐다. [게임](../../../../../public/circuits/south.json) 배율은 약 1.001576, 기준 표고는 약 461.716 m다. [경로 제작](../../../../../tools/circuits/courses.py)에서 이미 보간한 현대 도로와 GP 공사 구간이 있다. 현대 수관·시설을 담은 DOM1은 사용하지 않는다.

## 주행 시야로 읽는 세 단면

그래프는 진행 방향 왼쪽 180 m부터 오른쪽 180 m까지다. 기준점은 0부터 세고, 12 m 사각 영역의 지면 중앙값과 게임 도로의 표고 차이를 원래 좌표계에서 비교했다. 수평·수직 축척이 같다. 1968년 실측값으로 해석하지 않는다.

- **A · 625, 2.005 km.** 44 m에서 왼쪽은 +9.5 m, 오른쪽은 −6.7 m다. 104 m에서는 +23.1 m, −11.3 m다. [기존 한낮](../sued/day-heath.png)의 왼쪽 숲과 오른쪽 높은 둔덕이 가린 밭에 주목했다. SU11–12는 1978년의 자료다. 굽이 안쪽 낮은 울타리 뒤로 들판, 가는 관목과 뒤 언덕이 차례로 보인다. 전화 초소와 코스의 울타리는 보존한다.
- **B · 1095, 3.513 km.** 오른쪽 44 m에서는 −6.3 m이고 170 m에서는 +9.0 m다. [기존 화면](../sued/day-bocksberg.png)과 SU13, homes78을 대조했다. 농로와 울타리, 경작지의 경계선, 낮은 박공이 뒤 능선과 구별되어야 한다. 민가와 관람객이 있는 저점은 기존 위치와 높이를 따른다. 초기 사진과 1978–80년 사진은 공간 관계를 판단할 때만 썼다. [인근 보를러의 건초 저장 창고 기록](https://www.kuladig.de/Objektansicht/KLD-341970)은 이 시대 아이펠 지역의 들판에 창고가 있었음을 뒷받침한다. 뮐렌바흐의 특정 창고나 수확 시기는 확인하지 못했다. 작은 헛간의 목조 박공과 회벽, 울타리 문과 말리는 풀은 창작이다.
- **C · 1486, 4.768 km.** 오른쪽 44 m에서 +5.2 m, 왼쪽은 −0.2 m다. SU14–16의 긴 이음매, 전정한 생울타리, 안쪽 관목과 더 높은 나무를 [기존 오르막](../sued/day-repair.png)과 비교한다. 생울타리의 반복되는 층과 각진 잎은 가까이서 고치고, 뒤 숲에서는 줄기가 드러나는 정도를 바꾼다.
- SU10의 관람 둑은 통행 흔적과 이중 울타리, 그 아래 풀의 차이를 보여 준다. SU1–9의 출발 시설과 SU17–20의 옛 교량은 기존 조립을 유지한다. 1960년판에 표시된 부지, 1968년 경기 사진과 후대의 시야를 구별한다. 나무 종류, 밝기, 보행량과 작업 순서, 계절은 추정이다.

## 실제 경로에서 확인할 것

한국어 메뉴 → 서킷 주행 → 솔로 → Südschleife → 타임 어택 → Skycrest GT-32. 낮과 심야, 추적과 운전석에서 [FH-C07·FH-B·FH-N](../../78a/observations.md)의 전경과 원경, 수관의 그림자와 헤드램프 안팎 구별을 본다. Chrome WebGPU 1440×900 DPR 1 품질, 시험용 브라우저와 출력 장치 무음. 차량과 주로, 기록과 소리를 유지한다. 사진과 타 작품의 에셋은 넣지 않는다.

[©GeoBasis-DE / LVermGeoRP 2026](https://www.lvermgeo.rlp.de/), [dl-de/by-2-0](https://www.govdata.de/dl-de/by-2-0), www.lvermgeo.rlp.de [Daten bearbeitet]. [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [경로와 사용 조건](../../../../circuit-sources.md).
