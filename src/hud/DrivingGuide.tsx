import { useState } from 'preact/hooks';
import type { DriverSettings } from '../shared/driver-settings';
import { drivingBindings, type Binding, type GuideMode } from './driving-guide';
import { defaultChase } from '../shared/drive-view';
import { ChaseSettings, type PauseChase } from './ChaseSettings';
import './driving-guide.css';

interface Props {
  settings: DriverSettings;
  mode: GuideMode;
  canShift?: boolean;
  chase: PauseChase;
}

export function DrivingGuide({ settings, mode, chase, canShift = true }: Props) {
  const en = settings.language === 'en';
  const [preview, setPreview] = useState(false);
  const framing = preview && chase.canPreview;
  const { drive, view, mouse } = drivingBindings(mode, settings, canShift);
  function bindings(title: string, rows: Binding[]) {
    return (
      <table aria-label={title}>
        <thead>
          <tr>
            <th scope="col">{title}</th>
            <th scope="col">{en ? 'Keyboard' : '키보드'}</th>
            <th scope="col">{en ? 'Gamepad' : '표준 패드'}</th>
          </tr>
        </thead>
        <tbody>
          {rows.map(({ action, keyboard, pad }) => (
            <tr key={action}>
              <th scope="row">{action}</th>
              <td>{keyboard === '—' ? keyboard : <kbd>{keyboard}</kbd>}</td>
              <td>{pad ? <kbd>{pad}</kbd> : '—'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    );
  }
  return (
    <div
      class="driving-guide"
      role="group"
      data-camera-preview={framing || undefined}
      aria-label={
        framing ? (en ? 'Chase preview' : '추적 미리보기') : en ? 'Driving controls' : '주행 조작표'
      }
    >
      {bindings(en ? 'Driving' : '운전', drive)}
      {bindings(en ? 'View & sound' : '시점 · 표시 · 소리', view)}
      {mouse && <div class="guide-mouse">{mouse}</div>}
      <div class="guide-camera">
        <div class="guide-camera-heading">
          <b>
            {chase.view.farChase
              ? en
                ? 'Far chase'
                : '원거리 추적'
              : en
                ? 'Near chase'
                : '근접 추적'}
          </b>
          {!framing && (
            <span>
              {en ? 'Tab or D-pad ↑↓ to move · ←→ to adjust' : 'Tab 또는 패드 ↑↓ 이동 · ←→ 조절'}
            </span>
          )}
          {chase.canPreview && (
            <button
              type="button"
              class="chase-preview"
              aria-pressed={framing}
              onClick={() => setPreview(!framing)}
            >
              {framing ? (en ? 'Controls' : '조작표로') : en ? 'Preview' : '미리보기'}
            </button>
          )}
          <button type="button" class="chase-reset" onClick={() => chase.change(defaultChase)}>
            {en ? 'Reset chase' : '추적 기본값'}
          </button>
        </div>
        <ChaseSettings view={chase.view} change={chase.change} en={en} />
        {framing && (
          <button class="chase-resume" type="button" onClick={chase.resume}>
            {en ? 'Resume' : '계속'} · Esc / Start
          </button>
        )}
        {chase.temporary && (
          <div role="status">
            {en ? 'Storage unavailable · Session only' : '저장 불가 · 이번 실행에만 적용'}
          </div>
        )}
      </div>
    </div>
  );
}
