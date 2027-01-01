# 북쪽 코스의 시야 밖 지형 · #556

## 916번과 Aremberg 진입을 함께 보는 이유

[Schwedenkreuz](../courses-416/ahr/day-cross.png)에서는 왼쪽 초지와 울타리 뒤가 밝게 비고, [Aremberg 진입](../courses-416/ahr/day-brake.png)에서는 시선이 서쪽으로 크게 돌아간다. 같은 능선이 다른 각도에서도 지면과 자연스럽게 연결되는지 판단한다. [기존 현지 자료](../courses-416/ahr/reference.md)로 지면과 시설의 범위를 구분하고, [FH-C07](../78a/observations.md)의 직선 주행에서 전경의 대비와 멀어지는 지형의 구분을 참고한다.

기준 주행은 `4c50e4bc123b19ff7cf4430e33166f8fb36ac9e1`의 GT-32 한낮 추적이다. [기록](../courses-416/ahr/pairs.csv)의 2,938.206 m / 100.177 km/h와 3,628.856 m / 106.953 km/h를 기준으로 한다. 이것은 작업 시작 시점의 main 재촬영이 아니다.

## 서로 다른 거리

- `circuit-relief.ts`와 `ahr-lands.ts`는 코스 근접도에 따라 671–733 m에서 실측 지면과 기존 기초 지형을 섞는다.
- `circuit-landscape.ts`의 수관 감쇠는 시점에서 잰 공간 거리 528–680 m다.
- 한낮의 기본 안개는 카메라 전방 깊이 177–707 m에서 변하며 주 투영의 절단면은 960 m다. 측면에서는 공간 거리보다 전방 깊이가 작다.

위 설정을 유지한다. 추가 지면은 실측 높이를 기존 좌표계로 옮겨 별도 깊이 범위로 투영한다. 가까운 기복과 기존 시설을 가리지 않고, 멀수록 하늘과의 대비가 줄어들게 한다. 걸쳐 있는 도로·건물·수목을 지면 표고로 추정하지 않는다.

## 판정 계획

M1 Max의 Chrome WebGPU quality, 1440×900 DPR1, Chrome과 오디오 출력 무음. 실제 메뉴에서 한 번 출발해 두 지점의 전후 자세와 접근 속도, 입력·충돌을 원본과 대조한다. 지면이 벽처럼 서거나 갑자기 나타남, 경계 틈, 지나친 선명도, 제동 시야 퇴행, 육안으로 구분하기 어려운 개선은 미달이다. 독립 검수 전 이 구간 밖으로 확대하지 않는다.

## 지면 자료와 권리

[GeoShop DGM1](https://geoshop.rlp.de/opendata-dgm1.html) · [제품 설명서](https://lvermgeo.rlp.de/fileadmin/lvermgeo/pdf/produktblaetter/DGM.pdf) · [원본 목록](tiles.csv) · [Ahr 기존 8 m 가공](../courses-416/ahr/tiles.csv). ©GeoBasis-DE / LVermGeoRP 2026, [dl-de/by-2-0](https://www.govdata.de/dl-de/by-2-0), [www.lvermgeo.rlp.de](https://www.lvermgeo.rlp.de/) [Daten bearbeitet]. 코스 선형은 [기존 출처](../../../circuit-sources.md)의 © OpenStreetMap contributors, ODbL 1.0. 지면은 레이저 측량의 지표면으로 수관·집·교량 상판을 포함하지 않는다. 촬영 연도나 수종을 판정할 자료로 쓰지 않는다.

- 2026-12-31 EST에 [07131](https://geobasis-rlp.de/data/dgm1/current/meta4/dgm1_tif_07131.meta4)과 [07233](https://geobasis-rlp.de/data/dgm1/current/meta4/dgm1_tif_07233.meta4) 목록에서 1 km 격자 200장을 골랐다. 198장은 2025판, 동쪽 두 장은 2024판이다. 주문형 5·10 m 대신 직접 조회할 수 있는 1 m GeoTIFF의 필요한 행만 썼다. 이곳의 40 m 표본은 정밀한 지물 경계를 표현하지 않는다.
- 25장은 기존 `ahr-ground.bin`의 8 m 중앙값 격자에서 매 다섯 번째 중심을 취한다. 나머지 175장은 각 40 m 셀 중심의 동서 8 m × 남북 4 m 중앙값이다. 각 파일 앞 6,000바이트와 줄 번호 18–21, 58–61, …, 978–981의 압축 스트립만 순서대로 읽었다. [장부](tiles.csv)의 `publisher_sha256`은 발행처가 제시한 **전체 파일** 해시다. 마지막 열은 실제 사용한 헤더와 해당 압축 스트립을 연결한 해시 또는 기존 자료 이름이다. 부분 수신으로 원본 전체의 무결성을 검증했다고 주장하지 않는다. 350/5582 한 장은 파일 전체 해시와 행 디코딩도 대조했다.
- GeoTIFF의 EPSG:25832(ETRS89 UTM 32N), EPSG:7837(DHHN2016 높이, m), PixelIsArea와 좌상단·1 m 해상도를 확인했다. 기존 `RLP1` 헤더와 동일하게 `s = 1.0007705688476562`, `h₀ = 324.995849609375 m`를 쓰며, 게임 위치는 `s × (E − 354000, H − h₀, 5578000 − N)`이다. 이 높이 원점은 기존 게임의 정규화 값이다.
- `AHR1`은 기존과 같은 20바이트 리틀엔디언 헤더에 첫 **중심** 좌표 (−12980, −12980), 열 500·행 400, s와 h₀를 담는다. 이어지는 zlib 스트림은 행 우선 부호 없는 16비트 데시미터 표고다. 빈 셀은 0이며 빠진 꼭짓점을 넘어 면을 잇지 않는다. 영역은 두 시점 사이를 중심으로 북서쪽을 포함하는 부채꼴이다.
- 저장소 루트에서 `uv run tools/circuits/ahr_ridge.py <전용 임시 폴더>`로 재생성한다. 선택된 파일·발행처 해시·사용 부분 해시가 바뀌면 중단한다. 원본은 배포하지 않는다. [파생 지면](../../../../public/av/venues/ahr-ridge.bin) SHA-256은 `a63da699c6e5bea34c3177b9b12e1d265d6c600553d426c03b455b99b4897e6a`다.
