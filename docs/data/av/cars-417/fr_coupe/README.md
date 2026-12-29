# Broad St Coupe · 1.155.0 · 일본형 1999 Silvia spec-R Aero 6MT

[차량별 진행](../README.md) · [실차와 기준선](reference.md) · [실차 출처 49건](sources.csv) · [시점](angles.json) · [접지와 여유](clearance.json) · [주행 기록](passes.json) · [보존 해시](evidence.csv) · [PR #442](https://github.com/SaehwanPark/drive-lets-drive/pull/442)

![Broad St Coupe 선택 화면](noon-menu.png)

하루나산 → 다운힐 → 솔로 → 타임 어택 전 구간 → Broad St Coupe (FR) → 주간 또는 심야를 선택한다. 주행 시작 후 W로 출발하고 V로 추적, 보닛, 운전석을 차례로 본다. 이번 시연은 출발선 앞뒤의 약 410 m 구간이다.

[실차 자료 6761dbc3](https://github.com/SaehwanPark/drive-lets-drive/commit/6761dbc3724e061a847090c5d87374484cb0697c) → [외판과 날개 2f58ada7](https://github.com/SaehwanPark/drive-lets-drive/commit/2f58ada77c3bcf38473fddfe964c75cdfc29127f) → [실내와 게임 연결 1dfab54e](https://github.com/SaehwanPark/drive-lets-drive/commit/1dfab54e3135bcb1fb60b4244629f8dc24eadf71). [전용 모델 제작 코드](../../../../../tools/av/silvia) · [Blender 원본](../../../../../assets/source/cars/fr_coupe/silvia/fr_coupe.blend) `466abee0` · [메뉴와 주행에서 공유하는 GLB](../../../../../public/av/cars/fr_coupe.glb) `00c8ccfb` · [메뉴 사진](../../../../../public/av/cars/fr_coupe.webp) `00c06f80`.

## 3점 지지 날개와 긴 문

![선루프와 날개, 왼쪽 두 출구](parts/aero6-turn.png)

| 구간 | 실제 개체에서 가져온 관찰과 조립 |
| --- | --- |
| [앞 사선](parts/aero6-sprint.png) · [측면](parts/aero6-profile.png) | [바퀴와 옆선](parts/arch-profile.png)부터 B10의 앞유리 시작과 끝, 긴 문과 짧은 고정창을 놓았다. [첫 지붕](parts/hardtop-sprint.png)은 너비가 1,938 mm까지 벌어지고 엔진 윗면이 후드를 뚫었다. [후드 안에 넣고 폭과 길이를 줄였다](parts/coupe-stance.png). 완성체는 4,500 × 1,860 × 1,299 mm, 미러 포함 2,099 mm다. 게임의 축거와 전폭이 실차보다 크다. |
| [전면](parts/aero6-front.png) · [앞 범퍼](parts/aero6-flag.png) | [금형과 흡입구](parts/dies-flag.png)에서 B4의 중앙 입과 검은 방 두 개를 팠다. B54·60의 광축, 반사실과 투명 덮개를 겹쳤다. [마지막 틈](parts/apex-blade.png)에 아래로 말리는 플랜지를 잇고 번호판 받침을 어둡게 했다. |
| [후면](parts/aero6-rear.png) · [등화](parts/aero6-bridge.png) | [날개를 얹기 전](parts/optics-bridge.png)부터 B17에 따라 호박색, 적색과 안쪽 삼각 후진등을 나눴다. [세 받침](parts/aero-flag.png)을 세우고 보조 제동등을 가운데 붙였다. [왼쪽 두 출구](parts/aero6-foot.png)는 끝이 차체 후단보다 35 mm 안쪽에 있다. |
| [바퀴](parts/aero6-blade.png) · [추적 위치](parts/aero6-road.png) | [초기 형상](parts/arch-blade.png)에 B141·146의 5스포크와 볼트 자리, 앞 통풍식과 뒤 단판을 조립했다. [완성 직전](parts/redline-profile.png) 뒤 차축 받침과 후면 안쪽 판에서 6건 간섭을 찾았다. 판을 줄이고 받침을 37 mm 안쪽으로 옮겼다. 앞 ±35°, 상하 ±40 mm 안의 60가지 조합에서 최종 교차 0건이다. |
| [유리와 문](parts/aero6-glass.png) · [앞 사선](parts/aero6-stance.png) | 얇은 창 테두리, 위로 닫히는 뒤 삼각창과 선루프 경계를 잡았다. 오른쪽 문과 창, 미러와 손잡이는 하나의 축에서 열린다. 실차는 우핸들이다. 게임 좌측 운전 위치, 탑승 제어와 거울의 시선은 보존했다. |

## 운전석과 계기

[시트](parts/aero6-seat.png), [문과 계기판 안쪽](parts/aero6-right.png), [센터 터널](parts/aero6-stick.png)은 B153·185·225의 가로로 눌리는 천과 원형 벤트, 우하단 후진 표시를 따른다. [첫 좌석](parts/lounge-stick.png) → [대시보드](parts/dashboard-eye.png) → [보조계](parts/cards-pillar.png)에서 오른쪽 숫자가 겹쳐 글자와 눈금을 나눴다. [필러의 LOAD 계기](parts/aero6-pillar.png)는 게임 부하를 0–100으로 읽는 52 mm 보조계다. 과급압 단위로 환산하지 않는다.

[처음에는 기어 표시를 가린 에어백](parts/airbag-eye.png)이 문제였다. [칼럼을 내리고](parts/gloves-eye.png) 계기대를 노면에서 776 → 791 mm로 올리고 5 mm 앞으로 옮겼다. [운전석](parts/aero6-eye.png)에서 [속도와 회전계](parts/aero6-speed.png)의 눈금과 숫자 창이 모두 보인다. 속도 바늘은 180 km/h에서 멈추며 숫자는 그 위도 표시한다. 중앙 눈금은 9천 rpm까지이고 게임의 적색 시작은 7,200 rpm이다. 오른쪽 수온·연료, 공조 온도와 와이퍼, 선루프는 장식이다. 눈에서 가장 가까운 차양 고정부까지 161.1 mm다.

[운전자](parts/aero6-driver.png)와 [노브 쪽으로 이동하기 전의 오른손](parts/aero6-shift.png)은 139 mm 레버와 우하단 후진 홈을 따르게 했다. [손과 레버 제어](../../../../../src/renderer/silvia-driver.ts)는 직선에 가까울 때 회전수 변화를 보고 손만 준비한다. 확정한 단이 바뀌면 약 154 ms에 걸쳐 중립을 거쳐 다음 단으로 이동한다. 바퀴와 시점은 [현재 게임의 가이드](../../../../../assets/source/cars/fr_coupe/silvia/contract.json)에 맞췄다. 기존 카메라와 물리, 저장, 입력과 메뉴 ID를 지켰다.

## 실제 메뉴와 하루나산 주행

1dfab54e에서 M1 Max의 독립 Chrome 159, WebGPU, 1440 × 900, DPR 1, 품질 설정 한 가지로 확인했다. 실제 선택 화면에서 900 × 400 사진을 불러왔다. W로 출발한 뒤 개발용 주행 보조 입력을 사용했다. 같은 경로 지점 70–83에서 가속을 놓고 104–117에서 55%로 제동했다. 기어가 바뀌고 사진을 저장하는 사이에도 주행이 진행되므로 아래 회전수는 변속 주위의 표본 값이다.

| 주행 | 거리와 최고 속도 | 관찰 |
| --- | --- | --- |
| 한낮 | 409.7 m · 128.6 km/h | [출발](noon-launch.png) · [운전석](noon-hands.png) · [재가속](noon-wheel.png) · [제동](noon-braking.png). 뒤 유리 너머 운전석과 콘솔, 범퍼 아래 두 관이 분리된다. 추적에서 1→2단 6,658→4,583 rpm, 2→3단 6,671→4,748 rpm이다. |
| 심야 | 409.7 m · 128.3 km/h | [2단](night-first.png) · [3단](night-eyes.png) · [미등](night-glass.png) · [제동](night-pedal.png) · [실내 복귀](night-view.png). 운전석에서 6,600→4,588 rpm과 6,675→4,758 rpm을 확인했다. 미등보다 제동등과 중앙 역삼각형이 밝고 노면에도 붉은빛이 보인다. |

변속 네 번 모두 오른손과 노브의 기준점 간격이 0까지 줄었다. 개별 손가락의 압력과 접촉 면적은 측정하지 않았다. 운전석 77개와 191개 표본에서 속도·회전수·기어 숫자와 두 주 바늘이 해당 눈금과 일치했다. 주야간 전체 817개 표본에서 부하계가 4.7 rad 범위의 입력을 따랐고 조향비 12.2가 유지됐다. 주행 관측 중 네 바퀴 접지, 충돌 0건과 이탈 없음, ESC 일시 정지와 재개, R 복구 직후 정지 및 W로 4.3 km/h, 네 바퀴 접지 복귀를 모두 확인했다. 경주 전 구간, 연속 코너와 후진 주행은 미확인이다.

## 앞 터보에서 뒤 소음기까지

[SR20 전용 합성](../../../../../src/audio/motor/sr20.ts)은 4행정 4기통에서 180° 간격으로 연소를 일으키고 4,800 rpm에서 초당 약 160회로 울린다. 단일 터빈의 관성과 가속을 놓을 때 되돌아가는 공기, 앞쪽 흡기와 밸브 소리를 나눴다. 배기는 한 관에 7.42 ms 지연을 두고 뒤 소음기와 두 끝관을 거쳐 x −485.5, z +2,215 mm에서 합쳐 듣는다. 공명 주파수, 지연과 유량 반응은 제작 추정이다. 음향 신호는 주행 판정에 영향을 주지 않는다.

독립된 테스트 브라우저의 오디오를 음소거하고 Web Audio의 출력 장치가 `none`인지 확인했다. 시스템 설정을 바꾸지 않았고 물리 스피커로 출력하지 않았다. 게임 마스터 0.65, 음악을 제외한 리미터 직전의 스테레오를 48 kHz WAV로 기록했고 누락 구간은 없다. 크기와 피크는 원본 측정값이다. 192 kbps로 변환한 두 파일을 디지털로 청취했다.

| 실제 주행음 | 크기 · 피크 | 청취 결과 |
| --- | --- | --- |
| [주간 20.523초](noon-drive.mp3) | −21.7 LUFS · −13.6 dBTP | 낮은 소리가 가속과 함께 빠르게 올라가고 3.819초, 6.099초의 짧은 충격 뒤에 음이 꺾인다. 7.60초 보닛에서 잠깐 밝아진 뒤 실내에서 둔해진다. 10.29초에 바람 빠지는 소리가 나고 12.28초부터 다시 커진다. 15.62–16.99초에 제동 마찰음이 엔진을 덮는다. |
| [심야 18.901초](night-drive.mp3) | −23.8 LUFS · −13.3 dBTP | 실내에서 4.800초와 7.349초 변속 때 짧은 타격과 낮아지는 음이 또렷하다. 8.94초 바깥에서 거칠어지며 10.65초 가속을 놓으면 짧은 바람 소리와 낮은 울림이 남는다. 13.69초 마찰음 뒤 15.09초 실내에서 낮은 음이 돌아온다. |

## 남은 차이

[FH6 PC 화면](../../78a/observations.md)의 FH-G·B와 [은색으로 본 외피](parts/aero6-clay.png)를 대조하면 은색과 [게임의 붉은 도장](parts/aero6-sprint.png)에 반사되는 띠가 단순하고 어두운 렌즈 안의 깊이가 약하다. FH-D에서 비교한 손과 노면은 구별되지만 실내에서 필러 계기 밑받침이 두껍고 모서리가 거칠다. FH-C07과 야간 화면을 기준으로 가장 약한 곳은 심야 뒤 유리에 가려지는 뒷좌석과 검은 내장에 묻히는 장갑이다. 고회전에서 일정한 음이 길게 이어져 합성음의 규칙성이 남는다. 실차 녹음 대조, FH6 실기 동등성과 사용자 선호는 확인하지 않았다.

압축 GLB와 실제 제어, 48 kHz 합성, 일반차 연결과 메뉴를 포함한 테스트 10개, TypeScript 두 구성과 Ruff·ESLint를 확인했다. 진입마다 기존 UV 경고 3건이 남는다. #417 여섯 번째 차량의 내부 시연 기록이다.
