# 79A · 같은 입력과 같은 상태의 차이

[#460](https://github.com/SaehwanPark/drive-lets-drive/issues/460) · [물리 변경 전 계약](phase79a-contract.md) · [79A 원표](phase79a-audit.md#직접-계측한-최소-기준선) · [고정 소스 v1.171.0](https://github.com/SaehwanPark/drive-lets-drive/tree/e4fe7ba0cdff1bcf9c4806c35af93a8d022abe5f) · 2026-12-30 UTC

**두 차의 출구 횡위치 차이 1.344 m를 AYC의 효과로 읽을 수 없다.** 가속 직전부터 횡위치가 1.164 m 다르다. Evo 한 대에서 진입 이력을 맞추고 가속 때부터 현행 뒤 토크 재배분만 제외하면, 같은 출구 지점의 횡위치 변화는 약 0.7 mm이고 50 m 뒤에도 약 3.1 cm다. 다른 진입·노면이나 실차의 제어 효과, 사람이 느끼는 크기는 미확인이다.

## 비교 설계와 시간 기준

M1 Max, Node 26.15.1, `node --import tsx --input-type=module` 표준 입력, 단일 스레드 Rapier 120 Hz, 무음. [bench](../dev/mountain/bench.ts) 스포츠 물리 5·차량 사양 각 1, 순정 Sport·기본 보조 100/100/100·seed 731·아스팔트, 기본 `wide=true`로 각 점의 좌우 폭 12 m, 별도 날씨 없음. [원 루프](../dev/mountain/evo6.ts#L25)의 `sign=+1`과 `metres=8`만 선택했다. 영구 파일, 차량 ID나 프리셋을 바꾸지 않았다.

1. [합성 헤어핀](../dev/mountain/hairpin.ts)은 평면 반경 60/π m다. [첫 게이트 20 m 차감](../src/shared/circuit/track.ts#L131) 후 **점 110/120/150/172/180 = s 90/100/130/152/160 m**다. `stage(34,110)`은 점 번호로 배치한다. [TrackPosition](../src/shared/circuit/track.ts#L210)의 횡위치 y는 진행 방향 오른쪽이 양수다. 월드 높이와 구분한다.
2. GC8만 [CircuitDriver.roll](../src/core/competition/driver.ts#L105)로 34/3.6 m/s를 추종해 `step` 전 s와 원시 입력을 복사한다. s≥170 직전까지 998개다. 가속·조향·제동 순 연속 Float64 LE의 SHA-256은 `1c65d9af1bcd43392e97a09dde454b1c8a849f642ad42b00310c232c803597ae`다. 아날로그 입력, 수동 변속·사이드브레이크 없음. `bench.drive(가속, 조향, 제동)`과 `makeInput(가속, 제동, 조향, 0, false)`의 순서가 다르다.
3. 각 회차는 새 bench다. i는 0부터 세며 `pre(i)`에서 입력을 정하고 `post(i)`에서 스냅샷을 복사한다. 첫 .85 가속 입력을 K라 하면 `pre(K) = post(K−1)`, 입력 후 100 ms는 **post(K+11)**이다. 원표의 772→784는 두 post 사이의 100 ms다. 원표와의 대조는 표본 그대로, 고정 거리 비교는 s를 사이에 둔 두 post에서 y와 속도만 선형 보간한다. 보간값을 입력이나 물리 초기화에 쓰지 않는다.

| 실험 | 바꾼 것 | 고정한 것과 한계 |
| --- | --- | --- |
| T · 같은 틱 | GC8 / Evo VI | 둘 다 GC8 기준 K=772. 그때부터 가속 .85, 제동 0. 조향은 원 테이프의 같은 i, 소진 뒤 0. 차 전체의 차이를 관측 |
| P · 같은 위치 기준 | 각 차가 처음 `pre.s ≥ 152`일 때만 페달 전환 | GC8은 T와 동일하여 재사용. Evo는 K=777, 5틱 늦다. 조향을 되감지 않는다. 위치 문턱만 맞으며 속도·자세·실조향은 남는다 |
| P− · Evo 단독 개입 | P의 K부터 [vectorRear](../src/physics/drivetrain.ts#L229) 호출만 생략 | 같은 Evo, 같은 사전 시퀀스와 모든 후속 입력, 50:50 센터·기어·하중·타이어·보조 그대로. 뒤 좌우 균등이 기준이다. 변화한 피드백은 결과에 포함 |

## T · 79A 표 대조

| 측정 위치와 단위 | gc8 | evo6 |
| --- | ---: | ---: |
| s≥130 / ≥150 첫 속도 km/h | 34.143 / 34.144 | 32.985 / 32.476 |
| **pre(772)** s / y m | 152.04951 / −.37016 | 151.63129 / −1.53392 |
| 같은 때 km/h / 방위 rad / 요레이트 rad/s | 34.143 / 2.68443 / .50424 | 32.439 / 2.69065 / .50696 |
| post(772) s m / 1단 rpm / 왼앞 실조향 rad | 152.129 / 4163 / .13765 | 151.707 / 3418 / .14371 |
| post(772)→post(784) 요레이트 rad/s | .5112→.5279 | .5124→.5141 |
| 같은 두 표본 앞축 타이어 하중 N, 각 바퀴 반올림 후 합 | 7324→6272 | 8213→6855 |
| K 이후 뒤 우−좌 요구 토크 절댓값 최대 Nm / 역조향 절댓값 최대 rad | 0 / 0 | 36.37 / 0 |
| 추종기와 다음 원시 조향 차 절댓값 최대 | .311 | .254 |
| 마지막 s≤160 / 첫 s≥210의 y m | +.084 / +1.384 | −1.260 / +.018 |
| 첫 s≥180 / ≥210 km/h | 75.04 / 95.91 | 74.29 / 94.38 |

원표와 표시 정밀도에서 일치했다. 가속 직전 s 차이는 **.41822 m**, 한 틱 뒤는 **.42233 m**다. 원표 출구 표본은 각각 s=159.96654와 159.90241 m다. 정확히 160 m에서 보간하면 차이는 1.33925 m로 바뀐다. K부터 별도의 `CircuitDriver(track,731)`가 post에서 현재 속력으로 제시한 조향과 테이프 다음 틱의 차이를 기록했다. 제시된 수정량은 입력에 더하지 않았다.

### 원시 입력에서 접지까지

양쪽 모두 i=772에 원시 가속·조향·제동 `.85 / .282556 / 0`을 넣었다. post(772)의 평활 조향은 .282994다. 속도 감응 후 실조향이 갈린다. 뒤 좌우에 **같은 토크**를 요구한 GC8에서도 우−좌 종력은 **+1264.17 N**이다. 좌우 종력 차이만으로 벡터링 유무를 역추정할 수 없다.

| 입력 후 100 ms, post(783) | gc8 | evo6 |
| --- | ---: | ---: |
| 왼앞 실조향 rad / 요레이트 rad/s / 요레이트÷속력 m⁻¹ | .12621 / .52924 / .05150 | .13393 / .51621 / .05304 |
| 평활 종·횡 가속 g / 차체 슬립각 ° | +.486·−.504 / −2.560 | +.437·−.481 / −3.038 |
| 앞·뒤 요구 Nm / 타이어 하중 N | 1791·1791 / 6310·6088 | 1692·1692 / 6937·6412 |
| 앞·뒤 종력 N / 횡력 N | 5146·4977 / −2782·−2921 | 5207·4893 / −3038·−2694 |
| 왼앞·오른앞·왼뒤·오른뒤 슬립각 rad | .0240·.0315·.0338·.0313 | .0225·.0311·.0284·.0262 |
| 같은 순서의 요구 기반 슬립률 | .120·.081·.120·.084 | .120·.066·.120·.069 |

위 하중은 원값 합산 뒤 반올림했다. 축별 힘은 바퀴 좌표계 성분 합으로, 차체 순가속력과 다르다. [바퀴별 요구](../src/physics/vehicle-rig.ts#L1067)와 [마찰 한계·제동·구름저항을 거친 최종 힘](../src/physics/vehicle-rig.ts#L1291)을 같은 단계로 보지 않는다. 요레이트÷속력은 차체가 미끄러질 때 경로 곡률의 근사다. 같은 속도를 전제하지 않고 실조향과 함께 본다.

## P와 P− · 같은 Evo에서 분리한 효과

GC8과 Evo의 P는 s=152 m에서 보간해도 y가 −.37016 / −1.54930 m이고 속도는 34.143 / 32.431 km/h다. 이 비교로 차동 효과를 분리할 수 없다. **원인 대조는 Evo의 두 회차 사이에만** 적용했다.

- Evo P와 P−의 pre(777)은 s=152.08708 m, y=−1.55041 m, 속도 32.43036 km/h, 방위 2.71179 rad, 요레이트 .50651 rad/s, 차체 슬립 −3.30357°, 실조향 .14348 rad, 1단 3416.75 rpm이었다. 네 바퀴가 닿아 있었다. T와 P 모두 K 이전 뒤 우−좌 요구 차의 절댓값 최대는 0 Nm였다. 같은 틱에 같은 입력 `.85 / .281358 / 0`을 넣었다.
- 두 회차에서 i=0…776의 입력·자세·속도·바퀴 이력과 전환 직전 스냅샷·필터·구동·하중 상태의 해시가 각각 일치했다. 아래는 재현한 경계다. 전체 Rapier 내부 메모리를 복제하거나 비교하지 않았다. 비교 전 차이가 하나라도 있으면 단독 효과 판정을 중단한다.
- P−는 Node 프로세스 안에서 [리그의 import](../src/physics/vehicle-rig.ts#L986)에만 `node:module.registerHooks`의 resolve로 `./drivetrain` 재수출 모듈을 연결했다. 원 함수는 `i<K`일 때 호출하고 이후 호출 369건을 생략했다. P는 항상 원본을 호출한다. 생략 횟수에는 원 함수가 스스로 조기 반환할 경우도 포함된다.

| 보간한 횡위치 m | T GC8 = P GC8 | T Evo | P Evo | P− Evo | P − P− |
| --- | ---: | ---: | ---: | ---: | ---: |
| 출구 160 m | +.08948 | −1.24977 | −1.29060 | −1.28987 | −.00072 |
| 출구 +20 m | +1.21564 | −.19654 | −.33143 | −.31872 | −.01272 |
| 출구 +50 m | +1.38329 | +.01689 | −.19571 | −.16447 | −.03124 |

차이는 반올림 전 원값에서 뺐다. 같은 순서로 s=160 속도는 52.450 / 50.016 / 49.359 / 49.357 km/h다.

**가장 큰 반례**는 Evo만으로도 페달 전환을 5틱 늦추면 210 m의 y가 −.21261 m 변해 중앙선 반대편으로 넘어간다는 점이다. 같은 구간에서 재배분을 제외했을 때보다 크다. 서로 다른 기준에서 얻은 두 차이를 더하거나 1.344 m 중 기여율로 환산하지 않는다.

| 첫 개입 틱 post(777) | P | P− |
| --- | ---: | ---: |
| 앞·뒤 요구 합 Nm | 1698.735·1698.735 | 1698.735·1698.735 |
| 뒤 우−좌 요구 Nm | +26.329 | 0 |
| 뒤 우−좌 종력 N / 뒤 종력 합 N | +940.797 / 4396.472 | +899.288 / 4354.963 |
| 요레이트 rad/s | .511676 | .511567 |
| 100 ms 후 post(788) 요레이트 rad/s | .511877 | .511976 |

독립 계산으로 부호와 규모를 대조했다. 단순 요구 차이÷반지름은 `26.329 / .31715 ≈ 83.02 N`이지만 실제 뒤 종력 차이의 변화는 +41.51 N이다. 첫 틱에 앞 종력과 뒤 횡력 합은 두 회차에서 같았다. [현행 평균 윤거](../src/shared/mountain-cars.ts#L245) 1.5075 m와 [상자 관성](../src/physics/vehicle-rig.ts#L2611) 2374.63 kg·m²를 쓰면 평면 추정 `ΔM ≈ 41.51 × 1.5075 / 2 = +31.29 Nm`, `Δr ≈ ΔM / (120 I) = +.000110 rad/s`다. 관측 +.000109와 가깝다. 100 ms에는 차이가 −.000098로 역전되고 공통 틱에서 절댓값 최대는 i=859의 .001242 rad/s다. 단일 틱의 일치로 지속적인 선회 우위나 실제 제어 지도를 입증할 수 없다.

<details>
<summary>같은 상태인지 확인한 순서와 재현 값</summary>

`r = sim.rig`의 필드는 이 소스에서만 읽은 개발용 내부값이다. i별로 `u = [throttle, steer, brake]`라 하고 각 post의 `JSON.stringify([u,v.position,v.rotation,v.linearVelocity,v.angularVelocity,v.wheels])`를 순서대로 구분자 없이 UTF-8로 누적했다. SHA-256은 `c0f48e8d304c0a69b36cb398044debf5a7c007ce85997dae17b9d001fea0d0ff`였다. pre(777)의 아래 순서 JSON 한 건은 `488eb88148d039cea03e177b52c6343d83fb98e5be9d95478ff868063a49d4ff`였다.

동결 소스 루트에서 `node --import tsx --input-type=module`의 표준 입력으로 쓰는 예다. 위 계측에서 거리별 y·속력 대조를 추렸다. 원 계측을 반복하지 않고 이 발췌본은 구문만 확인했다. 훅은 이 프로세스의 특정 import 한 곳에만 걸린다. 해시와 호출 횟수는 이 소스와 환경의 재현 확인용이며 신판의 허용 오차로 쓰지 않는다.

```js
import { registerHooks } from 'node:module'
import { pathToFileURL } from 'node:url'
import { createHash } from 'node:crypto'
import assert from 'node:assert/strict'

const url = JSON.stringify(pathToFileURL(process.cwd() + '/src/physics/drivetrain.ts').href)
const shim = 'export * from ' + url + '; import {vectorRear as run} from ' + url +
  '; export function vectorRear(...a){ if(globalThis.skip79) globalThis.n79++; else run(...a) }'
let resolved = 0
registerHooks({ resolve(id, ctx, next) {
  if (ctx.parentURL?.endsWith('/src/physics/vehicle-rig.ts') && /^\.\/drivetrain(\.ts)?$/.test(id)) {
    resolved++
    return { url: 'data:text/javascript,' + encodeURIComponent(shim), shortCircuit: true }
  }
  return next(id, ctx)
}})
const { bench } = await import('./dev/mountain/bench.ts')
const { hairpin } = await import('./dev/mountain/hairpin.ts')
const { TrackPosition } = await import('./src/shared/circuit/track.ts')
const { CircuitDriver } = await import('./src/core/competition/driver.ts')
const hash = data => createHash('sha256').update(data).digest('hex')
const track = hairpin(1), input = [], ref = await bench('gc8', track)
const loc = new TrackPosition(track, 110), driver = new CircuitDriver(track, 731)
ref.stage(34, 110)
while (input.length < 1600) {
  loc.update(ref.v.position)
  if (loc.s >= 170) break
  const { throttle, steer, brake } = driver.roll({ loc, state: ref.v, spec: ref.p }, 34 / 3.6)
  input.push([throttle, steer, brake])
  ref.drive(throttle, steer, brake)
}
ref.sim.dispose()
assert.equal(resolved, 1)
assert.equal(hash(Buffer.from(Float64Array.from(input.flat()).buffer)),
  '1c65d9af1bcd43392e97a09dde454b1c8a849f642ad42b00310c232c803597ae')

for (const [id, mode] of [['gc8','T'], ['evo6','T'], ['evo6','P'], ['evo6','P−']]) {
  const { sim, v, stage, drive } = await bench(id, track)
  const pos = new TrackPosition(track, 110), r = sim.rig, path = createHash('sha256')
  globalThis.skip79 = false
  globalThis.n79 = 0
  stage(34, 110)
  pos.update(v.position)
  let K = -1
  const rows = []
  for (let i = 0; i < 1800 && pos.s < 210; i++) {
    if (K < 0 && (mode === 'T' ? i === 772 : pos.s >= 152)) {
      K = i
      if (mode !== 'T') {
        assert.equal(K, 777)
        assert.equal(path.digest('hex'), 'c0f48e8d304c0a69b36cb398044debf5a7c007ce85997dae17b9d001fea0d0ff')
        assert.equal(hash(JSON.stringify([v, r.inputAssistState, r.drivetrainState, r.weightState,
          r.wheelCurrLengths, r.wheelCompressions, r.wheelDriveLoads, r.wheelSpringForces,
          r.wheelSlipRatios, r.maxLockSlipRatio, r.avgDrivenSlipRatio])),
          '488eb88148d039cea03e177b52c6343d83fb98e5be9d95478ff868063a49d4ff')
      }
      globalThis.skip79 = mode === 'P−'
    }
    const u = K < 0 ? input[i] : [.85, input[i]?.[1] ?? 0, 0]
    drive(...u)
    pos.update(v.position)
    if (K < 0) path.update(JSON.stringify([u,v.position,v.rotation,v.linearVelocity,v.angularVelocity,v.wheels]))
    rows.push([pos.s, pos.lateral, v.speedKmh])
  }
  assert(pos.s >= 210 && K >= 0)
  assert.equal(globalThis.n79, mode === 'P−' ? 369 : 0)
  for (const s of [152, 160, 180, 210]) {
    const j = rows.findIndex(row => row[0] >= s), a = rows[j-1], b = rows[j]
    const t = (s-a[0]) / (b[0]-a[0])
    console.log(id, mode, K, s, ...[1,2].map(n => a[n] + t*(b[n]-a[n])))
  }
  globalThis.skip79 = false
  sim.dispose()
}
```

</details>

## 직선과 방향 전환 · 보조의 반례

[평지](../dev/legends/straight.ts) 점 350에 각 회차를 `stage(12 × 3.6, 350)`로 바로 배치했다. [handling](../dev/headless/handling.ts)의 제동 종료 조건과 첫 두 입력만 가져왔다. 원래의 Comfort 가속 접근, 차량·부품·노면 전수 루프를 돌리지 않았다.

| Sport 순정 | gc8 | evo6 |
| --- | ---: | ---: |
| 가속·조향 0, 제동 1로 처음 ≤1 m/s까지 수평 이동 합 m / 끝 m/s | 7.051 / .974 | 6.870 / .942 |
| 제동 틱 / ABS 표시 틱 / `absFactor` 최솟값 | 131 / 131 / 1 | 128 / 128 / 1 |
| 가속 1, 나머지 0으로 120틱 뒤 m/s / 단수 / rpm | 19.553 / 2 / 5013 | 19.547 / 2 / 5246 |
| S자 가속 .22, 조향 +.25 120틱 중 첫 100 ms 요레이트 rad/s | +.24164 | +.24651 |
| 이어서 조향 −.30 120틱, 왼앞 실조향 / 요레이트가 처음 음수가 되는 경과 틱 | 4 / 11 | 4 / 11 |

원표의 직선 제동 표시와 거리가 재현됐다. 완전 정차 거리나 실차 제동 성능으로 해석하지 않는다. ABS 표시가 전 구간 켜졌어도 [페달 배율](../src/physics/input-assist.ts#L155)은 1이었다. 헤어핀 T도 GC8/Evo의 TCS 표시가 104/95틱이었으나 K 이후 구동 `tcsFactor` 최솟값은 모두 1이다. [요구력 제한도 표시를 켠다](../src/physics/vehicle-rig.ts#L1264).

**보조 한 항목만 바꾼 반전 대조.** 같은 Evo S자에서 두 번째 입력의 첫 틱 i=120부터 `assists.response`만 100→50으로 바꿨다. 역조향·안정화는 100이다. 동일한 post(119)에서 시작했다. 개발용 원시 입력 실험이며 고정 Sport 메뉴의 사용자 설정을 바꾸지 않았다.

| i=131, 반전 입력 후 100 ms | 기본 100 | 응답 50 |
| --- | ---: | ---: |
| 원시 조향 → 평활 명령 → 보조 후 각 rad → 왼앞 실조향 rad | −.30 → −.25011 → −.07532 → −.05929 | −.30 → −.13434 → −.04832 → −.04571 |
| 실조향 / 요레이트 부호 전환 틱 | 4 / 11 | 7 / 13 |
| 요레이트 rad/s / 평활 횡가속 g | −.07232 / +.0644 | +.02720 / −.0353 |

조향 명령은 [입력 보정](../src/physics/input-assist.ts#L82) 뒤에도 [바퀴별 구름 제약](../src/physics/vehicle-rig.ts#L1145)에서 달라진다. 조향각과 요레이트의 반전 시각도 다르다. 기본 응답에서 두 차의 지연이 같은 경우를 그대로 남긴다.

## 다음 측정의 경계

- **비교 기준 유지** · 구 버전의 입력 테이프를 소스 SHA와 함께 재사용한다. 추종기나 GC8이 바뀐 상태로 테이프를 다시 만들면 입력 자체가 바뀐다. [bench](../dev/mountain/bench.ts#L41)는 GC8 앞 50%를, [기존 헤어핀](../dev/mountain/evo6.ts#L67)은 양축 요구 합의 일치와 GC8 뒤 좌우 차이 0을 검사한다. 구판 회귀에는 그대로 유지하고, 새 기구를 켠 경우에만 그 기구의 보존·상한·대칭 계약으로 분리한다.
- **접지 시점** · 헤어핀에서 네 바퀴가 모두 닿지 않은 틱이 GC8 16개, Evo 13개였다. 진입만 다시 읽어 i=0의 네 바퀴 비접지와 각각 i=11…25, 12…23의 접지 수 감소를 확인했다. 미접지 바퀴에 최대 82.05 / 82.46 Nm 요청이 남아도 접지 종·횡력은 0이었다. 첫 배치와 현가 안정화의 원인은 미확인이다. 이 구간의 축중을 정적 실측으로 쓰지 않는다. K 직전은 네 바퀴 접지다.
- **기록 단위** · source SHA, P/V, ID, seed, 노면·구간, 보조와 원시 입력을 남긴다. 축·바퀴별 부호를 보존한다. 조향·요는 좌회전 양수, 차체 횡속도·횡력은 우측 양수다. [실제 계산](../src/physics/vehicle-rig.ts#L1570)은 우측 가속을 [필터](../src/physics/suspension.ts#L82)에 넣어 좌회전에서 `latG`가 음수다. 주석과의 불일치를 주의한다. `normalLoadN`은 스프링 지지력에 해석 이동과 클램프를 더한 타이어용 값이다. `slipRatio`는 요구력 추정, `angularVelocity`는 시각 회전이다. 차동 입력에 쓰는 실측 축속으로 간주하지 않는다.
- **원인 대조 중단** · 같은 사전 이력·회차 상태·진입 위치와 속도·자세·실조향·기어·페달 필터·접지·보조를 맞춘 뒤 한 기구만 바꾼다. 접촉·페널티·복구·비유한값, 전환 직전 불일치, 비교 지점 미도달은 무효다. 이력이 다르면 T/P처럼 전체 응답이나 타이밍 민감도로만 보고한다. 한 번의 작은 차이는 통계적 유의성이나 체감의 근거가 아니다.
- **진입 제동은 미실행** · 다음 사양 대조에는 [감사 설계](phase79a-audit.md#다음-작업과-중단-기준)대로 점 110, 34 km/h에서 60틱 가속·조향 0과 제동 .19 후 같은 원시 조향·페달 테이프의 i=60부터 이어간다. 정점 s=130, 출구 s=160과 미도달·이탈도 남긴다. 필요하면 이 절차의 시작 접지 이력을 함께 비교한다.
- **운전 적응은 별도 미실행** · #462에서 정상 메뉴→하루나 하행 1889–2069, 낮·건조·같은 장치·순정 Sport, 무음 1440×900 DPR1 WebGPU quality로 같은 운전자가 차마다 제동 시작·해제, 정점 라인, 조향을 풀고 재가속하는 지점을 선택한다. 화면·입력과 기준점을 연결하고 보정량·회전 복귀·가장 어긋난 사례를 남긴다. 추종기 요구량을 사람 조향으로 바꾸어 적지 않는다. FH6는 조작 경험 참조만 허용한다. 사람 평가·실기 비교·전 구간 우열은 판정하지 않았다.
