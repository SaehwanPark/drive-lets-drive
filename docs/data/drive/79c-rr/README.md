# 79C · 911 Heritage P9/V2 관측 원본

[결과와 한계](../../../phase79c-rr.md) · [후보 #472](https://github.com/SaehwanPark/drive-lets-drive/pull/472) · [SHA-256 목록](SHA256SUMS)

| 질문 | 자료 |
| --- | --- |
| 같은 질량중심에서 엔진 위치가 응답을 바꾸는가? | [정지·직선·방향 전환과 평면 헤어핀](fixed.json) |
| 하루나에서 같은 순간과 같은 거리의 차이는? | [P3·P9 RR, FR·MR·AWD 및 단일 변인 대조](hill.json) |
| 앞바퀴 각도까지 맞춰도 리프트 반응이 남는가? | [24틱 조향과 속력·요레이트](lock.json) |
| 정상 메뉴에서 페달과 실제 힘은 언제 바뀌는가? | [입력·체크포인트](rr_classic-game.json) · [진입](rr_classic-1975.jpg) · [탈출](rr_classic-1988.jpg) |

JSON은 추출기가 반올림한 숫자를 유지하고 들여쓰기를 정리했다. 추출물과 다시 파싱한 값의 일치를 검사했다. 두 장은 원본 JPEG다. 다른 차의 정상 주행은 [P7](../79c/README.md)과 [P8](../79c-awd/README.md)을 재사용했다.

## 실행 근거

로컬 Apple M1 Max, Node 26.15.1, 120 Hz, 무음. [하루나 내리막 v1](../../../../public/circuits/haruna.json) SHA-256은 `0accb401fe84c307ba5e195bd348a520cf87d3a4926cc67418f21ceaad8c95e5`다. `source`는 각 계측을 실행한 커밋이다. 정상 메뉴 계측 뒤 게임 소스·코스·에셋은 바뀌지 않았다.

| 구분 | 커밋 |
| --- | --- |
| 기존 P3/V1 964를 읽은 [v1.175.0](https://github.com/SaehwanPark/drive-lets-drive/tree/3facb092bd0c4d2fb86e5a7c34ee43ad0c29396f) | `3facb092bd0c4d2fb86e5a7c34ee43ad0c29396f` |
| P5 GC8로 [79A 입력](../../../../dev/mountain/frozen.ts) 복원 | `cb540df0020dd10975ad4e9978212a1b572897a5` |
| [안내 표 측정](../../../../dev/duel/road-limits.ts) | `96f4095fa2cdfa3e2759359d604aad2b443c9ccf` |
| [정상 메뉴](../../../../dev/mountain/phase79c/play.ts) | `93e1119ad3439c38f687d2ea2da067d91fc924a5` |
| [평면](../../../../dev/mountain/rr/fixed.ts)과 [하루나](../../../../dev/mountain/rr/hill.ts) | `4c20162946105456881a5f73d84e0f911689a2a0` |
| [실조향 대조](../../../../dev/mountain/rr/lock.ts) | `c5c2c2bb5d661548b8cfd7d4ed7c9c4835e770cf` |

- **정상 게임** · Playwright의 독립 Chrome 159.0.8154.113 컨텍스트에서 한글, 한낮, quality, WebGPU, 1440×900 DPR1, 추적 시점, 안내 켜기, Sport, 보조 100/100/100을 썼다. 타이틀 → 산길 → 차량 선택 → 출발로 진입했다. [패드 입력과 관측](../../../../dev/mountain/phase79c/observe.ts)은 개발용 Vite에서만 연결했다. [운전 계획](../../../../dev/mountain/phase79c/line.ts)은 게임패드 축·트리거를 요청한다. 사용자의 브라우저 프로필·저장과 연결하지 않았다.
- `inputSha256`은 출발부터 39,585번 물리 틱까지 [가속, 조향, 제동, 사이드브레이크, 변속 요청, 디지털 조향 여부] Float64 LE의 SHA-256이다. 파일에는 모든 입력 대신 지점·변속 표본 33개와 페달·단수 전환 7개를 보존했다. 이벤트 문턱은 .02다. `exit.lock`은 1970–1985번의 가장 큰 왼앞 조향, `exit.drive`는 1979번부터 뒤 순종력이 처음 양수가 된 순간이다. `windowStats`는 1889–2069번으로 한정한다. 화면은 `screens.before`와 `after` 사이에서 찍혔다. 촬영 호출과 물리 틱이 동기화돼 있지 않다.
- **고정 계측** · [공용 관측기](../../../../dev/mountain/awd/contact.ts)로 seed 731, 순정 Sport·기본 보조의 지형을 배치점부터 생성했다. `initial.pose`는 x·z, 회전, 선·각속도, 기어, 엔진 rpm, 조향 명령의 해시다. 세로 높이 `y`와 4,000 rpm 통일 전 `stagedRpm`을 따로 남겼다. `i`는 0부터 시작하며 행은 해당 입력 후다. `commands`는 사용한 [가속, 조향, 제동, 변속 요청] Float64 LE의 해시다. `liftInputs`는 i=158까지다. `lift`와 `exit`의 `history`는 분기 전까지의 입력과 자세·속도·바퀴 이력, `state`는 경계의 스냅샷과 구동·보조·하중·슬립·접지 상태의 해시다. Rapier 내부 전체의 해시는 아니다.
- `crossings`는 같은 코스 거리 s를 끼는 입력 직전 `a`와 직후 `b`, 선형 분율 `t`, 보간값 `at`를 담는다. 각 배열은 [코스 거리 m, 오른쪽 양수 횡위치 m, km/h, 요레이트 rad/s, 보조 후 조향 명령 rad]다. `missed`는 미도달 지점, `stats.edge`는 첫 비아스팔트 접지 틱이다. `stats.distance`는 수평 이동 거리다. 각 차의 주행거리와 코스 중심선 거리 s는 다를 수 있다.
- `raw`는 고정 시험의 네 입력이다. 게임에서는 앞 세 값이다. `steer`는 [평활 조향, 처리 후 명령, 왼앞, 오른앞]이고 뒤 세 값과 게임의 `actualSteer`는 rad다. `yaw`는 rad/s, `slip`은 차체 미끄럼각(°), `g`는 평활 종·횡가속도다. `moment`는 [접지점 임펄스, 별도 요 임펄스]로 계산한 수직축 모멘트 N·m다. `curvaturePerSteer`는 요레이트를 속력(m/s)과 앞바퀴 평균 각(rad)으로 나눈 값이다.
- `pedals`는 [엔진 부하, 가공 제동, 축별 가속 한도 중 최솟값], `flags`는 [ABS, TCS] 표시, `assists`는 [ABS 배율, TCS 배율, 역조향 rad]다. `coast`와 `service`는 각각 앞·뒤 엔진 저항과 서비스 제동 요구 N이다. `wheels` 또는 게임의 `contact`는 왼앞·오른앞·왼뒤·오른뒤 순으로 [하중 N, 요구 N·m, 순종력 N, 횡력 N, 요구 기반 슬립률, 슬립각 rad, 마찰 사용률]이다. 게임에서 `wheels`는 접지 바퀴 수다.
- `cap`은 바퀴별 마찰 한도 μFz, `spare`는 현재 횡력을 유지한다고 가정한 추가 종력 여유 `max(0, √max(0, cap²−Fy²)−abs(Fx))`다. `stats.excessN`은 마찰원 초과량, `residualNm`은 구동 요구 합계와 앞 배분의 최대 검산 잔차다. `lock.json`의 `trace`는 [i, 목표 각, 스틱, 왼앞, 오른앞, 속력, 요레이트, 별도 요 모멘트]다. 7자리 반올림으로 `maxError`가 0으로 보인다. 판정은 반올림 전 0.00001 rad 미만이다.

## 다시 운전하지 않고 대조하기

이 폴더에서 아래 명령으로 체크섬과 두 분기, 공통 입력과 화면을 검산할 수 있다.

```sh
shasum -a 256 -c SHA256SUMS
node --input-type=module <<'JS'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
const read = name => JSON.parse(readFileSync(name + '.json'))
const { reference, controls } = read('hill')
const [old, rr] = reference
for (const r of reference) {
  assert.equal(r.initial.pose, rr.initial.pose)
  assert.equal(r.commands, rr.commands)
  assert.equal(r.stats.ticks, 183)
  assert.equal(r.stats.light + r.stats.collisions + r.missed.length, 0)
  assert.equal(r.stats.edge, null)
  const x = r.samples.find(t => t.i === 170)
  console.log(r.car, r.revision.physics, x.wheels[2][2] + x.wheels[3][2], r.crossings.at(-1).at)
}
for (const r of controls) {
  const p = r.revision.physics === 3 ? old : rr
  assert.deepEqual(r.lift, p.lift)
  if (r.exit) assert.deepEqual(r.exit, p.exit)
  if (r.change === 'equalWidths') assert.equal(r.commands, p.commands)
  if (['free', 'noLiftYaw'].includes(r.change)) assert.equal(r.commands, p.liftInputs)
}
const lock = read('lock')
assert.deepEqual(lock.lift, rr.lift)
for (const r of lock.trials) {
  for (const [,a,,l,t] of r.trace) assert(Math.max(Math.abs(l-a),Math.abs(t-a)) < 1e-5)
  console.log(r.change, r.trace.at(-1))
}
const g = read('rr_classic-game')
for (const s of g.screens)
  assert.equal(createHash('sha256').update(readFileSync(s.name)).digest('hex'), s.sha256)
console.log(g.start.revision, g.rows.at(-1).index, g.windowStats)
JS
```

검수용 추출기 호출은 아래와 같다. 고정 시험은 먼저 `fixed.ts`와 `hill.ts`, 이어서 `hill.json`을 읽는 `lock.ts` 순이다. `P8`과 `P5`는 위 두 별도 소스 경로다. `play.ts`는 지정된 장비와 설정에서만 쓰며 기존 기록을 확인하는 데 다시 실행할 필요가 없다.

```sh
node --import tsx dev/mountain/rr/fixed.ts "$P8" "$P5"
node --import tsx dev/mountain/rr/hill.ts "$P8"
node --import tsx dev/mountain/rr/lock.ts "$P8"
node --import tsx dev/mountain/phase79c/play.ts rr_classic
```
