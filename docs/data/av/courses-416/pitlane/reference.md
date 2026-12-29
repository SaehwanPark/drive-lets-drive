# GP · 직선의 끝에서 오른쪽이 열릴 때까지

[네 코스 순서](../README.md) · [사진 시점·출처·원본 해시](sources.csv) · [기존 FH6 관찰](../../78a/observations.md)

## 실제 장소

- [2003년 노면](<https://commons.wikimedia.org/wiki/File%3AStart-ziel_boden.JPG>)에서 왼쪽 방호벽과 철망 위로 둥근 관제실이 보인다. [2006년 반대편 관람석에서 본 피트동](<https://commons.wikimedia.org/wiki/File%3AN%C3%BCrburgring_Boxengasse_Panorama.jpg>) 양 끝에 둥근 유리층이 있고, 길게 이어진 흰 띠 위로 한쪽만 한 층 더 올라간다. [당시 보도 자료 9쪽](https://motor-kritik.de/sites/default/files/Fakten_N%C3%BCrburgring_allgemein.pdf#page=9)의 피트 통로 폭 16 m, 길이 381.40 m는 실제 통로의 수치다. 게임 벽과 차고의 간격, 경기선 또는 제동 거리로 환산하지 않는다.
- [NLS의 2009년 공사 기록](https://www.nuerburgring-langstrecken-serie.de/language/de/2009/02/27/neue-haupttribuene-bietet-platz-fuer-5000-fans/)에 따라 옛 보행교와 옛 관람석의 케이블은 제외한다. [시공사 기록](https://www.seitz-stahlbau.de/portfolio-item/umbau-des-nuerburgring-in-ein-freizeit-und-businesszentrum/)의 주 관람석은 길이 350 m, 지붕 폭 약 23.5 m 중 돌출 11.5 m다. NBS2 하부 시선에서 처마 안쪽에는 낮은 가로보가 이어지고 NBS3에서 끝벽과 뒤쪽 통로가 드러난다. NBS10은 부지 관계에만 쓴다.
- [Marc Lieb의 주행 설명](https://au.motorsport.com/elms/news/nurburgring-a-lap-with-marc-lieb/2341152/)은 직선 다음 첫 우회전이 좁은 헤어핀이라고 설명한다. [관람석 시점](<https://commons.wikimedia.org/wiki/File%3AMercedes-Arena_N%C3%BCrburgring.jpg>)에서 포장 바깥으로 모래가 벌어진다. [2009년 측면](<https://commons.wikimedia.org/wiki/File%3A2009_24h_Race_N%C3%BCrburgring_-_Mercedes_Grandstand.jpg>)의 위아래 파란 좌석과 좁은 유리층, [2016년 공중 시점](<https://commons.wikimedia.org/wiki/File%3AN%C3%BCrburgring%2C_Mercedesarena_105x.jpg>)의 펼친 부채 같은 처마, 층마다 끊기는 계단을 구분한다. 각 시기의 사진으로 최신 광고·좌석 수·조명·잔향을 단정하지 않는다.

## 게임에서 지킬 거리

[GP 데이터](../../../../../public/circuits/gp.json)를 [기존 해석기](../../../../../src/shared/circuit/track.ts)와 [표지 배치](../../../../../src/renderer/circuit-boards.ts)로 읽었다. 구간 번호는 0부터 센다.

| 지점 | 누적 m | y m | 읽을 단서 |
| --- | ---: | ---: | --- |
| 0 | 0 | 65.13 | 왼쪽 유리와 오른쪽 처마 사이로 열린 가속선, 출발 신호 |
| 146 / 162 / 178 | 469.56 / 521.04 / 572.53 | 하강 | 왼쪽 150 / 100 / 50 표지, 짙은 수목과 철망 구분 |
| 190 | 611.15 | 54.51 | 내리막 너머 바깥쪽 2단 관람석, 오른쪽 연석 |
| 200 | 642.89 | 53.03 | 좁아지는 안쪽 여유 폭과 회전 뒤 시야 |

기존 차고 칸·계단과 맞물리게 하며, 새 처마는 약 6.43 m씩 54칸에 걸친다. 관제실 반지름, 층고, 계단 폭, 관람석 곡률과 야간 조도는 게임에 맞춘 추정이다. 사진과 상표는 제작물에 넣지 않는다. 주행로, 장벽, 신호, 시간 측정, 충돌과 카메라를 그대로 쓴다.

낮 추적에서 FH-C07의 차 밑 접촉과 가까운 선의 흐름, 밤에는 FH-N의 헤드램프 감쇠와 반사 표지 순서를 비교한다. 실제 메뉴에서 진입해 운전석에서 표지와 출구가 남는지, 피트 끝과 첫 제동 전후에 엔진·노면·변속 소리가 분리되는지 기록한다. 두 자료 모두 주행 화면의 관찰 기준이다. 뉘르부르크링 지도나 실제 소리의 근거로 쓰지 않는다.
