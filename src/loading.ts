const stages = {
  scene: ['주행 환경 준비 중…', 'Preparing the driving scene…'],
  menu: ['주행 메뉴 불러오는 중…', 'Opening the driving menu…'],
  course: ['코스 불러오는 중…', 'Loading the course…'],
  vehicle: ['차량과 도로 준비 중…', 'Preparing cars and road…'],
  frame: ['첫 화면 그리는 중…', 'Drawing the first frame…'],
} as const;

let revision = 0;

export function showLoading(stage: keyof typeof stages) {
  const panel = document.getElementById('loading');
  if (!panel) return;
  revision++;
  panel.hidden = false;
  delete panel.dataset.failed;
  document.getElementById('hud-root')!.inert = true;
  panel.querySelector('[role="status"]')!.textContent =
    stages[stage][document.documentElement.lang === 'en' ? 1 : 0];
  const bar = panel.querySelector<HTMLElement>('[role="progressbar"]')!;
  bar.removeAttribute('aria-valuenow');
  bar.removeAttribute('aria-valuemax');
  bar.style.removeProperty('--placed');
}

// Only the starting grid has a known number of slots. This count says
// nothing about optional textures, download size or time remaining.
export function gridProgress(placed: number, total: number) {
  const panel = document.getElementById('loading');
  if (!panel || panel.hidden || total < 1) return;
  const label = document.documentElement.lang === 'en' ? 'Placing opponents' : '상대 차량 배치 중';
  panel.querySelector('[role="status"]')!.textContent = `${label} · ${placed} / ${total}`;
  const bar = panel.querySelector<HTMLElement>('[role="progressbar"]')!;
  bar.setAttribute('aria-valuemax', String(total));
  bar.setAttribute('aria-valuenow', String(placed));
  bar.style.setProperty('--placed', `${(100 * placed) / total}%`);
}

export function hideLoading() {
  const panel = document.getElementById('loading');
  if (!panel) return;
  revision++;
  panel.hidden = true;
  document.getElementById('hud-root')!.inert = false;
}

export function loadFailed(error: unknown) {
  console.error(error);
  const panel = document.getElementById('loading');
  if (!panel) return;
  revision++;
  panel.hidden = false;
  panel.dataset.failed = '';
  document.getElementById('hud-root')!.inert = true;
  panel.querySelector('button')!.focus();
}

// A submitted WebGPU frame can still be in flight. Its completion must
// never dismiss the loading screen of a newer session.
export function firstFrameDrawn(
  submitted?: Promise<void>,
  focus?: HTMLElement | null,
  onReady?: () => void,
) {
  const current = revision;
  const ready = () => {
    if (current !== revision) return;
    hideLoading();
    onReady?.();
    // A title mounted under an inert HUD could not focus its chosen entry.
    focus?.focus({ preventScroll: true });
  };
  if (!submitted) return ready();
  void submitted.then(ready, (error) => {
    if (current === revision) loadFailed(error);
  });
}
