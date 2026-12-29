# 911 Heritage (RR) · 1.160.0 · 1992 Porsche 911 Carrera RS 3.6 Basic

[차량별 진행](../README.md) · [실차와 게임의 차이](reference.md) · [자료 103건](sources.csv) · [촬영 각도](angles.json) · [간섭 확인](clearance.json) · [두 경로 기록](passes.json) · [해시 740건](evidence.csv) · [PR #448](https://github.com/SaehwanPark/drive-lets-drive/pull/448)

![하루나산에서 고른 차](noon-menu.png)

하루나산 → 다운힐 → 솔로 → 타임 어택 전 구간 → 911 Heritage (RR) → 주간 또는 심야 → 주행 시작. W로 가속하면서 V로 추적·보닛·운전석을 바꾼다. 80 km/h를 넘길 때 추적에서 뒷유리 아래 검은 흡기망과 그 테두리를 본다. 확인 구간은 출발부터 첫 제동 후 재가속까지 약 410 m다.

[사양 ab518e75](https://github.com/SaehwanPark/drive-lets-drive/commit/ab518e751770d472b3cae40c3dc0433a115a5ac3) → [바퀴 638a1089](https://github.com/SaehwanPark/drive-lets-drive/commit/638a10890282d660933e248fe10ec9bfdbb7e4ad) → [펜더와 조명 22678563](https://github.com/SaehwanPark/drive-lets-drive/commit/22678563a75c18c3720a6b1018d95ab1a9d08ebf) → [유리 34b0b5a5](https://github.com/SaehwanPark/drive-lets-drive/commit/34b0b5a576f2cc710ff7f3034c59c4d63f7e5c98) → [가변 흡기구 387640a5](https://github.com/SaehwanPark/drive-lets-drive/commit/387640a567017109cb368e8cdf63acdde8c726b8) → [하부 55d4c4e8](https://github.com/SaehwanPark/drive-lets-drive/commit/55d4c4e844ae843609453b2b3b6498c53cab192c) → [고정 좌석 b20672d9](https://github.com/SaehwanPark/drive-lets-drive/commit/b20672d9a2816cd9422344492b39349d4ac01ae4) → [계기판 4c677452](https://github.com/SaehwanPark/drive-lets-drive/commit/4c677452c8d53c6c14f559c565c437351e3c56d9) → [주행 f5faf90b](https://github.com/SaehwanPark/drive-lets-drive/commit/f5faf90b4dd2d4175a1cd332ff2b48a5f03001e7).

[모델링 코드](../../../../../tools/av/weissach) · [Blender 원본](../../../../../assets/source/cars/rr_classic/weissach/rr_classic.blend) `84096b22` · [GLB](../../../../../public/av/cars/rr_classic.glb) `51bf7aa5` · [메뉴 카드](../../../../../public/av/cars/rr_classic.webp) `41a49390`. 스위스 인도 C10의 흰색 5단 차를 관찰했다. 게임의 황색, RR 6단·구동 수치, 차축·타이어·외곽과 기존 ID, 입력·시점·저장을 유지했다.

## 높은 헤드램프와 짧은 후방

![초기형 964의 코와 양쪽 펜더](parts/rs36-arrival.png)
![뒤에서 본 유리와 차축, 연결등](parts/rs36-studio.png)

| 관찰 | 조립하며 바꾼 부분 | 결과 |
| --- | --- | --- |
| B27·100·233에서 마그네슘 5구와 앞뒤 반대쪽 캘리퍼 | [첫 휠](parts/cupone-frontWheel.png)의 밝은 턱을 [창 안쪽까지](parts/alloy-dish.png) 이어 붙였다. 볼트 구멍에 보이던 허브 반지름을 60에서 43 mm로 줄이고 검은 너트 다섯 개를 안에 뒀다. | [앞](parts/rs36-frontWheel.png) · [뒤](parts/rs36-rearWheel.png) |
| B11·27에서 양 펜더 사이로 낮아지는 앞 덮개와 둥근 문 모서리 | [초기 측면](parts/wings-profile.png)에서 문 끝을 굴리고 빈 휠 하우스에 댐퍼와 스프링을 조립했다. [앞 덕트](parts/chamfer-turn.png) 뒤에 벽을 세우고 렌즈 안쪽의 반사면도 다듬었다. | [측면](parts/rs36-profile.png) · [렌즈](parts/rs36-glass.png) · [정면](parts/rs36-front.png) |
| S20과 B55의 옆 유리 모서리, 와이퍼, 비대칭 거울 | [접힌 끝](parts/canopy-arc.png)을 풀고 [유리 고무](parts/eave-sail.png)를 돌렸다. [거울을 뚫은 다리](parts/aero-wing.png)를 바깥 고무 밑에 물렸다. | [거울](parts/rs36-wing.png) · [문 손잡이](parts/rs36-lift.png) · [주유구](parts/pull-fill.png) |
| B71·73과 S29·30의 고정망과 가변부 사이 골 | [관통해서 보이던 곳](parts/grille-fold.png)에 [접히는 측벽](parts/lightbar-fold.png)을 넣었다. [연결등](parts/lightbar-course.png)의 거울상 글자와 후진등 크기를 조정했다. | [망](parts/rs36-deck.png) · [전개](parts/rs36-rise.png) · [뒤](parts/rs36-rear.png) |
| B60·64·78의 한쪽만 열린 배기구와 분할 범퍼 | [타원 안쪽](parts/under-slash.png)을 어둡게 하고 [짧아진 하부](parts/under-low.png) 끝을 되살렸다. 우측 끝단 중심 x +603, y 264, z +2,015 mm. | [옆](parts/rs36-slash.png) · [아래](parts/rs36-bottom.png) |

최종 차체는 약 4,320 × 1,820 × 1,291 mm다. 조향과 상하 움직임 조합 60개에서 타이어와 차체 간섭 0건. [출발 직후](noon-launch.png) 두 주행 모두 80.8 km/h에서 가변부가 움직이기 시작했다. [3단](noon-drive.png)에서 경사축을 따라 128 mm 이동하고 −0.307 rad 기울었다. 15 km/h 미만 복귀는 모듈 테스트로 확인했다. [차량 전용 동작](../../../../../src/renderer/weissach-driver.ts)은 구동과 접지를 바꾸지 않는다.

## 2인승과 다섯 계기

![등받이와 바닥](parts/rs36-buckets.png)
![검은 원 다섯 개와 운전대](parts/rs36-rim.png)

- B105·115·118의 버킷에 어깨와 허리 벨트 구멍을 냈다. [방석이 들린 자리](parts/pad-backrest.png)를 [쉘에 맞추고](parts/card-backrest.png) [쿠션을 찌르던 레일](parts/card-lap.png)을 [터널 옆 바닥](parts/rs36-shift.png) 아래로 내렸다. [붉은 손잡이 끈과 수동 크랭크](parts/rs36-leftCard.png)는 B166·169를 따랐다.
- B153·154처럼 뒷좌석을 비웠다. [뒤집힌 자수](parts/bins-tailMat.png)를 [카펫 위](parts/rs36-tailMat.png)에 바로 놓고 [시야에 내려온 차양](parts/bins-crown.png)을 [안감 쪽으로](parts/rs36-crown.png) 올렸다. 눈에서 가장 가까운 표면은 128.54에서 149.91 mm로 멀어졌다.
- B127·128·131의 나란한 원과 네 스포크를 맞췄다. [숫자 창과 눈금](parts/chronos-close.png)을 줄이고 [림에 가린 표시창](parts/spokes-rim.png) 앞에서 운전대를 18 mm 앞으로, 패널을 13 mm 뒤로 옮겼다. [회전계 눈금 12개](parts/fresh-rim.png)를 가리던 윗덮개를 깎고 [유리 밑의 도장 틈](parts/fresh-eye.png)을 [아치로 닫았다](parts/lipshade-eye.png). 정면 눈 위치에서 회전계 눈금 41개와 수치창 표본 27개가 모두 보였다. 양 바깥 계기와 속도계 일부에는 림이 겹친다.
- B147의 [레버](parts/rs36-ball.png)는 1단 왼쪽 앞에 후진을 두고 앞뒤로 52 mm씩 움직인다. 게임 6단은 5단 뒤에 두고 표면에는 실차 도안을 유지했다. [페달](parts/rs36-shoe.png)은 아래 힌지를 쓴다. [손가락 밖의 솔기](parts/club-mitten.png)를 [손등](parts/rs36-mitten.png)에 맞추고 소매 끝을 줄였다. [오른손](parts/rs36-driveHands.png)은 변속 때 레버로 이동한다. 작은 시계는 시뮬레이션에서 09시 10분부터 움직인다. 유온·유압 등은 고정 표시다.

## M64와 주행

[공랭 엔진](../../../../../src/audio/motor/m64.ts)과 [배기 경로](../../../../../src/audio/motor/m64-exhaust.ts)는 1-6-2-4-3-5 순서의 이중 점화와 단일 벨트 팬, 감속 시 기어 떨림을 합성한다. 오른쪽 세 기통은 열교환기에서 반대쪽으로 건너가 촉매와 두 소음기를 거쳐 단일 우측 출구로 이어진다. 엔진 중심은 z +1,463 mm다. 실내의 얇은 차음과 흡기 전환 4,590–5,240 rpm, 팬 회전비 1.6, 관별 전달 시간은 추정했다. 3,600 rpm에서 점화 180 Hz와 팬 1,152 Hz를 분리해 확인했다. 6,400 rpm에서 상쇄되던 점화 성분은 열교환기 벽으로 전달되는 소리를 더해 보완했다.

Chrome 159에서 1440 × 900, DPR 1, 품질 한 가지로 확인했다. 테스트 전용 `--mute-audio`와 Web Audio 장치 `none`을 함께 사용했다. 마스터 0.65, 음악 제외 리미터 직전의 48 kHz 스테레오 WAV로 측정하고 192 kbps 파일을 디지털로 청취했다. 물리 스피커 출력은 사용하지 않았다.

| 구간 | 시점과 변속 | 실제 녹음에서 들린 점 |
| --- | --- | --- |
| 주간 · 410.6 m · 최고 141.4 km/h | [운전석](noon-hands.png) · [감속](noon-wheel.png) · [제동](noon-braking.png). 추적 1→2단 6,931→4,783, 2→3단 6,966→5,089 rpm | [16.427초](noon-drive.mp3) · −26.7 LUFS · −14.4 dBTP. 낮은 떨림에 얇은 고음이 겹치며 올라간다. 3.29·5.31초에 짧게 끊기면서 음높이가 내려간다. 7초에 실내로 들어가면서 둥글게 바뀌고 가속을 놓으면 위쪽의 가는 소리가 남는다. 12.55초부터 두드러진 두 번의 마찰 뒤에 다시 낮게 오른다. |
| 심야 · 410.8 m · 최고 142.1 km/h | [2단](night-first.png) · [3단](night-eyes.png) · [추적](night-glass.png) · [제동](night-pedal.png) · [운전석](night-view.png). 운전석 1→2단 6,888→4,818, 2→3단 6,986→5,111 rpm | [18.176초](night-drive.mp3) · −27.0 LUFS · −14.6 dBTP. 실내의 완만한 상승 도중 4.38·7초에 짧은 충격이 들린다. 9초 추적 전환 때 거친 배음과 바람 소리가 커진다. 가속을 놓으면 소리가 급히 작아지고 13.25초부터 타이어 소리가 덮은 뒤 14.59초부터 부드러워진다. |

두 주행의 운전석 표본 241개에서 단수·속도·회전수가 일치했다. 전체 741개에서 조향비 13.6이 맞고 변속 네 번 모두 노브와 오른손 접촉을 기록했다. 충돌과 이탈, 녹음 누락 0건. 네 바퀴 접지, ESC 정지·재개와 R 복구 후 W로 두 번 모두 4.8 km/h 재출발을 확인했다. 주야 각 3건의 기존 UV 경고가 남았다. [964 테스트](../../../../../tests/weissach.test.ts)와 탑승·엔진 연결 등 15개, 두 TypeScript 구성과 ESLint, Ruff를 확인했다.

## 남은 차이

[FH6 공식 PC 자료](../../78a/observations.md) FH-G·B에 비해 문 아래와 범퍼 끝 반사가 단순하고 뒤 타이어 폭이 작다. FH-D에 비해 아래로 손이 잘리고 밤에는 장갑과 검은 대시보드 경계가 약하다. FH-C07 및 야간과 대조할 때 가장 불리한 장면은 [심야 추적](night-glass.png)이다. 날개의 실루엣과 연결등은 보이지만 검은 흡기구, 유리 뒤 격벽과 배기구 안이 어둡다. 일정한 고회전의 팬음이 단조롭고 강한 제동 시 타이어가 엔진을 가린다.

#417 열한 번째 내부 시연이다. 후진 실주행과 전 구간, 실차 음색 일치, FH6 실기 동급과 사용자 선호는 미확인이다.
