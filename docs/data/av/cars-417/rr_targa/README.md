# Rittenhouse S (RR) · 1.159.0 · 2015 Porsche 911 Targa 4S

[차량별 진행](../README.md) · [사양과 추정](reference.md) · [실차 자료 80건](sources.csv) · [각도와 재료](angles.json) · [치수와 접지](clearance.json) · [두 주행](passes.json) · [근거 738건](evidence.csv) · [PR #447](https://github.com/SaehwanPark/drive-lets-drive/pull/447)

![선택 카드와 하루나산](noon-menu.png)

하루나산 → 다운힐 → 솔로 → 타임 어택 전 구간 → Rittenhouse S (RR) → 주간 또는 심야 → 주행 시작. W로 출발하고 V로 추적·보닛·운전석을 바꾼다. 출발부터 약 410 m를 확인했다.

[사양 bea196d7](https://github.com/SaehwanPark/drive-lets-drive/commit/bea196d75979a64acc7eac669d8d11dbec8d3d98) → [바퀴 7ff960cc](https://github.com/SaehwanPark/drive-lets-drive/commit/7ff960cc7c035a95171bca86fd110dccb22eaf74) → [차체와 유리 5cce33d3](https://github.com/SaehwanPark/drive-lets-drive/commit/5cce33d3e92d623a5afc051233349df5c025d1eb) → [날개와 배기 7ad1529c](https://github.com/SaehwanPark/drive-lets-drive/commit/7ad1529c0756fbb4a46363fed96da5d51fa3f250) → [좌석 59e728c2](https://github.com/SaehwanPark/drive-lets-drive/commit/59e728c23dbfc9ea75fec366d6499087741320cd) → [조작계 a5677e09](https://github.com/SaehwanPark/drive-lets-drive/commit/a5677e09c410cb1ded95053d7b80827f6ee905fc) → [주행 15c15cc6](https://github.com/SaehwanPark/drive-lets-drive/commit/15c15cc61a6f5d57aecc10238a41b17999faaaeb).

[제작 코드](../../../../../tools/av/targa) · [Blender 원본](../../../../../assets/source/cars/rr_targa/targa/rr_targa.blend) `d07c0fca` · [GLB](../../../../../public/av/cars/rr_targa.glb) `83e4cb16` · [선택 카드](../../../../../public/av/cars/rr_targa.webp) `94266da1`. 실차는 미국형 991.1 4S PTM 7단 수동이다. 게임은 기존의 청록색 RR 6단과 바퀴, 외곽·물리·입력·카메라·저장을 유지한다.

## 지붕을 연 차의 단면

![앞 사선](parts/ptm-gallery.png)
![뒤 사선](parts/ptm-turn.png)

| 관찰과 조립 | 변경한 이유와 확인 범위 |
| --- | --- |
| B141·144·150 [천공판](parts/cast-depth.png) · [앞바퀴](parts/cast-wheel.png) | [너무 넓은 살 뿌리](parts/plating-wheel.png)로 가려진 [다섯 볼트 자리](parts/dish-wheel.png)를 좁은 살 열 개 사이로 드러냈다. 앞 340 × 34, 뒤 330 × 28 mm 통풍판을 나누고 붉은 캘리퍼를 회전부에서 분리했다. |
| B42·51 [창턱](parts/ptm-side.png) · [문틈](parts/ptm-pull.png) · [거울](parts/ptm-reflect.png) | [휠 아치 안이 비고 문 끝이 급하게 꺾이던 면](parts/flank-crown.png)에 [안쪽 벽](parts/gasket-crown.png)을 세우고 문 위로 [반사](parts/gasket-reflection.png)가 이어지게 다듬었다. [안쪽까지 물든 검은 지지대](parts/silver-reflect.png)를 수정했다. 오른쪽 문을 열면 유리와 거울, [수납부](parts/ptm-card.png)가 함께 움직인다. |
| B6·57·60·69 [정면](parts/ptm-front.png) · [투사부](parts/ptm-optic.png) | [앞으로 떠 보인 흡기구](parts/breathe-mouth.png) 양쪽을 [범퍼 안](parts/sockets-mouth.png)으로 넣었다. [등 아래의 꺾임](parts/sockets-fold.png)을 줄이고 주황 반사판과 두 줄의 날, [앞 덮개](parts/intake-bonnet.png)를 분리했다. |
| B81·84·111·135 [개방부](parts/ptm-high.png) · [뒤 유리](parts/ptm-three.png) | [뒤 유리 안이 차색으로 보이던 부분](parts/hoop-dome.png)에 [검은 수납 공간](parts/openair-dome.png)을 두고 열선과 세 홈의 은색 바를 만들었다. 지붕은 수납 위치에 고정했다. |
| B18·45·72·90·93 [뒤](parts/ptm-rear.png) · [아래](parts/ptm-under.png) | [굵은 연결등](parts/link-roll.png)을 가늘게 하고 [핀 사이로 나온 지지대](parts/louvers-grille.png)를 [안으로](parts/drivebox-grille.png) 옮겼다. [밝은 소음기](parts/drivebox-mouths.png)의 차폐판을 27 mm 올리고 [네 끝단](parts/ptm-mouths.png)의 반사를 줄였다. 지름 80 mm, 좌우 중심 x ±429·521 mm다. |

실제 주행에서 [가라앉은 날개](noon-launch.png)는 주간 120.28, 심야 120.13 km/h 표본에서 움직이기 시작했다. 다 펴진 [날개](parts/ptm-foil.png)와 [양쪽 지지대](parts/ptm-actuator.png)가 61 mm 오르고 뒤가 약 16.73° 기운 상태를 각각 177·178개 표본에서 확인했다. 제동 중 [틈](noon-braking.png)이 유지됐다. 80 km/h 미만으로 내려가는 동작과 재진입 초기화는 [압축 모델 테스트](../../../../../tests/targa.test.ts)에서 확인했다. 두 속도 문턱은 일반 991 기준이며 각도와 시간은 사진을 보고 정했다. 다운포스는 바뀌지 않는다.

## 조립 중 발견한 간섭과 계기 가림

- [뒤 타이어를 뚫고 나온 안감](parts/targa-side.png)이 [오른쪽 문을 열었을 때](parts/targa-hinge.png) 두드러졌다. 기존 외판 검사에서 빠진 이 차의 실내 전체를 포함하니 좌우 아래 벽이 중립과 ±40 mm에서 걸렸다. 안감을 [휠 하우스 안으로](parts/recess-hinge.png) 당기고 가려진 [뒷좌석과 벨트](parts/ptm-backseat.png)를 다시 배치했다. [최종 조립](parts/ptm-hinge.png)은 조향 ±35°와 상하 ±40 mm 범위 60가지에 간섭 0건이다. 길이 4,359.94, 폭 1,820.00, 거울 포함 1,975.95, 높이 1,253.84 mm다.
- [선바이저](parts/openair-inside.png)와 [창 윗틀](parts/receiver-inside.png)이 눈에서 각각 123.18·127.13 mm로 가까웠다. [상단 단면](parts/stamp-angle.png)을 바꿔 가장 가까운 면까지 148.83 mm를 확보했다.
- B196·201·204의 원형 다섯 계기를 조립할 때 [옆 테두리](parts/clocks-five.png)가 숫자를 잘랐고 [윗면](parts/dome-brow.png)이 높은 눈금을 가렸다. [눈금과 봉제선](parts/leather-brow.png)을 분리했다. [핸들 안쪽에서](parts/helm-inside.png) 디지털 표시로 향하는 선 27개 중 6개가 걸려 핸들을 20 mm 낮췄다. [최종 위치](parts/ptm-rack.png)는 27개가 모두 통한다. 200 mph·9천 rpm까지 새긴 [계기](parts/ptm-five.png)에 아날로그 바늘과 km/h, 단수, 회전수, 주차 제동 및 구동 제어 표시를 연결했다.
- [콘솔](parts/ptm-center.png)에는 게임 차체 옆선이 고정 표시된다. [스톱워치](parts/ptm-chrono.png)는 시뮬레이션 시간에 맞춰 돈다. 온도·연료·유압은 장식이고 공조는 기능이 없다. [7단 무늬](parts/ptm-seven.png)에서 1·3·5단은 앞으로, 2·4·6단은 뒤로, 후진은 왼쪽 끝 앞으로 움직인다. [손](parts/ptm-glove.png)과 [페달](parts/ptm-footwell.png)은 변속과 부하, 제동에 맞춰 움직인다. 후진과 최대 조향은 압축 모델에서 확인했다.

## 하루나산 주행과 소리

M1 Max, 테스트 전용 Chrome 159 WebGPU, 1440 × 900, DPR 1, quality. 900 × 400 카드를 통해 진입했다. 개발용 보조 입력으로 경로의 70–83번째에서 가속을 놓고 104–117번째에 55% 제동했다. 변속 회전수는 전후 렌더 시점 값이다.

[MA.103 합성](../../../../../src/audio/motor/ma103.ts)은 양쪽 세 기통씩 1-6-2-4-3-5 순서로 120°마다 점화한다. 3,600 rpm에서 초당 180회다. 직분사음, 밸브와 부하 시 3,910–4,640 rpm에 걸쳐 달라지는 흡기 공명을 더했다. 3개씩 합치는 배기관 입구까지의 전달 시간은 3.62·3.31·3.08·3.71·3.42·3.16 ms로 가정했다. 뒤의 엔진은 z +1,463, 배기 4구 평균은 +2,077.5 mm에 두고 가까운 추적 시점에 맞춰 전달량을 조정했다.

테스트 브라우저의 `--mute-audio`와 Web Audio 출력 장치 `none`을 함께 사용했다. 사용자 설정과 마스터 0.65를 유지하고 음악을 뺀 리미터 직전의 48 kHz 스테레오 WAV로 음량과 피크를 측정했다. 192 kbps 파일을 디지털로 청취했다.

| 시각 | 장면과 변속 | 청취 |
| --- | --- | --- |
| 주간 · 408.8 m · 최고 135.0 km/h | [출발](noon-launch.png) · [운전석](noon-hands.png) · [두 손](noon-wheel.png) · [제동](noon-braking.png). 추적 1→2단 6,739→4,622, 2→3단 6,769→4,891 rpm | [17.109초](noon-drive.mp3) · −25.2 LUFS · −14.6 dBTP. 거친 낮은 떨림이 가늘고 높은 소리로 오르고 3.26초와 5.38초에 짧은 타격과 함께 음높이가 떨어진다. 7초 부근 짧은 바람 소리 뒤 실내에서 둥글게 들린다. 가속을 놓으면 작아지고 12.87초부터 마찰음이 두 번 두드러진 뒤 낮은 소리가 다시 오른다. |
| 심야 · 409.0 m · 최고 134.5 km/h | [2단](night-first.png) · [3단](night-eyes.png) · [날개](night-glass.png) · [제동](night-pedal.png) · [재가속](night-view.png). 운전석 1→2단 6,739→4,688, 2→3단 6,751→4,901 rpm | [18.901초](night-drive.mp3) · −26.4 LUFS · −14.7 dBTP. 실내의 부드러운 상승을 4.29초, 6.91초에 끊는 소리가 뚜렷하다. 9초경 추적에서 높은 마찰음과 거친 배음이 늘고 가속을 놓으면 낮은 떨림이 남는다. 13.55초부터 큰 타이어 소리 뒤 운전석에서 다시 부드러워진다. |

네 번 모두 손과 노브가 닿은 표본을 기록했다. 운전석 252개에서 속도·단수·회전수가 일치하고 795개에서 조향비 13.2를 유지했다. 충돌·이탈·녹음 누락은 없었다. 네 바퀴 접지, ESC 정지와 재개, R 복구 후 W 재출발 주간 3.7·심야 4.3 km/h를 확인했다. 주야 각 3건의 기존 UV 경고가 남았다. 압축 모델 및 소리·일반차 연결 테스트 11개와 TypeScript 두 구성, ESLint, Ruff를 확인했다.

## 남은 차이

[FH6 공식 PC 자료](../../78a/observations.md) FH-G·B와 대조하면 앞 범퍼 모서리 반사와 문 아래 곡률 변화, 안쪽 바퀴 폭이 단순하다. FH-D에 비해 시야 위의 검은 창틀이 두껍고 아래로 핸들이 잘리며 손목이 어둡다. FH-C07과 야간을 기준으로 가장 불리한 장면은 [심야 추적 제동](night-pedal.png)이다. 지붕 개방부와 은색 바, 올라간 날개, 양쪽 제동등은 읽히지만 뒤 유리 아래 수납부와 네 배기구 안은 어둠에 묻힌다. 가속을 오래 유지하면 고음이 단조롭고 강한 제동 마찰이 엔진을 덮는다.

#417 열 번째 내부 시연이다. 실주행 후진과 전 구간, 실차 음색 일치, FH6 실기 동급과 사용자 선호는 미확인이다.
