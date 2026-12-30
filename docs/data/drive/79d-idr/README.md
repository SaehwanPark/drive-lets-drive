# 79D · Volt ID-X P10/V2 검수 자료

[수치와 해석](../../../phase79d-idr.md) · [후보 #473](https://github.com/SaehwanPark/drive-lets-drive/pull/473) · [원본 네 파일 SHA-256](SHA256SUMS)

| 자료 | 범위 |
| --- | --- |
| [정상 메뉴 입력과 실제 차량 관측](game.json) | 첫 틱 질량 수정 전. Chrome 159.0.8154.113, 1440×900 DPR1 WebGPU quality, 무음, 한낮, 추적 시점, 고정 Sport, 기본 보조. 가상 표준 패드가 게임 입력 어댑터를 거친 한 번의 주행 |
| [제동 중](idr-20488.jpg) · [오른쪽 굽이 탈출](idr-20630.jpg) | 정상 메뉴 JPEG 원본. 각각 촬영 직전과 직후 836–858틱 및 1,358–1,382틱이다. 파일명의 거리는 촬영 요청 기준이다. 단일 물리 틱과 대응시키지 않는다. |
| [수정판과 구판 대조](comparison.json) | 질량 수정 후 같은 입력으로 `room` 정상 여유, `full` 첫 제동 직전 포화, `old` 판본 P4. `level`은 평지 정지 확인, `unchanged`는 사양과 판본이 모두 보존된 17대 |

Apple M1 Max · Node 26.15.1 · 120 Hz · seed 71. [북쪽 코스 v1](../../../../public/circuits/north.json) SHA-256 `675502a769c25ad5cb7d0db11d77931fb33ba53b167345f2dd978b08f75f067f`. 코스 6,308번에서 6,436번까지 타이밍 라인 전의 준비 주행이다. 실제 사용자 저장을 열지 않았다. 브라우저 기록은 새 컨텍스트의 합성 설정으로 시작했으며 콘솔 오류 0, Three.js의 `Vertex attribute "uv" not found on geometry.` 경고가 있었다. 이 경고의 원인과 미감에 대한 영향은 미확인이다.

## 계측을 실행한 커밋

| 작업 | 전체 SHA |
| --- | --- |
| [이전 ID.R P4/V1](https://github.com/SaehwanPark/drive-lets-drive/tree/faab850a6825181e5e7361b15c85c5d95f0e5a4e) | `faab850a6825181e5e7361b15c85c5d95f0e5a4e` |
| [P10/V2 안내 계측기](https://github.com/SaehwanPark/drive-lets-drive/tree/a3995c0559b3e00f3353dfd3d18fe67bcce8d337) | `a3995c0559b3e00f3353dfd3d18fe67bcce8d337` |
| [안내표 반영](https://github.com/SaehwanPark/drive-lets-drive/tree/875762cb2719e34cc1ff4a6dfca13aa11d332c2d) | `875762cb2719e34cc1ff4a6dfca13aa11d332c2d` |
| [정상 게임과 입력 원본](https://github.com/SaehwanPark/drive-lets-drive/tree/f1afc862d0af64631477c29191c6c9cf31b767ef) | `f1afc862d0af64631477c29191c6c9cf31b767ef` |
| [첫 틱 수정과 내부 대조](https://github.com/SaehwanPark/drive-lets-drive/tree/535d5d8c8c28739db66f5184155e5ba055878538) | `535d5d8c8c28739db66f5184155e5ba055878538` |

정상 주행과 내부 대조 사이의 [제품 코드 차이](https://github.com/SaehwanPark/drive-lets-drive/compare/f1afc862d0af64631477c29191c6c9cf31b767ef...535d5d8c8c28739db66f5184155e5ba055878538)는 분산 질량의 설치 시점 하나다. `loadPreset` 후 `preset_change`에서는 Rapier의 0초 갱신을 생략했다. 평지 안내 측정은 [stage](../../../../src/physics/vehicle-rig.ts#L820)의 0초 갱신 후 시작하므로 첫 입력부터 ID.R 질량이 설치돼 있었다. [측정값](../../../../src/data/generated/legend-limits.json)의 trace는 `f0427d8b94c87183469d2c997a4093c4a48276f46d52f40f26c98271fe665dab`, 설정·판본·측정 결합값은 `d2183844`다.

## 직접 확인하는 법

- [관측기](../../../../dev/legends/phase79d/sample.ts)의 `rows`는 각 거리 기준을 처음 지난 틱이다. `events`의 최대 조향은 저속 출발을 포함한다. `raw`는 가속, 제동, 조향, 사이드브레이크, 변속 요청, 디지털 여부 순이다. `processed`는 가속, 제동, 실제 조향 명령과 역조향이다. `contact`는 좌전·우전·좌후·우후 순으로 각 바퀴의 하중 N, 구동 요구 N·m, 순종력 N, 횡력 N, 슬립률, 슬립각 rad, 접지 사용률을 담았다. `driveN`은 구름저항을 분리한 구동 성분이다. `regenKW`는 바퀴에서 돌아오는 출력이다.
- `controls`는 각 입력을 유지한 마지막 틱(포함), 가속, 제동, 조향, 디지털 여부, 키보드 반응률이다. 첫 틱은 1이다. 나머지 조작은 0이다. 519개 연속 입력을 풀어 1,425틱 × 5개 Float64 리틀엔디언 필드를 연결한 SHA-256은 `8e9c77c77ab4b791feed9a0950ca168c618b15c6e25745a7ab0636e51e05f3cc`다. 저장 키의 `keyboard`는 설정값이고 실제 신호는 패드다.
- [대조기](../../../../dev/legends/phase79d/compare.ts)의 `matched`는 지정한 같은 틱, `crossings`는 코스 거리 m, 보간 틱, km/h, 횡위치 m, 요레이트 rad/s, 조향 rad이다. 수정판 두 조건의 `motionSha256`은 `320d33efc660be377fe3eff1179e2957bb79bb8f1d2a4b932be91da14160d499`다. 매 틱 자세·속도·각속도·축 요구·기어·조향·총제동 및 바퀴별 하중·종횡력·조향·구동 토크를 포함한다. 충전량과 분담은 따로 읽는다. `old`는 663틱의 `outside`까지 같은 입력 접두부만 썼다.
- JSON은 숫자를 반올림하지 않고 들여쓰기만 정리했다. 추출물과 다시 읽은 값이 같은지 검사했다. 아래 검산은 게임과 시뮬레이터를 실행하지 않는다. 저장소 루트에서 실행한다.

```sh
(cd docs/data/drive/79d-idr && shasum -a 256 -c SHA256SUMS)
node --input-type=module - <<'JS'
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
const read = name => JSON.parse(readFileSync('docs/data/drive/79d-idr/' + name + '.json'));
const game = read('game'), {room, full, old} = read('comparison');
const input = [];
for (const [end, ...row] of game.controls)
  while (input.length < 5 * end) input.push(...row);
for (const run of [room, full, old]) {
  const tape = new Float64Array(input.slice(0, run.stats.ticks * 5));
  assert.equal(createHash('sha256').update(tape).digest('hex'), run.inputSha256);
}
assert.equal(room.motionSha256, full.motionSha256);
assert.deepEqual(room.crossings, full.crossings);
assert.equal(room.stats.serviceNs, full.stats.frictionNs);
for (const run of [room, full]) {
  const e = run.end;
  const spend = run.initial.energy + run.addedKWh - e.energyKWh;
  assert(Math.abs(spend - e.wheelKWh - e.gearLossKWh - e.conversionLossKWh + e.recoveredKWh) < 1e-9);
  assert(Math.abs(run.stats.serviceKWh - e.recoveredKWh - e.frictionKWh) < 1e-9);
  console.log(run.stats.ticks, e.speed, spend, e.recoveredKWh * .84);
}
JS
```

계측 진입점은 `node --import tsx dev/duel/legend-limits.ts --car idr --write`, `node --import tsx dev/legends/phase79d/play.ts`, `node --import tsx dev/legends/phase79d/compare.ts <P4 체크아웃 경로>`였다. 실제 원본은 위 실행 커밋에 귀속된다. 패드는 화면 갱신 시점에 표본화하므로 새 브라우저 주행의 입력이 같다는 보장은 없다. 내부 대조는 저장한 원래 입력을 사용한다.
