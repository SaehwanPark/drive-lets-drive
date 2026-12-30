import type { DriftIntent } from '../input/drift-intent';

let badge: HTMLElement | undefined;
export function hideDrift() {
  badge?.remove();
  badge = undefined;
}

export function showDrift(
  intent: Readonly<DriftIntent>,
  en: boolean,
  before: number,
  after: number,
) {
  if (!intent.weight && !(import.meta.env.DEV && intent.phase !== 'idle')) {
    if (badge) hideDrift();
    return;
  }
  if (!badge) {
    badge = document.createElement('div');
    badge.className = 'drift-notice';
    document.body.append(badge);
  }
  const label = en ? 'Drift input' : '드리프트 입력';
  const detail = import.meta.env.DEV
    ? ' · ' +
      intent.source +
      ' ' +
      intent.phase +
      ' ' +
      intent.reason +
      ' ' +
      before.toFixed(2) +
      ' → ' +
      after.toFixed(2)
    : '';
  const text = label + (intent.direction > 0 ? ' ←' : intent.direction < 0 ? ' →' : '') + detail;
  if (badge.textContent !== text) badge.textContent = text;
}
