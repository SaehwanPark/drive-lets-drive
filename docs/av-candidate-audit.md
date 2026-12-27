# 1.114.2 로컬 후보 독립 비교감사

> **역사 기록 전용:** 당시의 참조·판정·재현 절차이며 [현행 드라이빙 참조 범위](av-direction.md#visual)의 입력·기준이 아니다. 우마무스메와 비운전 게임 인용 및 옛 `dev/av/references.json`은 현행의 필수·선택·간접 참조에서 전면 배제한다.

[77B 후보](av-candidate.md) · [76B 기록실](data/av/76b/index.html) · [원 판정](av-master.md) · [보존 범위](av-preservation.md) · [후속 구현과 장면](av-audit-fixes.md)

**가장 먼저 손볼 장면은 첫 승차다.** 정차 지점은 잘 보이는데 정작 손님이 차에 타는 순간이 약하다. 기존 검수가 확인한 차체 분리·진행로 가독성은 유효하다. 그 결과만으로 공간의 일관성이나 차 안의 마감까지 FH6와 동급이라고 판단할 수 없다.

## 관측 범위

- main 7c4050af, 게임 d4154c35. M1 Max Mac Studio에서 77B 해제본의 첫 화면을 임시 Chrome 프로필로 열었다. 기본 WebGPU 어댑터 사용 가능, 1440×900 DPR 1, quality, 48kHz 스테레오 기준. 새 관측은 자유 연습 한 번이다. 기존 [차종별 판정](av-atlas.md), 영상과 게임음을 재사용했다. 새 빌드·전수 검사·성능 측정·공개 배포는 없었다.
- 주 비교는 [FH6 공식 소개](https://forza.net/news/forza-horizon-6-coming-may-2026)의 [City Free Roam](https://cdn.forza.net/strapi-uploads/assets/massive_Forza_Horizon6_Pre_Order_Gameplay_03_City_Free_Roam_16x9_WM_1f6e379b8b.jpg)이다. 낮, 추적, HUD 켬, 65mph 표시. 실내는 [Red Bull 플레이 화면](https://www.redbull.com/int-en/forza-horizon-6-review)의 [운전석 접전](https://img.redbull.com/images/q_auto%2Cf_auto/redbullcom/2026/5/12/dlusn6ooiimizunsroye/forza-horizon-6-cockpit-gameplay)을 봤다. 모두 정지 화면으로 촬영 기기·렌더 해상도·입력은 미확인이다. [기존 목록](../dev/av/references.json)의 F2·3·5·6은 연출 스틸, F9는 산길 조감이라 기본 카메라나 실제 속도 비교에서 제외했다. U1의 측면 질주는 배경과 주체 분리만 참고했다.
- 외부 게임을 조작하거나 음향을 청취하지 않았다. 외부 자산을 가져와 게임에 쓰지 않았다. 사람 구매자의 선호, 실차 일치도와 절대적인 우열은 확인하지 않았다.

## 다음 작업 순서

1. **[승차 동작 #325](https://github.com/SaehwanPark/drive-lets-drive/issues/325)** · [도심 영상](data/av/76b/city.mp4) 끝 1.1초를 보면 오른쪽 손님이 팔을 내리고 인도에 선 자리에서 흐려진다. 핀과 그림자가 빠지고 좌상단에 252m 우회전이 뜬다. [구현](../src/renderer/waiting-passenger.ts)은 승차 진행에 따라 투명도를 줄인다. [도심음](data/av/76b/city.flac)의 감속과 짧은 신호는 정차를 잘 알리지만 시선을 차 옆에 둔 채로는 탑승 완료를 알아보기 어렵다. 기존 대기 시간 안에 차 쪽으로 향하는 동작이나 완료 표시를 비교할 가치가 있다. FH6에 운송 규칙을 대응시키지 않았다.
2. **[Civic 운전석 #326](https://github.com/SaehwanPark/drive-lets-drive/issues/326)** · 운전 연습 → Civic Hatch (FF) Comfort → Enter → V 두 번 → W. [44km/h 원본](data/av/audit/civic.jpg)에서 전방 유도선과 1단·속도는 선명하다. 왼쪽 송풍구 아래 날개는 계단처럼 끊기며 계기 덮개 양 끝과 대시보드의 접점이 모호하다. FH6 접전 화면에서는 원형 송풍구의 외곽과 계기 후드 아래 음영이 부품의 깊이를 만든다. 차종과 운전대 형태는 다르다. 이 한 장에서 메시 관통이나 다른 차의 결함까지 단정하지 않는다.
3. **[시청 앞 거리의 빛 #327](https://github.com/SaehwanPark/drive-lets-drive/issues/327)** · FH6에서는 보도에서 횡단보도까지 이어지는 건물 그림자와 뒤창에 비친 입면이 도로 폭을 짐작하게 한다. [필라델피아](data/av/76b/city-road.jpg)는 포장 입자·차선·타이어 아래 그림자와 지붕 광택이 보이나 긴 창문 열 옆을 지날 때 차도와 뒤창에서 건물 경계를 따라가기 어렵다. 속도·구름·도로 재질이 달라 밝기와 흐림의 양은 비교하지 않았다. 신호와 승차 면을 유지하면서 한 블록의 차광 또는 반사 변화를 먼저 볼 만하다.

## 별도 이슈를 보류한 이유

- **경주와 추격** · [남쪽 2대](data/av/76b/south.mp4) 약 1.5~2초에 불투명한 왼쪽 지도 뒤로 상대 후미가 들어간다. FH6 자유주행의 반투명 지도보다 아래 도로를 많이 가린다. 그래도 89→96km/h 구간에 상대 앞끝·옆창과 순위 교체가 남는다. [8대 출발](data/av/76b/session-driving.jpg)의 밀집한 번호만으로 차간 거리를 재기는 어렵지만 전방 대열은 보인다. 이 표본에서 잘못된 차선 선택이나 판정 누락은 확인되지 않았다.
- **풍경과 속도** · [하루나 심야](data/av/76b/down.mp4) 54→148km/h에서 가드레일 반사판과 점선이 빨라지고 [주행음](data/av/76b/down.flac)이 두 번 꺾인다. 경주의 순간 순위와 달리 앞선 뒤에도 추월 유지 시간이 올라가므로 계속 간격을 벌릴 이유가 보인다. 억새는 우측에 밝은 띠를 만들지만 옆차와 중앙선은 이어진다. [아침 여관](data/av/76b/up-road.jpg)의 가까운 지붕과 굽이처럼 거리를 구별할 표지는 적다. 직선 한 곳에서 시선 이탈을 입증할 수 없다.
- **차종의 개성** · R32의 네 등과 흰 경주차의 넓은 윙은 추적 중에도 갈린다. [76A 표본 목록](data/av/76a/verdicts.json)의 저속 0번 [NSX](data/av/68c/take1/questions/sound/f7772d68cb293ff2ba1b105501fc1e33.wav)는 이어지는 낮은 울림, [ONE](data/av/70c/audio/ear/questions/sound/b13fb8e02c48fc32159a0060210a1d2a.wav)은 거친 맥동이 두드러졌다. 답을 알고 들은 과거 표본이다. [ONE의 저속 두 오답](av-one.md)은 남지만 최종 혼합음에서도 혼동된다는 증거는 부족하다. [FH6 공식 설명 8항](https://forza.net/en-GB/news/forza-horizon-6-features)은 녹음과 터보·배기음 제작 방식의 간접 근거다. 음질이나 핸들링의 상대 순위를 매기지 않았다.

후속 구현 시 [공통 기준](av-direction.md#checks)에 따라 해당 장면만 확인한다. 이번 감사는 기존 통과 판정과 버전을 유지한다.
