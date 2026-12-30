# 79D · Apex One Hybrid P11/V2 검수 자료

[관측값과 한계](../../../phase79d-one.md) · [후보 #474](https://github.com/SaehwanPark/drive-lets-drive/pull/474) · [일곱 파일 SHA-256](SHA256SUMS)

## 원본과 대조

| 파일 | 내용 |
| --- | --- |
| [game.json](game.json) · [game.csv.gz](game.csv.gz) | 정상 메뉴 한 번. 시작 시 장착 GLB·설정·판본·기록 키, 패드 입력, 캡처 두 구간, 변속과 제동, 전체 1,452틱 |
| [제동 화면](one-20488.jpg) · [재가속 화면](one-20630.jpg) | 원본 JPEG. 각각 836–868틱, 1,390–1,428틱 사이에 촬영했다. 파일명의 거리는 요청 기준이다. HUD 숫자는 해당 구간 안에서 읽는다. |
| [comparison.json](comparison.json) | P4/V1과 P11/V2의 질량·관성·감속비, 평지 지지 하중, 다른 17대의 사양 해시와 판본, 동일 입력의 두 내부 대조 |
| [room.csv.gz](room.csv.gz) · [full.csv.gz](full.csv.gz) | 노면과 조작을 고정한 내부 대조. 전자는 정상 충전 여유, 후자는 743틱 계산 직전에만 외부에서 0.4173397590520942 kWh를 보충했다. 이후 `addedKWh`는 누계다. |

Apple M1 Max에서 Chrome 159.0.8154.113의 새 컨텍스트로 Nordschleife v1 → Apex One Hybrid → 타임 어택을 선택했다. WebGPU quality 1440×900 DPR1, 무음, 한낮, 추적 시점, Sport와 기본 보조(100/100/100), Sport 안내 켬. 실제 사용자 프로필과 저장소에는 접근하지 않았다. 콘솔 오류 0건. Three.js의 `Vertex attribute "uv" not found on geometry.` 경고가 있었고 원인과 화면에 미친 영향은 미확인이다.

- [정상 메뉴 계측기](../../../../dev/legends/phase79d/play.ts)는 개발 서버에서만 [가상 패드·관측기](../../../../dev/legends/phase79d/observe.ts)를 연결한다. `start.attachment`는 렌더러에 장착된 `one`이다. 타이틀용 `ff_compact`도 요청됐다. 파일은 [차량 장부](../../../../src/shared/car-models.json)의 `av/cars/one.glb`, SHA-256 `e61375469c1db9cc8e1b1d2ba85ea0b9cdd26bf9de7fbe5f67589fd21b978cff`다.
- [코스](../../../../public/circuits/north.json) SHA-256 `675502a769c25ad5cb7d0db11d77931fb33ba53b167345f2dd978b08f75f067f`. 6,308번에서 T13 이전 6,436번의 20,645 m 첫 통과까지, 고정 120 Hz, 시드 71. 제동 중 HUD는 4단 170 km/h, 재가속 중 1단 93 km/h다. P/V와 배터리는 계측기에서 읽었다.
- [대조 코드](../../../../dev/legends/phase79d/one-compare.ts)는 Node 26.15.1에서 포화 대조를 먼저 수행했고, 브라우저와의 미세한 수치 차이를 분리하기 위해 같은 런타임에서 정상 여유도 확인했다. 추가 코스 주행이나 별도 운전자 조정 없이 원래 5개 입력 열을 그대로 사용한다.

## 실행 커밋

| 용도 | 전체 SHA |
| --- | --- |
| [기준 main · ONE P4/V1](https://github.com/SaehwanPark/drive-lets-drive/tree/d79e828cd28ca85a132ce4956e3486af2e306ca0) | `d79e828cd28ca85a132ce4956e3486af2e306ca0` |
| [P11/V2 안내 계측](https://github.com/SaehwanPark/drive-lets-drive/tree/72ae99f15080e2c5dbea15aff2e77bc8c48fc77c) | `72ae99f15080e2c5dbea15aff2e77bc8c48fc77c` |
| [안내표 반영](https://github.com/SaehwanPark/drive-lets-drive/tree/185e0660ecc843d3c5087ad880f6deb11f876041) | `185e0660ecc843d3c5087ad880f6deb11f876041` |
| [게임·화면·원시 입력](https://github.com/SaehwanPark/drive-lets-drive/tree/73064313454a66b6b0c88b1384159b130de74f40) | `73064313454a66b6b0c88b1384159b130de74f40` |
| [충전 여유 대조 및 17대 확인](https://github.com/SaehwanPark/drive-lets-drive/tree/1052fdd3dfb5d7c4cbf519aa38f1d082a0d70986) | `1052fdd3dfb5d7c4cbf519aa38f1d082a0d70986` |

정상 메뉴 이후 제품 코드와 안내표는 그대로다. [안내표](../../../../src/data/generated/legend-limits.json)의 `one.trace`는 `94d04c5ba0c132c5d7e82c660c6dccea2c8add58a38755a47b5b0883df1079ac`, 바인딩은 `3af889a5`다.

## 검산과 열 정의

저장소 루트에서 다음 명령으로 [독립 검산기](../../../../dev/legends/phase79d/one-check.ts)를 실행할 수 있다. Node 26 표준 라이브러리만 사용하며 게임 실행이나 저장소 쓰기는 없다.

```sh
(cd docs/data/drive/79d-one && shasum -a 256 -c SHA256SUMS)
node dev/legends/phase79d/one-check.ts
gzip -dc docs/data/drive/79d-one/game.csv.gz | sed -n '1p;406,407p;744p;1377p'
```

각 CSV는 헤더 뒤에 **1,452행 × 109열**을 보존한다. JSON은 읽기 쉬운 형태로 줄을 나누고 값의 동등성을 확인했다. 압축 CSV와 두 JPEG는 캡처 바이트 그대로다. [샘플러](../../../../dev/legends/phase79d/one-sample.ts)와 [저장 형식](../../../../dev/legends/phase79d/one-frames.ts)을 함께 볼 수 있다.

- `tick`은 1부터 시작한다. `s/offset`은 코스 진행·횡위치 m, `speed`는 km/h, `yaw`는 rad/s다. 위치·자세·선속도·각속도는 단계 종료 시점, 접지 속도·힘과 구동축 계산은 그 단계에서 물리 엔진에 전달한 값이다. `rpm`은 게임 엔진 표시용 회전수, `crankRpm`은 뒤 접지 경로와 클러치로 구한 축 회전수다.
- `controls`의 한 행은 그 입력을 유지한 마지막 틱(포함), 가속·제동·조향·디지털 여부·키보드 반응 값이다. CSV의 `gas,brake,steer,digital,keyboard`와 같다. 기록 키의 `keyboard:100:75`는 기본 설정이다. 실제 입력 경로는 가상 표준 패드다. `pedal,service,steerRad,counterRad`는 보조 처리 후 명령이다. 사이드브레이크 및 수동 변속은 사용하지 않았다.
- `fl/fr/rl/rr`은 좌전·우전·좌후·우후다. `V`는 종방향 접지 속도 m/s, `Load/Grip`은 하중·가용 종력 N, `Nm`은 바퀴 구동 요구 N·m다. `Drive/Service/Drag`는 실제 전달한 구동·서비스 제동·엔진 감속 N, `Fx/Fy`는 구름저항 포함 종력과 횡력 N, `Steer`는 실조향 rad다. `flRegen/frRegen`은 해당 서비스 제동 중 회생 몫 N이다.
- `engineNm/crankNm`과 `frontNm/rearNm`은 접지 최종 제한 전 요구다. `engineKW/crankKW/frontKW`는 전달된 일과 손실로 다시 구한다. `wheelKW`는 구동에 쓴 양의 바퀴 일률이다. `motorKW`는 전륜과 크랭크, 압축기의 합이다. `deliveredKWh/recoveredKWh`는 공급 후·회수 전 기계 에너지 누계, `lossKWh`는 배터리 경계 손실 누계다.
- 해시는 열 순서대로 각 틱을 이어 붙인 little-endian Float64 바이트의 SHA-256이다. 부호 있는 0을 보존한다. 원시 입력 5열은 모두 `3dab641e2bac86025963a93a0f5ce761f153439880717a3eeca373dde946ef48`이다. 운동 해시는 `tick`부터 `rrSteer`까지 첫 95열로 계산한다. 배터리와 회생·마찰 분담 등 뒤 14열은 제외한다.

| 95열의 SHA-256 | 관측 범위 |
| --- | --- |
| `42a0513af298e1d71498177ab28af7d4207000aaada6544d96e9590641db017b` | 정상 게임 |
| `d6e02da9ac8dea15dc0662ec9cafcb04ccca5976ab969b7dad0201419ddd2268` | 내부 정상 여유와 포화 대조가 서로 정확히 일치 |

브라우저와 내부 정상 대조에서는 137,940개 운동 값 중 1,297개가 달랐다. 가장 큰 절대 수치 차이는 우전 횡력 1.4552×10⁻¹¹ N이다. 위치·자세·선속도·각속도·기어·입력과 서비스 제동량은 일치했다. 단일 틱을 특정할 수 없는 화면과 달리 세 CSV는 같은 틱끼리 대조할 수 있다.
