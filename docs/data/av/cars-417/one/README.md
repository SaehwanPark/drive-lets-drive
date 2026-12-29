# Apex One Hybrid · 1.164.0 · 2024 Race Plus

[차량별 장부](../README.md) · [실차 대조와 단면](reference.md) · [출처 76건](sources.csv) · [촬영 조건](angles.json) · [메뉴부터 복구](passes.json) · [작동 기록](check.json) · [해시 903건](evidence.csv) · [PR #452](https://github.com/SaehwanPark/drive-lets-drive/pull/452)

![하루나산 레전드 메뉴](day-menu.png)

하루나산 → 다운힐 → 솔로 → 타임 어택 전 구간 → 레전드 → Apex One Hybrid → 주간 또는 심야 → 주행 시작. 직선에서 W를 밟으면 양 펜더의 날이 누우며 뒤 날개가 낮아진다. 발을 떼고 제동하면 앞 날이 일어서고 뒤 날개가 올라간다. V로 운전석에 들어가 위쪽 후방 영상과 변속등, 중앙의 하이브리드 표시를 확인할 수 있다.

[실차 5378766d](https://github.com/SaehwanPark/drive-lets-drive/commit/5378766d68e145369b24c617d1b8e50881228026) → [휠 e1d7ac14](https://github.com/SaehwanPark/drive-lets-drive/commit/e1d7ac146a976ef9f7b17756464657bd1a5b5ace) → [통풍판 804c1023](https://github.com/SaehwanPark/drive-lets-drive/commit/804c1023ada932b6537f6666011b7599dce69620) → [전조등 4ff631fe](https://github.com/SaehwanPark/drive-lets-drive/commit/4ff631fede5b360e32f55a47827288eed3c03680) → [옆면 43a95aa3](https://github.com/SaehwanPark/drive-lets-drive/commit/43a95aa34ba84b17855541f58578682c27c8d944) → [캐노피 78a47370](https://github.com/SaehwanPark/drive-lets-drive/commit/78a473707f9d217e5951db931aa0cc463b482b02) → [수직판 5e5e012b](https://github.com/SaehwanPark/drive-lets-drive/commit/5e5e012b65aab3e439dc5089c4a0eed5bfe9fee6) → [후면 e90dce2a](https://github.com/SaehwanPark/drive-lets-drive/commit/e90dce2abac7ca5a54b9161d0a0d2df0ecd686d0) → [현가 e4b5c11e](https://github.com/SaehwanPark/drive-lets-drive/commit/e4b5c11e94e6b3f255d41951addf1b610728551a) → [구동기 3aebdef4](https://github.com/SaehwanPark/drive-lets-drive/commit/3aebdef4fdcde3be790ea7ebf33953863fbb3732) → [좌석 309470cc](https://github.com/SaehwanPark/drive-lets-drive/commit/309470ccec4c9678602d3ac1a7a15e867b281a84) → [실내 99b23b28](https://github.com/SaehwanPark/drive-lets-drive/commit/99b23b28ff76c3af6be7475df5fd5d467b35b5d6) → [계기 447b4b7c](https://github.com/SaehwanPark/drive-lets-drive/commit/447b4b7c2bc2ae2a809b3d47ada37015a3349778) → [조향기 da002101](https://github.com/SaehwanPark/drive-lets-drive/commit/da002101a1170b1a86f154c471af12d431f945cd) → [운전자 162e7aa2](https://github.com/SaehwanPark/drive-lets-drive/commit/162e7aa2317cb15db11d094a70400bc495856531) → [흙받이 e42b3278](https://github.com/SaehwanPark/drive-lets-drive/commit/e42b3278570f7f80a9fcfd9fec7fbc5e408eeb0e) → [출력 a523842c](https://github.com/SaehwanPark/drive-lets-drive/commit/a523842c6ab598969376659e334307a3c376e059) → [합성음 65a90ee5](https://github.com/SaehwanPark/drive-lets-drive/commit/65a90ee56fef953f31bd007230bb655a382273cd) → [낮 ab0894a1](https://github.com/SaehwanPark/drive-lets-drive/commit/ab0894a1b80f384f60fb7ceb09a4341e528bdda0) → [심야 279f1444](https://github.com/SaehwanPark/drive-lets-drive/commit/279f14442d146030c579f2c9a926b90efa192766)

[제작 코드](../../../../../tools/av/galgenkopf) · [Blender](../../../../../assets/source/cars/one/galgenkopf/one.blend) `0dcbcd2c` · [주행 GLB](../../../../../public/av/cars/one.glb) `e6137546` · [차고 카드](../../../../../public/av/cars/one.webp) `16fd93e8`. 2024년 9월 23일 기록일 R·M, 발표 S, 제조사 A, 별도 출고차 L을 구별했다. 1,770 kg, 7단, 8.4 kWh, 조향비 10.8과 자동 DRS 등 기존 게임 사양을 유지했다. 조향·시점과 저장, 타이어와 주행 계산은 그대로다.

## 차체와 구동부

![네 장의 날과 지붕 공기 입구](parts/tagged-hero.png)
![앞바퀴 뒤 세로판에서 뒷바퀴로 이어지는 흡입구](parts/tagged-profile.png)
![후면 카메라와 윙, 디퓨저](parts/tagged-quarter.png)

| 실차 관찰 | 조립하며 고친 부분 | 확인 화면 |
| --- | --- | --- |
| M15·L33·39에서 40°마다 끊어지는 덮개와 청록색 살 | [밝은 통이 드러난 구멍](parts/cup-wheel.png) 뒤로 날을 접었다. 19·20인치 림 안에 398·380 mm 디스크와 고정 제동기를 넣었다. | [앞](parts/nine-wheel.png) · [덮개 안](parts/nine-naked.png) · [뒤](parts/nine-rearWheel.png) |
| A13과 M0에 보이는 펜더당 네 장의 날과 L44의 2단 배출구 | [외판](parts/press-shell.png)을 뚫고 [날과 지렛대](parts/vents-outlet.png)를 넣었다. 끝과 축이 걸려 넷째 날을 4 mm 줄이고 다섯째 축의 연결부를 66 mm 내렸다. 냉각 통로를 가리던 바퀴집도 낮췄다. | [열림](parts/rocker-outlet.png) · [닫힘](parts/rocker-flush.png) · [바퀴집](parts/tubs-outlet.png) |
| M12·L41의 입구와 눈꼬리, L47의 수직판 | [렌즈 끝의 꺾임](parts/quartz-hook.png)과 [거꾸로 보인 앞 글씨](parts/quartz-apron.png)를 고쳤다. [앞바퀴 뒤 접힌 외판](parts/channel-exit.png)을 [위로 올렸다](parts/chine-exit.png). | [세 광학계](parts/split-optics.png) · [정면](parts/split-headOn.png) · [하단](parts/split-chin.png) · [옆 통로](parts/channel-inlet.png) |
| L45의 지붕 곡선과 L31의 양쪽 통로 | [삼각 구멍](parts/core-plan.png)과 [가로 틈](parts/core-slits.png) 아래 [망과 경사면](parts/core-ramp.png)을 뒀다. [벌어진 이음](parts/fin-intake.png)을 [닫고](parts/cowl-intake.png) [수직판](parts/fin-knife.png)으로 이었다. | [직선 자세](parts/tagged-strait.png) · [날개 축](parts/blade-journal.png) · [작동](parts/blade-release.png) |
| L29·35의 뒤 망, 세 불빛과 L30의 세 관 | [뒤판과 겹친 망](parts/halo-tailMask.png)과 [배기를 가린 망](parts/shroud-pipe.png)을 잘라냈다. 좌우 세 등은 한쪽씩 묶어 각각 한 번씩 빛을 퍼뜨린다. | [렌즈](parts/jewel-cluster.png) · [제동](parts/jewel-brakes.png) · [관](parts/hot-pipe.png) · [바닥](parts/hot-pans.png) |
| 가로 댐퍼와 열 차폐, 전륜 모터 둘과 V6 | [앞 링크](parts/carrier-lower.png)가 바퀴에 걸린 16자세를 [굴곡을 바꿔](parts/dogleg-lower.png) 고쳤다. 완성차의 [35° 조향](parts/race-lock.png)에서 틈을 통해 와이퍼가 보여 [통풍판 아래 안감](parts/liners-outlet.png)을 [연장했다](parts/liners-lock.png). | [전륜](parts/compressor-front.png) · [후륜](parts/compressor-over.png) · [터보](parts/compressor-shaft.png) · [차폐판](parts/insulate-shield.png) |

[조립 검사](clearance.json)에서 외판은 4,756 × 2,010 mm, 미러 포함 폭 2,223.72 mm다. 지붕은 1,112.10, 흡입구를 포함한 높이는 1,261 mm다. 눈에서 가장 가까운 천장재까지 147.58 mm다. 조향 ±35°와 상하 ±40 mm에서 타이어 60자세, [날개와 연결부 11축](motion.json) 각 33자세에서 검사 대상과 간섭이 없었다. 뒤 날개의 최고점은 1,013.50에서 954.59 mm로 내려온다. 차의 실제 공력이나 강성을 해석한 값은 아니다.

## 운전석과 후방 영상

![두 화면과 시야, 자세 확인용 입력](parts/tagged-forward.png)
![실제 심야 운전석](night-eyes.png)

- L17에서 등받이와 어깨의 두 구멍을 보고 [좌석](parts/chairs-buckets.png)을 만들었다. [안쪽 손잡이](parts/cell-pull.png)와 [지지대](parts/bridge-tunnel.png), [페달](parts/fascia-well.png)과 [왼쪽 기둥](parts/fascia-pillar.png)을 이었다. [두 와이퍼](parts/stalk-wipers.png)와 [바깥 미러](parts/lens-mirror.png)를 맞춘 뒤 [오른쪽이 잘리던 모니터](parts/lens-eye.png)를 [옮겼다](parts/header-eye.png). [후방 영상](../../../../../src/renderer/skycrest-mirrors.ts)은 윙 아래에서 약간 아래를 본다. 좌우 유리는 별도 시점이다. 조립 화면의 모니터는 꺼져 있다.
- L27과 L20의 양쪽 스위치, 위쪽 [12등](parts/tagged-pulse.png)과 [패들](parts/rim-edgeR.png)을 나눴다. [주 화면](parts/panel-primary.png)의 테두리와 숫자를 고쳤다. [고정 계기](parts/race-meter.png)와 [구동](parts/race-power.png)·[회생](parts/race-regen.png) 두 화면은 자세를 지정해 찍었다. [실제 계기](../../../../../src/renderer/galgenkopf-screens.ts)는 회전수·속도·기어·잔량 외에 엔진, 크랭크와 앞 모터, 터보 축, 제동 회수를 따로 그린다.
- [처음의 하네스](parts/hans-belt.png)와 [반짝이는 소매](parts/crew-knit.png)를 [무광으로 다듬고](parts/pass-knit.png) [아래 손잡이](parts/dive-transfer.png) 곡선을 추가했다. [팔 제어](../../../../../src/renderer/galgenkopf-driver.ts)는 조향비 10.8에 맞춰 [한 손씩 넘긴다](parts/tagged-second.png). 0.5° 간격의 141자세에서 항상 한 손 이상이 손잡이 경로에 남았다. 손목과 팔 끝이 이어지고 양손이 동시에 1 mm 이내인 자세는 65개였다. 실제 직선 주행에서 이만큼의 교차 조향은 쓰지 않았다.

## 하루나산 출발부

![낮 3단의 점등과 도로](day-hands.png)
![심야 직선 추적](night-glass.png)
![심야 제동과 윙 복귀](night-pedal.png)

격리한 Chrome 159.0.8154.113, WebGPU quality, 1440×900 DPR1. 실제 메뉴에서 캔버스를 누르고 W로 출발한 뒤 가상 패드로 가속·타력·재가속·제동·재출발했다. 거리는 출발선까지의 접근을 합친 값이다. 화면 저장이 요청보다 늦어 요청값과 계기 숫자가 다를 수 있다.

| 버전 | 구간 | 공력과 전기 회수 | 조작 |
| --- | --- | --- | --- |
| 주간 `ab0894a1` | [출발](day-launch.png) → [추적](day-drive.png) → [3단 184](day-hands.png) → [4단 190](day-wheel.png) → [제동](day-braking.png). 414.1 m, 최고 195.6 km/h. 1→2→3→4→3 | 완전 개방 56표본, 제동 회생 26표본, 누적 0.17562 kWh | ESC 전후 1418→1425틱. R 복구 후 W 4.5 km/h |
| 심야 `279f1444` | [운전석](night-first.png) → [점등](night-eyes.png) → [추적](night-glass.png) → [제동](night-pedal.png) → [복귀](night-lift.png) → [재가속](night-view.png). 414.6 m, 최고 194.5 km/h. 1→2→3→4→3→2→3 | 완전 개방 52표본, 제동 회생 27표본, 누적 0.17865 kWh | ESC 전후 1430→1437틱. R 복구 후 W 4.2 km/h |

낮의 [메뉴](day-menu.png)와 [카드](parts/day-card.webp)에는 빈 번호판이 남았다. A23·M6을 보고 자체 표기 [AP ONE 24](parts/tagged-tag.png)를 달았다. 첫 시도에서 나사 반지름 단위를 잘못 넣은 출력은 event로 기록했다. 단위를 고쳐 [뒤판](parts/tagged-rake.png)과 [차고](../../../../../public/av/cars/one.webp)를 다시 출력하고 심야에 확인했다.

[481표본](check.json)에서 앞 10축과 뒤 날개, 운전자와 조향, 변속등 개수가 주행 상태와 맞았다. 운전석 184표본에서 계기 위치와 속도·회전수·기어, 후방 영상 연결을 확인했다. 상향 때 12등이 동시에 켜졌고 열 번의 변속 모두 패들 변위 0.156 rad, 손가락 이동량 8.2 mm가 잡혔다. 최고 구동 601.59 kW, 제동 회생 240 kW다. 누적 회수는 터보 축을 포함한다. 두 구간 모두 네 바퀴 접지, 충돌 0건, UV 경고는 주행마다 세 건 남았다.

## 음향과 청취

[배기와 캠](../../../../../src/audio/motor/spur-drive.ts)은 크랭크 두 바퀴마다 여섯 압력파와 반사, 평기어의 맞물림을 합성한다. [뒤 기계음](../../../../../src/audio/motor/one.ts)은 상향 때 120 ms 동안 약해지고 하향 때 짧게 오른다. [앞 모터와 회생음](../../../../../src/audio/motor/recovery.ts)은 변속 중에도 축 속도를 따른다. 터보 축은 압축기 소비와 회수량에서 추정한다. 위상, 38개 이, 공명과 음량은 창작한 값이다. 엔진·앞축·끝관의 음원 위치를 시점과 차체에 맞췄다.

브라우저 음소거와 Web Audio 무출력 장치를 함께 썼다. 48 kHz 스테레오 두 파일을 디지털로 끝까지 들었다. 녹음 단절과 스피커 재생은 없었다.

- [낮 13.867초](day-drive.mp3) · −22.7 LUFS · −9.1 dBTP. 빠르게 두드리는 금속성 공회전에서 고음이 솟는다. 4.181·5.880·9.192초 상향 때 피치가 내려가며 짧게 걸린다. 6.71초 보닛에서 바람이 튀고 6.93초 실내로 들어가며 약해진다. 7.94–8.80초 타력 뒤 10.01–11.51초 제동 때 마찰음이 회생음을 덮는다. 11.152초 하향은 짧게 들린다.
- [심야 14.251초](night-drive.mp3) · −24.8 LUFS · −9.6 dBTP. 접지한 채 미끄럼이 작은 직진 회생에서만 마찰음을 줄였다. 옆미끄러짐과 잠김 경고는 유지한다. 4.701·6.232초 실내에서 두 번 낮게 걸리고 6.98초 추적으로 바뀌며 크게 밝아진다. 8.20–9.13초 타력, 9.541초 상향 뒤 10.30–11.86초 제동에서는 쓸리는 소리 뒤에 전동음이 내려간다. 11.381초 하향이 들린다. 11.901초 두 번째 하향은 보닛 전환과 겹쳐 구분하기 어렵다. 12.13초 실내로 돌아와 13.781초에 다시 오른다. 두 실행의 시점과 입력 시각이 달라 음량 차이를 수정 효과로 단정할 수 없다.

[차량과 음원](../../../../../tests/galgenkopf.test.ts) 7건, [기존 구동](../../../../../tests/hybrid-drive.test.ts) 4건, [음향](../../../../../tests/audio.test.ts) 6건, 두 TypeScript 구성, ESLint와 제작 코드 Ruff를 확인했다.

## 남은 차이

[FH6 공식 PC 장면](../../78a/observations.md) FH-G·B에 비해 차체 옆면과 휠 안쪽의 반사 변화가 적다. FH-D와 대조하면 두 화면과 도로가 읽히지만 왼쪽 기둥이 두껍고 큰 조향에서 림이 계기를 가린다. 가장 약한 곳은 심야 추적이다. FH-C07에서 읽히는 뒷날개 받침, 망과 바닥의 깊이가 줄고 주홍 도장이 전조등 아래에서 옅은 분홍으로 보인다. 음향은 시점 사이 밝기 차이와 두 번째 하향의 분리가 아쉽다.

#417 열다섯 번째 내부 시연이다. 하루나산 출발부 밖의 주행과 5–7단, 실차 기록과 음색, FH6 실기 동등성과 사용자 선호는 확인하지 않았다.
