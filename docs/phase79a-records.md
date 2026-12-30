# 79A · 기록과 고스트의 판본 경계

[#460](https://github.com/SaehwanPark/drive-lets-drive/issues/460) · [물리 변경 전 계약](phase79a-contract.md) · [승인 기준](vehicle-handling-rebalance.md) · [감사](phase79a-audit.md) · [동결 소스 v1.171.0](https://github.com/SaehwanPark/drive-lets-drive/tree/e4fe7ba0cdff1bcf9c4806c35af93a8d022abe5f)

**지금은 조회 계약과 반례만 고정한다.** 아래 ‘현행’은 코드를 읽고 메모리에서 키와 보관 표본을 대조한 결과다. ‘변경 시’는 첫 거동 변경과 함께 충족해야 할 설계다. 사용자 브라우저·저장소를 열지 않았으며 새 판본, 조회 UI, 복원 기능을 아직 적용하지 않았다.

## 현행 개인 기록

[서킷](../src/shared/circuit/setup.ts#L94)과 [산길](../src/shared/mountain.ts#L55)의 실제 키다. [기본 입력](../src/shared/driver-settings.ts), 순정, Sport, `north`와 `haruna` 코스 판본 1로 추출했다. [공개 차량 ID](../src/shared/fleet.ts)를 쓴다. `gc8`과 `evo6`의 공여 프리셋 `awd_rally`를 저장 ID로 쓰면 두 차가 충돌한다.

```text
drive-lets-drive:lap:north:1:3:ff_compact:Sport:0:0:0:0:100:100:100:keyboard:100:75
drive-lets-drive:lap:north:1:5:sports:gc8:1:Sport:keyboard:100:75
drive-lets-drive:lap:north:1:4:legends:idr:1:Sport:keyboard:100:75
drive-lets-drive:mountain:haruna:1:forward:full:ff_compact:stock:1:Sport:3:100:100:100:keyboard:100:75
drive-lets-drive:mountain:haruna:1:forward:full:gc8:stock:1:Sport:5:100:100:100:keyboard:100:75
drive-lets-drive:mountain:haruna:1:forward:full:idr:legends:1:Sport:4:100:100:100:keyboard:100:75
```

| 경로 | 물리 / 사양 | 키에서 의미 있는 차이 |
| --- | --- | --- |
| 서킷 일반 | [3](../src/shared/circuit/timing.ts) / 독립 필드 없음 | 모드, 서스펜션·터보·타이어·제동 순 등급, 반응·역조향·안정화 순 보조 |
| 서킷 스포츠 / Legends | [5 / 차량별 1](../src/shared/mountain-cars.ts) 또는 [4 / 공용 1](../src/shared/circuit/challenge.ts) | 그룹·차량·사양·고정 Sport. 개인 차고 부품과 개인 보조 제외 |
| 산길 편도 | 일반 3 / 순정 1, 스포츠 5 / 차량별 1, Legends 4 / 공용 1 | 방향 `forward` 하행·`reverse` 상행, `full`, 차, 일반·스포츠 모두 `stock`, Legends만 `legends`, **사양→Sport→물리**, 고정 보조 100·100·100 |

세 경로 모두 끝은 scheme·keyboard·mouse다. 코스 ID/판본과 이 입력 필드를 보존한다. 날씨·시간·시점·안내·자유시점 감도는 현행 키에 없다. [연습·대회](../src/circuit-drive.tsx#L162), [드릴·왕복](../src/mountain-run.ts), 배틀을 개인 공격 기록으로 바꾸지 않는다. [왕복](../src/mountain-trip.ts)은 [정방향 키](../src/mountain-session.tsx#L182)에 `:round-trip:v1`을 더하고 하행·상행·합계 틱을 따로 검사한다.

## 보관 표본에서 확인한 반례

[61A 개인 자료](data/drive/61a/personal.json.gz)의 `redline-fare` 행 중 아래 셋만 읽었다. Node 26.15.1에서 `gunzipSync` 후 `record` JSON과 Base64 `bytes`를 풀고 [원 코스](../public/circuits/)를 `parseTrack`으로 읽었다. 제품명만 현행으로 치환한 키와 한 필드를 더 바꾼 가상 키 각각에 [parseLap(key, length, record)](../src/circuit-store.ts#L121), [decodeGhost(bytes, record.time, boundRecord(key) ? key : '')](../src/shared/circuit/ghost.ts#L97)를 적용했다. 아래 순서는 기록 / 고스트다. 실제 저장·키 이관은 하지 않았다.

| 표본 | 초 / bytes | 제품명만 변경 | 추가 변형 | 추가 변형 결과 |
| --- | ---: | --- | --- | --- |
| GP 일반 ff_compact | 221.774196 / 31094 | 허용 / 허용 | 물리 3→6 | **허용 / 허용** |
| 하루나 하행 일반 ff_compact | 492.779012 / 69034 | 허용 / 허용 | 물리 3→6 | 거부 / 거부 |
| 하루나 하행 스포츠 gc8 | 460.453473 / 64512 | 허용 / 허용 | 사양 1→2 | 거부 / 거부 |

시간 표시는 반올림했다. 검증에는 원래 실수를 썼다. **일반 서킷은 저장 주소가 유일한 판본 경계다.** 현행 정확한 키 조회가 자동으로 구판을 읽었다는 뜻은 아니다. 누군가 시간과 바이트를 그대로 신 키로 잘못 복사하면 [일반 경로](../src/ghost-store.ts#L9)는 그 오류를 검출하지 못한다. 스포츠·Legends 서킷과 산길의 검사값은 키에 결합된다. 같은 시간이라고 다른 궤적을 이어 붙여서도 안 된다.

## 변경 시 · 무엇을 올리는가

[공용 판정](phase79a-audit.md#다음-작업과-중단-기준)을 적용하는 단위는 `(코스·판본·방향·규칙, 그룹, 공개 ID, 물리 P, 차량 사양 V, 실제 적용 세팅, 입력)`이다. 세션 진입 때 한 번 정해 메뉴·계시·재생·비동기 저장·AI·안내가 같은 값을 사용한다. 앱 버전, JSON/고스트 형식 버전, 코스 판본은 각각 별개다.

1. 문서·관측만 바뀌면 키 불변이다. 공통 힘·손실·관성·접지·보조처럼 결과가 달라질 수 있는 경로가 바뀌면 그 경로를 타는 그룹의 P를 새 값으로 발급한다. 같은 경로를 쓰는 차와 모드, 산길과 서킷을 함께 처리한다. 공통 영향이 불분명하면 해당 그룹 전체를 분리한다. 영향 없는 그룹은 키도 자료도 보존한다.
2. 차량만 바뀌면 해당 공개 ID의 V만 올린다. 스포츠는 기존 `version`, 일반과 Legends는 차량별 V 조회를 새로 두고 구판의 실효 V는 1로 해석한다. Legends의 공용 설정 자체가 바뀌면 모든 대상의 V를 각각 올린다. 이미 V가 다른 차를 같은 상수로 되감지 않는다. P와 V 양쪽이 바뀌면 둘 다 남긴다.
3. **일반 서킷의 첫 변경**부터 해당 조합에 `…:lap:<코스>:<코스판>:<P>:road:<차>:<V>:<모드>:<부품4>:<보조3>:<입력3>`을 쓴다. 실제 필드는 위 예의 순서대로 콜론으로 분리한다. 변경 없는 구 조합에는 `road`를 삽입하지 않는다. 신 형식을 [boundRecord](../src/circuit-store.ts#L121)와 [진입 시 복구](../src/circuit-drive.tsx#L87) 양쪽에 연결하고, 기록 stamp·키 결합 고스트·`{record, ghost}` 한 쌍을 사용한다. 기존 무결합 형식을 새 주소에서 허용하지 않는다. [CircuitReplay](../src/circuit-replay.ts#L23)에 재생 부재를 `null`로 전한다. `undefined`를 넘기면 구 일반 고스트 조회로 내려갈 수 있다. 저장 실패와 백업 상태도 새 키의 결합 여부로 판단한다. `fixed` 자체를 바꾸면 일반차 모드와 보조까지 강제로 바뀌므로 구분한다.
4. 산길 일반의 `stock:1`, Legends 양쪽의 사양 위치와 [referenceId](../src/shared/circuit/challenge.ts#L13)에 해당 V를 공급한다. 예를 들어 GC8 단독 변경이면 `…:5:sports:gc8:2:Sport:…`와 `…:gc8:stock:2:Sport:5:…`만 신 비교군이다. 가상의 일반 공통 변경이면 `…:6:road:ff_compact:1:Sport:…`와 `…:ff_compact:stock:1:Sport:6:…`이다. **6과 2는 충돌 검사용 예시**이며 이번에 예약하거나 기록한 판본이 없다.

## 변경 시 · 읽기와 쓰기

- 현행 순위·개인 최고·델타·메달·개인 고스트는 정확히 일치하는 키에서만 읽는다. 저장 위치, stamp, 고스트의 결합 키와 시각, 동일 기록의 splits·trace를 검사한다. 옛 기록만 있으면 현행은 빈칸이고 ‘이전 기록’에서 코스·차·설정·P/V·시간과 검증 상태를 따로 표시한다. 판본 미상은 그대로 표기한다. 이전 기록은 조회만 하며 재채점하거나 자동 선택하지 않는다.
- [제품명 이전](../src/shared/storage-keys.ts)은 동일 접미사의 `drive-lets-drive`, `redline-fare`, `philly-fare`만 동치로 둔다. `recordBinding`의 기준은 `redline-fare`다. [기존 읽기](../src/migrate-storage.ts)에는 복사, [리플레이 조회](../src/replay-database.ts)에는 DB 생성·복사, [loadBoundBest](../src/ghost-store.ts#L67)에는 임시본 재저장·시간 복구가 있다. 구판 목록에는 복사 없는 검증기와 존재하는 DB의 readonly 조회만 쓴다. `:repair`와 산길 탭 임시본도 확인하되 손상·미완료 원본을 바꾸지 않는다.
- 신판은 자기 키에만 쓴다. 구판이 더 빠르거나 정확히 같은 시간이어도 덮어쓰기·승계·재인코딩하지 않는다. 동일 키의 정상 최고 기록 갱신 정책만 유지한다. 다른 탭의 더 빠른 기록, 늦게 도착한 이전 세션 콜백, 할당량 부족, 손상·누락 시 시간과 잘못된 고스트를 결합하지 않는다. 정상 기록만 있으면 시간만 표시하고 저장 실패·고스트 부재를 알린다. 옛 키를 빈 공간으로 재활용하지 않는다.
- [산길 라이벌](../src/mountain-rival-store.ts)은 단일 `mountain-rivals:v1` 안의 검사값에 **두 차의 산길 키**를 포함한다. P/V 변경만으로 진행 중 시리즈가 손상처럼 보일 수 있다. 기존 본문은 당시 조작 설정과 판본을 담고 있지 않다. 원래 설정과 알려진 이전 판본으로 일치하는 경우만 복원하고 찾지 못하면 미확인 원본으로 남긴다. 양쪽 판본과 설정을 기록하는 별도 저장 칸을 둔다. 이전 진행을 이어갈 때 원래 승점·역할을 보존하고 판본 경계를 표시한다. 신 결과로 구 슬롯을 교체하거나 판본을 바꿔 재서명하지 않는다.
- [트로피](../src/shared/trophies.ts)의 `route:car`와 `bestSeconds`에는 판본이 없다. 구 슬롯은 읽기 전용으로 남긴다. 새 완주는 별도 판본에 기록하고 [수집함](../src/hud/TrophyCase.tsx#L43)의 획득·횟수만 중복 없는 완주 ID로 통산한다. 최초·최고 시간은 원래 판본 또는 판본 미상으로 표시하고 현행 최고·순위에 섞지 않는다. [기존 백업](../src/shared/save-backup.ts)의 같은 완주를 두 번 읽어도 중복 합산하지 않는다. [대회 두 슬롯](../src/competition-store.ts)과 라이벌·챔피언십 진행, [면허·구매·차고·튜닝과 백업](drive-rename.md), ID·모드 접근·규칙·개인 설정은 판본 분리 때문에 지우거나 다시 시작하지 않는다.

## 변경 시 · 정적 AI와 안내

| 대상 | 현행 의존성 | 새 물리 전 계약 |
| --- | --- | --- |
| [AI 카탈로그](../src/data/circuit-references.ts) | 일반 24개 `north:1:3:road:ff_compact:Comfort:stock:1` 등, Legends 15개 `north:1:4:legends:idr:1` 등. 스포츠 및 비공격·연습은 미제공 | 일반은 [고정 Comfort·순정 참조](../dev/competition/references.ts)임을 표시한다. 플레이어와 다른 모드·부품을 동등한 개인 기록으로 취급하지 않는다. 일반 끝의 1과 [Legends](../dev/legends/references.ts) 사양을 해당 V에 결합한다. 정확한 코스·P·ID·참조 세팅·V와 파일 해시·시각 검증이 필요하다. 원본 파일명은 코스와 차만 포함하므로 새 파일은 판본별 경로로 분리한다. 없거나 검증 실패면 ‘호환 랩 없음’으로 두고 개인 계시를 계속한다. 구 파일 재라벨·목표 시각 합성 금지 |
| [안내 프로필](../src/data/guide-profile.ts) | 스포츠는 [차량별 P/V](../dev/mountain/limits.ts), 일반·Legends는 [공용 헤더](../src/data/generated/guide-limits.json) 3·4·1과 스프링·μ·브레이크·토크 인덱스. 한 헤더의 불일치가 다른 그룹의 진입도 막을 수 있음 | 실배치 차량별 P/V·모드·부품·보조 조건과 측정 출처를 검증한다. 인덱스가 같아도 차동·관성 변경은 재계측 대상이다. 영향을 받는 행만 다시 측정하고 미변경 행은 유지한다. [운전자 AI](../src/core/competition/driver.ts#L81)도 소비하므로 안내 OFF로 우회하지 않는다. 누락된 필수 행은 물리 적용을 보류한다 |

## 인수 예시

#461의 첫 거동 변경부터 해당 경로를 확인하고 #464에서 남은 조합을 인수한다. 실제 사용자 프로필과 분리한 사본에서만 진행한다. [기존 저장 표본](data/drive/61a/saves.json.gz)을 메모리에서 풀어 세대별 `progression:v1` 원문을 확인했다. 버전 1·2·3 모두 소유 [`ff_compact`, `rr_classic`], 활성 `rr_classic`, FF 터보 1단계, 잔액 10달러다. 1은 면허 필드가 없고 2·3은 `issued`다. 3의 `:previous`도 보존한다. [JSON 백업](drive-rename.md)은 세대별로 진행·트로피를 담는다. 별도 저장인 설정·대회·IndexedDB 재생과 탭 임시본의 보존을 이 백업만으로 검증할 수 없다.

1. 위 여섯 키에 대응하는 유효 구 기록과 개인 재생, 한 역방향·왕복·진행 중 라이벌, 이전 제품명·임시본 한 건을 둔다. [61A](drive-rename.md)의 세 표본은 일부만 제공한다. 빠진 조합은 명시한 합성 fixture로 보충한다. 원문·바이트·키와 무관한 진행/설정/트로피의 사전 목록을 고정한다.
2. 구판만 있을 때 구판 조회가 쓰기 0건이며 신 순위와 고스트가 비어 있는지 본다. 동일 시간의 구 바이트를 신 주소에 둔 반례도 거부해야 한다. AI 누락·다른 판본, 안내 헤더만 바꾼 자료도 거부한다.
3. 다른 시간의 신 기록을 신 주소에 저장하고 재시작한다. 정확한 신 기록·재생 쌍만 복귀하고 구판과 무관한 키·바이트·소유·면허·진행은 전후 동일해야 한다. 저장 거부와 이전 버전 재진입에서도 원본이 유지돼야 한다. 사용자의 통상적인 별도 진행 변경과 물리 변경에 의한 이관을 구별한다.
