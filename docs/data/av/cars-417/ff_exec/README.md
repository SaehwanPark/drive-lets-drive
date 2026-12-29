# Center City Sedan · 1.154.0 · 유럽형 2003 CL9 2.4 Executive 6MT

[차량별 진행](../README.md) · [실차 시트](reference.md) · [출처 31건](sources.csv) · [촬영 위치](angles.json) · [접지와 실내 여유](clearance.json) · [주행 기록](passes.json) · [보존 해시](evidence.csv) · [PR #441](https://github.com/SaehwanPark/drive-lets-drive/pull/441)

![하루나산 메뉴에 표시된 Center City Sedan](sun-menu.png)

하루나산 → 다운힐 → 솔로 → 타임 어택 전 구간 → Center City Sedan (FF) → 주간 또는 심야를 선택한다. 주행 시작 후 W로 출발한다. 추적에서 V를 두 번 누르면 운전석으로 바뀐다. 관찰 범위는 출발선 직전부터 약 410 m다.

## 2003년형의 형태와 고정한 게임 사양

[실차 확인 0a628b59](https://github.com/SaehwanPark/drive-lets-drive/commit/0a628b5951a7a15a229df1e9a929344e281ff50c) → [외판과 가동부 7d242eb4](https://github.com/SaehwanPark/drive-lets-drive/commit/7d242eb4f6e56e0788ec0352df995da85792c35d) → [실내와 착좌 4fb9bfea](https://github.com/SaehwanPark/drive-lets-drive/commit/4fb9bfeaca2d8a42b88e06b36ef442e698a271e7) → [시야 교정과 초기 주행 8f7e6aa5](https://github.com/SaehwanPark/drive-lets-drive/commit/8f7e6aa521e2ee04891e4e7f75609d57e06e29d4) → [시야와 음색 수정 26def89c](https://github.com/SaehwanPark/drive-lets-drive/commit/26def89c5f0da890810d16bf166e5fe9bae65b6d). [저작 코드](../../../../../tools/av/saitama)와 [Blender 원본](../../../../../assets/source/cars/ff_exec/saitama/ff_exec.blend) `69429ba5`, [게임 GLB](../../../../../public/av/cars/ff_exec.glb) `649bde92`, [메뉴 카드](../../../../../public/av/cars/ff_exec.webp) `4789161a`을 연결했다. 메뉴와 주행이 같은 GLB를 사용한다.

![앞 사선에서 본 네 문과 그릴](parts/touring-gallery.png)

| 관찰 | 원본에서 고친 부분과 결과 |
| --- | --- |
| [앞](parts/touring-nose.png) · [뒤](parts/touring-end.png) · [옆](parts/touring-side.png) | A1과 K8의 유리 기점, 뒤 고정창 끝과 트렁크 꺾임을 축거 2,820 mm에 맞췄다. [첫 조립](parts/shell-side.png)에서 B필러 방향과 [선루프](parts/shell-sky.png) 경계를 보고 뒤쪽 창틀을 정돈했다. 4,760 × 1,880 × 1,507 mm, 거울 포함 폭 2,209 mm다. 공인 치수와 다르다. |
| [바퀴](parts/touring-rim.png) · [휠 안쪽 디스크](parts/touring-disc.png) | [처음](parts/mould-nut.png)에는 휘어지는 다섯 살이 너트를 침범했다. [소켓을 비웠다](parts/milled-nut.png). [앞바퀴 안쪽의 빈 공간](parts/press-steer.png)을 [휠하우스로 막고](parts/shield-steer.png) 타이어 반지름 340 mm, 앞 ±35°, 상하 ±40 mm에서 60가지 조합을 확인했다. 교차 0건이다. |
| [렌즈](parts/touring-lamp.png) · [뒤 사선](parts/touring-rear.png) | [앞 반사경이 늘어나던 안](parts/biarc-lamp.png)에서 광학부의 축을 외피와 분리했다. [잘린 번호판](parts/trunk-backPanel.png)은 [윗 경계](parts/touring-backPanel.png)를 열었다. [선반에 가린 정지등](parts/five-stop.png)도 [위로 옮겼다](parts/perch-stop.png). [하부](parts/undertray-pan.png)에서 K61의 좌우 [92 mm 끝관](parts/touring-outlet.png)까지 연결했다. |
| [움직이는 조수석 문](parts/touring-hinge.png) · [좌우 창틀](parts/touring-wingglass.png) | 전방 문과 뒤 문을 나눠 앞쪽 손잡이와 거울만 경첩에 연결했다. [가려진 미러 지시등](parts/continuity-doorMirror.png)은 [검은 띠 위의 세 점](parts/repeaters-doorMirror.png)으로 드러냈다. [문 안쪽 손잡이](parts/walnut-map.png)와 [스위치](parts/panel-map.png)를 시트에서 닿는 높이에 매립했다. |
| [앞좌석](parts/touring-pairs.png) · [뒷좌석](parts/touring-bench.png) | [좌석 주름](parts/leather-quilt.png), 뒤 선반과 다섯 머리받침을 따로 만들었다. K69의 공조기와 [화면](parts/headunit-face.png), K82의 [수동 부츠](parts/six-manual.png)를 선택했다. 시계, 공조 화면, 수온과 연료는 장식이다. |
| [시야](parts/touring-eye.png) · [계기](parts/touring-dials.png) | [그릴이 비친 틈과 손잡이](parts/moulding-eye.png)를 [분리](parts/axis-eye.png)했다. [림이 눈금을 덮고](parts/cl9-through.png) [휠을 당기면 더 가려졌다](parts/executive-through.png). 눈을 고정한 채 휠 중심을 눈보다 516 mm 앞으로 잡고 위쪽 투영에 맞춰 두 눈금을 줄였다. [기어창에 걸린 축](parts/sightline-through.png)까지 좁혀 [계기 세 창을 열었다](parts/touring-through.png). 눈과 가장 가까운 표면은 차양 안쪽 153.0 mm다. |
| [운전자](parts/touring-driver.png) · [손목](parts/touring-wrists.png) | [얇았던 신발](parts/pilot-heels.png)의 [발등](parts/wrists-heels.png)과 [네 손가락](parts/wrists-fingers.png)을 다듬었다. 조향비 14.4를 유지하고 오른손이 직선에서 변속을 준비한다. 레버는 실제 기어가 바뀐 뒤에만 중앙을 지난다. 후진은 5단 오른편이다. |

보관된 초기 모델의 추적 표식은 높이 1.65 m, 거리 7.143 m여서 현재 게임의 재출력 검사를 통과하지 못했다. [현재 가이드](../../../../../assets/source/cars/ff_exec/saitama/contract.json)는 #410의 0.780 m와 4.905 m로 다시 산출했다. 기존 원본, 좌측 운전석, 차축, 물리, 조작과 카메라 코드는 유지했다.


## 실제 메뉴와 하루나산

M1 Max의 별도 Chrome 159에서 WebGPU, 품질 설정, 1440 × 900, DPR 1 한 가지로 확인했다. `/?seed=71` → 실제 하루나산 화면에서 차를 선택하고 W로 출발했다. 일반 차량은 생성 시점에 이미 사양이 적용된다. 재설정을 기다리던 첫 기록 도구는 출발 전에 멈춰 생성 직후부터 읽도록 변경했다. 게임 내 스냅샷과 경과 시간은 그대로 읽었다. 개발용 주행 보조 입력으로 70–83 지점에서 가속을 떼고 104–117에서 55% 제동했다. V로 시점을 바꿨다.

| 시점 | 거리와 최고 속도 | 관찰 |
| --- | --- | --- |
| 8f7e6aa5 주간 | 410.5 m · 110.9 km/h | [평평한 천장 앞쪽과 유리 모서리](noon-hands.png)가 가장 부자연스러웠다. [접은 차광판](parts/touring-visor.png), 유리 위쪽 검은 띠와 [앞 기둥 아래 마감](parts/touring-seal.png)을 추가했다. |
| 26def89c 주간 | 410.8 m · 110.7 km/h | [출발](sun-launch.png) · [운전석](sun-hands.png) · [재가속](sun-wheel.png) · [제동](sun-braking.png). 전방 차선과 후방의 출발선이 두 거울에서 이어진다. 제동하면 바깥쪽 원형 등과 뒤 선반의 빨간 띠가 함께 밝아진다. |
| 26def89c 심야 | 409.3 m · 110.7 km/h | [2단](night-first.png) · [출발선 근처](night-eyes.png) · [미등](night-glass.png) · [제동](night-pedal.png) · [운전석 복귀](night-view.png). 뒤 유리 아래 실내와 번호판 옆의 작은 등은 어둡다. 뒤 선반 정지등과 범퍼 아래의 끝관 두 개는 구분된다. |

최종 주간에는 1→2단에서 5,779→3,761 rpm, 2→3단에서 5,773→4,099 rpm을 기록했다. 두 번 모두 오른손과 노브의 기준점 간격이 0까지 줄었다. 심야 운전석에서 두 변속을 다시 확인했다. 손가락별 접촉을 실측하지는 않았다. 주간 93개와 심야 229개 운전석 표본에서 속도, 회전수, 단수 표시가 게임 값과 일치했다. 조향각과 휠 회전도 일치했다.

주행 기록 중 네 바퀴 접지, 충돌 0건과 이탈 없음, ESC로 정지·재개, R 복구, W 재출발을 확인했다. 복구 직후의 속도 0과 접지 0에서 각각 4.0과 4.6 km/h, 네 바퀴 접지로 돌아왔다. 경주 전체 기록과 코너를 잇는 조향은 이번 범위에 들어가지 않는다.

## 가속과 변속, 두 배기 출구

[직렬 4기통 합성](../../../../../src/audio/motor/collector.ts)은 크랭크 반 바퀴마다 한 번씩 압력을 보낸다. 3,600 rpm에서 점화 주파수 120 Hz, 2,354 cc와 99 mm 행정은 차량을 고른 근거다. 앞쪽 분기관에 378 Hz와 709 Hz 공명을 주고 상단에서 짧은 관의 기여를 높였다. 뒤쪽은 두 소음기를 6.39 ms와 7.52 ms로 갈라 좌우 590 mm, 뒤쪽 2,263 mm에 있는 끝관의 중앙에서 합친다. 옆으로 갈라진 두 스피커를 따로 움직이지 않는다. [차음](../../../../../src/audio/motor/partition.ts)은 기존 세단의 앞쪽 3,150 Hz, 뒤쪽 760 Hz 기준을 지켰다. 주파수와 지연은 추정값이다.

독립된 테스트 브라우저만 음소거해 Web Audio에서 출력 장치 `none`과 48 kHz를 확인했다. 물리 스피커를 쓰지 않았다. 게임의 마스터 0.65를 유지하고 음악을 제외한 리미터 직전 스테레오 신호를 파일로 기록했다. 원본 WAV에 끊긴 구간이 없는지 확인하고 같은 시간 범위의 192 kbps MP3를 디지털로 청취했다. 아래 크기와 피크는 원본 기준이다.

| 파일 | 크기 · 피크 | 청취 결과 |
| --- | --- | --- |
| [수정 전 주간 21.419초](noon-drive.mp3) | −25.0 LUFS · −13.1 dBTP | 변속 충격에 비해 가속 중 일정한 저음이 너무 두드러졌다. 흡기 밸브가 닫힐 때의 짧은 소리와 압력 편차를 키웠다. 배기 난류에 섞인 저역은 다시 줄여 점화음과 나눴다. |
| [최종 주간 21.035초](sun-drive.mp3) | −26.5 LUFS · −14.1 dBTP | 출발 후 낮은 울림에 거친 흡기음이 섞인다. 4.731초와 8.211초에 짧은 충격 직후 음이 낮아지고 8.54초 보닛 전환 때 밝아진다. 실내에서 11.0–12.8초 가속을 놓으며 가늘어진다. 15.48–17.18초 제동에서 마찰음이 엔진을 덮는다. |
| [최종 심야 23.424초](night-drive.mp3) | −27.5 LUFS · −14.4 dBTP | 처음에는 낮은 떨림이 들리고 운전석에서 6.080초와 10.459초 두 번 음이 떨어진다. 10.82초 추적 전환 직후 거칠어진다. 12.78–14.19초 관성 주행 뒤 짧게 올라오고 16.26–18.02초 제동을 지나면서 실내의 낮은 울림으로 돌아온다. |

## 남은 차이

[FH6 PC 공개 화면](../../78a/observations.md)의 FH-G·B에서 도장 위 반사와 램프 속 깊이, FH-D에서 손과 노면의 경계, FH-C07과 야간 장면에서 유리와 차체 아래의 여유를 비교했다. 어두운 차체에서 긴 문 사이의 경계가 약하고 야간에는 검은 실내와 장갑이 가까운 톤으로 뭉친다. 운전석에서는 앞 기둥 밑과 차광판이 단단하게 각져 보인다. 고회전을 길게 유지하면 높은 음에 일정한 주기가 남는다. 실차 녹음 대조, FH6 실기와의 동등성, 사용자 직접 인수는 미확인이다.

압축 모델에서 기어창까지의 시선과 미러 방향, 조수석 문, 팔과 변속봉, 외곽과 음원 기준점, 48 kHz 점화음과 기존 일반차 연결까지 선별 검사 7개, TypeScript 두 구성과 Ruff·ESLint를 확인했다. 브라우저에는 진입당 기존 UV 경고 세 건이 남았다. #417 다섯 번째 차량의 내부 시연 기록이다.
