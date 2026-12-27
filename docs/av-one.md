# Race Plus의 통로와 변속 · Phase 70C

[직전 1.99.0](av-electric.md) `88e0faa0`과 [1.84.1 원본](av-baseline.md)을 보존한다. [2022년 양산 제원](https://media.mercedes-benz.com/en/article/f2612158-3abe-409c-8b75-6581489ee0f2), [2024년 기록차](https://media.mbusa.com/news/629090-min-mercedes-amg-one-breaks-its-own-lap-record-on-the-nurburgring-nordschleife), [AMG ONE 공식 사진과 소리](https://www.mercedes-amg.com/en/amg-one), [내연기관](https://www.mercedes-amg.com/en/technical-briefing-combustion-engine)과 [전동계](https://www.mercedes-amg.com/en/technical-briefing-hybrid-system)를 대조한다. 자료는 열람만 한다. 외부 표식·녹음·메시를 게임에 넣지 않는다.

- [이전 물리](legends-hybrid.md)의 축거 2720mm, 길이·폭·높이 4756·2010·1261mm를 기준으로 한다. 19·20인치 휠과 시각 폭 285·335mm를 적용하고 게임의 실효 반경 348mm, 앞뒤 하강 37·30mm, 윤거와 시점은 유지한다. 은색 측면과 빨간 서킷 사선의 창·펜더 경계를 맞추고 정면 3셀, 뒷등과 중앙 배기, 보닛에서 보이는 루버, 조향할 때 계기와 도로의 경계를 비교한다.
- 설계는 바람이 지나는 개구부와 좁은 천장을 따라가는 안, 차폭 양단의 조명과 뒤 날개·중앙 배기 위치를 먼저 정하는 안으로 나눈다. 같은 중성광과 젖지 않은 주행·제동 장면에서 비교한다. 구현과 수정은 용도별 두 안을 다시 비교한다. 날개와 루버가 서로 또는 덮개에 닿으면 제외한다.
- 음향은 세 배 회전 점화 성분과 중단되는 뒤축 하중, 전륜의 연속 음정과 터빈의 잔향 중 어느 것이 변속을 더 잘 읽히게 하는지 비교한다. 시간축은 고정하고 1단 출발과 변속, 재가속과 제동을 한 입력으로 남긴다. 가려진 V·S와 같은 속도의 대조는 [공통 기준](av-direction.md#identity)을 따른다. 개발 자료를 새 판정에서 배제한다.
- 표준 Chrome WebGPU 1440×900, DPR 1, quality, 48kHz 스테레오. 성능 계측은 하지 않는다. 배터리와 120Hz 위치·변속, 기록 키·고스트, 복구를 확인한다. 제품 완성 후의 사람 평가는 별도다.
