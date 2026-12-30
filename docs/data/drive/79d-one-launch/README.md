# 79D · ONE P12/V3 원자료

[대표 기구 승인 범위와 남은 가속 차이](../../../phase79d-one-launch.md) · [초안 #474](https://github.com/SaehwanPark/drive-lets-drive/pull/474) · [이전 P11/V2 원본](../79d-one/README.md) · [원본 9개 SHA-256](SHA256SUMS)

## 계측별 실행 커밋

| 자료 | 전체 SHA와 범위 |
| --- | --- |
| [기준 main](https://github.com/SaehwanPark/drive-lets-drive/tree/d79e828cd28ca85a132ce4956e3486af2e306ca0) | `d79e828cd28ca85a132ce4956e3486af2e306ca0` · P4/V1 |
| [보류한 첫 후보](https://github.com/SaehwanPark/drive-lets-drive/tree/9697014dec73a8826abfdafa724417d9ab3d6dc8) | `9697014dec73a8826abfdafa724417d9ab3d6dc8` · P11/V2. [7개 원자료](../79d-one/SHA256SUMS)를 그대로 유지했다. |
| [평지 가속](https://github.com/SaehwanPark/drive-lets-drive/tree/95a10b5da5914e9350249acbcf066f5a33a2d2a6) | `95a10b5da5914e9350249acbcf066f5a33a2d2a6` · P12/V3 물리. [기존 안내 계측](../../../../dev/duel/dynamometer.ts)의 발진 720틱을 [첫 200 km/h 통과](../../../../dev/legends/phase79d/one-launch.ts)까지 37틱 연장했다. |
| [정상 메뉴·화면](https://github.com/SaehwanPark/drive-lets-drive/tree/d4e4fe79156f047126a11bc243878c14b9f6e184) | `d4e4fe79156f047126a11bc243878c14b9f6e184` · [ONE 안내표](../../../../src/data/generated/legend-limits.json)를 반영했다. 평지 이후 물리 동작은 같다. |
| [같은 입력의 충전 여유 대조](https://github.com/SaehwanPark/drive-lets-drive/tree/90fe7826ee4ed5e2eaa87ffb0b34f31e69f883a0) | `90fe7826ee4ed5e2eaa87ffb0b34f31e69f883a0` · [두 내부 대조](../../../../dev/legends/phase79d/one-compare.ts). 정상 메뉴 이후 제품 코드와 관측 열은 같다. |

- [평지 요약](launch.json) · [757틱 전부](launch.csv.gz). Apple M1 Max, 120 Hz, 정지·평지·1단·8.4 kWh, 순정 Sport, 가속 1, 제동과 조향 0. `crossings`는 속도를 사이에 둔 두 틱의 선형 보간이다. 안내표의 `launch`는 720틱 시점의 속도를 0.1 km/h 단위로 반올림한 1930이다. 바인딩 `71c046a4`와 추적 해시 `0a36bfd737dab12e6f810cabb428623c588880e0a71cadde296e075afc1e419e`를 사용한다.
- [정상 메뉴와 입력](game.json) · [1,581틱 전부](game.csv.gz). 같은 M1 Max의 Chrome 159.0.8154.113 새 컨텍스트에서 1440×900 DPR1 WebGPU quality, 무음, 한낮, 추적 시점, Sport, 보조 100/100/100, 안내 켬. [메뉴](../../../../dev/legends/phase79d/play.ts)로 Nordschleife v1 → Apex One Hybrid → 타임 어택을 선택했다. [가상 표준 패드](../../../../dev/legends/phase79d/observe.ts)가 게임 입력 어댑터를 거쳤다. 개인 저장을 사용하지 않았다. 콘솔 오류는 0건이다. Three.js의 `Vertex attribute "uv" not found on geometry.` 경고와 영향은 미해결이다.
- [제동 4단 160 km/h](one-20488.jpg) · [재가속 1단 89 km/h](one-20630.jpg). 원본 JPEG이며 각각 944–978, 1,516–1,546틱 사이에 촬영했다. 파일명의 거리는 캡처 요청 기준이다. 정확한 촬영 틱은 미상이다. HUD에는 호환 AI 랩 없음이 표시된다. P/V·배터리는 계측으로 읽었다.
- `start.attachment`는 `one`, `revision`은 P12/V3, 실제 요청된 [one.glb](../../../../public/av/cars/one.glb)의 SHA-256은 `e61375469c1db9cc8e1b1d2ba85ea0b9cdd26bf9de7fbe5f67589fd21b978cff`다. 타이틀용 `ff_compact`도 요청됐다. [북쪽 코스](../../../../public/circuits/north.json)의 SHA-256은 `675502a769c25ad5cb7d0db11d77931fb33ba53b167345f2dd978b08f75f067f`다. 시드 71, 6,308번에서 6,436번의 20,645 m 첫 통과까지다.
- [대조 요약](comparison.json) · [기본 잔량](room.csv.gz) · [제동 직전 포화](full.csv.gz). 각 1,581틱 전부다. 같은 Node 환경에서 정상 게임 입력을 한 조건당 한 번 사용했다. 포화 사본에서만 843틱 계산 직전에 0.43081678368161036 kWh를 보충했다. `unchanged`는 이전에 main과 비교한 [17대의 고정 사양·판본](../79d-one/comparison.json)을 다시 해시로 확인한 결과다.

## 시뮬레이션 없이 검산하기

저장소 루트에서 Node 26 표준 라이브러리로 읽는다. 명령은 게임, 브라우저, 개인 저장에 접근하지 않는다.

```sh
(cd docs/data/drive/79d-one-launch && shasum -a 256 -c SHA256SUMS)
node dev/legends/phase79d/one-check.ts --launch
node dev/legends/phase79d/one-forces.ts
gzip -dc docs/data/drive/79d-one-launch/game.csv.gz | sed -n '1p;507,508p;844p;1430,1431p'
```

[수지 검산](../../../../dev/legends/phase79d/one-check.ts)은 각 CSV의 입력·하중·요구 한도·접지 일률·슬립 열·배터리를 재계산한다. 옵션을 생략하면 보존한 P11/V2를 검산한다. [가속 원인 분석](../../../../dev/legends/phase79d/one-forces.ts)은 P11의 663개 상태에서 한 조건씩 바꿔 힘을 계산하고 양 판본의 가속과 하중 0을 집계한다. 새 궤적이나 통과 시간을 예측하지 않는다.

- JSON의 들여쓰기를 정리한 뒤 파싱한 값이 같은지 확인했다. CSV와 JPEG는 원본 바이트다. [샘플러](../../../../dev/legends/phase79d/one-sample.ts)의 네 CSV는 모두 [같은 형식](../../../../dev/legends/phase79d/one-frames.ts)이다. 총 **147열**에서 앞 133열은 운동과 조작, 나머지 14열은 배터리·제동 분담이다. 해시는 `-0`을 포함한 행 순서의 Float64 리틀엔디언 바이트에 적용한다.
- `tick`은 1부터 시작한다. 위치·자세·차체 선속도·각속도·`speed`(km/h)·`s`(m)는 단계 종료 후 값이다. 접지점 종속도 `V`와 힘은 그 단계의 전달값이다. `controls` 각 행은 마지막 적용 틱(포함), `gas,brake,steer,digital,keyboard`다. 기록 키의 `keyboard:100:75`는 설정이다. 주행 중 수동 변속과 사이드브레이크는 쓰지 않았다.
- `clutch`는 0–1 결합 요구, `selectorSec`는 남은 기어 선택 시간이다. `rpm`은 표시 회전수, `crankRpm`은 뒤축·클러치 계산 회전수다. `dragN`은 차체 항력, `frontDownN/rearDownN`은 공력 하중이다. `frontSlipKW/rearSlipKW`는 양의 구동 슬립에 쓴 일률이다.
- `fl/fr/rl/rr`별 `Length`(m)는 서스펜션 길이, `Compression`은 요철을 포함한 압축률, `Spring`은 댐퍼를 합한 힘, `Support`는 안티롤바까지 반영한 지지력, `Load`는 타이어 계산 하중이다. `Peak`는 마찰 정점, `Grip`은 횡력을 고려한 종방향 한도, `Limit`은 전진 구동 한도다. 힘 단위는 N이다.
- `Nm`은 바퀴 토크 요구, `Drive`는 실제 구동력, `Service`는 서비스 제동력, `Drag`는 엔진 감속력, `Fx/Fy`는 부호 있는 종·횡력이다. `Slip`은 전달 후 추정한 양의 슬립률, `Tread`(m/s)는 앞선 틱의 슬립으로 구한 이번 축속 환산값이다. 제동 시에는 접지점 속도를 쓴다. `addedKWh`는 외부 보충 누계다.

`SHA256SUMS` 자체의 SHA-256은 `dd2f1732cfdd46dbd275361c9a4dc683c640162f8d5056cca91c72c9276e5322`다.
