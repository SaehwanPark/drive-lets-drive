import type { DriftFeedback } from '../shared/drift-intent';

let badge: HTMLElement | undefined;
export function hideDrift() {
  badge?.remove();
  badge = undefined;
}

export function showDrift(feedback: DriftFeedback, en: boolean) {
  const { intent, action, beforeRad, afterRad } = feedback;
  if (!intent.weight && !(import.meta.env.DEV && intent.phase !== 'idle')) {
    if (badge) hideDrift();
    return;
  }
  if (!badge) {
    badge = document.createElement('div');
    badge.className = 'drift-notice';
    document.body.append(badge);
  }
  const label =
    action === 'input'
      ? en
        ? 'Drift input'
        : '드리프트 입력'
      : en
        ? 'Practice assist'
        : '연습 보조';
  const detail = import.meta.env.DEV
    ? ' · ' +
      intent.source +
      ' ' +
      intent.phase +
      ' ' +
      intent.reason +
      ' ' +
      action +
      ' ' +
      beforeRad.toFixed(3) +
      ' → ' +
      afterRad.toFixed(3) +
      ' rad'
    : '';
  const text = label + (intent.direction > 0 ? ' ←' : intent.direction < 0 ? ' →' : '') + detail;
  if (badge.textContent !== text) badge.textContent = text;
}
