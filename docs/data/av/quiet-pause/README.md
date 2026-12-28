# 창 이탈과 클릭 복귀 · 1.132.0

2026-12-28 · [#410](https://github.com/SaehwanPark/drive-lets-drive/issues/410) · [#411](https://github.com/SaehwanPark/drive-lets-drive/pull/411) · 실행 소스 `f3145cd32e42522b72db2849b5786ba8a138b217`

M1 Max, 데스크톱 Chrome 159.0.8154.113 WebGPU, 1440×900 DPR 1, quality, 48 kHz stereo. 개발 서버 `/?seed=71`에서 별도 프로필의 GT-32 선택과 그래픽 설정을 읽었다. 도심 버튼에 포커스가 있는 타이틀에서 H → 하루나산 한낮 다운힐 솔로 → Enter → W로 한 번 주행했다. Playwright의 포커스 강제를 해제했다. 브라우저에서 기존 함수의 호출을 전달하며 시뮬레이션 스냅샷, 입력 어댑터, 오디오 믹서를 관찰했다.

| 입력 | 관찰 |
| --- | --- |
| Esc → 다른 Chrome 탭 → 복귀 → 메뉴 바깥 여백 클릭 | 92틱, 11.53 km/h 그대로. 조작표, 추적 설정, 계속·재시작·산길 메뉴가 있는 일시정지 창 유지. Esc로 재개. |
| 주행 중 다른 탭 → 복귀 | Chrome의 blur와 visibilitychange, focus와 visibilitychange 확인. 143틱, 11.19 km/h, 메뉴 없음, 믹서 master gain 0 유지. 복귀 후 PNG 두 장의 SHA-256 앞 16자리 모두 `e0d536a910056136`. |
| W를 누른 채 화면 클릭 → W 반복 | 183틱, 10.92 km/h, gain 0.65. 가속 없이 진행. |
| W 해제 → 포인터를 뷰포트 밖 (−8, 410)으로 이동 → (640, 420) 복귀 | Chrome의 mouseleave와 mouseenter 확인. 포커스 유지, 메뉴 없음, 183틱, 10.92 km/h, gain 0 유지. PNG 두 장 모두 `a163b24ebd26e281`. [복귀 후 클릭 전 화면 JPEG](return.jpg) |
| 우클릭 → 기본 클릭 → Esc | 우클릭 후 183틱 유지. 기본 클릭 후 219틱, 10.67 km/h, gain 0.65. Esc로 메뉴 열림. |

탭·포인터 이벤트는 브라우저가 발생시킨 신뢰 이벤트였다. macOS 전면 앱이 loginwindow로 유지돼 Finder 전환은 확인하지 못했다. 실물 패드·브라우저의 실제 Pointer Lock 해제·다른 모드·실제 청취는 이번 확인 범위 밖이다. 포커스에 따른 잠금 해제 구분과 페달 중립 대기는 모의 입력 계약으로 확인했다.
