# ID.R 북쪽 사양 · Phase 70B

[1.84.1 원본](av-baseline.md)과 [직전 1.98.0](av-manthey.md) `3f072ed`를 보존한다. [기존 주행](legends-electric.md)의 물리 4·사양 1, 두 축 500kW, 단일 감속과 회생 입력 320kW, 게임 세션 165kWh, DRS 상태를 읽는다. 모델과 소리에서 동력과 저장 값을 바꾸지 않는다.

## 두 가정과 확인 순서

- [2019년 기술 자료](https://cdn.uc.assets.prezly.com/70a897bb-dc5d-40cd-ad65-3f1aa4ff8b8e/-/inline/no/20190424_IDR_Booklet_Weltpremiere_en.pdf#page=18)와 [기록 당일](https://www.volkswagen-newsroom.com/en/press-releases/605336-minutes-volkswagen-idr-sets-new-electric-record-on-the-nuerburgring-5045)의 파란 사양, [가변 날개](https://www.volkswagen-newsroom.com/en/press-releases/volkswagen-id-r-uses-formula-1-technology-for-optimal-aerodynamics-4849)를 대조한다. 5219×2350×979mm, 축거 2850mm, 타이어 330/40 R18. 자료의 윤거 1600mm와 게임 1932mm가 다르다. 접지 좌표·반지름 360mm를 고정하고 시각 폭 210mm를 330mm로 바꾼다. 외부 로고·리버리·메시·소리를 가져오지 않는다.
- 외형은 좁고 둥근 캐노피와 휠 포드 높이 차가 지배하는 안, 앞쪽 음각과 날개 아래의 열린 공간이 지배하는 안을 별도로 제작한다. 시점과 조명·조향을 맞추고 정면 광선·앞바퀴 덮개·측면 유리·뒤 터널·날개 개폐·시야에서 919와 구분한다.
- 음향은 모터 회전 차수 중심과 회생·타이어·바람 대비 중심을 따로 제작한다. 좌우·앞뒤 추월을 양쪽 역할에서 재생하고 정차·하중 전환과 복귀, 매 틱 에너지 수지를 비교한다. 전기차는 회전하는 구간만 익명화한다. 18종 검색은 [공통 V·S 기준](av-direction.md#identity)을 따른다. 정답을 열기 전에 개발·검증 표본과 판정기를 분리하고 고정한다.
