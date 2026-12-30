import { useEffect, useState } from 'preact/hooks';
import { formatTime } from '../shared/circuit/timing';
import { carName } from '../shared/fleet';
import type { PreviousRun, RecordHistory } from '../shared/record-history';
import { trophySlotId, type Trophy, type TrophyPlace } from '../shared/trophies';
import type { HudActions } from './App';
import { HudDialog } from './HudDialog';
import { Icon } from './Icons';
import './previous-records.css';

function Run({ run, en }: { run: PreviousRun; en: boolean }) {
  const { parts, assists, scheme } = run;
  const input = {
    keyboard: en ? 'Keyboard' : '키보드',
    mouse_steer: en ? 'Mouse steering' : '마우스 조향',
    mouse_freelook: en ? 'Mouse look' : '마우스 시점',
  }[scheme];
  const check = {
    bound: en ? 'Key and trace verified' : '키·주행 경로 확인',
    unbound: en ? 'Time verified · version from key only' : '시간 확인 · 판본은 주소 기준',
    trip: en ? 'Both legs and total verified' : '왕복 구간·합계 확인',
    unverified: en ? 'Could not verify this time' : '시간 검증 불가',
  }[run.check];
  return (
    <article class="ph-record">
      <div class="ph-line">
        <b>
          P{run.physics} / V{run.version}
        </b>
        <span>
          {en ? 'Course' : '코스'} v{run.courseVersion} ·{' '}
          {run.roundTrip ? (en ? 'Round trip' : '왕복') : en ? 'Time attack' : '타임 어택'} ·{' '}
          {run.mode}
        </span>
        <strong>{run.seconds === null ? '—' : formatTime(run.seconds)}</strong>
      </div>
      {parts && assists ? (
        <>
          <p>
            {en ? 'Suspension' : '서스펜션'} {parts.suspension} · {en ? 'Turbo' : '터보'}{' '}
            {parts.turbo} · {en ? 'Tires' : '타이어'} {parts.tires} · {en ? 'Brakes' : '브레이크'}{' '}
            {parts.brakes}
          </p>
          <p>
            {en ? 'Response' : '반응'} {assists.response} · {en ? 'Countersteer' : '역조향'}{' '}
            {assists.countersteer} · {en ? 'Stability' : '안정화'} {assists.stability}
          </p>
        </>
      ) : (
        <p>{en ? 'Fixed setup and assists' : '고정 사양·기본 보조'}</p>
      )}
      <p>
        {input} · {en ? 'Key response' : '키 반응'} {run.keyboard}% ·{' '}
        {en ? 'Mouse response' : '마우스 반응'} {run.mouse}%
      </p>
      <p class="ph-check" data-verified={run.seconds !== null}>
        {check}
        {'hasReplay' in run &&
          ' · ' +
            (run.hasReplay
              ? en
                ? 'Ghost present'
                : '고스트 있음'
              : en
                ? 'No verified ghost'
                : '확인된 고스트 없음')}
      </p>
    </article>
  );
}

interface Props {
  place: TrophyPlace;
  course: string;
  en: boolean;
  trophies: readonly Trophy[];
  load: HudActions['onRecordHistory'];
  back: () => void;
}

export function PreviousRecords({ place, course, en, trophies, load, back }: Props) {
  const [history, update] = useState<RecordHistory | null>(null);
  useEffect(() => {
    let open = true;
    void load(place).then(
      (result) => {
        if (open) update(result);
      },
      () => {
        if (open) update({ runs: [], incomplete: true });
      },
    );
    return () => {
      open = false;
    };
  }, [load, place]);

  function pad(dialog: HTMLDialogElement, pressed: number) {
    if (pressed & 3) return back();
    const list = dialog.querySelector('.ph-list');
    if (list && pressed & 0x3000) list.scrollBy(0, pressed & 0x1000 ? -160 : 160);
  }
  return (
    <HudDialog titleId="history-heading" onDismiss={back} onPad={pad} initialFocus=".ph-list">
      <section class="trophy-case ph-case">
        <header>
          <Icon name="clock" />
          <div>
            <h2 id="history-heading">{en ? 'Previous records' : '이전 기록'}</h2>
            <div class="tc-name">
              {carName(place.car)} · {course}
            </div>
          </div>
          <button type="button" class="ph-back" onClick={back}>
            ← {en ? 'Trophies' : '진열장'}
          </button>
        </header>
        <div class="ph-list" tabIndex={0} role="region" aria-labelledby="history-heading">
          <h3>{en ? 'Personal times' : '개인 기록'}</h3>
          <div aria-live="polite">
            {!history && <p>{en ? 'Reading records…' : '기록을 읽고 있습니다…'}</p>}
            {history?.incomplete && (
              <p role="alert">
                {en ? 'Some records could not be checked.' : '일부 기록을 확인할 수 없습니다.'}
              </p>
            )}
            {history && !history.runs.length && !history.incomplete && (
              <p>
                {en
                  ? 'No earlier times for this car and course.'
                  : '이 차와 코스에 저장된 이전 판본 기록이 없습니다.'}
              </p>
            )}
            {history?.runs.map((run, i) => (
              <Run key={i} run={run} en={en} />
            ))}
          </div>
          <h3>{en ? 'Clean driving trophies' : '무충돌 트로피'}</h3>
          {!trophies.length && <p>{en ? 'No previous trophies.' : '이전 트로피가 없습니다.'}</p>}
          {trophies.map((item) => (
            <article class="ph-record ph-line" key={trophySlotId(item)}>
              <b>
                {item.revision
                  ? `P${item.revision.physics} / V${item.revision.version}`
                  : en
                    ? 'Version unknown'
                    : '판본 미상'}
              </b>
              <span>
                {en
                  ? item.count + (item.count === 1 ? ' finish' : ' finishes')
                  : item.count + '회 완주'}
              </span>
              <span>
                {en ? 'First' : '최초'} {formatTime(item.firstSeconds)}
              </span>
              <span>
                {en ? 'Best' : '최고'} {formatTime(item.bestSeconds)}
              </span>
            </article>
          ))}
        </div>
        <footer>
          <span>
            {en
              ? 'Read only · Excluded from current times and ghosts'
              : '조회 전용 · 현행 기록 비교와 고스트에서 제외'}
          </span>
          <span>{en ? 'P · Physics   V · Vehicle spec' : 'P 물리 · V 차량 사양'}</span>
          <span>Esc / B · {en ? 'Back' : '돌아가기'}</span>
        </footer>
      </section>
    </HudDialog>
  );
}
