# 1.116.0 3차 비교감사 · 후진할 때 뒤집히는 제동 신호

> **이력 전용 · 비교 범위 정정 (2026-12-27)**: 이 문서의 우마무스메 비교는 드라이빙 게임과 무관한 기준 혼입으로 기각됐다. 현재 제작·검수의 요구나 참조자료가 아니다. 당시 기능·기록·재현 자료는 보존한다. [현행 드라이빙 참조 범위](av-direction.md#visual)만 적용한다.

**[후속 #336](https://github.com/SaehwanPark/drive-lets-drive/issues/336) · [1.116.1 수정 결과](#result)**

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

[바퀴 제동력](https://github.com/SaehwanPark/drive-lets-drive/blob/1e13830c1c3f99ab7cc2f42fc18572a2f69dde66/src/physics/vehicle-rig.ts#L1226)은 R에서 W에 해당하는 throttle을 쓰고 [엔진 부하](https://github.com/SaehwanPark/drive-lets-drive/blob/1e13830c1c3f99ab7cc2f42fc18572a2f69dde66/src/physics/vehicle-rig.ts#L2087)는 S에 해당하는 brake를 쓴다. 관측한 부하는 1→0이었다. 그러나 [제동등](https://github.com/SaehwanPark/drive-lets-drive/blob/1e13830c1c3f99ab7cc2f42fc18572a2f69dde66/src/physics/vehicle-rig.ts#L2106)은 기어와 무관하게 brake를 읽는다. [감속 공명](https://github.com/SaehwanPark/drive-lets-drive/blob/1e13830c1c3f99ab7cc2f42fc18572a2f69dde66/src/audio/contact-sound.ts#L104)은 이 등화 신호와 음의 종가속도를 함께 요구한다. 후진 제동에서는 종가속도가 양수라 등화만 고쳐도 소리는 돌아오지 않는다.

## 참조와 비교한 범위

- [FH6 City Free Roam](https://cdn.forza.net/strapi-uploads/assets/massive_Forza_Horizon6_Pre_Order_Gameplay_03_City_Free_Roam_16x9_WM_1f6e379b8b.jpg)의 3단 65mph 화면은 흰 차체 뒤 가로등화와 앞차를 한 시선에 둔다. 우리 장면도 차체와 청록 유도선이 분리되고 상단 등까지 선명하다. [U0](../dev/av/references.json)의 앞 주체와 흐린 배경처럼 시선이 모이는 곳에서 생긴 오류라 광량을 높이면 오히려 잘못된 신호가 강해진다. 스틸로 타 작품의 후진 동작은 알 수 없다.
- [FH5의 타이어 온도와 연기 설명](https://forza.net/news/forza-horizon-5-road-to-mexico-october-update/)은 효과를 실제 차량 상태에 맞추는 기준이다. [Motor Town의 운송과 키보드 보조](https://store.steampowered.com/app/1369670/)는 저속 조작을 고른 이유다. 어느 쪽도 동일한 입력에서의 제동등이나 음향 우위를 증명하지 않는다. 외부 게임 직접 조작·청취, 음질 동급 여부, 사람의 선호와 식별률은 미판정이다.

## 후속 한 건의 목표와 최소 검증

선행 이슈는 없다. 실제 서비스 브레이크 입력으로 등화를 정하고 진행 방향에 대한 감속에만 제동 공명을 준다. 후진등은 독립으로 유지한다. 입력·물리·변속 시점은 보존한다. [타이어 판정](../src/shared/tire-feedback.ts#L51)도 등화 신호를 읽으므로 전진 잠김과 주차 브레이크, 자동 정차는 짧은 계약으로 보호한다.

같은 장면에서 S 중 흰 등만 켜지고 제동 공명 목표가 0인지, W 중 흰 등과 제동등이 함께 켜지며 감속 공명이 생기는지 확인한다. W를 조금 더 유지해 전진 복귀 시 두 등이 꺼지고 공명이 잦아드는지 한 번에 본다. [공통 절차](av-direction.md#ab)에 따라 구현할 때 두 안을 같은 입력으로 익명·역순 비교한다. 잘못된 신호가 남으면 보류한다.

[첫 감사](av-candidate-audit.md)와 [수정 세 건](av-audit-fixes.md), [잠김과 횡미끄러짐](av-audit-1152.md)의 통과 조건은 재사용했다. 별도 서킷 믹스는 미판정이다. [76B](av-master.md)와 [보존 결정](av-preservation.md), [후보 ZIP](av-candidate.md)은 그대로 유지했다.

<a id="comparison"></a>

## [#336](https://github.com/SaehwanPark/drive-lets-drive/issues/336) 비교 조건

같은 연습장과 시점, 음량, 시드에서 210틱까지 S를 누른다. 211틱부터 W를 유지해 1단으로 돌아온 뒤까지 한 번에 본다. 후진등과 제동등의 분리, 전방 유도선과 등화가 함께 읽히는지, 감속 공명의 시작과 풀림을 비교한다.

- **페달과 진행 방향** · 바퀴와 등이 같은 서비스 브레이크 입력을 읽는다. 앞뒤로 움직이는 방향에 맞춰 종가속도의 부호를 해석하고 기존 속도별 감쇠를 유지한다. 진행 방향을 바꿀 때 공명이 다시 생기면 보류한다.
- **제동 요청과 에너지 손실** · 변속 직후 바퀴에 보낼 제동 요청을 등화에도 전달한다. 종방향 속도와 가속도의 곱으로 잃는 에너지에 따라 공명을 낸다. 정차 직전 소리가 남거나 기존 전진 제동의 균형이 바뀌면 보류한다.

차명과 설명을 가린 화면과 게임 믹스를 X→Y, Y→X 순으로 비교한 뒤 같은 기록의 등화 신호와 공명 목표를 대조한다. 210틱과 250틱에서 동률이면 334틱부터 전진으로 바뀌는 구간을 본다. 그래도 차이가 없으면 기존 전진 동작을 더 적게 건드리는 안을 택한다.

<a id="result"></a>

## 1.116.1 · 후진 가속과 제동, 전진 복귀 통과

[게임 소스 bf07383c](https://github.com/SaehwanPark/drive-lets-drive/commit/bf07383c39e1b059f71a1f14d825733954d0149c) · [PR #337](https://github.com/SaehwanPark/drive-lets-drive/pull/337) · [게임 믹스 4초](data/av/audit/reverse-1161-mix.wav)

M1 Max Mac Studio, Chrome 159.0.8154.113 기본 WebGPU, 1440×900 DPR 1, quality, 48kHz 스테레오, 라디오 0. 로컬 Vite 첫 화면 → 운전 연습 → Civic Hatch (FF) 순정 Comfort → 아스팔트 자유 주행. 시드 20261219와 기본 추적 시점으로 [키보드 시계](../dev/browser/keyboard.ts)에서 1~210틱 S, 211~480틱 W를 눌렀다. 두 안에서 480틱의 입력·위치·속도·기어가 일치했다. 타이어 판정은 계속 quiet였고 충돌은 없었다.

| 시점 | HUD | 전진 속도 | 종가속도 | 흰 후진등 | 상단·양옆 제동등 | 채택안 공명 목표 게인 |
| --- | --- | --- | --- | --- | --- | --- |
| [210틱 후진 가속](data/av/audit/reverse-1161-drive.jpg) | R 35 km/h | −9.68 m/s | −0.635 g | 켜짐 | 꺼짐 | 0 |
| [250틱 후진 제동](data/av/audit/reverse-1161-brake.jpg) | R 29 km/h | −7.68 m/s | +0.704 g | 켜짐 | 켜짐 | 0.261 |
| [334틱 정차 직전](data/av/audit/reverse-1161-slow.jpg) | R 8 km/h | −2.00 m/s | +0.819 g | 켜짐 | 켜짐 | 0.079 |
| [480틱 전진](data/av/audit/reverse-1161-forward.jpg) | 1단 14 km/h | +4.02 m/s | +0.456 g | 꺼짐 | 꺼짐 | 0 |

[바퀴와 제동등](../src/physics/vehicle-rig.ts#L99)이 같은 서비스 브레이크 입력을 읽는다. W를 누른 211틱에 제동 신호가 들어온다. [감속음](../src/audio/contact-sound.ts#L108)은 평활화된 종가속도의 부호가 이동 방향과 반대가 된 222틱 표본부터 목표 게인이 양수다. 354틱에 두 등이 꺼지고 목표 게인이 0으로 돌아온다. 이때 이미 1단이지만 −0.70 m/s로 구른다. 화면 표본에서 전진 속도가 양수가 된 374틱에도 다시 켜지지 않았다. HUD 수치는 화면에 표시된 값이고 속도와 종가속도는 해당 틱의 스냅샷이다.

### 같은 녹화의 순서를 바꿔 본 결과

차명과 HUD를 가린 뒤 X→Y와 Y→X로 화면의 좌우 배치와 재생 순서를 바꿨다. 네 시점 모두 두 안의 JPEG가 바이트 단위로 일치했다. [녹음기](../dev/duel/recorder.ts)의 게임 출력은 비교할 때만 전체 RMS를 맞췄다. 두 순서에서 엔진음이 높아졌다가 낮아지고 전진하며 다시 높아졌다. X에서 감속 중 낮은 소리가 더 두드러졌으나 혼합음만으로 공명을 확실히 분리하기는 어려웠다.

| 구현 | 게임 믹스 원본 SHA-256 | 250틱 → 334틱 → 352틱 공명 목표 | 판정 |
| --- | --- | --- | --- |
| [X · 제동 요청과 에너지 손실](data/av/audit/reverse-1161-work.wav) | `5b7c601716dfedfd783bf5cd4dc848ad75674a86ce6c249e3e2f59865811b3d3` | 0.3717 → 0.2045 → 0.1291 | 에너지 손실률에 제곱근을 적용해 정차 직전까지 더 크게 남고 전진 음량 곡선도 바뀐다. |
| [Y · 페달과 진행 방향](data/av/audit/reverse-1161-mix.wav) | `ffe4ab708af6bb4ba494a77a4322d2057b0f121622985031e77f76daede32727` | 0.2607 → 0.0789 → 0.0315 | **채택**. 저속에서 더 일찍 잦아들고 전진 시 기존 공명과 속도별 감쇠를 유지한다. |

목표 게인은 `brake.level.setTargetAtTime`의 첫 인자다. 같은 OfflineAudioContext에서 Y의 공명 게인 노드 출력도 1,024표본씩 읽었다. 1.72초, 2.08초, 2.78초, 3.94초의 RMS는 0 → 0.0107 → 0.0039 → 0이었다. 기존 게임의 자체 합성음만 썼다.

[기어별 제동·주차 브레이크·자동 정차와 해제](../tests/simulation.test.ts#L205), [전진 잠김](../tests/tire-feedback.test.ts#L151), [종가속도 부호](../tests/audio.test.ts#L8)의 계약 4건이 통과했다. 서비스 제동력, 입력, 변속 조건과 후진등 규칙을 유지했다.

[U0 근접 질주](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3224770/ss_67f95b138da201b52e9bcc43ab6f01ae820b7f12.600x338.jpg?t=1796027695)의 전경과 배경 분리는 동등하다. 하단 자막이 동작과 겹치는 U0와 비교해 250틱의 제동등과 차체 아래에 HUD가 겹치지 않는 점이 우세하다. [FH6 도심 추적](https://cdn.forza.net/strapi-uploads/assets/massive_Forza_Horizon6_Pre_Order_Gameplay_03_City_Free_Roam_16x9_WM_1f6e379b8b.jpg)의 흰 차체 뒤 가로등화와 앞차처럼, 두 안 모두 상단 등과 전방 유도선이 분리되고 시선 이동을 가리지 않는 점이 동등하다. 공개 스틸의 공통 요소에 한정한 AI 판단이다. 외부 게임의 후진 동작·음질과 사람의 청취 식별률은 미판정이다.
