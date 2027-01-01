# Arch St 남측 상가 한 면 · #545 / #547

**#546 혼합본 전체 기각. #547은 새 주행이나 렌더가 없는 분리 후보.** 아래 사진과 시각 판정은 모두 이전 기록이다.

- [보관 운전석](https://github.com/SaehwanPark/drive-lets-drive/blob/945e87f0f136338b1099cd7c5e53746f6b3d327c/docs/data/av/arch-fronts/archive-terminal.png)과 [#546 혼합 운전석](https://github.com/SaehwanPark/drive-lets-drive/blob/945e87f0f136338b1099cd7c5e53746f6b3d327c/docs/data/av/arch-fronts/candidate-terminal.png). Dot은 776 m 양쪽 공공·업무 입면이 넓은 무채색 면, 밝은 상자와 작은 반복 창으로 바뀌어 정보량과 완성도가 퇴행했다고 판정했다. 혼합본 병합 금지.
- [보관 추적](../philly-415/center/dayTour-gate.png)과 [#546 혼합 추적](https://github.com/SaehwanPark/drive-lets-drive/blob/945e87f0f136338b1099cd7c5e53746f6b3d327c/docs/data/av/arch-fronts/candidate-gate.png). 오른쪽 가까운 점포의 창턱과 넓은 벽돌 중간벽, 별도 문이 구별되는 부분만 검토한다. [혼합 실행과 44개 증거](https://github.com/SaehwanPark/drive-lets-drive/blob/945e87f0f136338b1099cd7c5e53746f6b3d327c/docs/data/av/arch-fronts/README.md)는 실행 b3d68216, 제출 945e87f0에 보존했다.

## 위치와 분리 범위

혼합 추적 882.727 m에서 카메라 x,z는 (274.044, −209.299), 진행은 동쪽이다. [지도](../../../../src/data/generated/philly-pack.json)와 [상층 용도](../../../../src/renderer/market-profile.ts)에서 문루 x320 직전 오른쪽은 남측 건물 b_5_3_0_0의 북향 2번 면이다. x232–308, z −198, garment 유형이다. 화면의 NIGHT SHIFT 코너 중심 x302.37과 옆 구획 중심 x291.11이 이 면에 놓인다. x332부터 건너편 오른쪽의 다른 garment와 건너편 왼쪽 cafe는 제외했다. 실물 문루는 10번가를 가로지른다. [현지 자료](../philly-415/center/reference.md)의 벽돌과 창 관계만 참고했고 업종과 문 위치는 창작이다.

main 5bedfeba에서 시작한 [분리 코드](../../../../src/renderer/arch-south.ts)는 이 한 면의 상층 네 칸 단위와 점포 구획을 연결한다. 원래 차양과 진열 재료를 사용하며 일반 돌출물과 세로 간판도 이 면에서만 조정한다. 전시장·극장·업무동과 나머지 면은 main 경로를 그대로 쓴다. 776 m 화면에 먼 상가 일부가 보일 수 있어 화면 전체가 main과 같다는 보장은 없다. 새 접수대·전시 모형·공공 입구 및 상층 변경은 포함하지 않았다.

구현 3e4b4ee489dc3e9b88b9ed9c276a7067678b9a90. [계약 1건](../../../../tests/arch-south.test.ts)에서 도시 전체 중 선택된 면, 구획 순서, 외곽과 문·중간벽의 유리 위치 표본을 확인했다. 변경 TS ESLint·Prettier 및 제품·개발 타입 검사 통과. 질감, 어두운 창틀 반복, 상층 출입구의 목적과 실내 깊이, 일곱 구획 전체와 분리 후 화면 가독성은 미입증이다. 주행·카메라·충돌·저장·80L 변경 없음. 미채택 시 main 유지, 채택 이후에는 분리 PR만 되돌려 혼합 증거와 이력을 유지한다.

## Dot 독립 판정

**#547 부분 채택 (2026-12-31 EST), #546 전체 기각.** 혼합 실행 b3d68216의 전후 네 장과 참조, 44개 증거 해시의 기존 검수 후 분리 후보 ca60206d의 소스를 main 5bedfeba와 직접 대조했다. `onArchSouth`는 b_5_3_0_0 garment 북향 2번 면 한 곳만 선택하며 공공·업무·극장 및 다른 입면은 원래 경로를 유지한다. 상가 문·중간벽·창턱의 구획과 외곽을 나누는 부분만 채택한다. 혼합 후보의 883 m에서 오른쪽 상가 구획이 전보다 구별되었으나 어두운 반복 창틀과 부족한 실내 표현은 남는다. 776 m의 명백한 퇴행은 제외했다.

분리 구현 3e4b4ee4의 관련 계약 한 건과 정적 검사 통과는 보고된 결과이며 새 실제 주행/렌더가 없다. 혼합 사진은 분리본 화면이 아니다. 전체 입면 공간 미감, 연속 주행, 실제 장소와의 일치·FH6 수준, 분리 후 실기 가독성은 미검증이다. 기존 상층과 도로·충돌·차량·입력·카메라·기록은 유지한다. #546의 원 브랜치와 증거는 남기고 PR만 닫는다.
