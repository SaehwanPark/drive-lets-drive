# GP-Strecke · 헤어핀의 두 사면

[기존 전체 주행](../grandprix/README.md) · [사진 11점](sources.csv) · [표고 원본과 발행처 해시](tiles.csv) · [FH6 관찰](../../78a/observations.md)

![왼쪽은 게임 선형을 표시한 지면·표면 요약도, 오른쪽은 세 곳의 가로 단면](plan.svg)

## 관찰

- **A · 644** 포드 뒤 내리막. 왼쪽 44 m에서 지면이 중앙선보다 6.67 m 높다. 표면과 지면 차이는 104 m까지 작고 170 m에서 8.53 m로 커진다. 가까운 경사면을 드러내고 숲은 물린다.
- **B · 749** Goodyear 바깥. 왼쪽 44 m에서 +8.12 m, 66 m에서 +2.30 m, 104 m에서 −12.02 m다. 66 m에서 표면 차이 14.63 m. 관람석 뒤쪽에 나무가 빽빽해도 먼 나무까지 같은 높이로 보일 수 없다. GP1의 1984년 공사 사진에서 계단과 길의 단차만 본다. 2011년 GP9에는 넓어진 자갈 부채꼴, 포장, 잔디, 관람석과 수목 사이의 짙은 통로가 보인다.
- **C · 878** 슈마허 S. 오른쪽 44 m와 66 m에서 −1.55 m와 −2.17 m, 104 m에서 +2.78 m. GP8, GP11처럼 가까운 풀밭을 열어 평행한 주로를 구분한다. GP3·5–7·10의 분리된 수림과 관리 구역을 비교한다. GP4에서 본 피트 시설은 [앞선 해석](../pitlane/reference.md)을 따른다.

## 자료와 재구성

[주정부 지면 DGM1](https://geoshop.rlp.de/opendata-dgm1.html)과 [표면 DOM1](https://geoshop.rlp.de/opendata-dom1.html)의 2025년 1 m 격자에서 동 352–354, 북 5576–5578 km인 아홉 쌍을 대조했다. [원래 경로의 좌표계와 권리](../../../../circuit-sources.md)를 유지한다. EPSG 25832의 동에서 354000 m를 빼고 북은 5578000 m에서 뺀다. 원래 선형에 쓴 표고와 일치하는지 [고정 표본](../../../../../tools/circuits/gp.csv)과 같은 위치에서 확인했다. 게임의 기준 높이는 약 554.24 m이며 x·y·z 모두 5148 / 5122.882 배율이다.

그림의 평면은 24 m 구획별 지면 평균과 표면 차가 4 m를 넘는 면적 비율이다. 단면은 게임 측점의 앞뒤 표본으로 정한 법선 위 4 m마다 12 m 정사각형 지면 중앙값과 표면 차의 84백분위를 썼다. 각 지점의 원래 도로 표고를 0으로 삼았다. 표면 차에는 건물·관중석·기둥도 잡힌다. 사진의 시기도 다르다. 수종과 울타리, 배수·작업 동선, 길의 색과 폭은 별도로 추정한다. 구간이 겹치는 곳과 갓길은 기존 주로·벽·시설이 우선이다.

[©GeoBasis-DE / LVermGeoRP 2026](https://www.lvermgeo.rlp.de/), [dl-de/by-2-0](https://www.govdata.de/dl-de/by-2-0), www.lvermgeo.rlp.de [Daten bearbeitet]. [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). 사진과 원본 타일은 배포하지 않는다.

## 확인할 화면

기존 FH-C07의 주로와 바깥 질감 분리, FH-B의 전경과 원경, FH-N의 빛이 닿지 않는 구간을 비교한다. 한국어 서킷 주행 → 솔로 → GP-Strecke → 타임 어택 → Skycrest GT-32로 같은 내리막과 저점, 오르막을 대조한다. WebGPU 품질 1440×900 DPR 1, 시험용 브라우저 무음. 기존 노면·주행 폭·판정·벽·카메라·효과음은 고정한다.
