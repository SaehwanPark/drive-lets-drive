# 1.115.2 시청각 비교감사 · 미끄러짐을 알아채고 회복하기

[1차 후속 결과](av-audit-fixes.md) · [기존 접촉음](av-contact.md) · [표준 설정](av-direction.md#checks)

**[후속 #332](https://github.com/SaehwanPark/drive-lets-drive/issues/332)** · 타이어가 한계를 넘는 순간은 잘 전달된다. 전방을 보며 제동을 풀지 조향을 줄일지 판단하려면 바퀴가 잠겨 끌릴 때와 차가 옆으로 흐를 때의 차이가 더 뚜렷해야 한다.

## 자유 연습 한 번

M1 Max Mac Studio, main 6dea915c. 로컬 Vite 첫 화면에서 Chrome WebGPU, 1440×900 DPR 1, quality, 48kHz 스테레오, 라디오 0으로 운전 연습 → Civic Hatch (FF) Comfort → 자유 주행을 열었다. W로 가속하며 70km/h 부근에서 D를 누르고 약 0.3초 뒤 Space를 더했다. 두 키를 풀고 W를 유지하다 놓았다.

- **화면** · 67km/h에서 HUD 텍스트를 읽을 때는 ‘바퀴 잠김’, 직후 [화면](data/av/audit/scrub.jpg)에는 ‘타이어 마찰’이 보인다. 뒷바퀴 아래 두 줄이 차 그림자와 겹치고 아래 계기판까지 짧게 드러난다. 청록 유도선과 제동등은 선명하다. 70km/h로 돌아오자 문구와 차 바로 뒤의 짙은 줄이 보이지 않았다. 텍스트와 화면은 순차로 채집해 HUD 지연 여부는 알 수 없다.
- **소리** · [게임 출력 3.07초](data/av/audit/turn.wav)에서 엔진음이 낮아졌다 올라온 뒤 짧게 스치는 음과 더 거친 마찰음이 이어지고 다시 엔진이 남는다. 상태별 시작 시각은 동기화하지 않았다. 이 표본만으로 잠김과 횡미끄러짐의 청취 식별률을 매길 수 없다.
- **원인과 범위** · [판정](../src/shared/tire-feedback.ts)과 [표시](../src/hud/TireStatus.tsx)는 잠김·횡미끄러짐·헛돌기를 구별한다. [주 마찰음](../src/audio/drive-sound.ts), [샘플 재생](../src/audio/circuit-effects.ts), [자국](../src/renderer/skid-marks.ts)은 세 상태를 isSkidding으로 합친다. 속도·하중·노면 및 [감속과 좌우 차이](../src/audio/contact-sound.ts)는 이미 반영된다. 공통 소리의 크기보다 각 바퀴의 종·횡 슬립에 따른 음색과 흔적의 방향·농담을 함께 다듬을 가치가 있다.

## 비교의 한계와 최소 확인

[FH6 Drift Attack 공식 사진](https://cdn.forza.net/strapi-uploads/assets/large_FH_6_Gamescom_Drift_Attack_01_16x9_9b9cf6f25b.jpg)은 가까운 뒤 타이어에서 멀어지며 퍼지는 연무로 차가 흘러온 방향을 보여 준다. 낮은 홍보 구도와 짧은 연습 제동의 강도를 직접 비교할 수 없다. [FH5 제작 설명](https://forza.net/news/forza-horizon-5-road-to-mexico-october-update/)에서도 연기는 타이어 온도에 따라 달라진다. 이 장면에 짙은 연기를 더할 근거는 약하다. [FH6 음향 설명](https://support.forza.net/hc/en-us/articles/48409181275539-Forza-Horizon-6-FAQ)은 노면 반응을 다루지만 잠김 전용 음색은 확인하지 못했다.

[Motor Town](https://store.steampowered.com/app/1369670/)은 키보드 운전 보조와 운송 중의 차량 조작을 비교할 근거다. 같은 조작에서 타이어 반응이 더 명확한지는 미판정이다. [우마무스메 첫 스틸](../dev/av/references.json)은 앞 인물과 배경 분리만 참고했다. 외부 게임 직접 조작·청취, 사람 취향과 작품 간 동급 판정은 하지 않았다.

구현 때는 같은 설정에서 잠김과 횡미끄러짐만 짧게 대조한다. 전방을 보면서 두 소리와 흔적을 구별하고 회복 시 새 흔적과 소리가 잦아드는지 확인한다. 기존 저속 보조와 물리 판정은 유지한다. [보존 후보](av-candidate.md) 및 1차 수정 세 장면은 재검사하지 않았다.
