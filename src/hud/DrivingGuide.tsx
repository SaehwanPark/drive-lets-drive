import type { DriverSettings } from '../shared/driver-settings';
import { drivingBindings, type Binding, type GuideMode } from './driving-guide';
import './driving-guide.css';

interface Props {
  settings: DriverSettings;
  mode: GuideMode;
  canShift?: boolean;
}

export function DrivingGuide({ settings, mode, canShift = true }: Props) {
  const en = settings.language === 'en';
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
    <div class="driving-guide" role="group" aria-label={en ? 'Driving controls' : '주행 조작표'}>
      {bindings(en ? 'Driving' : '운전', drive)}
      {bindings(en ? 'View & sound' : '시점 · 표시 · 소리', view)}
      {mouse && <div class="guide-mouse">{mouse}</div>}
    </div>
  );
}
