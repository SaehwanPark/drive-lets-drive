# 3번가 북행 · 두 점포 전면과 열린 정원

[기존 한낮 추적 화면](../philly-ecotopes/review-third.png) · [두 이전 주행의 위치 차이](../philly-ecotopes/pairs.csv) · [원본 목록](../philly-ecotopes/evidence.csv) · [범위 #497](https://github.com/SaehwanPark/drive-lets-drive/issues/497)

## 좌표와 실제로 막힌 곳

- **게임 안의 거리** · 압축한 [3rd St 원본](../../../../tools/osm-pipeline/philly_source.geojson#L7894-L7920)의 `ns_8_5_1_r`은 [게임 지도](../../../../src/data/generated/philly-pack.json)의 X 840, Z 420→315다. 진행 방향은 북쪽이고 오른쪽이 동쪽이다. 월넛가에서 체스트넛가까지의 두 구간만 다룬다. 비교 화면의 촬영 요청 시점은 FF Compact 한낮 추적, 41.57 km/h, 카메라 (841.490, 1.850, 371.608), 차체 (841.483, 366.730)이다. 비교 자료는 과거 681ce274의 실제 주행이다.
- **동쪽** · 차도 반폭 4.6 m, [기존 보도](../../../../src/shared/street-border.ts)의 뒤쪽은 X 848.195다. [건물 생성 격자](../../../../tools/osm-pipeline/convert_osm.py#L309-L336)는 X 840에서 끝난다. [외곽 벽](../../../../src/data/philly-city.ts#L286-L350)의 안쪽은 X 998이다. 그 사이에는 약 150 m의 주행 가능한 땅이 있다. 녹색은 [렌더러가 정한 잔디와 보행로](../../../../src/renderer/liberty-square.ts#L121-L142)다. 이 압축 팩에는 해당 위치의 공원·주차장·회차장 구획이 없다. 보도 쪽 나무와 가로등, 벤치에는 실물 충돌이 있다. 안쪽 공간은 지면과 부드러운 초화만 써서 연결한다. 현관·담·새 고목을 이곳에 세우려면 다른 충돌 설계가 필요하다.
- **서쪽** · 기존 [상업 건물과 인쇄소 전면](../../../../src/renderer/old-addresses.ts)은 각각 `b_7_5_1_1`, `b_7_5_1_0`의 동향 벽이다. 두 벽의 X는 828, Z 범위는 327–408과 222–303이다. 점포 간판과 출입구는 게임 안의 창작이다. 벽을 따라 진열 유리를 배치하고 문은 안쪽에 둔다. 실제 차량 접촉면과 보행 공간은 유지한다.
- **출처** · © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. 저장소의 압축 도로 자료와 도로명은 보존한다. 직선화한 축에서 실측 필지 경계나 영업 중인 점포 주소를 역산할 수 없다.

## 실제 거리에서 읽은 관계와 창작의 범위

| 자료 | 관찰과 적용 범위 |
| --- | --- |
| [미국 제1은행 위치 · NPS](https://www.nps.gov/places/000/first-bank-of-the-united-states.htm)와 [박물관 외부 공간 · OLIN](https://theolinstudio.com/projects/museum-of-the-american-revolution/) | 은행은 두 교차로 사이에 있다. 박물관 3번가 쪽 테라스는 은행 쪽을 보고 모서리는 뒤로 물러나 보행과 모임을 받는다. OLIN의 사진에서 붉은 벽돌과 회색 판석의 경계, 그늘 밖 보행 폭과 좌석의 관계를 참고했다. 모서리의 열린 공간을 게임에 맞춰 해석한다. |
| [벤저민 러시 정원 · NPS](https://home.nps.gov/articles/000/benjamin_rush_garden_project.htm)와 [북서쪽을 바라본 사진](https://www.nps.gov/articles/000/images/Rush-Garden-NW-view.jpg) | 실제 3번가와 월넛가 북동쪽의 정원은 2024년에 다시 열렸다. 월넛 쪽 경사로와 종 주변 길, 조명, 붉은 경계와 낮은 화단을 참고했다. 게임에서는 정원 쪽에 원형 포장과 꽃을 두고 종 모양은 기존 등주에 건 천에만 쓴다. 실제 기념물과 진입로를 재현하지 않는다. |
| [필라델피아시 2025년 5월 연석 계획 6쪽](https://www.phila.gov/media/20250522121951/3rdSouthtoMarket_ParkingLoadingChanges_5.22.25.pdf#page=6) | 월넛–독–체스트넛 구간은 계획상 변경이 없다. 박물관은 기존 적재 구역 또는 하역장, 공원 건물은 노외 공간을 이용한다. 게임의 압축 도로에는 새 승하차 지점이나 후진 공간을 보태지 않는다. |
| [월넛가 18세기 정원 · NPS](https://www.nps.gov/places/18th-century-garden.htm) | 실제 정원은 3번가와 4번가 사이에 있다. 식재 구획과 통행 가능한 주 동선의 관계만 참고한다. 게임 동쪽의 정원과 보행축은 가정이다. |
| [기존 3번가 조사와 HABS PA-1086](../philly-415/old/reference.md), [자료별 출처·권리](../philly-415/old/sources.csv) | 33–39번지의 서로 다른 폭과 층수, 주철 살과 기둥 뒤의 창, 화강암과 붉은 벽돌의 접합을 참고한다. 해당 건물들을 실제 같은 위치에 옮긴 것은 아니다. |
| [FH6 공식 City Free Roam 홍보 화면](https://forza.net/news/forza-horizon-6-coming-may-2026) | 차체 가까이의 보도, 한 걸음 물러난 입구, 돌출 간판과 다음 건물의 경계가 주행 방향으로 겹치면서도 구별된다. 도시 공간의 깊이와 재료 구분을 목표로 삼는다. 실기 비교는 미확인이다. |

외부 사진과 홍보 화면은 관찰에만 썼다. 이미지·건물 원본·로고·음원은 가져오지 않는다.
