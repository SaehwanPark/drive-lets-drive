# 도심 운행 중 Esc 일시정지와 재개

[#517](https://github.com/SaehwanPark/drive-lets-drive/issues/517) · [이전 운전석 확인](../city-mirror/README.md)

## 기준과 절차

1.183.9 main `c886cc4392bf5116dec1ffd6900fd658269e7bd0`에서 [Esc 직후 화면](before.png)과 [입력·시뮬레이션 기록](before.json)을 남겼다. Esc를 누른 286틱에 배차 상세가 표시됐고 기본 동작이 허용된 채로 같은 키를 떼기 전에 네이티브 cancel이 발생했다. 메뉴가 닫히면서 시뮬레이션이 356틱, 484틱까지 진행됐다. 포인터 잠금은 없었다.

M1 Max의 독립 Chrome 159.0.8154.113 headless, 한국어, WebGPU quality 1440×900 DPR1, Chrome 음소거 및 48 kHz 스테레오 무출력 싱크. Vite 개발 서버에서 빈 프로필에 임시 면허만 발급하고 seed 20261219로 시작했다. 메뉴에서 도심 주행 → 운행 시작 → FF Compact Broad St → L 두 번으로 심야 → V 두 번으로 운전석 → W로 6 km/h 초과 후 키를 놓고 F 수락 → Esc. Playwright 키보드로 조작했다.

첫 Esc 후 배차 상세와 정지 상태가 유지되고 다음 Esc로 닫혀 주행이 재개돼야 한다. 기록의 tick은 렌더링한 차량의 틱, steps는 도시 시뮬레이션의 실제 step 호출 누계다. at은 브라우저 관측 시각(ms), prevented는 해당 관찰 지점의 defaultPrevented 값이다. 첫 keydown은 캡처 단계에서, bubble은 게임의 입력 처리 뒤에 관찰한다.

## 후보 #518 · 실행 `07408d6042c2dd5f495321c36db51f18449bfa44`

입력 어댑터가 일반 주행과 창 포커스 복귀 대기에서 일시정지 콜백에 원래 키 이벤트를 전달한다. 필라델피아에서 패널이 닫혀 있고 Esc로 일시정지를 여는 경우에만 브라우저의 기본 동작을 취소한다. 열린 대화상자는 다음 Esc를 받아 기존 cancel 처리로 닫힌다. 타이머, 전역 키 차단, UI·카메라·주행 규칙 변경은 없다.

|관찰|[기준 화면](before.png) · [기록](before.json)|[후보 화면](after.png) · [기록](after.json)|
|---|---|---|
|첫 Esc 입력 시|286틱, 6.72 km/h, z 285.754 m|283틱, 6.32 km/h, z 285.786 m|
|입력 처리 직후|기본 동작 허용, keyup 전 cancel|기본 동작 취소, keyup 후에도 배차 상세 유지|
|afterEsc → held|356 → 484틱, 메뉴 닫힘|822.5 ms 간격에 tick과 steps 모두 283 유지, 위치 동일, VIP Eleanor P. · City Hall North Plaza 732 m|
|다음 Esc|메뉴가 이미 닫혀 생략|계속하기 버튼에 포커스가 있는 상태에서 네이티브 cancel 1회. 메뉴가 닫힌 뒤 345틱, z 284.891 m로 운행 재개|

동일한 관찰 도구로 기준과 후보 각 1회. held는 첫 키를 놓은 뒤의 추가 관찰로 장시간 키를 누른 시험은 아니다. 두 실행 모두 종료 시 임시 프로필의 면허·선택 차량·소유 차량·업그레이드는 시작 때와 같았다. 개인 저장은 열지 않았다. [SHA-256 목록](evidence.csv)의 local 항목은 M1의 작업 기록이다.

변경 파일 Prettier·ESLint, pnpm run typecheck, tests/quiet-pause.test.ts 2건 통과. 기존 dev/browser/smoke.ts에 두 번의 독립된 Esc 입력으로 열기와 닫기를 확인하는 절차를 추가했다. 전체 브라우저 모음은 실행하지 않았다. 실제 키보드 장치, 포인터 잠금 상태, 포커스 이탈 후 브라우저 복귀, P·버튼과 다른 모드는 이번 실제 브라우저 확인에서 제외했다. 전후 모두 동일한 Three.js uv 속성 경고가 남아 있다.
