# AGENTS.md — 운전하자운전 · Drive, Let's Drive!

필라델피아 도심 운송, 뉘르부르크링 서킷, 하루나산 산길과 운전 연습의 브라우저 심케이드 게임. 도심 면허/구매가 다른 모드를 제한하지 않는다. 저장 ID 이전·개인 기록·고스트·물리 계약·기존 릴리스와 후보는 보존한다. GitHub Pages/ZIP 공개 배포는 별도 승인으로 처리한다.

## 현행 우선순위

- **직접 플레이 피드백 우선 · Phase 78 작업 범위 종료** · 2027-01-02 사용자 승인에 따른 [잔여 배경 마무리 및 한계](docs/data/av/phase78-finish/README.md)를 현행 판정으로 삼는다. 이번 작업의 종료는 전체 환경·FH6 절대 품질의 승인이 아니다. 별도 사용자 요청 없이 새 배경 슬라이스, 기각된 후보의 반복 또는 제품 물리 변경을 시작하지 않는다. 첨부 사진은 관찰만 기록한다.

- **Phase 78 비교 기준** · [1.124.0 독립 감사](docs/av-independent-audit-1240.md) 후 [78M 한낮 수관·노견](docs/data/av/78m/README.md)과 [78N 심야 정점 안쪽 경계](docs/data/av/78n/README.md)를 순서대로 교정했다. [현행 장부](docs/av-phase78-ledger.md) 기준으로 순정 1989.08 E-BNR32(Skycrest GT-32) 한 대와 하루나산 1889–2069번을 비교 기준으로 유지한다. [1.126.0 독립 감사](docs/av-independent-audit-1260.md)에서 78K로 돌려보낸 [#389 변속과 왼손](docs/data/av/78o/README.md)을 국소 교정했다. [1.127.0 독립 감사](docs/av-independent-audit-1270.md)에서 이 조합을 내부 비교 기준점으로 추천했다. 확대 순서는 위 로드맵을 따른다. 공개 배포는 보류한다.
- **참조 범위 절대 규칙**: 실제 차량·장소·적법한 원본 및 실제 드라이빙/레이싱 게임만 쓴다. FH6를 주된 품질 목표로 한다. 우마무스메는 필수·선택·간접 참조 모두 금지한다. 과거 `dev/av/references.json`과 기존 비교 장부는 역사적 증거로만 보존한다. 현재 참조 입력/판정/유사성 비교에 넣지 않는다.
- **Phase 80L 개발 전용 진단 재개 · Phase 79 후속 이연(2027-01-02 01:45 EST):** [실험실](docs/drift-lab.md)과 [첫 원인분리 결과](docs/data/drive/80l-lab/README.md), [80L-2 조건부 게인 전이](docs/data/drive/80l-gain/README.md) 기준. 다음은 개발 전용 실제 하루나 비교; NSX 실험실에서만 지속 슬립·회복 확인. 기존 제품 물리·기록과 배경은 그대로 보존. 2027-01-02 02:30 EST 사용자 승인으로 [실제 하루나 검증](docs/data/drive/80l-haruna/README.md) 이후 검증된 제품 변경·드리프트 보조를 연속 수행한다. 기존 stock/OFF·기록/경쟁 및 다른 모드를 유지한다.
- [공통 절대 Pass Gate](docs/av-direction.md)와 [단계별 절차](docs/av-reference-rebuild.md) 우선. 정본 도판→신규 Blender 파츠→정적 차량/운전석→대표 환경·주야·접지→실제 청취→실주행 인수. 미달/미확인 필수 항목은 시트·파츠·장면으로 돌아간다. A/B는 필요한 가설 비교에 한정하고 자동 V/S·CI·PR·UI 가독성은 미감의 증거가 아니다. 실제 음향 청취·경쟁작 실기·사람 선호는 별도 근거가 없으면 미확인으로 기록한다. 사람에게 입력/자료/선택/검수/답변을 요구하거나 기다리지 않는다.
- **검증은 단일 표준 환경**: 데스크톱 Chrome 기본 WebGPU, 1440×900, DPR1, graphics quality, 48kHz stereo. 변경 사항의 기능/복구 및 실제 시청각 품질만 최소 계약·스모크로 확인한다. 이미 통과한 조건 반복·다해상도·타기기·성능 매트릭스·선제 최적화 금지. 메모리·FPS·p95·드로콜·용량 목표는 현재 Pass Gate에 포함하지 않는다. 필요 시 `pnpm run build:av`로 작업용 빌드. 정상 동작을 방해하는 실제 결함은 별도 수정한다.
- **과거 자료**: [완료 단계/재현 명령](docs/development-history-index.md)과 [증거 아카이브](docs/evidence-archive.md)은 찾을 때만 연다. [과거 판정 장부](docs/av-results.md)·[1.114.2 후보](docs/av-candidate.md)의 기능 진척과 기존 76A/76B 독립 뷰어/자료·원본 ZIP은 보존하되 현행 미감 합격 또는 이전 이슈의 자동 재개 근거가 아니다. Phase 78 결과는 [신규 장부](docs/av-phase78-ledger.md)에 기록한다.

## 핵심 계약

- 스택: TypeScript strict/Vite, Three.js WebGPU+WebGL2 폴백/TSL, 싱글스레드 Rapier WASM(COOP/COEP 비의존), 분리형 DOM HUD, Web Audio API. 120Hz 고정 물리+보간, 메인 루프 제로 할당을 유지한다.
- Physics/Traffic/Navigation/Audio/Renderer/HUD 직접 import 금지; 이벤트/읽기 전용 스냅샷만 사용한다. 도시 데이터는 City Data Pack 분리. 개발 MCP/헤드리스/브라우저 브리지는 프로덕션 모듈·번들과 완전히 격리한다.
- 에셋 원본/권리/라이선스·매니페스트와 게임 동작, 차량 ID/물리/접촉/루트/입력/저장을 유지한다. 사후 실제 배포 기준은 [기술 명세](docs/technological-considerations.md)의 배포 절만 적용한다 (드로콜≤100, 초기≤20MB, ZIP≤50MB 등은 현 시청각 게이트 아님). 새 브라우저 호환성/공개 릴리스는 별도 작업이다.
- 2스페이스 들여쓰기. 코드/런타임 변경 없는 문서·설정 작업은 테스트·CI·버전 변경 없음. 수직 슬라이스 작업은 [vertical-slice-ship](.agents/skills/vertical-slice-ship/SKILL.md)의 WIP PR/머지/북키핑 흐름을 따른다. 승인되지 않은 배포/강제푸시/이력 재작성 금지.
- 각 검증·인계 후 작업의 임시 파일·캐시·로그·빌드/시험 산출물 중 사용 주체/필요/재현성/대체본이 확인된 불필요한 파일만 경로별로 정리한다. 사용자 데이터·다른 세션·활성 프로세스 파일·원본/입력/활성 뷰어·증거·보존 ZIP은 삭제하지 않는다. 새 대량 캡처는 작업용 폴더에 두고 저장소에는 필요한 증거와 명시된 매니페스트만 둔다.

## 정본 문서 · 관련 절만 읽기

- 현행 시청각: [절대 기준](docs/av-direction.md), [Phase 78 작업/DAG](docs/av-reference-rebuild.md), [결과 장부](docs/av-phase78-ledger.md)
- 게임 기획·차량/튜닝·주행: [GDD](docs/project-proposal.md), [로드맵](docs/roadmap.md), [저장 이전](docs/drive-rename.md)
- 기술/배포·라이선스: [기술 명세](docs/technological-considerations.md), [엔지니어링](docs/guides/engineering.md), [UI/UX](docs/guides/interface-design.md)
- 과거 재현·아카이브: [이력 인덱스](docs/development-history-index.md), [증거 보관](docs/evidence-archive.md)

## 작업별 스킬 (필요한 것만 활성화)

| 작업 | 스킬 |
| --- | --- |
| 실제 차량·장소·드라이빙 게임 참조, 신규 독립 제작·절대 시청각 인수 | [av-direction](.agents/skills/av-direction/SKILL.md) |
| WIP PR·이슈 처리·버전/문서 북키핑 | [vertical-slice-ship](.agents/skills/vertical-slice-ship/SKILL.md) |
| 물리, 하중, 타이어, 구동, 입력 어시스트, 튜닝 | [simcade-physics-tuning](.agents/skills/simcade-physics-tuning/SKILL.md) |
| 도로 그래프, 교통 AI, 운송 루프 | [traffic-nav-system](.agents/skills/traffic-nav-system/SKILL.md), [city-data-pack](.agents/skills/city-data-pack/SKILL.md) |
| 에셋 원본·GLB·KTX2·음향·권리/라이선스 | [asset-pipeline](.agents/skills/asset-pipeline/SKILL.md) |
| 카메라·그림자·라이팅·음향/실제 결함 점검 (배포 성능 최적화는 별도) | [render-perf-budget](.agents/skills/render-perf-budget/SKILL.md) |
| 최소 개발용 자동 주행·기능/복구 확인 | [ai-playtest](.agents/skills/ai-playtest/SKILL.md) |
| 모듈/계약·Phase 절대 기준 감사 | [phase-gate-audit](.agents/skills/phase-gate-audit/SKILL.md) |

기본 패키지 관리자 `pnpm` (`pnpm-lock.yaml` 고정). `pnpm run dev`로 실제 진입, 필요한 변경 검증만 시행. 작업용 AV 빌드 `pnpm run build:av`; 공개 릴리스 전용 명령과 기존 검사·경계 규칙은 [기술 명세](docs/technological-considerations.md)와 [과거 명령 인덱스](docs/development-history-index.md)에 보존한다.
