# 79E · 옛 기록과 새 기록의 브라우저 재시작

[계획 4·5항](../../../phase79e-plan.md) · [#464](https://github.com/SaehwanPark/drive-lets-drive/issues/464) · 1.182.0 · 312e6748. **[#485](https://github.com/SaehwanPark/drive-lets-drive/pull/485)에서 여섯 조합의 기록 모듈과 재시작을 인수했다.** 더 빠른 구 기록 여섯 건을 조회하고 현행 개인 기록과 고스트를 새 주소에 썼다. Chrome 종료 후 같은 임시 프로필로 다시 실행하자 여섯 기록과 표본이 모두 일치했다. 기존 17개를 유지하고 14개만 추가했다.

[전후 전체 키와 값의 해시](report.json) · [실행기](../../../../dev/drive/restart.ts) · [브라우저 검사](../../../../dev/drive/restart-page.ts) · [검산 목록](SHA256SUMS)

## 격리와 입력

M1 Max, Node 26.15.1, Chrome 무음 1440×900 DPR1. 빈 임시 프로필에서 Playwright가 루프백 주소의 빈 문서와 저장소 GP·하루나 JSON 요청만 응답했다. 브라우저 안에는 게임의 실제 기록·가이드·고스트 모듈과 검사 코드를 메모리에서 묶어 넣었다. 외부 요청을 차단하고 두 번째 Chrome 종료 후 프로필을 삭제했다. 기존 브라우저·사용자 저장·실제 계정과 연결하지 않았다.

[61A](../../61a/) personal.json.gz에서 네 건을 가져왔다. 당시 빠진 GP 스포츠와 하루나 Legends는 원판 주소 규칙으로 만든 합성 대조군이다. saves.json.gz의 3번째 사본에서 진행과 설정 본문은 현행 제품명 키에 두고 대전과 트로피는 옛 이름으로 두었다. 제품 이름 변경에 따른 진행 이관 자체는 범위 밖이다. 무관 키 한 개를 더했다. 새 완주는 모두 일정한 구간 시간과 식별 가능한 합성 좌표로 구성했다. 실주행 기록으로 해석하지 않는다.

| 코스 · 그룹 | 공개 ID | 이전 → 현행 | 구 기록 초 | 새 기록 초 · 표본 수 |
| --- | --- | --- | ---: | ---: |
| GP 일반 | ff_exec | P3/V1 → P17/V2 | 223.708 | 300 · 3001 |
| GP 스포츠 | gc8 | P5/V1 → P8/V2 | 210 합성 | 300 · 3001 |
| GP Legends | one | P4/V1 → P16/V4 | 151.639 | 300 · 3001 |
| 하루나 내리막 일반 | awd_hatch | P3/V1 → P18/V2 | 464.938 | 600 · 6001 |
| 하루나 내리막 스포츠 | gc8 | P5/V1 → P8/V2 | 460.453 | 600 · 6001 |
| 하루나 내리막 Legends | one | P4/V1 → P16/V4 | 450 합성 | 600 · 6001 |

## 실제 읽기와 쓰기

- report.json의 before가 최초 전체 집합이다. localStorage 11개와 redline-fare-replays의 laps 6개다. 종료 직전과 재시작 직후·재조회 후는 모두 before와 added의 합집합이다. 현행 개인 기록 6개, 대전 v2와 트로피 v2 각 하나, drive-lets-drive-replays의 laps 6개만 추가됐다. 삭제와 기존 값 변경은 0건이다. sessionStorage에는 검사 시점마다 보류본이 없었다. localStorage는 문자열의 SHA-256, DB는 [결합 기록 또는 null, 고스트 바이트의 SHA-256]을 JSON으로 직렬화한 뒤 SHA-256으로 대조했다.
- 최초 조회와 재시작 조회에서 Storage의 setItem/removeItem/clear 및 IDBObjectStore의 put/add/delete/clear 호출은 0건이다. [기록 이력](../../../../src/record-history.ts)에서 각 구 기록의 초와 고스트 유무가 확인됐다. GP 일반의 원판은 주소 결합이 없어 원본 주행과의 일치까지 증명할 수 없다. 구 주소 쓰기와 현행 최고·재생 경로 진입은 거부됐다. 현행 최고는 처음에 비어 있었고 이후 더 느린 새 기록만 반환했다.
- [개인 재생](../../../../src/circuit-replay.ts)은 랩을 활성화한 뒤 모든 정수 표본을 비교했다. 같은 시간·표본을 옛 주소로 인코딩하면 현행 결합으로 디코딩하지 못했다. GP 일반·ONE의 구 AI 목록은 현행 주소에서 선택되지 않았다. 스포츠와 산길은 해당 AI 공급 경로가 없다. AI 전환 후 재생은 비었다. 호환 AI 주행과 순위·델타·메달 화면은 검사하지 않았다. 이 검사는 그 입력인 개인 최고와 재생 선택까지다.
- oldGuides는 [원판 일반·Legends 표](../../../../src/data/generated/guide-limits.json)의 Sport 첫 조합과 [GC8 P5 표](https://github.com/SaehwanPark/drive-lets-drive/blob/733f6be9/src/data/generated/mountain-limits.json)의 횡력·제동·출발 원자료를 읽은 것이다. 구 안내를 화면에서 선택하는 기능은 없다. 현행은 [판본과 사양을 검사하는 판독기](../../../../src/data/guide-profile.ts)에 순정 Sport 보조 100을 전달했다. 판독에 성공했고 출발 값도 재시작 전후 일치했다.
- 도시 진행은 ff_compact와 rr_classic 소유, 전자 터보 1단계, 발급 면허와 진행 본문 전체가 유지됐다. 입력은 키보드 100·마우스 75다. GC8 대 Evo VI는 기존 한 경기 1–0에서 합성 판정으로 1–1을 저장하고 재시작했다. 이전 경기는 1개로 남았다. 세단 GP 트로피 통산은 1→2회, 현행 최고는 300초였다. 구 트로피는 판본 미상으로 분리됐다.

## #464 판정 범위

| 인수한 기구 | 메뉴·제동·회복 증거 | 남은 차이 |
| --- | --- | --- |
| [FF 세단·RR 타르가 P17/V2](../79e-coast/README.md) | 타르가 메뉴 5888틱, 뒤 종력 −1632 → +4701 N. 두 차 평지 복귀 | 세단 메뉴 미확인, 구판 연장 입력 충돌, 작은 감속 차이와 저개도 중첩 |
| [FR 두 차 P3/V1 유지](../79e-fr/README.md) | 평지 재가속 108틱 모두 양수. 별도 메뉴 생략 | 다른 변속·노면에서의 차이와 휠 회전 |
| [고정 AWD 두 차 P18/V2](../79e-awd/README.md) | Fairmount 메뉴 5532틱, 앞뒤 제동 후 양쪽 재가속 | 해치 메뉴 미확인, 고정 분배 근사와 저개도 중첩 |
| [GT2·GT3 P4/V1 유지](../79e-gt/README.md) | 직선 가속·제동, 별도 메뉴 생략 | GT3 후진 3.30 대 3.42, 고정 공력과 코너 |

사람의 체감은 여덟 대 모두 미평가다. 964와 NA1, GC8과 Evo VI의 체감 구별, 964 치수, 919와 ONE의 가속·재접지·에너지 차이도 [종합 비교](../../../vehicle-handling-rebalance.md)에 남긴다. 실제 대회 재개, 전체 UI, 장기 주행과 실차 동등성을 인수하지 않는다. 향후 물리나 조작 보조가 기록 조건을 바꾸면 판본과 비교 대상을 다시 분리해야 한다.

저장소 루트에서 이력 6991b5c6의 부모까지 있는 사본으로 재현한다.

```sh
node --import tsx dev/drive/restart.ts | cmp - docs/data/drive/79e-restart/report.json
(cd docs/data/drive/79e-restart && shasum -a 256 -c SHA256SUMS)
```
