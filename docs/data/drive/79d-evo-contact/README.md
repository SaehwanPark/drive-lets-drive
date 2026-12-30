# 79D · 919 Hybrid Evo P14/V3 원자료

[검토 결과와 남은 구동 중단](../../../phase79d-evo-contact.md) · [기존 P13/V2 자료](../79d-evo/README.md) · [초안 #475](https://github.com/SaehwanPark/drive-lets-drive/pull/475) · [9건의 SHA-256](SHA256SUMS)

## 어디서 수집했나

| 자료 | Apple M1 Max 커밋 |
| --- | --- |
| [보류한 P13/V2](../79d-evo/game.json)와 원본 10건 | [`4101b08f0503182fb8a5d96570e901ec89e68c89`](https://github.com/SaehwanPark/drive-lets-drive/commit/4101b08f0503182fb8a5d96570e901ec89e68c89) |
| [수직 타이어 변형과 판본 분리](../../../../src/physics/radial-suspension.ts) | [`86f91b658e3ee603dc87693bd935df0fdc175bdc`](https://github.com/SaehwanPark/drive-lets-drive/commit/86f91b658e3ee603dc87693bd935df0fdc175bdc) |
| [안내 측정](launch.json)과 [평지 720틱](launch.csv.gz) | [`e183801714ce4c4080080113991320220b3cc5c5`](https://github.com/SaehwanPark/drive-lets-drive/commit/e183801714ce4c4080080113991320220b3cc5c5) |
| [실제 메뉴에서 진입](game.json)한 [1,441틱](game.csv.gz), [충전 여유 대조](comparison.json)의 [기본](room.csv.gz)과 [제동 직전 만충](full.csv.gz) | [`3be9b2d06c5476d37336584571cda8889fa36267`](https://github.com/SaehwanPark/drive-lets-drive/commit/3be9b2d06c5476d37336584571cda8889fa36267) |
| [원본 보존과 독립 검산기](../../../../dev/legends/phase79d/evo-clearance.ts) | [`0535e05df35f718942bfb7a5dec54a84ce09191b`](https://github.com/SaehwanPark/drive-lets-drive/commit/0535e05df35f718942bfb7a5dec54a84ce09191b) |

- **안내 측정** · Node 26.15.1, 시드 731, `straight` 지점 350, 정지 1단 6 kWh, Sport 기본 보조 100/100/100. [기존 측정](../../../../dev/duel/legend-limits.ts)에 붙인 관찰로 한 번의 발진을 기록했다. 첫 100 / 200 km/h 통과 틱과 직전 틱 사이를 선형 보간했다. 6초 속력은 237.565 km/h였다. [919 행](../../../../src/data/generated/legend-limits.json)은 `launch 2376`, 바인딩 `60668272`, 통합 해시 `b317d920f77dfe30b38f2b60959f567125f4f525466de09521fc1db9bb8e1dbd`, 12개 속도에서 유효 선회 표본은 9 / 10 / 10 / 10 / 10 / 10 / 10 / 5 / 4 / 4 / 3 / 3개다.
- **게임** · Chrome 159.0.8154.113 새 컨텍스트, 1440×900 DPR1 WebGPU quality 무음 한낮, 추적 시점. [정상 메뉴](../../../../dev/legends/phase79d/play.ts)에서 Nordschleife v1 → Proto 919 Evolution → 타임 어택을 골랐다. 설정은 합성값이며 실제 사용자 저장에 접근하지 않았다. 시작은 지점 6,308의 20,232.616 m, 끝은 20,645 m를 처음 지난 1,441틱의 20,645.035 m다. 화면 폴링으로 본 마지막 위치는 조금 뒤다. 계측 구간은 T13 이전 준비 주행이다.
- **입력** · [가상 패드](../../../../dev/legends/phase79d/observe.ts)는 P13과 같은 피드백 규칙으로 차를 몰았다. 두 판본의 실제 입력은 달라진다. `controls` 367행은 마지막 틱(포함)과 `gas, brake, steer, digital, keyboard`다. 펼친 패드 값은 P14 게임과 두 대조에서 동일하다. 기록 키의 `keyboard:100:75`는 설정값이다. 수동 기어 요청과 사이드브레이크 입력은 없다.
- **화면** · [제동 182 km/h · 4단](evo-20488.jpg)은 838~870틱 사이, [탈출 90 km/h · 1단](evo-20630.jpg)은 1,378~1,406틱 사이에 촬영했다. 이름은 캡처 요청 지점이다. 특정 무하중 틱을 정지 촬영하지 않았다. HUD에는 기준 기록 5:19.550, 호환 AI 랩 없음과 음소거가 보인다. 판본·페달·하중과 배터리는 로그에서 확인한다. 페이지 오류는 없었다. 기존 `THREE.AttributeNode: Vertex attribute "uv" not found on geometry.` 경고의 영향은 미확인이다.
- **원본** · 게임이 요청하고 장착한 [evo.glb](../../../../public/av/cars/evo.glb)는 11,246,832바이트, SHA-256 `5643c0bbaee4c6cca8a46ea9a6deac114db3ec3e3fa46e5009a7dc55c3abec86`이다. 타이틀에서 `ff_compact`도 요청했다. [코스](../../../../public/circuits/north.json)는 `675502a769c25ad5cb7d0db11d77931fb33ba53b167345f2dd978b08f75f067f`다. 구판 AI 요청은 없었다. JSON은 들여쓰기 전후의 모든 값을 비교했다. CSV 압축본과 JPEG는 수집한 바이트를 그대로 보관한다.
- **대조** · [동일 입력 재생기](../../../../dev/legends/phase79d/one-compare.ts)는 기본과 만충 모두 같은 설정과 차체로 시작한다. `full`에서만 765틱 직전 외부에서 .07390005884057427 kWh를 보충한다. `unchanged`는 나머지 17대의 `mountainPreset` JSON과 판본을 앞선 기준과 대조한 목록이다.

## 주행 없이 확인하기

저장소 루트에서 실행한다. 앞의 두 명령은 보관된 값으로 체크섬, 토크·하중·에너지와 해시를 검산한다. 뒤의 두 명령은 실제 노면 삼각형과 기록된 직전 자세를 사용한다. 첫 틱은 직전 자세가 없어 기하 검산에서만 제외했다. 게임이나 브라우저를 실행하지 않는다.

```sh
(cd docs/data/drive/79d-evo-contact && shasum -a 256 -c SHA256SUMS && shasum -a 256 SHA256SUMS)
node dev/legends/phase79d/one-check.ts --contact
node --import tsx dev/legends/phase79d/evo-clearance.ts --contact
node --import tsx dev/legends/phase79d/evo-clearance.ts --contact --ticks | awk -F, 'NR==1 || ($1>=1290 && $1<=1299)'
```

[힘과 에너지](../../../../dev/legends/phase79d/one-check.ts)의 `--contact`를 `--evo`로 바꾸면 P13이다. [거리와 탈출 구간](../../../../dev/legends/phase79d/evo-clearance.ts)은 `--contact`를 빼면 P13이다. `--ticks`는 20,590 m 이후의 오른쪽 뒤 교점, 직전 자세, 속도 방향의 삼각형 경사, 스프링·댐퍼와 축별 전달력을 인쇄한다. [사각형 보간과 복귀 적분](../../../../dev/legends/phase79d/evo-facets.ts)은 기록된 자세에만 적용한다. 위 목록 파일의 SHA-256은 `d324146b42f6725ddadd47d552f213bf23a4edacddfd84061dcc255c575e3a4b`다.

## CSV 읽기

- 120 Hz, 첫 줄 헤더, 1부터 세는 틱 번호에 1을 더하면 행 번호다. [이전 157열의 뜻](../79d-evo/README.md#열과-해시)에 바퀴마다 세 열을 더했다. `s`와 `offset`은 m, `speed`는 km/h, `yaw`는 rad/s다. `Drive`는 전달한 양의 힘, `Nm`은 요구 토크다. `frontKW`와 `engineKW`는 각 동력원의 기계 출력이다.
- `Hit`는 원래 길이의 레이가 실제로 닿은 경우 1이다. `Length`는 광선 거리에서 355 mm를 뺀 값이다. `Travel`은 노면 잔진동을 포함한 전체 압축량, `Stroke`는 스프링 압축량이다. 세 길이는 m다. `Compression`은 접촉 시 `Stroke / .139`다. `Spring`은 댐퍼를 포함한 부호 있는 힘, `Support`는 안티롤바와 평형을 이룬 타이어 지지력, `Load`는 하중 이동을 반영한 타이어 수직 하중이다. 힘은 N이다. `Travel ≤ Stroke`이면 레이가 닿아도 하중은 없다.
- 총 169열 중 `tick`부터 `rrSteer`까지 154열의 Float64 리틀엔디언 바이트를 행 순서로 잇는다. 부호 있는 0도 남겼다. 게임 기계 해시는 `7c01b4c7a40c881691a6b45fe47eabe97f287d99fd0c30dbfe9307c20fdc541d`, 두 대조는 `470728d38217f744bd1d445208d5aedb04ae40474a56530147e1cc4ed4b39014`다. 패드 입력 해시는 세 자료 모두 `b00254e89f5987e8d1db00f205d9d4c827987e36f5b04b3248127266390c3afa`다. `regenTorqueNm`부터는 회수와 에너지 열이다.
