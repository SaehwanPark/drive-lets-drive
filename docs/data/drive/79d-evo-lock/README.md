# 79D · 919 Hybrid Evo P15/V4 원자료

[관측과 한계](../../../phase79d-evo-lock.md) · [판본별 근거](../../../phase79d-evo-lock-basis.md) · [P14/V3 원본](../79d-evo-contact/README.md) · [초안 #475](https://github.com/SaehwanPark/drive-lets-drive/pull/475) · [이번 원본 9건](SHA256SUMS)

| 단계 | Apple M1 Max의 커밋 |
| --- | --- |
| [P14의 구간 기록](../79d-evo-contact/game.json) 보존 | [`2c4d1f3dfc2338262a1d142725c0bc438b951333`](https://github.com/SaehwanPark/drive-lets-drive/commit/2c4d1f3dfc2338262a1d142725c0bc438b951333) |
| [관성과 잠금 계수 고정](../../../phase79d-evo-lock-basis.md) | [`78c9c29ba14086df221d0d70b940aa5621fe7942`](https://github.com/SaehwanPark/drive-lets-drive/commit/78c9c29ba14086df221d0d70b940aa5621fe7942) |
| [후륜 회전·마찰](../../../../src/physics/rear-differential.ts)과 P15/V4 | [`e81aedb80c34c2ea6eac52bfa81f0b491768e6f3`](https://github.com/SaehwanPark/drive-lets-drive/commit/e81aedb80c34c2ea6eac52bfa81f0b491768e6f3) |
| [안내 측정](launch.json)과 [720틱 원본](launch.csv.gz) | [`647acf7827e32f24ffffc751675ab474c9bae0ad`](https://github.com/SaehwanPark/drive-lets-drive/commit/647acf7827e32f24ffffc751675ab474c9bae0ad) |
| [게임](game.json)과 [1,445틱 원본](game.csv.gz), [충전 여유 대조](comparison.json)의 [기본](room.csv.gz) 및 [만충](full.csv.gz) | [`fa05a61eefb40dff6d8b8b54a246438503009d45`](https://github.com/SaehwanPark/drive-lets-drive/commit/fa05a61eefb40dff6d8b8b54a246438503009d45) |
| [보관과 검산기](../../../../dev/legends/phase79d/lock-check.ts) | [`9c21603ffc01a518c623854cc1cf5b3ba653e83e`](https://github.com/SaehwanPark/drive-lets-drive/commit/9c21603ffc01a518c623854cc1cf5b3ba653e83e) |

게임·대조에 사용한 `src` 트리는 `fca88f2b339e554a3d09c76a873437ae39cbea88`다. JSON은 가독성을 위해 들여쓰고 값의 일치를 검사했다. CSV 압축본과 JPEG는 원래 바이트다. `SHA256SUMS`의 SHA-256은 `e8c9743e14e4dec0cbc03bc8a21e45815b465f1a5c8cdb9284d27d47af2b308c`이다.

## 다시 주행하지 않고 확인하기

저장소 루트, Node 26.15.1에서 아래 순서로 읽는다. 첫 검산기는 게임 코드와 차량 설정을 가져오지 않고 회전 상태 연결·정지 마찰과 미끄럼·타이어·수직 평형·제동·전력 및 배터리 수지를 확인한다. 두 번째는 두 게임 자료의 실제 틱과 0.1 m마다 보간한 값을 나눠 출력한다. `peakTickChange`는 네 종력의 합, 뒤 횡력의 합, 요율 순이다.

```sh
(cd docs/data/drive/79d-evo-lock && shasum -a 256 -c SHA256SUMS && shasum -a 256 SHA256SUMS)
node dev/legends/phase79d/one-check.ts --lock
node dev/legends/phase79d/evo-exit.ts
```

## 수집 조건과 입력

- [정상 메뉴](../../../../dev/legends/phase79d/play.ts)에서 Nordschleife v1의 Proto 919 Evolution 타임 어택을 선택했다. Chrome 159.0.8154.113의 새 컨텍스트, 1440×900 DPR1 WebGPU quality 무음 한낮, 추적 시점, Sport, 보조 100/100/100과 스포츠 안내를 사용했다. 합성 설정만 주입했고 사용자 저장은 열지 않았다. 시작은 지점 6,308의 20,232.616 m다. 끝은 20,645 m를 처음 지난 1,445틱의 20,645.213 m다. 이후 화면 폴링에서 본 틱은 기록에 포함하지 않았다.
- [피드백 방식 패드](../../../../dev/legends/phase79d/observe.ts)의 `controls` 391행은 마지막 틱(포함)과 `gas, brake, steer, digital, keyboard`다. 실제 게임과 두 사본의 펼친 입력은 같다. P14와는 운전 규칙이 같고 실제 입력은 다르다. 기록 키의 `keyboard:100:75`는 조작 설정이다. 사이드브레이크·수동 기어 요청은 없었다. [대조](../../../../dev/legends/phase79d/one-compare.ts)는 `full`에서만 773틱 직전에 외부에서 .06630700560162861 kWh를 보충했다. `unchanged`는 기존 17대의 사양 해시와 판본이다.
- [제동 화면 182 km/h · 4단](evo-20488.jpg)은 846~876틱 사이, [탈출 화면 94 km/h · 2단](evo-20630.jpg)은 1,384~1,412틱 사이에 촬영했다. 이름은 요청 지점이며 특정 무하중 틱을 지정하지 않는다. HUD에는 준비 주행, AI 랩 없음과 음소거가 보인다. 판본·페달·에너지는 로그에 있다. 페이지 오류는 없었고 기존 `THREE.AttributeNode: Vertex attribute "uv" not found on geometry.` 경고의 영향은 미확인이다.
- [장착한 evo.glb](../../../../public/av/cars/evo.glb)는 11,246,832바이트, SHA-256 `5643c0bbaee4c6cca8a46ea9a6deac114db3ec3e3fa46e5009a7dc55c3abec86`이다. 타이틀에서 `ff_compact`도 요청했다. [코스](../../../../public/circuits/north.json)는 `675502a769c25ad5cb7d0db11d77931fb33ba53b167345f2dd978b08f75f067f`다. 구판 AI 요청은 없었다.
- [919만 측정한 안내표](../../../../src/data/generated/legend-limits.json)의 바인딩은 `d57102ad`, 통합 해시는 `3568713956003aedf8a083bcbf43270bb6317573e1e0e1065debc26ba50f7c09`다. 12개 속도의 유효 선회 표본은 9/10/10/10/10/10/10/6/4/4/3/3개다. `launch` 파일은 안내 측정 중 이미 발생하는 정지 출발의 관측이다. 조향 0에서 16~70틱에 요율·뒤 횡력이 54회 반전한다. 통과 시간을 실차 성능 검증에 쓰지 않는다.

## 열과 해시

- 120 Hz, 헤더 다음 1틱부터 시작한다. [P14의 수직 관련 열](../79d-evo-contact/README.md#csv-읽기)은 유지했다. `Load`는 수직 하중, `Grip`은 횡슬립을 반영한 종력 예산, `Peak`는 마찰원 반경이다. `Fx, Fy`는 적용한 종·횡력 N, `V, Vlat`는 바퀴 좌표계의 노면 상대속도 m/s, `Angle`은 슬립각 rad다.
- 뒤 `Nm`은 차동기 출력 토크다. 부호가 다른 내부 전달이 있어도 합은 `rearNm`이다. 뒤 `Drive`는 이 전진 구간에서 `max(0,Fx)`다. 변속 중 회전 에너지가 노면으로 돌아올 수 있다. `Prev, Omega, carrierRadS`는 직전·현재 바퀴와 캐리어의 각속도 rad/s다. `Tread`는 `.355 × Omega`, `Slip`은 무하중일 때 0으로 표시한다. 무하중에서 헛도는 정도는 `Omega`로 읽는다.
- `Cap, RawLat`는 뒤 종력 한도·결합 전 횡력 N, `Rolling, Hand, Service, Drag`는 구름·사이드브레이크·서비스·엔진 감속을 원주력 N으로 환산한 값이다. `ResistNm`은 합산 저항 토크, `lockCapNm, lockNm`은 반축 간 마찰 상한과 왼쪽으로 전달하는 토크다. `lockKW`는 마찰 소산, `inertiaKW`는 회전 에너지 증감률, `integrationKW`는 수치 소산이다. `wheelKW`는 앞 구동 일률과 뒤의 부호 있는 종방향 노면 일률을 합친 값이다.
- 총 199열 중 `tick`부터 `rrSteer`까지 184열을 부호 있는 0까지 포함해 Float64 리틀엔디언으로 행 순서대로 이었다. `regenTorqueNm`부터는 회수와 에너지 열이다. 게임 기계 해시는 `63295ed95ada2b98d45d5b22bd751c74ddd2e38573f24dc8cc41723a37299369`, 대조 둘은 `1e0cf4b251665f847dbb1a619a221e35ae0753c634644dd03e59c46ecab5afca`다. 브라우저와 기본 대조는 4,284개 값이 다르며 최대 차이는 `frLimit`의 1.94×10⁻¹¹ N이다. 입력 해시는 셋 모두 `c25d67d89056e8aa911576db10a1ad569d60094d7fed704a684b9561c4a76f65`다.
