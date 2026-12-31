# 도심 운행 중 Esc 일시정지와 재개

[#517](https://github.com/SaehwanPark/drive-lets-drive/issues/517) · [이전 운전석 확인](../city-mirror/README.md)

## 기준과 절차

1.183.9 main `c886cc4392bf5116dec1ffd6900fd658269e7bd0`에서 [Esc 직후 화면](before.png)과 [입력·시뮬레이션 기록](before.json)을 남겼다. Esc를 누른 286틱에 배차 상세가 표시됐고 기본 동작이 허용된 채로 같은 키를 떼기 전에 네이티브 cancel이 발생했다. 메뉴가 닫히면서 시뮬레이션이 356틱, 484틱까지 진행됐다. 포인터 잠금은 없었다.

M1 Max의 독립 Chrome 159.0.8154.113 headless, 한국어, WebGPU quality 1440×900 DPR1, Chrome 음소거 및 48 kHz 스테레오 무출력 싱크. Vite 개발 서버에서 빈 프로필에 임시 면허만 발급하고 seed 20261219로 시작했다. 메뉴에서 도심 주행 → 운행 시작 → FF Compact Broad St → L 두 번으로 심야 → V 두 번으로 운전석 → W로 6 km/h 초과 후 키를 놓고 F 수락 → Esc. Playwright 키보드로 조작했다.

첫 Esc 후 배차 상세와 정지 상태가 유지되고 다음 Esc로 닫혀 주행이 재개돼야 한다. 기록의 tick은 렌더링한 차량의 틱, steps는 도시 시뮬레이션의 실제 step 호출 누계다. at은 브라우저 관측 시각(ms), prevented는 해당 관찰 지점의 defaultPrevented 값이다. 첫 keydown은 캡처 단계에서, bubble은 게임의 입력 처리 뒤에 관찰한다.
