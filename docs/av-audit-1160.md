# 1.116.0 3차 비교감사 · 후진할 때 뒤집히는 제동 신호

**후진 가속 중 제동등이 밝아지고 실제로 브레이크를 밟으면 어두워진다.** 뒤로 움직이는 동안 흰 후진등과 R 표시는 맞는다. 주차 위치를 조정할 때 차만 보고는 제동을 시작한 순간을 반대로 읽게 된다. 감속음도 같은 구간에서 잘못 작동한다. 한 장면에서 함께 고칠 문제다.

## 자유 연습에서 한 번의 방향 전환 입력

main `1e13830c`의 로컬 Vite 첫 화면 → 운전 연습 → Civic Hatch (FF) 순정 Comfort → 아스팔트 자유 연습. M1 Max Mac Studio, Chrome 159.0.8154.113 기본 WebGPU 1440×900 DPR 1, quality, 기본 추적, 시드 20261219, 라디오 0. [키보드 시계](../dev/browser/keyboard.ts)로 60Hz 화면마다 물리 두 틱을 진행했다. 정지에서 1~210틱 S, 211~334틱 W. 끝까지 R이었다.

| 화면 | HUD | 차체 기준 전진 속도 | 종가속도 | 상단과 양옆 제동등 | 감속음 목표 게인 |
| --- | --- | --- | --- | --- | --- |
| [210틱 후진 가속](data/av/audit/reverse-drive.jpg) | R 35 km/h | −9.68 m/s | −0.635 g | 밝음 | 0.296 |
| [250틱 후진 제동](data/av/audit/reverse-brake.jpg) | R 29 km/h | −7.68 m/s | +0.704 g | 어두움 | 0 |
| 334틱 계속 제동 | R 8 km/h | −2.00 m/s | +0.819 g | 꺼짐 신호 | 0 |

[게임 믹스 3초](data/av/audit/reverse.wav)는 [녹음기](../dev/duel/recorder.ts)의 48kHz 스테레오 OfflineAudioContext 출력이다. 약 1.75초에 S에서 W로 바꾼다. 엔진 소리가 올라갔다 내려오며 혼합음만으로 감속 공명을 따로 가려내기는 어렵다. 표는 실행 중 ContactSound.update에 들어온 차량 상태와 brake.level의 setTargetAtTime 첫 인자를 관찰한 값이다. 최종 음량이나 사람이 들을 확률을 뜻하지 않는다. 세 지점의 타이어 판정은 모두 quiet다.

## 어디서 어긋나는가

[바퀴 제동력](../src/physics/vehicle-rig.ts#L1226)은 R에서 W에 해당하는 throttle을 쓰고 [엔진 부하](../src/physics/vehicle-rig.ts#L2087)는 S에 해당하는 brake를 쓴다. 관측한 부하는 1→0이었다. 그러나 [제동등](../src/physics/vehicle-rig.ts#L2106)은 기어와 무관하게 brake를 읽는다. [감속 공명](../src/audio/contact-sound.ts#L104)은 이 등화 신호와 음의 종가속도를 함께 요구한다. 후진 제동에서는 종가속도가 양수라 등화만 고쳐도 소리는 돌아오지 않는다.

## 참조와 비교한 범위

- [FH6 City Free Roam](https://cdn.forza.net/strapi-uploads/assets/massive_Forza_Horizon6_Pre_Order_Gameplay_03_City_Free_Roam_16x9_WM_1f6e379b8b.jpg)의 3단 65mph 화면은 흰 차체 뒤 가로등화와 앞차를 한 시선에 둔다. 우리 장면도 차체와 청록 유도선이 분리되고 상단 등까지 선명하다. [U0](../dev/av/references.json)의 앞 주체와 흐린 배경처럼 시선이 모이는 곳에서 생긴 오류라 광량을 높이면 오히려 잘못된 신호가 강해진다. 스틸로 타 작품의 후진 동작은 알 수 없다.
- [FH5의 타이어 온도와 연기 설명](https://forza.net/news/forza-horizon-5-road-to-mexico-october-update/)은 효과를 실제 차량 상태에 맞추는 기준이다. [Motor Town의 운송과 키보드 보조](https://store.steampowered.com/app/1369670/)는 저속 조작을 고른 이유다. 어느 쪽도 동일한 입력에서의 제동등이나 음향 우위를 증명하지 않는다. 외부 게임 직접 조작·청취, 음질 동급 여부, 사람의 선호와 식별률은 미판정이다.

## 후속 한 건의 목표와 최소 검증

선행 이슈는 없다. 실제 서비스 브레이크 입력으로 등화를 정하고 진행 방향에 대한 감속에만 제동 공명을 준다. 후진등은 독립으로 유지한다. 입력·물리·변속 시점은 보존한다. [타이어 판정](../src/shared/tire-feedback.ts#L51)도 등화 신호를 읽으므로 전진 잠김과 주차 브레이크, 자동 정차는 짧은 계약으로 보호한다.

같은 장면에서 S 중 흰 등만 켜지고 제동 공명 목표가 0인지, W 중 흰 등과 제동등이 함께 켜지며 감속 공명이 생기는지 확인한다. W를 조금 더 유지해 전진 복귀 시 두 등이 꺼지고 공명이 잦아드는지 한 번에 본다. [공통 절차](av-direction.md#ab)에 따라 구현할 때 두 안을 같은 입력으로 익명·역순 비교한다. 잘못된 신호가 남으면 보류한다.

[첫 감사](av-candidate-audit.md)와 [수정 세 건](av-audit-fixes.md), [잠김과 횡미끄러짐](av-audit-1152.md)의 통과 조건은 재사용했다. 별도 서킷 믹스는 미판정이다. [76B](av-master.md)와 [보존 결정](av-preservation.md), [후보 ZIP](av-candidate.md)은 그대로 유지했다.
