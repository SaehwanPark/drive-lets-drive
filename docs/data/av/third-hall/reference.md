# 3번가 북행 · 테라스 뒤의 전시관

[#497](https://github.com/SaehwanPark/drive-lets-drive/issues/497) · [기존 주행과 비교 조건](../third-497/README.md) · [도로 자료·출처·권리](../third-497/reference.md)

## 관찰과 추정

[OLIN의 박물관 외부 공간](https://theolinstudio.com/projects/museum-of-the-american-revolution/)에서 3번가의 카페 테라스는 [제1은행](https://www.nps.gov/places/000/first-bank-of-the-united-states.htm)을 마주 본다. 체스트넛가의 후퇴한 주 출입 광장과는 용도가 다르다. 남쪽 월넛가 모서리에는 [벤저민 러시 정원](https://home.nps.gov/articles/000/benjamin_rush_garden_project.htm)이 있다. [필라델피아시 연석 계획 6쪽](https://www.phila.gov/media/20250522121951/3rdSouthtoMarket_ParkingLoadingChanges_5.22.25.pdf#page=6)에서 이 구간은 기존 하역 시설을 쓴다. 새 주차장이나 회차 공간을 가정하지 않는다.

거리의 공공 건물과 정원이 만드는 열림과 가림, 붉은 조적과 옅은 석재의 대비만 참고했다. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. [게임의 압축 도로](../../../../tools/osm-pipeline/philly_source.geojson#L7894-L7920)는 직접 구성한 도로 축에 OSM 태그를 쓴 자료다. 실제 필지나 주소를 특정할 수 없다. 사진·건물 원본·로고·음원은 가져오지 않았다.

## 게임 안의 단일 필지

- [변환기](../../../../tools/osm-pipeline/convert_osm.py#L309-L335)의 건물 격자는 X 840에서 끝난다. 동쪽 보도 끝 X 848.195와 외곽 벽 안쪽 X 998 사이가 약 150 m 비어 있다. [기존 창고열](../../../../src/renderer/city-skyline.ts#L88-L132)은 외곽 너머 X 1012부터 시작한다.
- [보관된 카메라](../third-497/frames.csv)는 기준점 요청 때 X 841.48, Z 371.47, 수직 화각 58.65°였다. 북향 수평 시야를 평면으로 근사하면 X 1012의 외벽은 약 190 m, X 886의 외벽은 약 50 m 앞에서 화면에 들어온다. 테라스 앞에서는 가까운 남쪽 모서리가 시야에서 벗어나 북쪽 끝만 보일 수 있다.
- **창작한 전시관 한 동**의 바닥은 X 886–914, Z 224–296이다. 폭 28 m, 길이 72 m, 최고 높이 15.2 m 모두 게임용 설계치다. 서쪽에는 낮은 카페 창과 테라스 출입구를 두고 북쪽에 전시실을 둔다. 월넛 쪽 정원, Z 315 횡단 보행로와 Z 210 쪽 길은 계속 열린다. 기존 굽은 길의 동쪽 가장자리는 최대 X 883.46이라 최소 2.54 m가 남는다.
- 기존 도로 그래프 밖에 놓인 건물이다. [필라델피아 배치](../../../../src/data/philly-city.ts)의 건물 목록에 한 동만 덧붙여 공간 청크와 [고정 충돌](../../../../src/physics/vehicle-rig.ts#L2717-L2735)에 함께 전달한다. 이전에 들어갈 수 있던 2,016 m²를 차단한다. 차도·연석·운송 지점·도로 그래프·주행 물리·접촉 정책은 유지한다.
