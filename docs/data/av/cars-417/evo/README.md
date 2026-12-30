# Proto 919 Evolution · 1.165.0 · 2018년 6월 29일 기록차

[차량별 장부](../README.md) · [실차 35건과 단면](reference.md) · [출처](sources.csv) · [카메라와 부품](angles.json) · [실행 기록](passes.json) · [해시 494건](evidence.csv) · [PR #453](https://github.com/SaehwanPark/drive-lets-drive/pull/453)

![하루나산 레전드 다섯 번째 차](sun-menu.png)

타이틀 → 하루나산 → 다운힐 → 솔로 → 타임 어택 전 구간 → 레전드 5/5 → Proto 919 Evolution → 주간 또는 심야 → 주행 시작. W로 출발해 직선에서 뒤 윙의 윗판이 눕는 곳을 본다. 발을 떼면 다시 선다. V로 보닛과 운전석에 들어가 펜더 사이 노면, 왼쪽 위의 후방 영상, 장갑 사이의 계기와 윗줄 변속등을 볼 수 있다.

[도면 3ccfad22](https://github.com/SaehwanPark/drive-lets-drive/commit/3ccfad22eca8e6945dc153bf3f8e2d5b5e058408) → [차체 d80ba0a2](https://github.com/SaehwanPark/drive-lets-drive/commit/d80ba0a25a7154f5ba4f9591313797095888e9ce) → [운전석 d4459479](https://github.com/SaehwanPark/drive-lets-drive/commit/d445947976aa76ace72e7dfd8b0aaa591fc26f1a) → [낮 주행 aa2631a1](https://github.com/SaehwanPark/drive-lets-drive/commit/aa2631a18a531d2780c9cfa2690387d5d4402b54) → [제동음과 심야 3608482d](https://github.com/SaehwanPark/drive-lets-drive/commit/3608482dcddd408513ef3bcd428a21f0b8faacdf)

## 5,078 mm에 담은 앞뒤 통로

[Blender 원본](../../../../../assets/source/cars/evo/schwedenkreuz/evo.blend) · [제작 코드](../../../../../tools/av/schwedenkreuz/) · [차고](../../../../../public/av/cars/evo.webp) · [주행 모델](../../../../../public/av/cars/evo.glb)

![조립 후 앞 ¾](parts/run19-hero.png)

| 실차에서 본 부분 | 따로 만든 형태와 합친 결과 |
| --- | --- |
| T7·S21의 얇은 살과 깊은 중앙 너트 | [살과 링](parts/casting-rim.png)·[센터 록](parts/casting-nut.png) → [휠 하우스](parts/housings-rim.png) → [일곱 쌍의 살](parts/run19-rim.png)·[너트와 카본 브레이크](parts/run19-nut.png). 네 바퀴에 310/710-18 슬릭을 씌웠다. |
| R9·S20의 낮은 노즈, P2의 높은 펜더 | [전후 축](parts/housings-side.png) → [바닥](parts/keel-lean.png)·[정면](parts/keel-face.png) → [옆 통로](parts/channels-side.png)·[앞 어깨](parts/channels-hero.png) → [노즈](parts/run19-face.png)·[옆모습](parts/run19-side.png)·[현가 변위](parts/run19-bump.png). 거울과 와이퍼를 생략했다. 밤에는 [앞 매립등](parts/run19-launch.png)과 [제동등](parts/run19-signal.png)으로 주행 상태를 보인다. |
| S18·M15의 입구와 미닫이창 | [옆창](parts/visor-slider.png)·[시야](parts/visor-eye.png) → [전면 유리](parts/run19-glass.png). [유로](parts/bonnet-ports.png) 위로 [덮개](parts/run19-lid.png)를 닫았다. [평면](parts/run19-plan.png)·[개구부](parts/run19-ports.png)에서 스커트까지 높이 차가 난다. |
| P5·T3·T9·M13의 등핀과 가로로 열린 꼬리 | [윙](parts/foil-yaw.png)·[후방 통로](parts/crossbar-diffuser.png)·[기계부](parts/rolling-gears.png)·[배출구](parts/rolling-stack.png) → [뒤 ¾](parts/run19-yaw.png)·[뒤판](parts/run19-back.png)·[안쪽](parts/run19-gears.png)·[열막](parts/run19-stack.png)·[꼬리](parts/run19-tail.png). 옥색, 사선과 19번은 자체 디자인이다. |
| 앞 디퓨저와 뒤 윙의 동시 작동 | [앞 닫힘](parts/run19-flap.png)·[개방](parts/run19-openF.png)과 [뒤 닫힘](parts/run19-diffuser.png)·[개방](parts/run19-openR.png). 축과 각도는 추정했다. 구동 판정은 유지했다. |

[치수와 접지](clearance.json)에서 외판은 5,078 × 1,899.98 × 1,050 mm다. 앞바퀴 ±35°, 상하 ±40 mm를 포함한 60개 자세에서 간섭이 없었다. 초기 가이드와 디퓨저 목, 뒤 부싱에 걸리던 부분을 깎고 축 주위에 틈을 냈다. [가동 검사](motion.json)는 앞 −0.105→0, 뒤 −0.370→−0.035 rad를 각각 33점에서 확인했다. 별도 리그의 해시와 게임 GLB 해시는 [목록](evidence.csv)에 구분했다.

## 운전자와 시야

- B 62–64쪽과 S3·M4·M27을 따라 [손잡이](parts/grips-yoke.png), [뒤쪽 세 쌍](parts/grips-paddles.png), [전원과 보조 조작계](parts/repeater-tub.png), [시야](parts/cell-eye.png)와 [버킷](parts/cell-bucket.png)을 나눴다. 게임은 눈을 오른쪽 92 mm에 두므로 장비와 전지 상자를 왼쪽에 배치했다. [좌석](parts/run19-bucket.png)·[감속 표시](parts/run19-brake.png)·[실내](parts/run19-tub.png)·[LCD](parts/run19-lcd.png)·[패들](parts/run19-paddles.png).
- [초기 헬멧](parts/collar-helmet.png)과 [벨트](parts/collar-seatbelts.png)에서 지붕으로 나오는 부분과 뒤집힌 글자를 고쳤다. [장갑](parts/linked-gloves.png)과 [눈높이](parts/linked-driver.png)에서 왼팔 주름의 이음새, 전면 띠의 뒷면을 손봤다. [직전 정면](parts/record-face.png)과 [측면](parts/record-side.png)에서 1의 윗획과 발을 다시 그렸다. 눈에서 머리받침까지 137.67 mm만 남아 옆 받침과 윗부분을 조정했다. 가장 가까운 천장까지 142.97 mm가 남는다.
- [조립](parts/run19-pro.png)·[헬멧](parts/run19-helmet.png)·[벨트](parts/run19-seatbelts.png)·[파지](parts/run19-gloves.png)·[손 교대](parts/run19-swap.png)·[직진](parts/run19-driver.png)·[조향](parts/run19-turned.png). [운전자](../../../../../src/renderer/schwedenkreuz-driver.ts)는 조향비 9.8과 반경 136 mm의 짧은 손잡이를 따른다. 큰 각도에서 아래 손이 가운데 상자 가장자리를 짚고 윗손이 건너간다. 전륜 −35°부터 +35°까지 0.5° 간격 141자세에서 두 손 중심은 최소 159 mm 떨어졌고 가장 긴 어깨–손목은 570.24 mm였다. 적어도 한 손의 기준점은 손잡이 또는 상자에 0.001 mm 이내로 닿았다. 개별 손가락의 모든 관절이 닿는다는 의미는 아니다.

## 타이틀에서 달린 두 구간

격리한 테스트 프로필에 레전드 자격을 주고 한국어 메뉴에서 직접 선택했다. Chrome 159.0.8154.113 WebGPU, 품질, 1440×900 DPR 1, 시드 71. W로 출발하고 직선에서 가상 조작으로 가속·타력·제동·재가속했다. 경로를 건너뛰지 않았다. 최초 시험은 정차 뒤에도 브레이크가 남아 후진에 들어가 중단했다. 실패 기록은 day에 보관했다. 시험 입력만 113번 지점 또는 90 km/h 이하에서 해제했다.

| 실행 | 실제 장면 | 복구 |
| --- | --- | --- |
| 주간 `aa2631a1` · 414.7 m · 최고 217.0 km/h | [출발](sun-launch.png) → [추적](sun-drive.png) → [운전석](sun-hands.png) → [타력](sun-wheel.png) → [제동](sun-braking.png) | ESC 전후 1326→1338틱, R 후 W로 4 km/h |
| 심야 `3608482d` · 416.9 m · 최고 217.9 km/h | [운전석](night-first.png) → [상향](night-eyes.png) → [추적](night-glass.png) → [제동](night-pedal.png) → [복귀](night-lift.png) → [재가속](night-view.png) | ESC 전후 1322→1329틱, R 후 W로 4 km/h |

[주행 상태와 대조](check.json)한 223+224표본 모두 가변판과 휠 각도, 손 위치, 변속등을 확인했다. 전후 완전 개방은 각각의 주행에서 62표본이었다. 1→2→3→4→3→2→3의 12회 변속에서 패들 0.131 rad와 검지 7.1 mm 이동을 기록했다. 상향 때 열 칸이 함께 켜졌다. 운전석 41+127표본에서 계기 속도·회전수·기어와 후방 영상 연결이 맞았다. 네 바퀴 접지와 충돌 0건, 시간 오류 없음. 두 실행에 UV 경고가 세 건씩 남았다.

엔진 최고 518.97 kW, 앞 전동기 주간 272.64·심야 281.07 kW, 배기 발전 48.02 kW, 회생 제동 360 kW를 관찰했다. 각각의 최대치는 시각이 다르다. 에너지는 약 5.968–6 kWh 사이였다. 게임의 949 kg, 동력 배분과 자동 가변판 판정, 7단 변속, 시점 및 조작을 유지했다.

## V4와 두 전기 계통

[압력파](../../../../../src/audio/motor/record-run.ts)는 720° 동안 90·180·270·180° 간격으로 네 번 밀리고 관 길이에 따른 작은 위상차를 둔다. 하나의 터빈을 거쳐 868·931 mm의 두 관으로 나눴다. [앞 회생과 배기 발전](../../../../../src/audio/motor/separate-ers.ts)은 따로 합성했다. 전륜은 뒤쪽 변속과 독립된 감속비 14.8을 따른다. 발전기 회전수 34,700–125,900 rpm, 점화 간격, 관 길이와 공진은 추정이다. [음원 위치](../../../../../src/audio/motor/anchors.ts)는 양쪽 끝관과 앞축, 엔진에 맞췄다. 실차의 전기 출발과 달리 게임은 정지 중 1,750 rpm으로 돈다.

브라우저를 음소거하고 Web Audio의 무출력 장치에서 48 kHz로 디지털 캡처했다. 음악과 물리 스피커 재생 없이 두 파일을 끝까지 들었다. 두 구간 모두 녹음 단절은 없었다.

- [낮 13.227초](sun-drive.mp3) · −24.8 LUFS · −13.1 dBTP. 불규칙하게 떨리는 낮은 소리 위에 가느다란 고음이 오른다. 3.960·5.139·6.520초 짧고 단단하게 걸린다. 약 6.7초 실내로 들어가며 바람이 줄고 7.44–8.29초 타력 후 다시 오른다. 9.45–10.43초 거칠게 쓸리는 소리가 10.128·10.429초의 하향을 가렸다.
- 직선 회생 7표본의 횡미끄럼각은 최대 0.00073 rad였다. 966틱에 전지가 가득 차 회생이 끝났고 989틱부터 하향했다. 이 차에서 작은 횡미끄럼각으로 직선 제동할 때 회생 종료 뒤에도 잔잔한 구름음을 유지하고 전동음을 살짝 키웠다. 옆미끄러짐과 잠김 경고는 유지했다.
- [심야 13.739초](night-drive.mp3) · −25.5 LUFS · −13.8 dBTP. 4.520·5.749초 실내, 7.149초 추적에서 세 번 올라간다. 8.03–8.80초 타력 후 9.92–10.89초 제동 때 높은 음이 내려가고 짧게 스친다. 10.640·10.891초에 각각 하향이 들린다. 11.47초경 보닛에서 11.7초경 실내로 넘어가며 다시 감기고 12.581초에 올라간다. 두 실행의 시점과 시각이 달라 음량 차이 전부를 보정 결과로 볼 수 없다.

[차량](../../../../../tests/schwedenkreuz.test.ts) 7건, [기존 구동](../../../../../tests/sprint-drive.test.ts) 3건, [음향](../../../../../tests/audio.test.ts) 6건, 두 TypeScript 구성, 변경 TS의 ESLint, 제작 코드 Ruff와 diff 공백을 검사했다.

## 남은 차이

[FH6 공식 PC 장면](../../78a/observations.md) FH-G·B에 비해 어깨 반사가 길고 타이어 가장자리 질감의 변화가 적다. FH-D와 대조하면 펜더 사이 노면, 장갑 사이 숫자와 후방 도로는 읽히지만 운전석 아랫줄 다이얼은 화면 하단에서 잘린다. 가장 약한 장면은 [심야 추적](night-glass.png)이다. 윙과 등핀 실루엣은 보이나 FH-C07처럼 날개 지지대, 배출구 안쪽과 접지를 나눠 읽기 어렵다. 변속 타격의 음색이 비슷하고 배기 발전기만 귀로 분리하기 어렵다.

#417의 열여섯 번째 내부 시연이다. 출발부 밖의 코스, 5–7단, 실차 기록과 음색, FH6 실기 동등성 및 사용자의 직접 평가는 확인하지 않았다.
