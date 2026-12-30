# 78Q 후속 · 필라델피아 운전석 배차 HUD와 룸미러 분리

[#515](https://github.com/SaehwanPark/drive-lets-drive/issues/515) · [78Q 범위](../78q/README.md) · [Market St 수락 전](../market-night/tower.png) · [Broad St 수락 후](../civic-414/shift.png)

FF Compact 심야 운전석에서 수락 대기·승객 이동 카드가 룸미러를 가린다. 운전석에서만 카드를 조수석 대시보드 쪽으로 옮기고, 이동 중 중복 안내를 줄인다. 요금·시간·승하차 지점과 F·마우스 수락 및 거절을 유지한다. 정차와 Esc에서 상세 정보를 확인한다. 한 번의 1440×900 DPR1 WebGPU quality 무음 주행에서 수락 전후 룸미러·교차로·차선과 배차 정보를 비교한다. 카메라·미러·운송·물리·추적 HUD 유지, 80L 보류.

## #516 부분 확인 · Esc 미확인으로 검수 대기

기준 main `429276cc63806aa479017002c510ca21f939dd84` · 실행 `96a4466dee3f5de37f55e127e6711befe3ef3b54`. M1 Max, 격리한 Chrome 159.0.8154.113 headless, 한국어 1440×900 DPR1 WebGPU quality, Chrome 음소거와 출력 없는 오디오 싱크. 임시 면허 프로필, seed 20261219. 도시 메뉴 → FF Compact Broad St 북행 → L 두 번으로 심야 → V 두 번으로 운전석 → 가상 게임패드로 출발 → F 수락. 한 경로에서 촬영했다.

|상태|보관 화면|후보 원본과 관찰|
|---|---|---|
|제안|[Market St 48 km/h](../market-night/tower.png) 상단 카드가 미러를 덮음|[Broad St 48 km/h](offer.png) 오른쪽 아래 y≈592–792. $133 VIP, 19초, 승하차 두 지점, 거리·예상 시간, 수락 F와 거절 표시|
|승차지 이동|[Broad St 53 km/h](../civic-414/shift.png) 카드가 미러 위쪽에 겹침|[같은 북행 46 km/h](pickup.png) y≈697–792. 좌상단 171 m 우회전과 우하단 승차지 690 m를 분리|

두 후보에서 후방 중앙선과 차선, 전방 적색 신호와 횡단보도가 보인다. 수락 후 미러 자체가 Chestnut 표지 끝에 걸친다. 후방 차량 식별은 판단하지 않았다. 속도는 계기판 표시이며 보관본과 위치·배차·속도가 동일하지 않다. [촬영 전후 상태](frames.csv) · [원본과 M1 로컬 기록 SHA-256](evidence.csv). local 항목은 Git 외부에 보존한다.

정차 중 상세 제안과 버튼은 DOM에서 확인했다. 이동 중 도착 안내와 중복되는 목적지·거리 생략 분기는 이 우회전 장면에서 발동하지 않았다. 마우스 수락·거절, 다른 시점과 해상도는 실행하지 않았다.

**Esc 확인 실패.** 수락 후 Esc 한 번 입력하고 3초간 일시정지 메뉴를 찾지 못해 관찰 도구가 코드 1로 종료했다. [중단 시점](failure.png)에도 승차지 이동이 계속됐다. 기존 입력 어댑터의 Esc/P 토글과 네이티브 대화상자의 취소 처리 경로는 유지했다. 메뉴가 열렸다 닫혔는지는 기록으로 판별할 수 없다. 일시정지 상세와 종료 시 임시 저장 비교는 미확인이다. 추가 주행 없이 검수에 넘긴다.

## Esc 원인 확인 · 버튼 정지 성공, Esc 보류

별도 허용된 짧은 기능 확인 1회. 실행 `508497ea7144d44835bfa2fb884e5ccaee99a4fe`는 최초 후보와 제품 코드가 같다. 위와 같은 M1·격리 Chrome·심야 FF Compact 운전석·무음 조건에서 출발 직후 F 수락 후 확인했다. [네이티브 이벤트와 시뮬레이션 기록](trace.json)에서 at은 performance.now()의 ms, steps는 실제 시뮬레이션 step 누계다.

- 300틱에서 Playwright keyboard.press('Escape')의 keydown이 BODY에 도달했다. 포인터 잠금은 없었다. 승차지 732 m가 있는 대화상자가 열린 뒤 같은 키의 keyup 전에 DIALOG cancel이 발생해 닫혔다. 다음 관측에서 372틱까지 진행했다.
- 같은 세션에서 우측 상단 [일시정지 버튼으로 연 메뉴](pause.png)에 VIP Eleanor P.와 City Hall North Plaza 730 m가 보인다. 828.8 ms 간격의 두 관측에서 tick과 steps 모두 398로 유지됐다. 계기상 속도가 7.6 km/h인 이동 도중 일시정지했다.
- main과 동일한 input-adapter.ts의 Escape 분기가 기본 동작을 취소하지 않고 main.ts의 togglePause를 호출한다. HudDialog.tsx는 showModal()로 열고 네이티브 cancel에 onDismiss()를 호출한다. Menus.tsx에 추가한 읽기 전용 상세는 정상 렌더됐다. 이 환경에서 한 키가 열기와 닫기 모두에 쓰였다. 기존 main의 실주행 대조나 실물 키보드 검증은 하지 않아 발생 시점과 일반화 여부는 미확정이다.
- #516의 신규 입력 회귀라는 근거는 없다. Esc 정지 실패는 남아 있다. 보류 중이며 제품 코드는 변경하지 않았다. 별도 수정 범위는 실제 주행에서 메뉴를 여는 Escape keydown만 기본 동작을 막고 이미 열린 대화상자의 Esc 닫기와 마우스 잠금 해제를 유지하는 것이다.
