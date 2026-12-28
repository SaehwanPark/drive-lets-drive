const stages = {
  scene: ['주행 환경 준비 중…', 'Preparing the driving scene…'],
  menu: ['주행 메뉴 불러오는 중…', 'Opening the driving menu…'],
  course: ['코스 불러오는 중…', 'Loading the course…'],
  vehicle: ['차량과 도로 준비 중…', 'Preparing cars and road…'],
  frame: ['첫 화면 그리는 중…', 'Drawing the first frame…'],
};

let revision = 0;

export function showLoading(stage: keyof typeof stages) {
  const panel = document.getElementById('loading');
  if (!panel) return;
  revision++;
  panel.hidden = false;
  delete panel.dataset.failed;
  document.getElementById('hud-root')!.inert = true;
  panel.querySelector('[role="status"]')!.textContent =
    stages[stage][document.documentElement.lang === 'en' ? 1 : 0]!;
  const bar = panel.querySelector<HTMLElement>('[role="progressbar"]')!;
  bar.removeAttribute('aria-valuenow');
  bar.removeAttribute('aria-valuemax');
  bar.style.removeProperty('--placed');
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
  panel.querySelector('button')!.focus();
}

// A submitted WebGPU frame can still be in flight. Its completion must
// never dismiss the loading screen of a newer session.
export function firstFrameDrawn(submitted?: Promise<void>) {
  if (!submitted) return hideLoading();
  const current = revision;
  void submitted.then(
    () => {
      if (current === revision) hideLoading();
    },
    (error) => {
      if (current === revision) loadFailed(error);
    },
  );
}
