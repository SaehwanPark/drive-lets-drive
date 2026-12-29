# Fairmount Turbo · 1.158.0 · 미국형 2019 WRX STI 기본형 02

[차량별 진행](../README.md) · [사양과 추정](reference.md) · [실차 자료 64건](sources.csv) · [각도와 재료](angles.json) · [치수와 접지](clearance.json) · [두 주행](passes.json) · [근거 826건](evidence.csv) · [PR #445](https://github.com/SaehwanPark/drive-lets-drive/pull/445)

![하루나산 선택 화면](noon-menu.png)

하루나산 → 다운힐 → 솔로 → 타임 어택 전 구간 → Fairmount Turbo → 주간 또는 심야 → 주행 시작. W로 출발하고 V로 추적·보닛·운전석을 바꾼다. 출발 지점부터 약 410 m 구간의 기록이다.

[실차 3cef0065](https://github.com/SaehwanPark/drive-lets-drive/commit/3cef0065eea805a153ae86a41bc4d23f91959733) → [옆면과 바퀴 b2b6039c](https://github.com/SaehwanPark/drive-lets-drive/commit/b2b6039c97db25251f85af7696e3ac4e4ad58c23) → [외판 987e5f2e](https://github.com/SaehwanPark/drive-lets-drive/commit/987e5f2e8f6d01839f79c4ef5d3e941c289a8ac2) → [기계부 ecfff6fa](https://github.com/SaehwanPark/drive-lets-drive/commit/ecfff6fa0eb56da248770a1d6edfea0271e3c359) → [좌석 5d60e33f](https://github.com/SaehwanPark/drive-lets-drive/commit/5d60e33fab44fabac273146394937444e79ef332) → [운전석 3d269dc7](https://github.com/SaehwanPark/drive-lets-drive/commit/3d269dc78bbface01d8b0dae273ada1dba74224b) → [주간 bb865b82](https://github.com/SaehwanPark/drive-lets-drive/commit/bb865b8210beb36ede45624b15977521198fe71f) → [야간 df3447d6](https://github.com/SaehwanPark/drive-lets-drive/commit/df3447d6df6fef3d8a61db3850972e03b26ce4b2).

[제작 코드](../../../../../tools/av/gunma) · [Blender 원본](../../../../../assets/source/cars/awd_rally/gunma/awd_rally.blend) `c24c787b` · [GLB](../../../../../public/av/cars/awd_rally.glb) `5b0d9bef` · [선택 카드](../../../../../public/av/cars/awd_rally.webp) `b9379fe7`. 영문 설명의 차체 형식을 sedan으로 바로잡았다. 차색과 외곽, 저장, 입력, 카메라와 구동 설정은 유지했다.

## 흡입구에서 뒤 날개까지

![앞 사선](parts/oizumi-saloon.png)
![뒤 사선](parts/oizumi-aft.png)

| 관찰과 출력 | 조립 중에 고친 점 |
| --- | --- |
| B43–51 [정면](parts/oizumi-hub.png) · [안쪽](parts/oizumi-fork.png) | [너무 밝은 면](parts/drilled-face.png)을 어둡게 하고 [비스듬히 쏠린 살](parts/pitch-fork.png)을 교차시켰다. 5개 볼트, 10갈래에서 20개로 나뉘는 살과 형광색 캘리퍼, [천공판](parts/pitch-rotor.png)을 따로 조립했다. |
| B12·17·39 [옆선](parts/oizumi-side.png) · [위](parts/oizumi-sun.png) · [도어](parts/oizumi-whole.png) | [희미한 경계](parts/pressed-press.png)에 앞 펜더 뒤의 좁은 통풍구, 뒷문 끝선과 [손잡이](parts/shoulders-shut.png)를 넣었다. [삼각형에 가까웠던 고정창](parts/steel-side.png)의 분할 위치를 옮겼다. 오른쪽 앞문을 열면 [안감과 손잡이](parts/oizumi-passenger.png), 창과 [거울](parts/oizumi-housing.png)이 따라간다. 뒤쪽은 고정이다. |
| B10·11·19·29 [정면](parts/oizumi-front.png) · [투사 렌즈](parts/oizumi-optic.png) · [점등](parts/oizumi-beam.png) | [흡입구](parts/scoop-intake.png)의 윗모서리를 닫고 [지나치게 밝은 코어](parts/ota-intake.png)를 [깊숙이 배치](parts/oizumi-intake.png)했다. [아래 그릴](parts/ota-front.png)은 가로대를 하나로 줄이고 앞끝 11.5 mm 돌출, [앞 범퍼 모서리의 틈](parts/chin-lock.png)과 폭 4 mm 초과를 고쳤다. |
| B3–6·13·16·20–24 [날개 지지대](parts/oizumi-tower.png) · [후미등](parts/oizumi-unlit.png) · [뒤](parts/otastop-back.png) | [트렁크](parts/span-boot.png)와 분리된 날개의 굴곡을 만들고 [뒤 기둥이 문에 겹치는 부분](parts/brake-hip.png)을 걷어냈다. [하부 도장면과 밝은 출구](parts/lower-pipe.png)를 다듬어 [네 개의 90 mm 끝단](parts/oizumi-pipe.png)을 어둡게 했다. 안쪽 끝단이 바깥보다 34 mm 더 뒤에 있다. |
| B108·111·115·118·120·126 [수평대향 엔진](parts/oizumi-valve.png) · [변속기](parts/oizumi-undercut.png) · [뒤 배관](parts/oizumi-tunnel.png) | 앞바퀴와 닿은 초기 지지부 32건을 고쳤다. 최종 [좌우 최대 35°](parts/oizumi-lock.png)와 상하 40 mm를 포함한 60조건에서 바퀴 간섭 0건이다. 길이 4,400, 거울 제외 폭 1,880, 축거 2,640, 바퀴 반지름 340 mm다. |

## 다섯 자리와 운전석

![좌석과 계기](parts/oizumi-station.png)
![운전석에서 보는 하늘색 보닛](parts/oizumi-actual.png)

- B52–92. [앞좌석](parts/oizumi-frontPair.png) 뒤 [뜬 주머니](parts/cloth-pocket.png)를 [등판에 붙였다](parts/bench-pocket.png). [뒤 시트](parts/bench-bench.png)의 붉은 면과 어깨 받침을 분리하고 [세 헤드레스트와 바깥 안전띠](parts/oizumi-bench.png)를 놓았다. [거울 뒤로 새던 검은 면](parts/silver-housing.png)을 [하우징 안으로 넣었다](parts/cloth-housing.png). 거울을 포함한 폭은 2,223 mm다.
- B58. [처음](parts/cluster-faceplate.png)에는 안쪽 km/h 글자가 겹쳤고 대시보드가 앞유리를 최대 78.4 mm 뚫었다. 계기 위치를 124 mm 옮기고 [가장자리에 남은 조각](parts/shield-shroud.png)을 [정리했다](parts/radio-shroud.png). [열쇠](parts/cast-ignition.png)도 [키 실린더에 끼웠다](parts/pilot-ignition.png). [회전계를 가린 윗덮개](parts/thumb-gaze.png)를 낮춰 최종 [시야](parts/oizumi-viewglass.png)에서 속도·단수·회전수 쪽 광선 27개가 통한다. 눈에 가장 가까운 천장까지 145.4 mm다.
- [알루미늄 페달](parts/oizumi-aluminium.png), [아래가 굽지 않은 휠](parts/oizumi-cuffs.png)과 [짧은 레버](parts/oizumi-lever.png)를 쓴다. [몸에 파묻힌 벨트](parts/sash-lap.png)를 [가슴과 허리 위로 옮겼다](parts/oizumi-stripe.png). [운전자 동작](../../../../../src/renderer/gunma-driver.ts)은 작은 조향각에서 회전수 기울기로 오른손을 준비하고 중립을 거쳐 164 ms에 전진 단수를 바꾼다. 후진은 66 ms 동안 링을 8 mm 올리고 6단 오른쪽 뒤로 보낸다. 6,700 rpm에서 변속 표시등이 켜진다. [상단 과급계](parts/oizumi-panel.png)는 부하와 엔진 회전수로 추정한다.

## 게임에서의 주행과 소리

M1 Max, 테스트 전용 Chrome 159 WebGPU, 1440 × 900, DPR 1, quality. 900 × 400 카드에서 진입했다. 개발용 보조 입력으로 70–83번째에 가속을 놓고 104–117번째에 55% 제동했다. 변속 회전수는 전후 렌더 시점 값이다.

[EJ257 합성](../../../../../src/audio/motor/ej257.ts)은 오른쪽 두 번, 왼쪽 두 번 1-3-2-4 순서로 180°마다 점화한다. 반대편 관이 엔진 아래를 지나는 길이를 고려해 도착 지연을 각각 8.48·8.22·10.42·10.13 ms로 추정했다. 3,600 rpm에서 초당 120회의 맥동과 함께 뒤의 90·150 Hz 성분을 확인했다. 엔진은 z −1,545 mm, 네 배기구 소리의 평균 위치는 +2,135 mm다. 추적 시점과의 거리에 따라 전달량을 맞췄다.

`--mute-audio`와 Web Audio 출력 장치 `none`으로 물리 스피커 출력을 차단했다. 사용자 설정과 게임 마스터 0.65를 유지하고 음악을 뺀 리미터 직전의 48 kHz 스테레오 WAV에서 음량과 피크를 측정했다. 아래 디지털 청취에는 192 kbps 파일을 사용했다.

| 시각 | 화면과 변속 | 녹음과 청취 |
| --- | --- | --- |
| 주간 bb865b82 · 410.0 m · 최고 142.1 km/h | [출발](noon-launch.png) · [오른손 이동](noon-hands.png) · [두 손](noon-wheel.png) · [제동](noon-braking.png). 추적 1→2단 6,710→4,851, 2→3단 6,674→4,844, 운전석 3→4단 6,736→5,135 rpm | [16.171초](noon-drive.mp3) · −27.3 LUFS · −13.9 dBTP. 처음 낮은 떨림에서 소리가 오르고, 2.42초와 3.95초에 짧은 타격과 함께 음높이가 내려간다. 운전석 전환 직전 바람 소리가 짧게 튄다. 8.05초에 세 번째 타격과 음 하강, 이어 가속을 놓은 뒤 약해진 일정한 저음이 남고 12.20초부터 타이어 마찰이 엔진을 덮는다. 이후 낮은 떨림이 다시 커진다. |
| 심야 df3447d6 · 408.2 m · 최고 142.0 km/h | [2단](night-first.png) · [3단](night-eyes.png) · [날개 아래](night-glass.png) · [제동](night-pedal.png) · [재가속](night-view.png). 운전석 1→2단 6,597→4,830, 2→3단 6,728→4,859, 추적 3→4단 6,728→5,133 rpm | [18.091초](night-drive.mp3) · −28.8 LUFS · −13.4 dBTP. 낮게 떨다가 실내에서 부드럽게 오르며 3.32초와 5.38초 짧은 타격 뒤 음높이가 꺾인다. 추적으로 나오면 높은 잡음이 커지고 9.90초 변속 직후 소리가 얇아진다. 12.86초부터 강한 제동 마찰음이 지나고 실내의 둥근 저음으로 돌아온다. |

두 주행에서 여섯 번 모두 손과 노브가 닿은 표본을 기록했다. 운전석 220개에서 속도·단수·회전수가 일치하고 전체 673개에서 조향비 12.1이 유지됐다. 충돌·이탈·녹음 누락은 없었다. 네 바퀴 접지, ESC 정지·재개와 R 복구 후 W 재출발 각 4.2 km/h를 확인했다. 후진은 압축 모델의 레버 동작을 확인했다. 실주행 후진과 전 구간은 미확인이다.

### 주간에서 발견한 제동등 오류

주간에 제동 렌즈는 켜졌으나 주변 산란을 붙일 대상이 없어 `Object3D.add` 오류가 한 건 발생했다. 좌우 위쪽 등 두 개의 이름을 기존 인식 규칙에 맞춰 `OuterStopL/R`로 바꿨다. [수정 전후 압축 모델 비교](lamps.json)에서 1,952개 노드의 이름을 대응시킨 뒤 부모, 위치와 자세, 재질 이름, 복원한 정점과 인덱스의 차이는 없었다. 재질 61개, 산란 대상은 0개에서 2개가 됐다. [점등](parts/otastop-rearLights.png)과 심야 제동에서 양쪽 산란과 중앙 보조등을 확인했고 오류는 재발하지 않았다. 주간 기록은 수정 전 것이다. 기존 UV 경고는 주야 각 3건 남았다.

## 남은 차이

[FH6 공식 PC 자료](../../78a/observations.md) FH-G·B에 비해 앞문에서 뒷문으로 넘어가는 반사와 휠 살의 깊이가 단순하다. FH-D와 비교하면 밤에도 회전계와 과급계는 분리되나 왼쪽 기둥이 넓고 검은 옷과 손목 경계가 어둡다. FH-C07과 야간을 기준으로 가장 불리한 장면은 심야 추적 제동이다. 양쪽 제동등과 날개 아래 가는 중앙등은 보이지만 유리 속의 붉은 띠와 차 밑 네 배기구 안쪽이 묻힌다. 오래 가속하면 고음이 일정해 합성한 느낌이 남고 제동 마찰음이 엔진을 덮는다.

압축 모델과 소리·일반차 연결 11개 테스트, TypeScript 두 구성, Ruff와 ESLint를 확인하고 제동등 인식 회귀 테스트 1개를 추가로 실행했다. #417 아홉 번째 내부 시연이다. 실차와의 음색 일치, FH6 실기 동급과 사용자 선호는 미확인이다.
