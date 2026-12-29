# Volt ID-X · 1.163.0 · 2019 ID.R Nordschleife

[차량별 장부](../README.md) · [실차 단면과 추정](reference.md) · [출처 46건](sources.csv) · [촬영 위치](angles.json) · [주행](passes.json) · [작동 기록](check.json) · [해시 586건](evidence.csv) · [PR #451](https://github.com/SaehwanPark/drive-lets-drive/pull/451)

![하루나산 레전드 선택](day-menu.png)

하루나산 → 다운힐 → 솔로 → 타임 어택 전 구간 → 레전드 → Volt ID-X → 주간 또는 심야 → 주행 시작. W로 출발해 직선 가속 중 윙이 열리면 발을 떼고 다시 밟는다. 제동 때 우측부터 켜지는 청록색 표시와 윙 복귀를 볼 수 있다. V로 시점을 순환한다.

[실차 38c7ba27](https://github.com/SaehwanPark/drive-lets-drive/commit/38c7ba27c643a04148e6df3625329bab2ea02959) → [바퀴 ebe8c7ef](https://github.com/SaehwanPark/drive-lets-drive/commit/ebe8c7ef8560a72b68d1ffd4804814d7fe727135) → [차축 358e482c](https://github.com/SaehwanPark/drive-lets-drive/commit/358e482c11b9e1ee408b7460fa1b2a7cf27678bf) → [코 48105572](https://github.com/SaehwanPark/drive-lets-drive/commit/48105572006677743119cea0e3cb51f02f5286f6) → [유리 76df1a81](https://github.com/SaehwanPark/drive-lets-drive/commit/76df1a818c56911bb9595d1b11d5709a23649863) → [측후면 753fcd8e](https://github.com/SaehwanPark/drive-lets-drive/commit/753fcd8e03afb8701a16ddbd8ad5b107caa85697) → [가동익 ea509521](https://github.com/SaehwanPark/drive-lets-drive/commit/ea50952135df3fe664d685391dd0b14c9bab61e0) → [계기 4db76aad](https://github.com/SaehwanPark/drive-lets-drive/commit/4db76aad3927bca8a652dac48fc013eb56806fe0) → [운전자 177702ee](https://github.com/SaehwanPark/drive-lets-drive/commit/177702eee726e24989da9abac91986e0a1bcac4e) → [게임 8fe2ef5c](https://github.com/SaehwanPark/drive-lets-drive/commit/8fe2ef5c0c048ea36364a88ff89bdb1a64a11ff0) → [회생음 f7e2fc07](https://github.com/SaehwanPark/drive-lets-drive/commit/f7e2fc0719fcadae804d49a01742c490cc38db30)

[제작 코드](../../../../../tools/av/flugplatz) · [Blender 원본](../../../../../assets/source/cars/idr/flugplatz/idr.blend) `517129ad` · [주행 GLB](../../../../../public/av/cars/idr.glb) `7585ddb0` · [차고](../../../../../public/av/cars/idr.webp) `fb5f6fd9`. 2019년 6월 3일의 낮은 윙과 덮개, 셀, 노출된 전장품을 보고 만들었다. VOLT와 팀 그래픽은 창작했다. 기존 1,090 kg, 전륜 배분 43%, 1단 8.4, 165 kWh 게임 주행 허용량과 자동 DRS를 유지했다. 윤거는 실차 공개치보다 332 mm 넓고 눈은 차 중심에서 왼쪽 48 mm다. 저장과 조작, 카메라와 공력·주행 계산을 유지했다.

## 윤곽과 하부

![덮개와 좁은 캐노피, 양옆으로 감긴 주간등](parts/record-hero.png)
![옆면과 지붕선, 윙 끝](parts/record-side.png)

| 관찰 | 제작과 수정 | 확인 화면 |
| --- | --- | --- |
| 풍동 13쪽 길이 분배, 결승선의 휠 덮개와 발표차 X21 | 330 mm 슬릭의 [잘린 글씨](parts/rolling-disc.png)를 안쪽으로 옮기고 가운데 열린 원반 뒤에 열 갈래 살과 고정 제동기를 뒀다. [두 봉우리의 꺾임](parts/arches-bank.png)을 [바퀴 위에서 펴고](parts/cradles-bank.png) 두 축 사이로 냉각 통로를 냈다. | [덮개](parts/quali-disc.png) · [살](parts/quali-open.png) · [안쪽](parts/quali-inboard.png) · [축](parts/cradles-axles.png) |
| 정면의 가는 흰 띠와 X0의 떠 있는 코 | [틈과 꺾임](parts/nose-lamp.png)을 [연속된 둘레](parts/bow-lamp.png)로 바꿨다. [차고 첫 출력](parts/missing-face.webp)에서 한 면만 그리는 도장에 앞판과 우측 치마가 빠졌다. 앞판과 가장자리 법선 방향을 고치고 원본부터 한 면으로 확인했다. | [정면](parts/record-face.png) · [켜진 등](parts/record-lamp.png) · [수정한 차고](../../../../../public/av/cars/idr.webp) |
| X18의 얇은 유리와 펜더 사이 홈, X22의 세로 덕트 | [차창](parts/greenhouse-glass.png)을 잇고 조향 중 앞 안쪽 림과 하부 링크가 겹치는 자세를 14개에서 [4개](parts/inner-coil.png), [0개](parts/arms-coil.png)로 줄였다. [옆구리 삼각형](parts/flanks-intake.png)과 [떠 있는 날](parts/wake-intake.png)을 [덕트 벽 안쪽](parts/slot-intake.png)으로 붙였다. | [바퀴집](parts/quali-coil.png) · [전장품](parts/quali-ports.png) · [윗면](parts/record-lapTop.png) |
| X1·19 뒤의 녹색 표시, 풍동 14·17쪽의 날개 | [올라가는 바닥](parts/wake-apron.png), 양쪽 등과 중앙 터널, [고정익과 상단 힌지](parts/slot-bearing.png)를 분리했다. 뒤쪽 덮개의 접힌 가장자리가 바퀴와 6자세에서 겹쳐 끝을 68 mm 옮겼다. | [후면](parts/record-tail.png) · [닫힘](parts/record-foil.png) · [개방](parts/record-slip.png) |

[정적 검사](clearance.json)에서 길이 5,219, 폭 2,350, 지붕 978.98 mm다. 안테나를 포함한 높이는 1,127.68 mm다. 조향 ±35°와 상하 ±40 mm 범위의 타이어 60자세에서 겹침이 없었다. 눈과 가장 가까운 실내 면은 오른쪽 고정대 153.78 mm다. [윙 33자세](motion.json)에서 상단 날이 −0.370에서 −0.035 rad까지 기울며 최고점이 951.58에서 868.05 mm로 내려왔다. 검사한 고정부와 간섭은 없었다.

## 운전석과 계기

![좌석과 구속장치](parts/record-mounted.png)
![지붕과 손, 구동 표시](night-eyes.png)

[실내](parts/cell-shell.png)에 [전원 스위치와 배선](parts/insulator-switches.png)을 넣고 [잘리던 글자와 반사](parts/wheel-switches.png)를 줄였다. [시험 계기](parts/current-draw.png)는 촬영기가 꺼진 등도 켜는 오류가 있어 수정했다. [구동 380 kW](parts/record-draw.png)는 왼쪽 8칸, [회생 148 kW](parts/record-harvest.png)는 오른쪽 5칸이다. 두 장은 자세를 지정해 찍었다. 촬영 메타데이터의 기본 입력 380 kW는 회생 자세 생성 시 0으로 치환된다. 실제 주행에서는 남은 에너지와 DRS 상태가 조향기 위에서 함께 돈다. 각도가 커서 숫자를 읽기 어려울 때는 속도 표시를 HUD로 보낸다.

[초기 좌석](parts/lap-drive.png) 아래 고정대와 [장갑](parts/dumas-knead.png), [교차 전환](parts/dumas-exchange.png)을 다듬었다. [조향 코드](../../../../../src/renderer/flugplatz-driver.ts)는 반 바퀴마다 낮은 손부터 넘기며 한쪽 이상이 두 손잡이 중 하나에 남는다. 압축 모델에서 조향비 9.2로 앞바퀴 각도 141개를 따라갔다. [팔과 휠](parts/record-locked.png), [바깥에서 본 헬멧](parts/record-pupil.png), [조종석](parts/record-cab.png)을 비교했다. 실제 직선 주행 중에는 큰 교차 조향을 쓰지 않았다.

## 메뉴부터 복구까지

![낮 추적](day-drive.png)
![심야 추적](night-glass.png)

격리한 Chrome 159.0.8154.113, WebGPU quality, 1440×900 DPR1, seed 71. 게임 메뉴로 들어가 W로 시작한 뒤 가상 패드 입력으로 가속, 타력, 재가속, 제동, 재출발을 했다. 표의 거리는 출발선 전 접근까지 합친 값이다. 원본 화면을 요청하는 시점과 캡처 시점이 달라 [주행 기록](passes.json)의 요청 값과 화면 속도는 약간 다르다.

| 실행 | 직선 구간 | 전력과 윙 | 조작 확인 |
| --- | --- | --- | --- |
| 낮 `8fe2ef5c` | [출발](day-launch.png) → [가속](day-drive.png) → [운전석](day-hands.png) → [다시 가속](day-wheel.png) → [제동](day-braking.png). 415.5 m, 최고 217.1 km/h, 13,428 rpm | 완전 개방 64표본, 회생 18표본, 누적 0.0756 kWh | ESC 전후 1188→1193틱, R 복구 후 W 5.9 km/h |
| 심야 `f7e2fc07` | [출발](night-first.png) → [개방](night-eyes.png) → [추적](night-glass.png) → [제동](night-pedal.png) → [복귀](night-lift.png) → [재개방](night-view.png). 415.3 m, 최고 217.7 km/h, 13,468 rpm | 완전 개방 78표본, 회생 20표본, 누적 0.0726 kWh | ESC 전후 1184→1190틱, R 복구 후 W 5.4 km/h |

두 주행 모두 구동 최고 480 kW, 회생 최고 320 kW, 1단 유지. 회생 누적은 충전 효율 적용 전이다. [483표본](check.json)에서 운전자, 조향과 손잡이, 전력 표시 열과 잔량, 날개 각도와 DRS 표시가 맞았다. 운전석 233표본의 LCD 위치와 속도·회전수 숫자를 확인했다. 네 바퀴 접지, 충돌 0건, 주행마다 UV 경고 세 건이 남았다.

## 디지털 청취

[합성기](../../../../../src/audio/motor/twin-motor.ts)는 하나의 회전수에서 앞 4차·뒤 8차와 3,560 Hz 반송파, 감속기 20차·약 6.43차, 회생 6차, 냉각과 윙 바람을 만든다. 두 모터의 위치는 세 시점의 차축에 맞췄다. 극수·기어 이 수·공명은 추정이다. 브라우저를 음소거하고 출력 장치를 연결하지 않은 Web Audio에서 48 kHz 스테레오로 저장했다. 두 파일을 디지털로 끝까지 들었다. 녹음 단절과 물리 스피커 재생은 없었다.

- [낮 10.368초](day-drive.mp3) · −34.6 LUFS · −21.2 dBTP. 가속 중 얇은 두 소리가 함께 올라가며 5.42초 부근에 762·1,531 Hz와 그 사이 1,231 Hz가 겹친다. 5.64초 보닛을 지나 5.84초 실내로 바뀌며 약해진다. 6.25–6.95초 타력에서는 얇게 내려가고 7.85–8.68초 제동 때 마찰음이 회생음을 가린다.
- [심야 10.880초](night-drive.mp3) · −34.5 LUFS · −22.3 dBTP. 실내 모터음을 올리고 보닛에서 낮췄다. 직진 회생 중 접지한 타이어가 작은 미끄럼 범위에 있을 때만 쓸리는 소리를 줄였다. 잠김·미끄러짐 경고는 유지한다. 초반 실내에서 소리가 올라가고 5.93초 추적으로 나가며 여전히 크게 밝아진다. 6.78–7.49초 타력 뒤 8.44–9.20초 제동에서는 짧은 하강음이 들리며 중간에 실내로 돌아온다. 8.93초에도 4차가 6차보다 강하다. 시점과 전환 시각이 달라 두 파일로 설정 효과의 크기를 단정할 수 없다.

[차체·표시·팔·음원](../../../../../tests/flugplatz.test.ts) 7건과 [기존 전기 구동](../../../../../tests/electric-drive.test.ts) 4건, [직진 제동](../../../../../tests/audio.test.ts) 1건, 양쪽 TypeScript 구성, ESLint와 제작 코드 Ruff를 확인했다.

## 남은 차이

[FH6 공식 PC 장면](../../78a/observations.md) FH-G·B에 비해 펜더 안쪽 하늘 반사와 타이어 옆면의 명암 차이가 작다. FH-D와 대조하면 펜더 사이 도로와 계기는 보이지만 상단이 좁고 실내 오른쪽의 스위치 글자가 안내 표시와 겹친다. 가장 약한 곳은 심야 추적이다. FH-C07에서 보이는 지붕과 날개의 분리감에 비해 검은 받침과 디퓨저가 묻힌다. 회생 중 내려가는 음과 타이어를 완전히 가려 듣기 어렵다.

#417 열네 번째 내부 시연이다. 이번 주행은 하루나산 출발부만 확인했다. 전체 코스와 실차 기록, 실제 모터 음색과의 일치, FH6 실기 동급과 사용자 선호는 확인하지 않았다.
