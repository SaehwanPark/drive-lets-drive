# 일반차의 외형과 동력원 · Phase 71

[참조와 제작 원칙](av-production.md) · [63B의 고정 정답](../dev/av/blind/key.json) · [게임 사양](../src/shared/presets.ts) · [검증](av-direction.md#identity)

## 기준 차와 게임의 차이

[1.101.0](av-919.md) `3fdb2906`에서 시작한다. 참조차의 세대·트림은 디자인과 소리를 결정한다. 게임은 기존 이름과 저장 ID, 차대·질량·휠·구동 배분·엔진 곡선과 전진 6단을 유지한다. 참조차의 사진·영상·로고·음원은 열람에만 쓴다. 도심 일반차의 운전석은 모두 왼쪽이다.

| ID와 기준차 | 실차 축거 mm · 최고 출력 · 전진 | 게임 축거 mm · Nm · 레드라인 kW @ rpm | 형상과 동력원 |
| --- | --- | --- | --- |
| ff_compact · [1991 Civic SiR EG6](https://www.tc-v.com/specifications/honda/civic/sir_mt_1.6/15944/) | 2570 · 170PS · 5MT | 2560 · 260 · 167.8 @ 6600 | 3도어의 짧은 해치, 앞쪽 직렬 4기통 고회전 흡기 |
| ff_exec · [2002 Accord 24S CL9](https://gazoo.com/catalog/maker/HONDA/ACCORD/200210/2003731/) | 2670 · 200PS · 5AT | 2820 · 325 · 199.1 @ 6300 | 긴 뒷문과 별도 데크, 앞 2.4L 직렬 4기통의 중역과 실내 차음 |
| fr_coupe · [1999 Silvia Spec-R b S15](https://gazoo.com/catalog/maker/NISSAN/SILVIA/199901/1501995/) | 2525 · 250PS · 6MT | 2700 · 365 · 256.1 @ 7200 | 가는 전후 렌즈와 2도어, 앞 직렬 4기통 터빈 |
| fr_grand · [1993 Supra RZ JZA80](https://www.toyota-global.com/company/history_of_toyota/75years/vehicle_lineage/car/id60006850/index.html) | 2550 · 280PS · 6MT | 2800 · 445 · 305.7 @ 7100 | 긴 코와 뒤 어깨, 앞 직렬 6기통 순차 과급 |
| awd_hatch · [2014 Golf R Mk7 5도어](https://www.auto-data.net/en/volkswagen-golf-vii-5-door-r-2.0-tsi-300hp-4motion-dsg-52617) | 2630 · [300PS · 6DSG](https://www.volkswagen-newsroom.com/en/the-new-golf-r-2432) | 2620 · 390 · 262.7 @ 6900 | 굵은 C필러와 짧은 뒤, 앞 직렬 4기통 과급과 변속 |
| awd_rally · [2014 WRX STI VAB](https://toyota.jp/ucar/catalog/brand-SUBARU/car-WRX_STI/201408/10092472/) | 2650 · 308PS · 6MT | 2640 · 470 · 329.8 @ 7200 | 넓은 4도어와 스쿠프, 앞 수평대향 4기통 터보 |
| rr_targa · [2014 Targa 4S 991.1](https://newsroom.porsche.com/dam/jcr%3A77b0aa7b-528a-44a0-9ee9-ea21d8fdf206/2014_Tech_Specs_Porsche_911_Targa_Models.pdf#page=1) | 약 2450 · 400hp · 7MT | 2570 · 380 · 270.1 @ 7300 | 바·뒤 유리와 후방 수평대향 6기통의 개방감. 실차 AWD와 달리 게임은 RR |
| rr_classic · [1992 Carrera RS 3.6 964](https://www.elferspot.com/en/magazine/porsche-964-portrait-facts-specifications/) | 2272 · 260PS · [5MT](https://www.elferspot.com/en/car/porsche-964-carrera-rs-1992-3197042/) | 2540 · 405 · 295.5 @ 7500 | 원형등을 감싼 돌출 펜더와 낮아지는 지붕, 뒤 공랭 수평대향 6기통 |

게임 kW는 [토크 곡선](../src/physics/drivetrain.ts)의 순정 계수 × 최대 토크 × 레드라인 rpm × π / 30000으로 구했다. 변속·주행 손실 전 단일 회전수의 이론값이다. 실차 열은 제조사·카탈로그의 최고 출력 기준이다. Targa의 미국 제원표는 축거를 96.4인치로 표시한다. 번호와 차명은 게임에 추가하지 않는다.

## 71A · Civic Hatch와 911 Heritage

- [Honda의 출시 자료](https://global.honda/jp/news/1991/4910910.html)와 [B16A 동작](https://global.honda/en/tech/engine/car/B16A_integra_vtec/), [EG6 전후·측면·실내](https://jdm-expo.com/vehicle-inventory/779-honda-civic-sir-sale.html)와 [특별 사양의 후면 개구](https://jota-garage.com/normale/stock2/EG6SIRS.html)를 대조한다. 중고차의 차고·휠·부착물은 따라가지 않는다. 왜건처럼 뻗은 뒤 지붕과 직립 유리를 피한다.
- [964 RS의 전후·측면·실내와 엔진실](https://www.canepa.com/photo-gallery/1992-porsche-911-carrera-rs6256/)에서 앞 펜더보다 낮은 보닛, 뒤 유리와 그릴의 연결, 좁은 전폭 렌즈와 단일 배기구, 깊은 원형 계기를 구분한다. 앞등과 펜더가 나란히 낮은 기존 쿠페를 대조군으로 쓴다.
- 설계 A는 차축과 창 비율, B는 등화와 엔진 위치에서 시작한다. 구현과 수정도 두 안을 각각 익명·역순으로 비교한다. 순정·튜닝의 물리 입력과 상태를 고정하고 8대의 기통·배치·과급을 음향에서 명시한다. 미디어가 없으면 기존 주행이 계속되어야 한다.
- Chrome 기본 WebGPU 1440×900, DPR 1, quality, 48kHz 스테레오. 새 두 차의 V·S와 변경된 기능·복구만 확인한다.
