# 79D · 919 Hybrid Evo P13/V2 원자료

[물리 근거와 알려진 한계](../../../phase79d-evo.md) · [검토 후보 #475](https://github.com/SaehwanPark/drive-lets-drive/pull/475) · [원본 10건의 SHA-256](SHA256SUMS)

## 수집 시점

| 자료 | Apple M1 Max에서 사용한 커밋 |
| --- | --- |
| [기존 P4/V1과 다른 17대](baseline.json) | [`96e7fafb53a4f9d97ea7ff2dff123a8ceaa8cf35`](https://github.com/SaehwanPark/drive-lets-drive/commit/96e7fafb53a4f9d97ea7ff2dff123a8ceaa8cf35) · #474 병합 직후 main |
| [P13/V2 구동과 기록 분리](../../../../src/physics/hybrid-drive.ts) | [`1d2ce1078b53294282101c4e17bd82a53357daa0`](https://github.com/SaehwanPark/drive-lets-drive/commit/1d2ce1078b53294282101c4e17bd82a53357daa0) |
| [안내 계측 중 평지 발진](launch.json) · [720틱](launch.csv.gz) | [`4992a2936bb82cd91d7bbff0a241bf1bab876b46`](https://github.com/SaehwanPark/drive-lets-drive/commit/4992a2936bb82cd91d7bbff0a241bf1bab876b46) |
| [안내 적용 후 실제 게임](game.json) · [1,446틱](game.csv.gz) | [`759597bdd517d3e590193f661da85a1bf0a39e78`](https://github.com/SaehwanPark/drive-lets-drive/commit/759597bdd517d3e590193f661da85a1bf0a39e78) |
| [동일 입력 대조](comparison.json) · [기본 여유](room.csv.gz) · [제동 직전 만충](full.csv.gz) | [`b5a43d4e594e7eca7fdea8d49f1c494b168b305a`](https://github.com/SaehwanPark/drive-lets-drive/commit/b5a43d4e594e7eca7fdea8d49f1c494b168b305a) · 실행 코드는 게임과 동일 |

- **평지** · Node 26.15.1, 정지 1단, 기본 보조 100/100/100, Sport, 6 kWh, `straight` 지점 350, 시드 731. [안내 측정](../../../../dev/duel/legend-limits.ts)에 관찰을 붙여 추가 발진 없이 첫 6초를 남겼다. 100 / 200 km/h 통과 시각은 첫 통과 틱과 직전 틱 사이를 선형 보간한다. 안내 `launch` 2354는 6초 속력을 0.1 km/h 단위로 반올림했다. 12개 속도에서 유효 선회 표본은 9 / 10 / 10 / 10 / 10 / 10 / 7 / 5 / 4 / 3 / 3 / 3개다. [가이드](../../../../src/data/generated/legend-limits.json)의 바인딩은 `588cacec`, 발진과 속도별 표본을 합한 추적 해시는 `73d0a2b224a276dd71ccdda161ba51b6513cb7b0de696b1072e732b787113dd5`다.
- **정상 메뉴** · Chrome 159.0.8154.113 독립 세션에서 한낮, 1440×900 DPR1 WebGPU quality, 무음, 추적 시점. [실제 메뉴](../../../../dev/legends/phase79d/play.ts)로 Nordschleife v1 → Proto 919 Evolution → 타임 어택을 골랐다. T13 이전 지점 6,308에서 6,436의 20,645 m 첫 통과까지다. Sport와 스포츠 안내, 기본 보조를 썼다. [표준 가상 패드](../../../../dev/legends/phase79d/observe.ts)의 조향은 시드 71의 개발용 운전자, 가감속은 별도 거리와 속도 기준이다. 사용자 저장에 접근하지 않았다.
- **화면** · [제동 184 km/h · 4단](evo-20488.jpg)은 839~869틱, [재가속 87 km/h · 1단](evo-20630.jpg)은 1,379~1,407틱 사이에 촬영했다. 파일명은 요청 지점이며 특정 틱을 뜻하지 않는다. HUD에 5:19.550과 호환 AI 랩 없음이 보인다. P13/V2·배터리는 계측에서 읽었다. 페이지 오류는 0건이고 `THREE.AttributeNode: Vertex attribute "uv" not found on geometry.` 경고가 있었다. 원인과 영향은 미확인이다.
- **리소스** · 게임에서 장착한 `evo`의 [GLB](../../../../public/av/cars/evo.glb) 11,246,832바이트, SHA-256 `5643c0bbaee4c6cca8a46ea9a6deac114db3ec3e3fa46e5009a7dc55c3abec86`. 타이틀의 `ff_compact`도 요청했다. [코스](../../../../public/circuits/north.json)는 `675502a769c25ad5cb7d0db11d77931fb33ba53b167345f2dd978b08f75f067f`다. 구판 AI 고스트 요청은 없었다.
- **대조** · [재생기](../../../../dev/legends/phase79d/one-compare.ts)에 실제 입력을 주고 같은 조건으로 두 사본을 계산했다. `full`에서만 768틱 직전에 .07541283868222859 kWh를 추가했다. 142개 기계열은 두 사본에서 동일하다. 브라우저와 수치 차이를 직접 볼 수 있도록 네 CSV 모두 157열 전체와 부호 있는 0을 남겼다. JSON은 들여쓰기 전후 값이 같은지 확인했다. CSV 압축본과 JPEG는 수집한 바이트 그대로다. `unchanged`의 사양 해시는 각 `mountainPreset` 결과의 JSON 직렬화에 대한 SHA-256이다.

## 주행 없이 다시 확인하기

저장소 루트에서 실행한다. 첫 두 명령은 저장한 값만 읽는다. 마지막 명령은 기존 노면 삼각형과 직전 차체 자세로 닿는 거리를 계산한다. 브라우저와 시뮬레이터를 실행하지 않는다.

```sh
(cd docs/data/drive/79d-evo && shasum -a 256 -c SHA256SUMS && shasum -a 256 SHA256SUMS)
node dev/legends/phase79d/one-check.ts --evo
node --import tsx dev/legends/phase79d/evo-clearance.ts
```

[공통 검산기](../../../../dev/legends/phase79d/one-check.ts)와 [919 전용 계산](../../../../dev/legends/phase79d/sprint-check.ts)은 타이어 하중·힘, 축속·토크·열, 좌우 제동 요구와 회생, 배터리 잔량과 손실을 확인한다. [접촉 검산기](../../../../dev/legends/phase79d/evo-clearance.ts)는 기록된 이전 자세가 없는 첫 틱을 제외한다. `SHA256SUMS` 파일의 SHA-256은 `eadf9e7553570a4768b99f75724c7e8a40373e0aade9c6c002f249c509116b26`다.

### 열과 해시

- 120 Hz, 첫 줄 헤더. 1부터 시작하는 `tick`의 행 번호는 틱 + 1이다. 예를 들어 3→4단 전환은 526–541틱, 서비스 제동은 768–1,163틱, 재가속의 접지 교대는 1,378·1,401틱을 본다. `s`·`offset`은 m, `speed`는 km/h, `steerRad`은 rad, `yaw`는 rad/s다.
- `controls` 각 행은 마지막 틱(포함)과 `gas,brake,steer,digital,keyboard`다. 378개 행을 펼친 입력은 게임과 두 대조에서 `bacd28f3659a4743366e49b3921e9ea0f21fb7dbfd8c6dc22dfa587dd2b2bfef`다. 키의 `keyboard:100:75`는 저장 설정이다. 수동 변속과 사이드브레이크 입력은 없다.
- 기계 해시는 행마다 `tick`부터 `rrSteer`까지 142열의 Float64 리틀엔디언 바이트를 이어 계산한다. 게임 `3f589ea1636ac465007b9d1cdf61dff47bb300a05ec07558078c70a604a5b245`, 두 내부 사본 `f2eb9210a0905bcfaf0dba403bd7942799c0435b0895525620bac0cf05d773ad`다. `regenTorqueNm`부터는 충전 여유에 따라 달라질 수 있는 에너지 열이다.
- `rpm`은 표시값, `crankRpm`은 V4 전달 계산값, `mguRpm`은 앞 두 바퀴의 평균 둘레 속력으로 구한 값이다. `boost`는 과급, `boostRequest`는 전륜 전개 요구, `clutch`는 뒤 결합률이다. `brakeYawRequestNm`과 `brakeYawNm`은 각각 좌우 압력 조정 목표와 여유를 반영한 요청이다.
- 각 바퀴 `fl/fr/rl/rr`의 `V`와 `Tread`는 접지·둘레 속도(m/s), `Slip`은 이번 틱의 구동 요구로 계산한 비율이다. `Length`는 m, `Compression`은 압축률, `Spring/Support/Load`는 댐퍼 포함 스프링 힘·안티롤바 반영 지지력·타이어 하중이다. `Peak/Grip/Limit`은 마찰 정점·횡력을 고려한 종력 여유·구동 한도다.
- 바퀴 `Nm`은 토크 요구, `Drive`는 전달된 구동력, `BrakeTarget/Service`는 압력 조정 후 요구와 실제 서비스 제동력, `Drag`는 엔진 감속력, `Fx/Fy`는 부호 있는 종·횡력이다. 힘 단위는 N이다. `flRegen/frRegen`은 양쪽 앞 회수력, `addedKWh`는 외부 보충 누계다.
