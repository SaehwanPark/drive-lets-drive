# Flat Six GT3-R · 1.162.0 · 992.1 GT3 RS Manthey

[차량별 장부](../README.md) · [실차와 제작 기준](reference.md) · [출처 111건](sources.csv) · [촬영 위치](angles.json) · [주행 기록](passes.json) · [해시 925건](evidence.csv) · [PR #450](https://github.com/SaehwanPark/drive-lets-drive/pull/450)

![하루나산에서 레전드 선택](day-menu.png)

하루나산 → 다운힐 → 솔로 → 타임 어택 전 구간 → 레전드 → Flat Six GT3-R → 주간 또는 심야 → 주행 시작. W로 출발하고 V로 시점을 바꾼다. 이 비교는 출발 직후 약 410 m에서 세 번 올리고 한 번 내리는 동안의 운전석과 추적 화면에 한정했다.

[실차 a2b4123a](https://github.com/SaehwanPark/drive-lets-drive/commit/a2b4123a3f59c31325f37bc2c99d5687a48e750f) → [휠 1d4f3a01](https://github.com/SaehwanPark/drive-lets-drive/commit/1d4f3a01ade38639e8d4dde6871165bf82aa5834) → [펜더 1d10f981](https://github.com/SaehwanPark/drive-lets-drive/commit/1d10f981e2f552ae7bdf9df737de77aefe953b69) → [중앙 냉각 3dc17385](https://github.com/SaehwanPark/drive-lets-drive/commit/3dc173854e03a345e03db1a5caf4ef2db34acd21) → [지붕 a70398d6](https://github.com/SaehwanPark/drive-lets-drive/commit/a70398d6d9582bc528ad4f2c226c25f3804d81a2) → [날개 211cc39a](https://github.com/SaehwanPark/drive-lets-drive/commit/211cc39a9f925e5b0a931f2372aea00d85fb1554) → [등화·배기 34f19d51](https://github.com/SaehwanPark/drive-lets-drive/commit/34f19d51d3528650ddb7398c23278af810b3db54) → [실내 09389756](https://github.com/SaehwanPark/drive-lets-drive/commit/0938975623179b5877d1bbcaee359c809a059076) → [계기 5b2889e9](https://github.com/SaehwanPark/drive-lets-drive/commit/5b2889e96059405d870488adf689f040ad111751) → [운전자 37154736](https://github.com/SaehwanPark/drive-lets-drive/commit/37154736da1ac79e0e5cca6ef2c693eb2c324861) → [게임 연결 570182f2](https://github.com/SaehwanPark/drive-lets-drive/commit/570182f2b2f6bd808116b5b8ca156f9458b1a7fa) → [표시 보정 0e38de92](https://github.com/SaehwanPark/drive-lets-drive/commit/0e38de92cdc8b7d2b7e1903b85a866436b699727)

[제작 코드](../../../../../tools/av/hoheacht) · [Blender 원본](../../../../../assets/source/cars/gt3/hoheacht/gt3.blend) `66c6ff2b` · [주행 GLB](../../../../../public/av/cars/gt3.glb) `a7d3296e` · [차고 카드](../../../../../public/av/cars/gt3.webp) `02e29be3`. 2026년 4월 15일의 흰 기록차를 관찰해 기존 민트색, RR 1,530 kg, 386 kW, 7단, 바퀴 규격과 시점·저장·입력 계약에 맞췄다. 수동 DRS와 앞 날개 작동은 구현하지 않았다. 물리와 공력 계수는 유지했다.

## 공기 통로와 가동 날개

![중앙 방열기와 두 보닛 출구](parts/fuchsbau-pole.png)
![뒷바퀴와 고정 하단 날개](parts/fuchsbau-rear.png)

| 실차에서 본 부분 | 조립과 수정 | 압축 후 |
| --- | --- | --- |
| B7·15와 K1의 옆면, H와 K5의 휠과 댐퍼 | [가는 바퀴 살](parts/flutes-frontWheel.png)을 [다섯 갈래 Y](parts/cast-frontWheel.png)로 잇고 뒤에 탈착식 덮개를 달았다. 움직이는 디스크와 고정 캘리퍼는 B42·43에서 본 황색 PCCB로 추정했다. [스프링](parts/blades-turn.png)이 보이는 펜더 뒤 통로를 열었다. | [옆면](parts/fuchsbau-side.png) · [앞](parts/fuchsbau-frontWheel.png) · [뒤](parts/fuchsbau-rearWheel.png) |
| R1·K16의 단일 방열기와 K7의 좌우 두 장씩 붙는 판 | [보닛 안쪽에 비치던 코일](parts/hot-hot.png)을 [경사 덕트](parts/ducting-hot.png)로 가리고 [범퍼 측면 꺾임](parts/apron-aero.png)을 줄였다. [과도한 돌출](parts/fillet-aero.png)을 걷고 [모서리](parts/radii-aero.png)에 반사선이 이어지게 했다. | [정면](parts/fuchsbau-front.png) · [앞사선](parts/fuchsbau-stance.png) |
| K14·19와 B34·35·38의 지붕, 스완넥과 유압축 | 여섯 핀과 양끝 두 가이드 아래 불투명 패널을 만들었다. 운전석에서는 기존 거울 시야를 유지한다. [분리됐던 핀](parts/swans-piston.png)에 고정축과 회전축 사이의 실제 거리로 [봉의 길이와 각도](../../../../../src/renderer/air-brake.ts)를 맞췄다. | [휴지](parts/fuchsbau-piston.png) · [제동](parts/fuchsbau-armOpen.png) · [전개](parts/fuchsbau-underload.png) |
| B12·R4의 연결등과 K18·B93의 배기 | [양끝을 나누고](parts/belt-gradient.png) [돌출된 반사판](parts/belt-end.png)을 [감싸](parts/lip-end.png) 여섯 장의 하부 핀과 이었다. [드러난 소음기](parts/tray-mouth.png)를 가리고 중앙에서 좌우 65 mm에 지름 106 mm의 이중 관을 놓았다. 간격은 사진 추정이다. | [후면](parts/fuchsbau-stowed.png) · [배기](parts/fuchsbau-mouth.png) |

[초기 조립](parts/marshals-driver.png)에서 조향과 상하 이동 60건 중 26건이 앞바퀴 안쪽 벽 또는 통풍구 바닥과 겹쳤다. 벽을 댐퍼 뒤로 옮기고 [통풍구](parts/dampers-louvre.png) 외측을 얕게 했다. [압축본의 틈](parts/nordwand-turn.png)이 남아 펜더 끝을 라이너까지 말아 넣고 [조향 시 뒤가 비치는 부분](parts/fuchsbau-turn.png)을 막았다. 앞바퀴 위로 작은 민트색 덕트 단면이 보인다.

[최종 조립](clearance.json) 전장 4,572, 거울 제외 폭 1,908, 포함 2,027, 지붕 높이 1,322 mm. 폭은 실차 기준보다 약 8 mm 넓다. 눈에서 가장 가까운 보이는 내장은 176 mm다. 전륜 ±35°와 상하 ±40 mm를 포함한 60건에서 타이어 간섭이 없었다. [날개 33단계](motion.json)도 간섭 없이 움직였다. 기존 연출대로 55 km/h 초과 제동 때 −0.52 rad까지 열린다. 날개 끝판 높이는 약 1,475 mm, 가동부 자체의 최고점은 1,420→1,502 mm다. 실차 작동각은 미확인이다.

## 운전석

![운전석과 앞길](day-hands.png)

- B46·49·70의 [버킷과 벨트](parts/harness-bucket.png), [문 안쪽](parts/harness-card.png), [짧은 PDK 레버](parts/fuchsbau-shifter.png)를 대조했다. [운전복에 파묻힌 벨트](parts/marshals-harness.png)를 [어깨 위](parts/dampers-harness.png)로 둘러 좌석 구멍으로 보냈다. [보호구와 양팔](parts/fuchsbau-driver.png)은 인물 특징 없이 제작했다. [운전대 표면과 직물](../../../../../src/renderer/hoheacht-trim.ts)은 직접 계산한 무늬다.
- B59–65의 [회전 스위치](parts/rotaries-dials.png)와 DRS 버튼은 장식이다. [겹친 단위](parts/timers-tach.png), [막힌 컵 홀더](parts/tower-lever.png), [계기판 아래쪽](parts/rotaries-gaze.png)을 고쳤다. [직진](parts/fuchsbau-flat.png)에서 단수·속도·회전수의 27개 지점이 보인다. [손을 바꿔 잡을 때](parts/fuchsbau-lift.png)는 운전대 살이 일부를 가린다.
- 첫 주간에 8,831→7,974 rpm으로 넘어갈 때 [파란 표시](parts/fuchsbau-handCue.png)를 놓쳤다. [보정](../../../../../src/renderer/hoheacht-driver.ts) 후에는 8,840 rpm에 도달하거나 마지막 250 rpm 구간에서 바로 다음 단으로 올라가며 회전수가 낮아져도 90 ms 동안 켠다. 화면 사이의 변속을 추정하므로 그 구간에서 일찍 수동 변속해도 켜질 수 있다. [주행 기록과 재입력](cue.json)에서 초기 누락은 낮 2건, 밤 1건이다. 수정한 심야 실주행은 세 번의 상향 변속 모두 점등했고 하향 변속 때는 꺼져 있었다.

## 실제 메뉴에서 출발한 결과

Chrome 159 WebGPU, 1,440×900 DPR 1, quality, 48 kHz 스테레오. 별도 브라우저에서 출력 음소거와 무음 장치를 함께 썼다. 물리 스피커로 재생하지 않고 마스터 출력 파일의 MP3 사본 두 개를 끝까지 들었다. 음량 수치는 변환 전 WAV 기준이다.

[개별 스로틀 여섯 개](../../../../../src/audio/motor/six-throttle.ts)와 두 공명 밸브, 120° 간격의 좌우 뱅크, 중앙 배기를 직접 합성했다. 공명 주파수와 4,650·7,050 rpm 전후 전환은 추정했다. [추적음 기준](../../../../../src/audio/motor/anchors.ts)을 실제 카메라 z 4.837 m에 맞추고 거리 보정을 적용했다. [패들의 접점과 복귀](../../../../../src/audio/motor/magnetic-paddle.ts)는 실내에서만 기존 변속음에 더해진다.

| 주행 | 차와 화면 | 디지털 청취 |
| --- | --- | --- |
| 주간 `570182f2` · 415.1 m · 최고 166.8 km/h | [출발](day-launch.png) · [가속](day-drive.png) · [4단](day-wheel.png) · [감속](day-braking.png). 세 번 상향 후 4→3단. | [15.531초](day-drive.mp3) · −20.0 LUFS · −11.1 dBTP. 저음에서 빠르게 높아지며 2.38·4.15초에 끊어지고 6.38초에 실내로 들어오며 가늘어진다. 7.77초부터 가속을 놓을 때 바람이 남고, 10.37초 충격 뒤 제동 마찰음이 두드러진다. |
| 심야 `0e38de92` · 410.7 m · 최고 166.3 km/h | [2단](dark-first.png) · [3단](dark-eyes.png) · [추적](dark-glass.png) · [제동](dark-pedal.png) · [재가속](dark-view.png). 회전계 표본은 상향 때 8,814→6,370, 8,768→6,713, 8,827→7,018, 하향 때 5,720→6,458 rpm. | [19.115초](dark-drive.mp3) · −22.4 LUFS · −11.4 dBTP. 4.30·6.96초에 둔탁한 변속 타격이 들린다. 오른쪽 패들 신호는 4.42·7.07초에 시작하나 복귀 타격은 따로 가려 듣기 어렵다. 10초부터 추적에서 밝아지고 13.58초부터 타이어가 엔진을 덮는다. 15.68초에 다시 실내가 조용해진다. |

첫 심야의 [두 녹음 조각](night-interrupted.json)은 시각 불연속 768프레임(16 ms)이 있어 따로 남기고 비교에서 제외했다. 장부의 `night`가 이 시도, `dark`가 수정 후 심야다. 위 두 비교 구간은 오디오 누락·충돌·이탈 0건, 네 바퀴 접지. 운전석 186표본에서 세 숫자가 맞고, 전체 606표본에서 조향비 11.4와 양손 위치를 확인했다. 제동 시 날개 회전은 0→−0.52 rad, 패들 이동은 상향 우측·하향 좌측 0.157 rad였다. ESC 정지·재개와 R 복구 후 W로 각각 4.6·4.8 km/h 재출발했다. 주행마다 UV 속성 경고 세 건이 남는다.

[압축 차체](../../../../../tests/hoheacht.test.ts)·[음향](../../../../../tests/six-throttle.test.ts)·기존 GT2와 후방 음원의 관련 검사 29건 및 표시 회귀 검사 1건, 양쪽 TypeScript 구성과 ESLint, 제작 코드 Ruff를 확인했다.

## 남은 차이

[FH6 공식 PC 장면](../../78a/observations.md) FH-G·B에 비해 측면 아래와 뒤 번호판 주변의 광택 변화가 적다. FH-D와 비교하면 왼쪽 바깥 눈금과 거울 일부는 지도와 손에 가리고 가운데 정보 화면은 어둡게 비워 뒀다. 가장 약한 곳은 [심야 추적](dark-glass.png)이다. FH-C07과 야간의 차체 분리감에 비해 검은 지붕 핀, 날개 받침, 범퍼 아래 핀과 배기구 안쪽이 묻힌다. 고회전이 유지되면 높은 음이 단조로워지고 패들 복귀음은 주 변속음에 묻힌다.

#417 열세 번째 내부 시연이다. 전 구간과 후진 실주행, 실제 소리와의 일치, FH6 실기 동급과 사용자 선호는 확인하지 않았다.
