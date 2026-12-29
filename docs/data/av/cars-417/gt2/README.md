# Flat Six GT2-R · 1.161.0 · 991.2 GT2 RS Manthey

[차량별 진행](../README.md) · [실차와 게임의 차이](reference.md) · [자료 139건](sources.csv) · [촬영 각도](angles.json) · [간섭 확인](clearance.json) · [주행 기록](passes.json) · [해시 943건](evidence.csv) · [PR #449](https://github.com/SaehwanPark/drive-lets-drive/pull/449)

![하루나산 차량 선택](day-menu.png)

하루나산 → 다운힐 → 솔로 → 타임 어택 전 구간 → 레전드 → Flat Six GT2-R → 주간 또는 심야 → 주행 시작. W를 누르고 V로 추적·보닛·운전석을 전환한다. 출발 직후 세 번의 변속과 제동 전후, 약 415 m가 이번 비교 범위다.

[실차 7299c745](https://github.com/SaehwanPark/drive-lets-drive/commit/7299c7452eca0dc082ec0f338ec5a94620a444cf) → [바퀴 40257996](https://github.com/SaehwanPark/drive-lets-drive/commit/40257996c85262df16927fe6f7f712ff96c9f7a5) → [차체 4bc2da7a](https://github.com/SaehwanPark/drive-lets-drive/commit/4bc2da7ab415a18ed9b906fe9d649157c0075821) → [흡기구 7728aa4b](https://github.com/SaehwanPark/drive-lets-drive/commit/7728aa4b55cb7b079913fc6ac06b3eda27365a0b) → [유리 f78a2841](https://github.com/SaehwanPark/drive-lets-drive/commit/f78a2841a76d966b75fdd316e325ce115b22ed7e) → [배기구 2711577f](https://github.com/SaehwanPark/drive-lets-drive/commit/2711577f6b947c4b33d1a8ba299ad2b2995cea1c) → [날개 9fcead6a](https://github.com/SaehwanPark/drive-lets-drive/commit/9fcead6a557546953a25f20da3dd1ac62e256541) → [실내 7ed459ad](https://github.com/SaehwanPark/drive-lets-drive/commit/7ed459ad74630034b3037d0dea72cca2453c919e) → [좌석 e61b3259](https://github.com/SaehwanPark/drive-lets-drive/commit/e61b3259b3f96727dc3d14ecd42738c02617f4a2) → [계기 45e0aa36](https://github.com/SaehwanPark/drive-lets-drive/commit/45e0aa36f624e19ad650333c1be8fe7ed62b760f) → [핸들 b85a07b7](https://github.com/SaehwanPark/drive-lets-drive/commit/b85a07b740a7c4406ce8fb75d5038feb4f67f121) → [콘솔 b70fd7f8](https://github.com/SaehwanPark/drive-lets-drive/commit/b70fd7f8666e5a6ae6e4b557cb9366812edd1bf6) → [운전자와 바닥 598b5a71](https://github.com/SaehwanPark/drive-lets-drive/commit/598b5a71862dae1f1ae52977273ca58ac141800c) → [게임 연결 302ff4b1](https://github.com/SaehwanPark/drive-lets-drive/commit/302ff4b16b01e731b179b01cca392c1b5879d9f7)

[모델링 코드](../../../../../tools/av/meuspath) · [Blender 원본](../../../../../assets/source/cars/gt2/meuspath/gt2.blend) `206a35ba` · [GLB](../../../../../public/av/cars/gt2.glb) `fba208f1` · [메뉴 카드](../../../../../public/av/cars/gt2.webp) `8e8a1c34`. 2021년 6월 14일의 검은 기록차를 관찰하고 게임의 황색, 1,550 kg, 515 kW, RR 7단, 타이어·차축·시점과 입력·저장을 유지했다. 실제 최고 회전수 7,200과 별도로 게임의 상한은 7,400 rpm이다.

## 냉각과 공력 부품

![차체와 뒤 휠 덮개](parts/recordkit-hero.png)
![고정 날개와 두 배기구](parts/recordkit-aft.png)

| 관찰 | 조립과 수정 | 결과 |
| --- | --- | --- |
| K10의 일곱 갈래 Y와 뒤 휠 덮개 | [밝은 림](parts/pcc-pccb.png)과 [중심 핀](parts/pcc-lug.png)을 다듬고 앞뒤 410·390 mm 천공 디스크와 중앙 잠금장치를 조립했다. [탄소섬유](../../../../../src/renderer/gt2-carbon.ts)의 두 올씩 건너는 결을 직접 계산해 색과 거칠기에 넣었다. | [휠](parts/recordkit-pccb.png) · [덮개](parts/recordkit-sheet.png) |
| S·B의 앞 펜더 공기 배출구와 보닛 NACA 덕트 | [뒤집힌 라이너](parts/flares-roller.png)를 돌리고 [댐퍼](parts/coil-pin.png)를 달았다. [틈에 비치는 황색](parts/coil-gills.png)을 막고 [덕트](parts/brakeflow-duct.png) 입구를 안쪽으로 옮겨 지지대를 피했다. [흡기구](parts/divers-slot.png)를 파고 안쪽 벽을 세웠다. | [정면](parts/recordkit-face.png) · [아가미](parts/recordkit-gills.png) · [램프](parts/bezel-reflector.png) |
| B36·88·90과 K15의 짧은 쪽창, 거울 | [불투명한 차실](parts/daylight-cabin.png)에 투명 유리를 끼웠다. [앞 유리를 뚫은 룸미러](parts/bridge-pod.png)의 발을 102 mm 뒤로 옮기고 반사면 세 장을 분리했다. | [옆](parts/recordkit-aside.png) · [거울](parts/housing-pod.png) |
| B24·50·227–235의 범퍼 아래와 소음기 | [하부판과 겹친 소음기](parts/transverse-can.png)의 앞쪽을 줄이고 테두리 안을 어둡게 했다. [흰 틈](parts/meuspath-tray.png)을 닫고 방열판을 둘렀다. 좌우 출구 중심은 x ±582, 뒤 끝 z +2,176 mm다. | [출구](parts/recordkit-can.png) · [하부](parts/recordkit-tray.png) · [디퓨저](parts/recordkit-diffuser.png) |
| K3–9와 S2186의 날개 받침과 덮개 | [램프 위 삼각 틈](parts/wicker-cover.png)을 막고 [떠 있는 받침](parts/stays-spring.png)과 아래 판을 연결했다. 양쪽 삼각 구멍과 날개 사이 공간은 열어 두었다. | [위](parts/recordkit-top.png) · [받침](parts/clamp-spring.png) · [후미등](parts/recordkit-prism.png) · [뒤](parts/recordkit-tail.png) |

차체 4,549 × 1,880, 지붕 1,297 mm. 거울 포함 폭 1,978, 날개 포함 높이 1,327 mm다. 기존 뒤 타이어는 각 17.5 mm 더 넓다. 조향과 현가 60조합에서 타이어 간섭 0건. 귀퉁이 면과 부품 두께는 관찰로 추정했다.

## 운전석과 PDK

![고정 시트와 보호대](parts/recordkit-visor.png)
![운전대와 패들](parts/recordkit-hands.png)

- S2184·2196의 [X자 케이지](parts/chairs-brace.png), 머리 보호대와 붉은 하네스에 맞췄다. [옆면의 틈](parts/loop-left.png)을 막고 [문을 연 단면](parts/recordkit-exit.png)과 [무릎 위치](parts/grasp-legs.png)를 확인했다. 실내에서 숨겨지는 몸통을 제외하면 눈에 가장 가까운 곳은 머리 보호대 152.65 mm다.
- E 28–29쪽, B184·191·202의 다섯 원, 중앙 회전계와 우측 원형 화면, [짧은 선택 레버](parts/recordkit-selector.png)와 [페달](parts/recordkit-pedal.png)을 따랐다. [테두리 겹침](parts/gauges-five.png)과 [통풍구 위 덮개](parts/mantle-vent.png)를 다듬었다. [림에 가려진](parts/pdk-frontpad.png) 두 지점을 보고 [계기 높이를 29 mm 낮추고 핸들 경사를 조절했다](parts/axis-frontpad.png). 최종 단수·속도·회전수 창 27방향 모두 보인다. 스톱워치는 시뮬레이션 시간을 따르고 보조 유체 표시는 고정이다.
- [운전자](../../../../../src/renderer/meuspath-driver.ts)는 양손을 운전대에 둔다. 주야 각 세 번의 상향 변속에서 검지가 8.3 mm 움직이고 오른쪽 패들이 −0.157 rad까지 당겨졌다. 왼쪽 패들과 D 위치 선택 레버, 뒤 날개 각도는 그대로다.

## 출발부터 첫 제동 후 재가속까지

![낮의 추적 시점](day-drive.png)
![심야의 3단](night-eyes.png)

[양쪽 배기와 가변 터빈](../../../../../src/audio/motor/vtg.ts)에 세 기통씩 맥동을 보내고 고부하에서 플랩을 연다. 4,000 rpm에서 합산 점화는 200 Hz다. 유효 길이 865·936 mm와 관내 음속 536 m/s, 차실 차음은 추정이다. 엔진 z +1,570 mm와 두 출구의 중점으로 공간을 나눴다. 과급과 48 ms 변속 절단은 기존 주행 신호를 사용한다.

302ff4b1에서 실제 화면을 통해 차량을 선택했다. 첫 준비 때 임시 대여차를 먼저 인식해 주행 전에 멈췄다. 기록 도구가 최종 프리셋을 읽도록 고쳐 다시 들어갔다. 가상 패드로 가속, 지점 69–82에서 가속 해제, 100–114에서 제동 51%를 적용했다. Chrome 159 WebGPU, 1440 × 900 DPR 1 품질 한 가지. 테스트 전용 `--mute-audio`와 Web Audio 장치 `none`을 함께 확인했다. 물리 스피커 출력 없이 음악을 제외한 리미터 직전 48 kHz 스테레오 WAV를 측정하고 192 kbps 파일을 디지털로 청취했다. 마스터 값은 0.65다.

| 주행 | 1→2, 2→3, 3→4단 전후 인접 표본 rpm | 디지털 파일에서 들린 점 |
| --- | --- | --- |
| 주간 · 415.1 m · 최고 177.3 km/h | [추적](day-launch.png) 6,914→4,960 / 7,068→5,321 / 7,151→5,500. [운전석](day-hands.png) · [가속 해제](day-wheel.png) · [제동](day-braking.png) | [13.269초](day-drive.mp3) · −21.2 LUFS · −11.4 dBTP. 1.93·3.11·5.18초에 짧은 마찰음과 함께 음높이가 내려간다. 실내에서 배음이 누그러지고 7.02초 이후 가느다란 소리가 남는다. 10.07초부터 제동 마찰이 크게 들리고 나서 밝아진다. |
| 심야 · 415.6 m · 최고 177.5 km/h | [운전석](night-first.png) 6,914→4,998 / 7,107→5,354 / 7,168→5,511. [추적](night-glass.png) · [제동](night-pedal.png) · [재가속](night-view.png) | [15.403초](night-drive.mp3) · −23.1 LUFS · −13.9 dBTP. 실내에서 낮은 웅음이 올라가는 중 3.24·4.86·7.80초에 짧은 타격이 들린다. 8.21초부터 추적의 거친 고음, 9.29초에 짧은 바람 소리, 11.31초부터 약 1초간 타이어 마찰이 두드러진다. 12.77초 실내에서 다시 낮아진다. |

주야 운전석 180표본에서 속도·단수·회전수 일치. 582표본에서 조향비 11.7 일치. 충돌·이탈·녹음 누락 0건. 네 바퀴 접지, ESC 정지·재개와 R 복구 후 W로 각각 4.8·5.8 km/h 재출발을 확인했다. 각 주행에 기존 UV 경고 3건이 남았다. [차량](../../../../../tests/meuspath.test.ts)과 [후방 엔진](../../../../../tests/motor-rear.test.ts) 17개 테스트, 두 TypeScript 구성, ESLint와 Ruff를 확인했다.

## 남은 차이

[FH6 공식 PC 화면](../../78a/observations.md) FH-G·B와 대조하면 범퍼의 황색 면과 번호판 자리가 단순하다. FH-D보다 왼쪽 아날로그 눈금과 거울이 운전대와 지도에 많이 가린다. FH-C07·야간과 비교할 때 [심야 추적](night-glass.png)에서 날개와 두 받침, 제동등은 구분되지만 검은 하부와 배기구 안쪽이 묻힌다. 고회전이 길면 음색 변화가 적고 터빈음을 따로 가려 듣기 어렵다. 강한 제동 때는 타이어가 엔진을 덮는다.

#417 열두 번째 내부 시연이다. 하향 변속과 후진 실주행, 전 구간, 실차 음색 일치와 FH6 실기 동급, 사용자 선호는 미확인이다.
