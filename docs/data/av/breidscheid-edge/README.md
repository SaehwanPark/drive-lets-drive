# 브라이트샤이트 · 숙소 뒤 비탈에서 엑스뮐레까지

[이슈 #541](https://github.com/SaehwanPark/drive-lets-drive/issues/541) · [원본 주행](../courses-416/ahr/README.md) · [계곡 단면과 좌표 변환](../courses-416/ahr/reference.md) · [원본 목록과 권리](../courses-416/ahr/sources.csv)

[2479번 접근](../courses-416/ahr/day-roofs.png)에는 지붕 사이로 접힌 녹갈색 흙면이, [2505번 저점](../courses-416/ahr/day-valley.png)에는 숙소에서 오르막 쪽으로 매끄럽게 비어 있는 비탈이 보인다. 기존 식생은 건물을 나무로 오인하지 않으려고 마을의 표면 높이 차 13.5 m 미만을 제외한다. 각 집 주변 반경 23 m와 수관 여유분을 비우며 2411–2549번은 노변 관목도 건너뛴다. 이 세 제한은 마당 너머 급경사까지 닿는다.

## 관찰과 판단 근거

- [NS8 · 2018년 겨울](https://commons.wikimedia.org/wiki/File:BreidscheidBridge.jpg) Hejnjahns, CC0. 내려다본 방음벽과 지붕 너머로 엑스뮐레 굽이 오른쪽의 줄기와 경사진 숲 바닥이 보인다. [NS9 · 2008년 여름](https://commons.wikimedia.org/wiki/File:Nordschleife_crossing_Breidscheid_Adenau.jpg) Martin Jakobsen, CC BY 2.0. 밝은 박공과 발코니 바로 뒤에 어두운 활엽수와 낮은 수관이 겹친다. 두 사진에서 같은 계절의 식생 상태나 현재 개별 나무 위치를 얻을 수는 없다.
- [주정부 DOP20](https://geoshop.rlp.de/opendata-dop20.html) village는 다리 동쪽의 넓은 지붕·마당과 북동쪽의 울창한 사면 사이에 진입 공간이 열린 모습을 보여 준다. [DGM1·DOM1](../courses-416/ahr/tiles.csv) 가공 격자의 높이 차에는 지붕도 포함된다. 게임의 숙소 위치, 완만하게 만든 기초와 도로변 높이는 항공사진과 다르다. 게임의 기존 기초와 통행 여유를 우선한다.
- [FH6 FH-H](../78a/observations.md) 공식 홍보 화면에서 보이는 높은 줄기 사이의 음영, 낮은 잎과 흙의 경계, 굽이의 시인성을 참고했다. 이 자료는 다른 장소다. 원본 사진과 게임 그래픽은 관찰용으로만 썼다.

### 보이는 구역 확인

보관한 두 화면의 저장 전후 카메라 중간값에서 기존 렌더 지형만 향해 광선을 보냈다. 좌상단 기준 픽셀은 설계 위치를 좁히는 근사치다. 가림 물체와 실제 렌더 틱은 반영하지 않았다. 높이는 게임 기준 m이며 자료 격자와 게임 경사면이 다르므로 게임 삼각면에 뿌리를 둔다.

| 화면과 픽셀 | 게임 X, Z | 지면 Y 게임 / 자료 | 표면 높이 차 | 표면 피복 | 계산된 습윤값 | 게임 경사 | 최근접 집 중심 |
|---|---|---|---|---|---|---|---|
| 접근 467, 258 | 322.78, −4639.87 | 25.72 / 25.81 | 15.15 | 1.00 | 0.18 | 30.79° | 14.49 m |
| 저점 710, 266 | 294.99, −4679.85 | 18.16 / 27.24 | 10.03 | 0.93 | 0.01 | 26.48° | 40.37 m |
| 저점 774, 274 | 297.04, −4664.43 | 16.64 / 23.55 | 12.93 | 1.00 | 0.16 | 44.31° | 30.78 m |

위쪽에는 수관이 남을 자리를, 아래쪽에는 관목이 모이다가 노출된 사면과 뜰로 열리는 자리를 구분한다. 수종·생장과 관리 범위는 추정이다. 두 장면 모두 GT-32 한낮 운전석에서 비교한다. 낮은 지붕, 50 표지와 연석, 숲 앞뒤가 구별되는지 확인한다. 녹색 벽처럼 덮이거나 접지 실패, 색조 차이에 그치면 보류한다.

[©GeoBasis-DE / LVermGeoRP 2026](https://www.lvermgeo.rlp.de/) · [dl-de/by-2-0](https://www.govdata.de/dl-de/by-2-0) · www.lvermgeo.rlp.de [Daten bearbeitet] · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)
