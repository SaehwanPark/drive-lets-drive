# 79C · 세 차의 검수 자료

[주행 결과와 해석](../../../phase79c-ff-fr-mr.md) · [#462](https://github.com/SaehwanPark/drive-lets-drive/issues/462) · [파일별 SHA-256](SHA256SUMS)

| 차 | 구판과 후보의 같은 입력 | 정상 메뉴·입력·체크포인트 | 헤어핀 진입 | 탈출 |
| --- | --- | --- | --- | --- |
| EG6 · FF | [고정](ff_compact.json) | [게임](ff_compact-game.json) | [1975](ff_compact-1975.jpg) | [1988](ff_compact-1988.jpg) |
| AE86 · FR | [고정](ae86.json) | [게임](ae86-game.json) | [1975](ae86-1975.jpg) | [1988](ae86-1988.jpg) |
| NA1 · MR | [고정](nsx.json) | [게임](nsx-game.json) | [1975](nsx-1975.jpg) | [1988](nsx-1988.jpg) |

## 무엇을 관측했나

- 모든 실행은 로컬 Apple M1 Max에서 무음으로 진행했다. [고정 계측](../../../../dev/mountain/phase79c/fixed.ts)은 Node 26.15.1, 120 Hz, seed 731이다. 비교 기준은 `15ffb65a8018fa315fef2ce4ad9d3e06e8ce068d`다. 각 파일의 `source`는 실행한 코드의 커밋이다. EG6 계측기를 처음 커밋한 시점은 `9c2269797e709e49427625491de0a3b7f9c37c25`이며, EG6를 실행할 때 게임 소스는 그 부모 커밋이다. 계측기에서 공통 입력과 표본 추출을 이후 [분리](../../../../dev/mountain/phase79c/measure.ts)했다.
- [접지 초기화 대조](ground.json)는 [79A의 같은 평면 헤어핀](../../../../dev/mountain/hairpin.ts)에서 지형을 처음부터 배치점 110에 생성했다. `edge`는 최초 비아스팔트 접지의 [i, s, 횡위치, 휠 번호], `missed`는 못 간 위치다. `contact`는 접점에 적용한 임펄스의 월드 Y축 모멘트 합에 120을 곱한 값이고 `direct`는 별도 요 보정의 같은 축 성분이다. 단위는 N·m다. `excess`는 접지력 크기에서 해당 표면의 바퀴별 한도를 뺀 양의 잔차 중 최댓값(N)이다.
- [단일 변수 대조](effects.json)는 [계측 코드](../../../../dev/mountain/phase79c/effects.ts)의 설치 질량·평형과 직선 제동, S자와 하루나 분기다. `hill`의 각 행은 후보의 `against` 입력에 해당하는 post(194)와 짝을 이룬다. post(134)의 기록 해시 `pre`가 원래 후보와 일치해야 처치를 시작한다. 대조 변경은 실험용 복제본에서만 수행했다.
- [게임 진입](../../../../dev/mountain/phase79c/play.ts)은 격리된 Chrome 프로필에 기본 설정과 음소거·한국어·quality만 넣고 타이틀 → 산길 → 차량 → 출발 버튼을 사용했다. `start`에 판본, 방향, 한낮, 출발점 10, Sport, 보조 100/100/100, WebGPU와 실제 캔버스를 담았다. `assets`는 응답한 차량 GLB 경로이며 차를 고르기 전 기본 차도 포함될 수 있다. Chrome 경고와 오류는 원문대로 남겼다.
- [입력과 관측](../../../../dev/mountain/phase79c/observe.ts)은 로컬 Vite의 개발용 변환으로만 삽입한다. [운전기](../../../../dev/mountain/phase79c/line.ts)는 1875번까지 기존 드라이버로 접근한 뒤 같은 조향 계산을 사용하면서 차마다 목표 궤적·속도·페달 상한·리프트 구간을 바꾼다. 표준 패드의 스틱과 트리거를 제공하고 실제 입력 어댑터를 거친 값을 `run.tick` 직후 읽었다. 게임의 시간, 좌표, 노면, 안내와 차의 상태를 바꾸지 않았다. 각 차를 2069번까지 한 번만 주행했다.

## 기록 읽는 법

- `before`와 `after`의 `entry`는 [동결 입력](../../../../dev/mountain/frozen.ts)이다. `crossings`는 [s m, 오른쪽 양수 횡위치 m, 속도 km/h]의 선형 보간값이다. `pose`는 x·z, 회전, 선속도·각속도, 기어, rpm, 조향 명령의 해시다. 차마다 다른 스프링 평형 높이 `y`는 별도로 기록했다. `stagedRpm`은 실험에서 4,000 rpm으로 통일하기 전 값이다. `commands`는 실제 실행한 입력까지만 계산한다. 충돌 또는 종점 때문에 틱 수가 다르면 달라진다.
- `i`는 0부터 센 입력 번호이고 표본은 해당 틱 **이후**다. `tick`은 정상 게임의 물리 틱이다. `raw`는 [가속, 조향, 제동], `pedals`는 [가공된 엔진 부하, 가공된 제동, 접지 기준 가속 한도], `assists`는 [ABS 배율, TCS 배율, 역조향 rad]다. `coast`와 `service`는 각각 엔진 저항·서비스 제동의 앞/뒤 축별 요구 크기 N이다. `g`는 하중 이동 계산의 종·횡 가속도(g)다.
- `steer`는 [평활된 조향, 보조 후 명령, 왼앞, 오른앞]으로 뒤 세 값은 rad다. 게임 `actualSteer`는 왼앞 rad다. `yaw`는 rad/s, `curvaturePerSteer`는 요레이트를 속도(m/s)와 앞바퀴 평균 실조향(rad)으로 나눈 값이다. `slip`은 차체 미끄럼각(°)이다. `wheels`(고정)와 `contact`(게임)는 왼앞·오른앞·왼뒤·오른뒤 순서로 각 [수직하중 N, 구동 요구 N·m, 전달 종력 N, 전달 횡력 N, 요구 기반 슬립률, 슬립각 rad, 마찰 사용률]이다. 게임의 `wheels`는 접지 휠 수다.
- `rows`는 지정 지점을 처음 지나는 틱과 중간 변속이다. `events`는 1952–2002번에서 가속·제동·타력의 구분(문턱 .02)이나 기어가 바뀐 틱이다. `windowStats`의 `lightTicks`는 네 바퀴가 모두 닿지 않은 틱의 수, `yawReversals`는 1889–2069번에서 |요레이트| > .1 rad/s인 표본의 부호 전환 횟수다. `screens`의 `before`와 `after`는 화면 요청 전후의 범위다. 촬영 중에도 주행이 계속돼 이미지가 한 틱과 정확히 대응하지 않는다.
- `inputSha256`은 첫 주행 틱부터 2069번 도달까지 [가속, 조향, 제동, 사이드브레이크, 변속 요청, 디지털 조향 여부] 전부의 Float64 LE 해시다. 고정 테이프 해시는 [가속, 조향, 제동]만 사용한다. 해시는 반올림 전에 계산했다. 전체 패드 스트림은 보관하지 않았다. JSON은 계측기가 내보낸 수치 정밀도를 유지하고 들여쓰기만 바꿨다. JPG는 캡처한 원본이다.

## 검수와 재현

추가 주행 없이 이 폴더에서 `shasum -a 256 -c SHA256SUMS`로 파일을 검사한다. 아래는 필요할 때 같은 M1 Max와 고정한 로컬 기준 트리에서 한 조건을 재현하는 명령이다. 저장소 루트에서 실행한다. `effects.ts`의 입력은 보관된 세 고정 파일이다.

```sh
export TSX_DISABLE_CACHE=1
node --import tsx dev/mountain/phase79c/fixed.ts ../drive-lets-drive-462-base ff_compact
node --import tsx dev/mountain/phase79c/ground.ts ../drive-lets-drive-462-base
node --import tsx dev/mountain/phase79c/effects.ts docs/data/drive/79c
node --import tsx dev/mountain/phase79c/play.ts ff_compact
```

고정 입력에는 위 기준 커밋의 깨끗한 작업 트리와 동일한 의존성이 필요하다. 정상 게임은 브라우저에서 입력을 읽는 시점과 촬영 시점에 따라 표본이 달라질 수 있다. 여기서 보관한 화면과 체크포인트가 해당 실행의 근거다.
