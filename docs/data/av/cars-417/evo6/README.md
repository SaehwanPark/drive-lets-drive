# Lance Evo VI · 1.152.0 · 1999년 1월 GSR 5MT

[차량별 진행](../README.md) · [실차 선정](reference.md) · [출처 31건](sources.csv) · [카메라와 조립](angles.json) · [간섭](clearance.json) · [주행 기록](passes.json) · [원본과 사본의 SHA-256](evidence.csv) · [PR #439](https://github.com/SaehwanPark/drive-lets-drive/pull/439)

![하루나산에서 실제 선택한 Lance Evo VI](noon-menu.png)

타이틀에서 하루나산 → 다운힐 → 솔로 → 타임 어택 전 구간 → Lance Evo VI → 주간 또는 심야로 들어간다. 출발할 때 W, 추적에서 운전석으로 바꿀 때 V 두 번을 쓴다. 출발선 앞에서 시작해 출발선을 넘어 약 410 m까지 구동과 조형을 봤다. 전 구간 완주는 확인 범위 밖이다.

## 정지 상태에서 본 차체

[제원과 단면 0a0f760a](https://github.com/SaehwanPark/drive-lets-drive/commit/0a0f760af08c79eb8f17d47270bc3f358964f681) 이후 [Blender 개별 제작](../../../../../tools/av/lancer)으로 외판 7a697563, 휠·조명·미러 61f94968, 실내·운전자·구동음·게임 설치 [bc703b9e](https://github.com/SaehwanPark/drive-lets-drive/commit/bc703b9eb853c81a2c30b62f0e04381f946f3221)를 거쳤다. [현재 원본](../../../../../assets/source/cars/evo6/lancer/evo6.blend) 18aed986, [주행 모델](../../../../../public/av/cars/evo6.glb) 9e3d6d03, [차량 선택 사진](../../../../../public/av/cars/evo6.webp) a6d67704이다. 정적 조립과 게임용 GLB가 바이트 단위로 일치한다. 이전 원본은 남겨 뒀다.

| 부위 | 근거와 수정 내역 |
| --- | --- |
| 차체 | [하부와 외피](parts/pillars-pan.png) · [보닛](parts/wings-hood.png) · [냉각구](parts/press-cowl.png) · [정면](parts/distinct-nose.png). MT·MH1의 냉각기와 옆으로 밀린 번호판을 기준으로 전면을 뚫었다. 립 아래 제동 덕트의 반짝임을 줄이고 지붕의 검은 점을 없앴다. |
| 측면 | [창틀과 펜더](parts/distinct-side.png) · [문과 발판](parts/distinct-open.png) · [앞 사선](parts/distinct-gallery.png) · [상단](parts/distinct-raised.png). 4,350 × 1,770 × 1,415 mm에 미러를 포함하면 폭 1,948.7 mm다. 앞뒤 920 mm로 맞춘 오버행과 차색, 유리 색은 게임용 선택이다. |
| 뒤 | [두 단의 단면](parts/wings-wing.png) · [초기 렌즈](parts/glass-signal.png) · [곡면 접합](parts/tail-corner.png) · [정후방](parts/distinct-end.png) · [뒤 사선](parts/distinct-rear.png). 후미등 아래에 들어온 흰 외판과 위쪽 검은 틈을 수정했다. [끝관](parts/distinct-outlet.png)은 왼쪽 508 mm, 노면 위 249 mm, 뒤끝 안쪽 35 mm로 잡았다. 지름 91 mm는 사진 추정이다. |
| 휠 | [초기 휠](parts/cast-wheel.png) · [마감](parts/distinct-wheel.png) · [캘리퍼](parts/distinct-brake.png) · [조향](parts/distinct-steer.png). 15스포크 뒤편의 지나치게 밝은 림 안쪽과 로터를 어둡게 했다. 회전하는 디스크와 고정 피스톤을 분리했다. 225/45ZR17과 앞 ±35°, 상하 ±40 mm를 포함한 60개 배치에 외판 간섭이 없었다. |
| 실내 | [앞좌석](parts/distinct-seat.png) · [뒤](parts/tricot-bench.png) · [안쪽 문](parts/tricot-panels.png) · [조작부](parts/distinct-cockpit.png) · [계기](parts/distinct-dials.png). 쿠션이 휠하우스 뒤로 새어 보이던 부분과 계기 숫자를 가리던 레버를 수정했다. 파란 회전계가 왼쪽, 속도계가 중앙이다. 180 km/h 뒤에는 바늘이 멈춰도 보조 숫자는 유지된다. 오른쪽 보조계는 정적이다. |
| 운전자 | [눈점](parts/distinct-eye.png) · [양팔](parts/distinct-hands.png) · [5단 레버](parts/distinct-shift.png). 오른쪽 348 mm인 눈점에서 천장까지 최단 142.4 mm다. [구동 코드](../../../../../src/renderer/lancer-driver.ts)는 왼손이 가속 중 변속을 준비하더라도 실제 단이 바뀔 때만 레버를 중립으로 빼고 다음 홈에 넣는다. |

## 실제 게임에서 본 차체

M1 Max Mac Studio의 Chrome 159.0.8154.113, 기본 WebGPU, 1,440 × 900, DPR 1, quality 한 조건이다. 별도 브라우저의 `/?seed=71`과 기존 개발용 면허를 썼다. 메뉴 선택과 W 출발 뒤 기존 계측용 운전 입력으로 가속하고 타력과 제동 구간을 뒀다. 속도를 직접 지정하지 않았다. 사용자 세이브와 기존 탭은 그대로다.

| 관찰 | 한낮 | 심야 |
| --- | --- | --- |
| 주행 거리와 최고속도 | [추적](noon-launch.png) 413.6 m, 147.7 km/h | [운전석](night-eyes.png) 412.1 m, 147.7 km/h |
| 단수 변화 | [3→4 복귀](noon-hands.png) · [실내 4단](noon-wheel.png). 6,926에서 5,206 rpm으로 바뀌었다. | 1→2→3은 실내, [3→4는 추적](night-glass.png)에서 확인했다. |
| 제동 주변 | [추적](noon-braking.png) 13.30~14.65초 | [페달을 뗀 직후](night-lift.png) 14.48~15.80초 부근 |
| ESC 두 번 → R → W | 틱 1,696 → 1,708 → 1회 복구 → 1,793에서 4.3 km/h | 틱 1,694 → 1,702 → 1회 복구 → 1,792에서 4.9 km/h |

두 주행에서 충돌 0건, 주행 표본 모두 네 바퀴 접지였다. 변속 6회의 왼손과 공 모양 노브 중심 거리는 직전 28~29 mm, 변속 중 최소 0 mm, 렌더 표본 일곱 개 뒤 355~392 mm였다. 오른손은 노브에서 604 mm 이상 떨어져 있었다. [압축 모델 검사](../../../../../tests/lancer.test.ts)에서 큰 조향각의 소매 길이와 재시작 자세를 확인했다. 운전석 81개와 167개 표본에서 반올림한 속도와 회전수, 기어가 상태와 일치했다. 캡처와 계측의 시각에는 차이가 있어 한낮 제동 사진은 감속 끝 무렵이다. 개별 손가락의 밀착과 등화가 바뀐 정확한 화상 시점은 단정하지 않는다.

## 소리와 남은 차이

[실차 녹음의 조건](reference.md)에 한계가 있다. [트윈 스크롤 합성](../../../../../src/audio/motor/twin-scroll.ts)은 뒤 소음기 146 Hz와 앞 재순환 호스 1,857 Hz로 추정했다. 배기구 중심과 추적 가이드 4,571.7 mm를 써서 가까워진 청점의 음량을 보정했다. 게임 기본 음량은 유지했다.

브라우저는 `--mute-audio`, 테스트 전용 AudioContext는 `sinkId: { type: 'none' }`으로 실행했다. 두 기록 모두 출력 장치 없음, 48 kHz를 확인했다. 음악을 제외한 게임 믹스를 2채널, 마스터 0.65, 리미터 전에 디지털 캡처했다. 공백 없이 담은 파일에서 평준화 없이 만든 192 kbps MP3를 끝까지 들었다. 물리 스피커를 쓰지 않았고 사용자 출력 환경은 확인하지 않았다.

- [한낮 17.067초](noon-drive.mp3) · 처음 낮게 떨리며 고르게 올라가다가 3.16초와 4.68초에 짧게 끊기고 음정이 내려간다. 7.19~7.40초 보닛을 지나면서 소리가 잠시 밝아진다. 7.73초 변속 뒤 9.27~10.89초 타력에서 가벼운 공기음이 남는다. WAV는 −18.6 LUFS, −9.8 dBTP였다.
- [심야 19.669초](night-drive.mp3) · 4.58초와 6.72초 실내에서는 단을 넣는 소리가 또렷하다. 10.01초 추적으로 돌아가면 굵은 저음이 드러나고 10.67초에 변속한다. 11.65~12.81초 타력에서 바람이 짧게 빠진다. WAV는 −20.7 LUFS, −11.2 dBTP였다.
- 가장 약한 대목은 한낮 13.91~14.77초, 심야 14.78~15.97초의 타이어 잠김이다. 마찰음이 엔진음을 덮고 긴 고회전에서 실제보다 일정한 합성음이 남는다. [모터 검사](../../../../../tests/motor-scroll.test.ts) 6건과 모델 3건, 두 타입 검사, 변경 TS 린트와 Blender 모듈 Ruff를 확인했다. 진입 시 UV 경고가 각각 3건 남았다.

[FH6 PC 스틸](../../78a/observations.md)의 FH-G·B에서 본 재질 분리와 비교하면 냉각 핀과 스포크 안쪽은 구분되지만 흰 도어의 밝기가 균일하다. FH-D의 도로와 계기 시야는 두 시간대에 읽힌다. FH-C07·N에 대응하는 심야 추적은 두 단의 날개와 등화가 보이는 반면 실내가 파란 덩어리처럼 겹치고 왼쪽 끝관과 노면 경계가 약하다. 이 구간에 한정한 내부 시연이다. 순정 실차와 소리 일치, FH6 실기와 동급 여부, 사용자 선호는 확인하지 않았다. 공개 배포는 하지 않았다.
