# 79C · AWD 세 차의 검수 자료

[주행 결과와 해석](../../../phase79c-awd.md) · [후보 #471](https://github.com/SaehwanPark/drive-lets-drive/pull/471) · [SHA-256 목록](SHA256SUMS)

| 차 | 고정 입력과 대조 | 게임 입력과 관측 | 진입 | 탈출 |
| --- | --- | --- | --- | --- |
| R32 · P8/V2 | [고정](r32-fixed.json) | [게임](r32-game.json) | [1975번](r32-1975.jpg) | [1988번](r32-1988.jpg) |
| GC8 · P8/V2 | [고정](gc8-fixed.json) | [게임](gc8-game.json) | [1975번](gc8-1975.jpg) | [1988번](gc8-1988.jpg) |
| Evo VI · P8/V3 | [고정](evo6-fixed.json) | [게임](evo6-game.json) | [1975번](evo6-1975.jpg) | [1988번](evo6-1988.jpg) |

[진입 첫 0.5초 제동](entry.json), [직선 가속](power.json), [정지 하중·엔진 저항·안정화·좌우 노면 차](checks.json), [고정 입력 충돌 경계](edge.json)는 세 차를 함께 기록했다. 각 JSON은 출력을 재계산하지 않고 들여쓰기만 정리했다. JPG는 화면 원본이다. 이 폴더에서 `shasum -a 256 -c SHA256SUMS`로 주행 없이 대조할 수 있다.

## 출처

로컬 Apple M1 Max, 무음, 순정 Sport, 기본 보조 100/100/100. [기준 커밋](https://github.com/SaehwanPark/drive-lets-drive/tree/cb540df0020dd10975ad4e9978212a1b572897a5)은 `cb540df0020dd10975ad4e9978212a1b572897a5`다. 아래는 파일의 `source`에 대응한다. 여섯 실행 사이에 게임 코드와 차량·코스 자료는 동일하다. 관측 후 [개발용 서버 종료 순서](https://github.com/SaehwanPark/drive-lets-drive/commit/f2de972f2ec947bb202e37d75cefd188fcb53c03)만 별도로 정리했다.

| 관측 | 실행 SHA |
| --- | --- |
| [정상 메뉴](https://github.com/SaehwanPark/drive-lets-drive/blob/7c643fe3a43259d65dc6b15716796ff0631119d5/dev/mountain/phase79c/play.ts) | `7c643fe3a43259d65dc6b15716796ff0631119d5` |
| [헤어핀, 직선 제동, S자, 산길](https://github.com/SaehwanPark/drive-lets-drive/blob/5c23ac33a607591a521e2629d5e32184aba03e7a/dev/mountain/awd/fixed.ts) | `5c23ac33a607591a521e2629d5e32184aba03e7a` |
| [정적 검산과 단독 대조](../../../../dev/mountain/awd/checks.ts) | `27403f38cafd6cfafd351e205c3cb0e40ee867e1` |
| [직선 가속](../../../../dev/mountain/awd/power.ts) | `5ed3a09c445781bea80bd88c4df012ec010e2c0b` |
| [노면 이탈 후속](../../../../dev/mountain/awd/edge.ts) | `5a430d624d169fe728ef60ad84f614a24742fcc3` |
| [79B 진입 제동](../../../../dev/mountain/awd/fixed.ts) | `80a3c25e61edeb41d8cd74c3467e419cdea6e9c7` |

- 하루나산 내리막 v1의 [코스 원본](../../../../public/circuits/haruna.json) 해시는 `0accb401fe84c307ba5e195bd348a520cf87d3a4926cc67418f21ceaad8c95e5`다. 고정 계측은 Node 26.15.1, Rapier 120 Hz, seed 731이다. 개발용 계산만 이 커밋에서 재현하려면 같은 M1 Max에서 기준 커밋의 깨끗한 별도 작업 트리를 첫 위치 인수로 쓴다. 게임은 별개 명령이다.
- [정상 메뉴 입력](../../../../dev/mountain/phase79c/observe.ts)은 Playwright의 독립 Chrome 프로필에서 기본 게임 설정을 한글·무음·quality로 열고 타이틀 → 산길 → 차량 선택 → 출발을 누른다. 한낮 WebGPU 1440×900 DPR1이다. 조작은 [차량별 운전 계획](../../../../dev/mountain/phase79c/line.ts)에 따른 가상 표준 패드를 실제 입력 어댑터로 보낸다. 개발 서버에서 관측 호출만 삽입한다. 위치나 물리 시간, 코스, 게임 보조, 안내 속도를 바꾸지 않는다.
- `start`는 10번 출발점의 HUD·판본·설정이다. `assets`는 실제 응답한 차량 GLB다. 메뉴의 초기 차가 함께 나타날 수 있다. `rows`는 지점 통과와 변속 직후, `events`는 1952–2002번에서 페달이 .02를 넘거나 풀리는 때와 변속이다. `exit`는 1970–1985번의 왼앞 최대 조향과 1979–2015번의 전륜 개입·최대·그 뒤 첫 복귀 또는 최대 뒤 좌우 요구 차다. `screens`는 촬영 요청 전후의 표본이며 프레임과 물리 틱 사이에 지연이 있다.
- `windowStats`는 1889–2069번만 센다. `yawReversals`는 |요레이트| > .1 rad/s에서의 부호 전환, `lightTicks`는 한 바퀴 이상 비접지, `nonAsphaltTicks`는 하나 이상 다른 노면에 닿은 틱이다. `frontDriveTicks`는 왼앞 구동 요구가 양수, `vectorTicks`는 뒤 우−좌 요구 차의 절댓값이 10⁻⁶ N·m를 넘은 틱 수다. `exitEngagements`는 위 출구 범위에서 가변 센터 비율이 0을 벗어난 횟수다. `inputSha256`은 출발부터 마지막 관측까지 [가속, 조향, 제동, 사이드브레이크, 변속 요청, 디지털 조향 여부] 전체의 Float64 LE 해시다. 전체 입력열의 사본은 보관하지 않았다.

## 고정 파일 읽는 법

1. `before`는 R32·GC8 P5/V1, Evo VI P6/V2다. `after`는 위 후보 사양이다. `initial.pose`는 배치 직후 x·z, 회전, 선·각속도, 기어, rpm, 조향 명령의 SHA-256이다. 지면·차고별 높이 `y`와 4,000 rpm으로 맞추기 전의 `stagedRpm`은 별도다. [지형 생성](../../../../dev/mountain/awd/contact.ts)은 처음부터 각 시작점에서 한다.
2. `i`는 0부터 시작하는 입력 번호이며 표본은 해당 입력 **후**다. `change`가 K면 마지막 사전 표본은 K−1, 100 ms 뒤는 K+11이다. `raw`는 [가속, 조향, 제동, 변속 요청]이고 게임 표본은 앞 세 값이다. `commands`는 실제 사용한 네 값의 Float64 LE 해시다. 제동은 1 m/s 이하에서 끝나므로 표본 수가 바뀔 수 있다. `pre.history`는 K 전 입력과 자세·속도·네 바퀴의 이력, `pre.state`는 경계의 스냅샷, 구동·보조·하중·슬립·서킷 접지 상태의 해시다. Rapier 내부 전체를 복제하지 않았다. 모든 해시는 반올림 전 값으로 계산했다.
3. `T`는 [79A의 GC8 입력](../../../../dev/mountain/frozen.ts)에 K=772부터 가속 .85, 제동 0을 준다. `P`는 각 차의 첫 입력 전 s≥152 m에서 바꾼다. K가 같으면 T를 재사용한다. `even`은 Evo VI에서 P의 K부터 뒤 재배분만 생략한다. 모두 조향은 원래 인덱스로 읽고 테이프 소진 뒤 0으로 한다. `crossings`는 [s m, 오른쪽 양수 횡위치 m, km/h]의 선형 보간값이다. T·P의 진입은 `tape` 원본이다. `entry.json`만 첫 60틱을 [0, 0, .19]로 바꾸어 T와 대조한다. `input.entry`는 79B의 1800틱 입력 세 값 전체, `commands`는 여기서 사용한 1200틱(충돌한 R32 P8은 1137틱) 입력 네 값의 해시다.
4. `brake`와 `steer`는 350번에서 12 m/s로 시작한다. `pulse`와 `rear`는 같은 직선의 R32에만 적용한다. `hold/lift/exit`는 [하루나 공통 입력](../../../../dev/mountain/phase79c/measure.ts)과 135번 틱의 페달 분기다. `noClutch`, `second`, `noVector`는 각각 가변 센터 끄기, 한 번 올리기, 뒤 좌우 재배분 끄기로 `exit`와 비교한다. `checks.json`의 `free`는 기어 연동 저항과 대체 리프트 저항을 모두 생략해 `lift`에, `noStability`는 명시적 안정화만 0으로 해 `exit`에 대응한다.
5. `pedals`는 [가공된 엔진 부하, 제동, 축별 가속 한도 중 최솟값], `flags`는 [ABS, TCS] 표시다. `assists`는 [ABS 배율, TCS 배율, 역조향 rad]다. `coast/service`는 앞·뒤 엔진 저항/서비스 제동 요구 N, `g`는 평활한 종·횡가속도다. `steer`는 [평활 조향, 보조 후 명령, 왼앞, 오른앞]이고 뒤 세 값과 게임 `actualSteer`는 rad다. `yaw`는 rad/s, `curvaturePerSteer`는 요레이트÷속력(m/s)÷앞바퀴 평균 실조향(rad), `slip`은 차체 미끄럼각(°)이다. `moment`는 [타이어 임펄스의 월드 Y축 모멘트, 별도 요 보정] N·m다.
6. `wheels`(고정)와 `contact`(게임)는 왼앞·오른앞·왼뒤·오른뒤의 [하중 N, 요구 N·m, 접지 종력 N, 횡력 N, 요구 기반 슬립률, 슬립각 rad, 마찰 사용률]이다. 게임의 `wheels`는 접지 바퀴 수다. `share/frontShare`는 앞 요구 비중, `next`는 다음 틱 제어에 쓸 앞·뒤 허용 요구 N·m와 네 바퀴의 아스팔트 접지 여부다. `rearDeltaNm`는 뒤 우−좌 요구 차다. `stats.edge`는 첫 비아스팔트 접지 틱, `excessN`은 마찰 한도 초과 잔차, `residualNm`은 총 구동 요구와 앞 요구 검산의 최대 절대 잔차다. `checks.traction`의 바퀴 배열만 [표면, 하중 N, 종력 N, 횡력 N, 슬립률]이다.

## 주행 없이 원자료 확인

이 폴더에서 아래 명령을 실행하면 1973번에서 출발한 고정 시험의 분기 전 이력과 상태를 검사한다. GC8만 변속 요청 한 틱이 달라서 전체 입력 해시도 달라진다. 첫 두 행은 재가속 100 ms 후 단수, 원시 입력, 요레이트(rad/s), 앞/뒤 순종력(N)이다. 이어 정상 메뉴 판본과 마지막 지점, 비아스팔트 접촉 틱을 읽는다. 문서의 정수 힘은 반올림했으며 R32 앞 구름저항 −107.5 N은 −108 N으로 적었다.

```sh
node --input-type=module <<'NODE'
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
const load = name => JSON.parse(readFileSync(name + '.json'))
for (const id of ['r32', 'gc8', 'evo6']) {
  const { after } = load(id + '-fixed')
  const pass = name => after.find(p => p.name === name)
  const a = pass('exit')
  const b = pass({ r32: 'noClutch', gc8: 'second', evo6: 'noVector' }[id])
  assert.deepEqual(a.pre, b.pre)
  assert.equal(a.commands === b.commands, id !== 'gc8')
  for (const p of [a, b]) {
    const r = p.samples.find(x => x.i === p.change + 11)
    const sum = w => (r.wheels[w][2] + r.wheels[w + 1][2]).toFixed(1)
    console.log(id, p.name, r.gear, r.raw, r.yaw, sum(0), sum(2))
  }
  const g = load(id + '-game')
  console.log(id, g.start.revision, g.rows.at(-1).index, g.windowStats.nonAsphaltTicks)
}
NODE
```

## 필요할 때만 재현

후보 저장소 루트에서 실행한다. `checks.ts`와 `edge.ts`는 `fixed.ts`의 결과를 읽는다. `edge.ts`는 고정 입력의 194번 마지막 표본 전체와 입력 해시 일치를 확인하고 조작을 그대로 유지해 첫 충돌 직전과 직후를 남긴다. 기준 트리는 예시 경로에 따로 준비하며 이 파일들이 재현을 위해 사용자 저장이나 기존 브라우저 프로필을 읽지는 않는다.

```sh
export TSX_DISABLE_CACHE=1
node --import tsx dev/mountain/awd/fixed.ts ../drive-lets-drive-462-awd-base
node --import tsx dev/mountain/awd/fixed.ts ../drive-lets-drive-462-awd-base --entry
node --import tsx dev/mountain/awd/checks.ts ../drive-lets-drive-462-awd-base > artifacts/phase79c-awd/checks.json
node --import tsx dev/mountain/awd/power.ts ../drive-lets-drive-462-awd-base > artifacts/phase79c-awd/power.json
node --import tsx dev/mountain/awd/edge.ts > artifacts/phase79c-awd/edge.json
node --import tsx dev/mountain/phase79c/play.ts r32 gc8 evo6
```
