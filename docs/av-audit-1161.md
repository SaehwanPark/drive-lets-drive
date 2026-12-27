# 1.116.1 4차 비교감사 · 후방 화면 왼쪽 차량의 엔진음이 오른쪽에 남는다

> **이력 전용 · 비교 범위 정정 (2026-12-27)**: 이 문서의 우마무스메 비교는 드라이빙 게임과 무관한 기준 혼입으로 기각됐다. 현재 제작·검수의 요구나 참조자료가 아니다. 당시 기능·기록·재현 자료는 보존한다. [현행 드라이빙 참조 범위](av-direction.md#visual)만 적용한다.

**[후속 #339](https://github.com/SaehwanPark/drive-lets-drive/issues/339) · [1.116.2 수정 결과](#result)**

**도심에서 Z로 뒤를 보면 카메라가 돌아가도 교통음 방향은 그대로다.** [브로드 스트리트의 교차로](data/av/audit/city-rear-1161.jpg)에서 흰 승용차는 화면 왼쪽 횡단보도를 가로지른다. 같은 차의 엔진음은 오른쪽 채널이 더 크다. 다른 차를 보려고 잠깐 뒤돌아보는 순간에 두 단서가 엇갈린다. 1단 전진 중이며 [후진 기어와 제동 신호](av-audit-1160.md#result)는 이번 문제와 독립적이다.

## 한 교차로에서 같은 차를 추적한 결과

M1 Max Mac Studio, main `fe9aacc0`, 로컬 Vite 첫 화면 → 도심 → 운행 시작 → 첫 호출 수락. Chrome 159.0.8154.113 기본 WebGPU 1440×900 DPR 1, quality, 48kHz 스테레오, 라디오 0. [62A 입력](data/drive/62a/inputs.json.gz)의 city.issued와 시드 20261219, 낮, rr_classic Comfort, 추적 시점이다. [키보드 시계](../dev/browser/keyboard.ts)에서 city.frames 각 항목을 세 번씩 60Hz로 보내고 457~462번째 화면에만 Z를 함께 눌렀다. 위치와 차량 상태는 주입하지 않았다.

| 물리 틱 | 카메라 | NPC 9의 음원 X / Z (m) | 왼쪽 / 오른쪽 RMS |
| --- | --- | --- | --- |
| 912 | 전방 | +9.88 / +16.14 | 0.00522 / 0.00932 |
| 924 | 후방 | +9.31 / +17.55 | 0.00511 / 0.00850 |
| 930 | 전방 복귀 | +9.02 / +18.25 | 0.00516 / 0.00830 |

924틱에 50.36km/h다. 카메라로 투영한 차 중심은 x=316px로 중앙 720px의 왼쪽이다. 반면 음원은 오른쪽(+X) 뒤(+Z)에 남았다. 실패 구간만 다시 재생해 같은 ID의 Web Audio PannerNode 출력에 채널 분리기를 병렬 연결했다. 각 지점에서 주행 시계를 멈추고 실제 시간 250ms 뒤 채널별 2,048표본을 읽었다. 전환 직후의 보간만으로 설명하기 어렵다. 다른 차와 반사음까지 합친 최종 출력의 좌우나 사람의 청취 결과는 이 수치로 판단할 수 없다.

## 비교 기준과 한계

- [FH6 도심 자유주행](https://cdn.forza.net/strapi-uploads/assets/massive_Forza_Horizon6_Pre_Order_Gameplay_03_City_Free_Roam_16x9_WM_1f6e379b8b.jpg)에서는 복잡한 간판 사이로 앞차와 횡단보도가 분리된다. [U0](../dev/av/references.json)의 가까운 주자와 흐린 배경만큼 강한 초점 차이는 없지만 우리 화면도 흰 차의 두 바퀴와 범퍼가 상가 아래로 드러나고 후방 표시가 차를 가리지 않는다. 시각적 위치는 충분히 읽힌다.
- [FH6 공식 접근성 안내](https://support.forza.net/hc/en-us/articles/56909987078675-Forza-Horizon-6-Accessibility-Support)는 사각지대 차량을 알리는 레이더와 선택형 소리 안내를 함께 제공한다. [FH5의 주행 상태별 촉각 안내](https://support.forza.net/hc/en-us/articles/39144665637651-Forza-Horizon-5-on-PS5-FAQ)도 한 사건을 여러 감각으로 전달하는 사례다. [Motor Town의 택시 운송](https://store.steampowered.com/app/1369670/)을 고려해 일상적인 승차 접근 도중을 골랐다. 여기서는 기존 교통음과 보이는 위치를 맞추는 일이 우선이다.
- 외부 게임은 공개 화면과 공식 설명만 확인했다. 동일 장면을 직접 조작하거나 녹음을 비교하지 않았다. 각 게임의 후방 음상, 상대 음질, 사람의 선호와 충돌 방지 효과는 미판정이다.

## 후속 한 건 · 도심 후방 보기에서 교통음의 방향 맞추기

[후방 카메라](https://github.com/SaehwanPark/drive-lets-drive/blob/34fedc03925bf4b7f79b6c990768cea1cdeb70ab/src/renderer/driver-view.ts#L56)는 좌우 반사 없이 180° 회전한다. [도심](https://github.com/SaehwanPark/drive-lets-drive/blob/34fedc03925bf4b7f79b6c990768cea1cdeb70ab/src/main.ts#L1043)은 오디오에 시점과 후방 여부를 undefined와 false로 고정한다. [연습·경주 경로](https://github.com/SaehwanPark/drive-lets-drive/blob/34fedc03925bf4b7f79b6c990768cea1cdeb70ab/src/center-session.ts#L208)는 둘 다 전달한다. 또한 [교통음](https://github.com/SaehwanPark/drive-lets-drive/blob/34fedc03925bf4b7f79b6c990768cea1cdeb70ab/src/audio/traffic-sound.ts#L82)은 weights가 없으면 후방 회전을 생략한다. 도심 호출부만 고쳐서는 부족하다. [거리 반사와 통과음](https://github.com/SaehwanPark/drive-lets-drive/blob/34fedc03925bf4b7f79b6c990768cea1cdeb70ab/src/audio/streets.ts#L102)도 방향 기준을 함께 검토하되 이 표본에서 별도 오작동을 입증한 범위는 NPC 직접음이다.

선행 이슈 없음. [두 안 비교](av-direction.md#ab)는 같은 입력에서 청취자 좌표 변환과 음원별 방향 보정을 각각 검토한다. 한 번의 전방 → Z → 해제에서 NPC 9의 직접음이 오른쪽 → 왼쪽 → 오른쪽으로 이동하고 후방에서 앞쪽 깊이로 바뀌는지 확인한다. 화면과 실제 스테레오 출력을 함께 확인하고 전환 시 끊김이나 중복 반전이 없어야 한다. 차 기준의 우회전 안내와 조작, 물리·변속은 보존한다. 전체 믹스의 좌우를 통째로 바꾸거나 새 HUD를 추가할 필요가 없다.

[첫 감사 후속](av-audit-fixes.md), [타이어](av-audit-1152.md#result), [후진 제동](av-audit-1160.md#result)은 기존 판정을 재사용했다. [1.114.2 후보](av-candidate.md)와 [보존 자료](av-preservation.md)는 그대로 둔다.

<a id="comparison"></a>

## [#339](https://github.com/SaehwanPark/drive-lets-drive/issues/339) 비교 조건

위의 첫 승차 접근을 같은 시드·차·낮·추적 시점·기본 음량(라디오 0)으로 재생한다. 457~462번째 화면에만 Z를 누른다. 두 안 모두 도심에서 실제 카메라 모드와 후방 여부를 전달하고 안내는 차 기준으로 유지한다.

- **청취자 좌표 변환** · 바라보는 방향으로 기준축을 돌려 차와 거리의 위치를 다시 구한다. 전후좌우가 한 번에 맞아야 한다. 반대 지점까지 보간하는 동안 차가 귀를 통과한 것처럼 커지거나 양옆 벽의 지연이 바뀌면 보류한다.
- **음원별 방향 전환** · 같은 엔진 루프를 앞뒤 두 위치에서 짧게 교차 전환한다. 반사면과 통과 차량은 계속 추적하고 들리는 쪽만 바꾼다. 엔진이 겹쳐 커지거나 키를 놓아도 한쪽에 남으면 보류한다.

차명과 구현을 가린 화면과 게임 출력을 X→Y, Y→X 순서로 비교한다. 924틱에 흰 차의 윤곽과 후방 표시가 겹치지 않고, NPC 9가 청취자 왼쪽 앞에 있어야 한다. 912→924→930틱의 직접음은 우→좌→우여야 한다. 같은 자료에서 전환 중 끊김·이중 반전과 우회전 안내를 확인한다. 동률이면 Z를 놓은 직후의 직접음 크기와 방향 회복을 비교하고, 그래도 같으면 수정 범위가 좁은 쪽을 택한다. 혼합음에서 사람이 이 차를 구별하는 비율은 판정하지 않는다.

<a id="result"></a>

## 1.116.2 · 도심 후방 보기와 전방 복귀 통과

[게임 소스 34e5e112](https://github.com/SaehwanPark/drive-lets-drive/commit/34e5e1125902f2e34ecafaaf1054c636c8bcc3e2) · [PR #340](https://github.com/SaehwanPark/drive-lets-drive/pull/340) · [게임 믹스](data/av/audit/city-rear-1162-mix.wav) · [NPC 9 직접음](data/av/audit/city-rear-1162-direct.wav)

**뒤돌아보면 흰 차가 화면 왼쪽에 보이고 이 차의 직접음도 왼쪽 채널에서 더 크다. Z를 놓으면 오른쪽이 다시 커진다.** [도심 프레임](../src/main.ts#L1043)에서 카메라 모드와 후방 여부를 함께 전달한다. [교통음](../src/audio/traffic-sound.ts#L24)은 가중치 없이도 같은 엔진 루프를 전방과 후방의 두 위치로 보낸다. 위치는 서로 반대이고 거리와 회전수는 같다. Z를 누르거나 놓을 때 두 경로의 게인만 12ms 시정수로 교차 전환한다. [거리 반사](../src/audio/city-acoustics.ts#L48)는 각 벽의 지연을 유지하고 통과음·신호기와 함께 들리는 쪽을 바꾼다. 전체 믹스와 경로 안내의 좌우는 유지한다.

위와 같은 M1 Max Mac Studio, 로컬 Vite 첫 화면 → 도심 → 운행 시작 → 첫 호출 수락, Chrome 159.0.8154.113 기본 WebGPU 1440×900 DPR 1, quality, 48kHz 스테레오, 라디오 0. 낮, rr_classic Comfort, 추적 시점, 시드 20261219와 62A 입력을 썼다. 두 안의 1~930틱에서 입력·위치·속도·기어·제동등과 호출 상태가 일치했다. 충돌은 없었다. 채택안에서 브라우저에 제공한 게임 소스 6개와 커밋의 해당 파일 해시가 일치했다.

| 화면 | NPC 9의 선택된 X / Z 목표 (m) | 직접음 왼쪽 / 오른쪽 RMS | 통과음 왼쪽 / 오른쪽 RMS |
| --- | --- | --- | --- |
| [912틱 전방](data/av/audit/city-rear-1162-912.jpg) | +9.88 / +16.14 | 0.00491 / **0.00910** | 0.00116 / **0.00286** |
| [924틱 후방](data/av/audit/city-rear-1162-924.jpg) | −9.31 / −17.55 | **0.00844** / 0.00492 | **0.00220** / 0.00119 |
| [930틱 전방 복귀](data/av/audit/city-rear-1162-930.jpg) | +9.02 / +18.26 | 0.00584 / **0.00818** | 0.00142 / **0.00154** |

924틱에는 1단 50.36km/h로 전진 중이다. 차량 높이의 절반에서 투영한 중심은 x=314px로 중앙 720px의 왼쪽이다. 음원의 −Z는 카메라 앞을 뜻한다. 912→914틱에 첫 벽의 지연 목표가 132.73→132.37ms로 이어지면서 팬은 왼쪽에서 오른쪽으로 바뀌었다. [통과음](data/av/audit/city-rear-1162-wake.wav)은 가장 뚜렷하게 스쳐 가는 차량 하나를 따로 선정한다.

### 같은 입력에서 전환을 비교한 결과

[녹음기](../dev/duel/recorder.ts)에 검증용 채널 분리기를 병렬로 연결했다. OfflineAudioContext에서 컴프레서 출력과 NPC 9의 직접음, 통과음을 스테레오로 각각 기록했다. 직접음은 같은 슬롯에서 두 게인을 지난 출력을 반사음이 더해지기 전에 합쳤다. 1.20초 파일에서 0.50초에 Z를 누르고 0.60초에 놓았다. 0.65초부터는 930틱의 마지막 상태를 유지했다. 최초 감사의 250ms 대기와 달리 전환 중에도 시계를 계속 진행했다. 표는 각 화면이 끝나는 0.50·0.60·0.65초 직전 채널별 2,048표본의 RMS다. 수치는 WAV로 변환하기 전의 실수 표본에서 구했다.

차명과 구현을 가리고 같은 화면과 녹음을 X→Y, Y→X로 비교했다. 비교용 재생에만 한 쌍에 같은 배율을 적용했다. 924·930틱 화면은 두 안의 JPEG가 각각 일치했다. 두 순서에서 Y의 직접음에만 짧은 울림이 두 번 두드러졌다. 게임 믹스에서는 내 차의 엔진음이 커서 직접음의 차이를 분리하기 어려웠다.

| 안 | Z를 누른 뒤 150ms 동안 직접음 10ms 구간 최대 RMS | 게임 믹스 WAV SHA-256 | 판정 |
| --- | --- | --- | --- |
| X · [음원별 교차 전환](data/av/audit/city-rear-1162-direct.wav) | 0.00919 | `72c99a02dabec82a6e23973a5fe81763279d51007b8df0ea3c3976c4920bf37c` | **채택**. 128표본씩 비교할 때 좌우 우세가 한 번씩 바뀌고 930틱에 오른쪽으로 돌아왔다. |
| Y · [청취자 좌표 변환](data/av/audit/city-rear-1162-basis-direct.wav) | 0.05668 | [`7222dab13178ee91e3d87ffb1661724d66f3f1794a6647390c6c753815a40a05`](data/av/audit/city-rear-1162-basis-mix.wav) | 보류. 원점을 지나는 위치 보간으로 전환마다 직접음이 커지고 930틱의 2,048표본에서도 왼쪽이 더 컸다. 양옆 벽의 지연도 서로 바뀌었다. |

X의 같은 150ms에서 10ms 구간 최소 RMS는 직접음 0.00545, 게임 믹스 0.02311이었다. 무음 구간이나 이중 반전은 관찰되지 않았다. 우회전 화살표는 세 화면에서 유지됐다. 남은 거리가 124m에서 122m로 줄어드는 구간이라 [안내음이 발생하는 거리](../src/navigation/nav-controller.ts#L513)에 이르지 않았다. 후방 전환 시 [우회전 신호](../src/audio/cues.ts#L66)를 같은 오디오 시계의 [분리된 출력](data/av/audit/city-rear-1162-control.wav)으로 보냈다. 팬 목표는 +0.76, Z를 누른 100ms의 좌우 RMS는 0.02105 / 0.10268이다. 이 대조 신호는 게임 믹스에 넣지 않았다.

[비대칭 벽과 통과음의 방향·복귀, 신호기 복구](../tests/city-acoustics.test.ts)와 [교통차 ID 유지](../tests/audio.test.ts#L16) 계약 3건이 통과했다. 입력과 물리·변속, [#336 후진 제동](av-audit-1160.md#result)의 규칙을 그대로 유지했다.

[U0 근접 질주](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3224770/ss_67f95b138da201b52e9bcc43ab6f01ae820b7f12.600x338.jpg?t=1796027695)의 두 주자처럼 흰 차의 윤곽과 바퀴가 배경에서 분리된다. 자막이 주자와 겹치는 U0에 비해 후방 표시와 화살표가 차량을 가리지 않는 점이 우세하다. [FH6 도심 추적](https://cdn.forza.net/strapi-uploads/assets/massive_Forza_Horizon6_Pre_Order_Gameplay_03_City_Free_Roam_16x9_WM_1f6e379b8b.jpg)과 비교해 차량과 횡단보도가 구별되고 진행로가 읽히는 점이 동등하다. 공개 스틸의 공통 요소에 한정한 AI 판단이다. 타 작품의 후방 음상·음질과 사람의 혼합음 식별률은 미판정이다.
