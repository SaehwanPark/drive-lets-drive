import type { Album, Matrix, Model, Single } from './model';

const get = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T;
const { cars, matrix } = JSON.parse(get('album').textContent!) as Album;
const labels: Record<Matrix, string> = {
  visual: '외형',
  sound: '음향',
  paired: '결합',
  close: '동계열',
  silhouette: '윤곽',
  covered: '부품 가림',
};
const views = ['앞 ¾', '뒤 ¾', '낮 추적', '심야 추적', '정측면'];
const states = ['저속', '부분 부하', '전가속', '타력·재가속', '통과'];
const near = ['저회전', '부하 전환', '고회전', '변속·회생'];
const index = (id: string) => cars.findIndex((car) => car.id === id);
const label = (id: string) =>
  id === '?' ? '모름' : id === '!' ? '불일치' : cars[index(id)]!.target;
const audio = new Audio();
const left = get<HTMLSelectElement>('primary'),
  right = get<HTMLSelectElement>('peer');
const cards = get('cards'),
  grid = get('grid');
const modes = Array.from(document.querySelectorAll<HTMLButtonElement>('[data-mode]'));
const one = (pos: number) => cars[pos]!;
const query = new URLSearchParams(location.search);
const blind = query.get('hide') === '1';
let main = Math.max(0, index(query.get('car') ?? 'awd_hatch'));
let idx = Number(query.get('at') ?? 1);
if (!Number.isInteger(idx) || idx < 0 || idx > 17) idx = 1;
let other = -1,
  hidden = blind,
  reversed = false;
let mode: 'visual' | 'sound' | 'paired' = 'paired';
let table: Matrix = 'sound';
let active: HTMLButtonElement | null = null;
let revision = 0;
const choose = (idx: number) =>
  idx < 10 ? 'paired' : idx < 14 ? 'close' : idx < 16 ? 'silhouette' : 'covered';
function imageKind(n: number): Single {
  return n < 10 ? 'visual' : n < 16 ? 'silhouette' : 'covered';
}
function primaryAnswer(c: Model, i: number) {
  if (i < 10) return mode === 'paired' ? c.paired[i]! : c.samples[mode][i]!.answer;
  return i < 14 ? c.samples.close[i - 10]!.answer : c.samples[imageKind(i)][i % 2]!.answer;
}
function condition(i: number) {
  if (i < 10) {
    const view = views[i >> 1],
      state = states[i >> 1];
    const name = mode === 'visual' ? view : mode === 'sound' ? state : view + '　/　' + state;
    return name + '　' + ((i % 2) + 1);
  }
  return i < 14 ? '동계열　/　' + near[i - 10] : labels[choose(i)] + '　' + ((i % 2) + 1);
}
function encoded(value: string) {
  return value.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('"', '&quot;');
}
function option(id: number, name: string) {
  return '<option value="' + id + '">' + encoded(name) + '</option>';
}
function stop() {
  revision++;
  audio.pause();
  if (active) {
    active.setAttribute('aria-pressed', 'false');
    active.querySelector('span')!.textContent = '▶';
    active.closest('article')!.style.removeProperty('--played');
    active = null;
  }
}
function broken() {
  stop();
  get('status').textContent =
    '재생이 차단됐거나 파일이 없습니다. 다시 재생하거나 다른 표본을 선택할 수 있습니다.';
}
async function play(button: HTMLButtonElement) {
  const same = button === active;
  stop();
  if (same) return;
  const request = revision;
  get('status').textContent = '';
  active = button;
  button.setAttribute('aria-pressed', 'true');
  button.querySelector('span')!.textContent = '■';
  audio.src = button.dataset.clip!;
  try {
    await audio.play();
  } catch {
    if (request === revision) broken();
  }
}
audio.onended = stop;
audio.ontimeupdate = () => {
  if (active && audio.duration)
    active
      .closest('article')!
      .style.setProperty('--played', (100 * audio.currentTime) / audio.duration + '%');
};
window.addEventListener('pagehide', stop);
document.addEventListener('visibilitychange', () => {
  if (document.hidden) stop();
});

function clips(player: Model) {
  const sample = player.samples;
  const pic =
    idx < 14 ? sample.visual[idx < 10 ? idx : idx - 10 + 4]! : sample[imageKind(idx)][idx % 2]!;
  const track = idx < 10 ? sample.sound[idx]! : sample.close[idx - 10];
  const control = sample.control[idx];
  return { pic, track, control };
}
function answer(car: Model, tag: string, result: string) {
  return (
    '<div class="answer"><small>' +
    tag +
    '</small><b class="' +
    (result !== car.id ? 'warn' : '') +
    '">' +
    encoded(label(result)) +
    '</b></div>'
  );
}
function clip(path: string, name: string) {
  return (
    '<button data-clip="../' +
    encoded(path) +
    '" aria-pressed="false"><span>▶</span>' +
    name +
    '</button>'
  );
}
function panel(car: Model, tag: string) {
  const { pic, track, control } = clips(car);
  const visual = idx >= 14 || (mode !== 'sound' && idx < 10);
  const sound = mode !== 'visual' && idx < 14;
  const match = primaryAnswer(car, idx);
  const name = hidden ? (car === one(main) ? '대상' : '비교') : encoded(car.label);
  const score = hidden ? '' : encoded(car.target);
  const image = visual
    ? '<img alt="표본 ' + tag + '" src="../' + encoded(pic.path) + '">'
    : '<div class="listen"><b>' + tag + '</b><span>48 kHz　/　STEREO</span></div>';
  const line =
    sound && track && control
      ? '<div class="audio">' +
        clip(track.path, tag + '　주행음') +
        clip(control.path, '피치 대조') +
        '</div>'
      : '';
  const results = hidden
    ? ''
    : (visual ? answer(car, idx >= 14 ? labels[choose(idx)] : '외형', pic.answer) : '') +
      (sound && track ? answer(car, idx >= 10 ? '동계열' : '음향', track.answer) : '');
  const cue = hidden
    ? ''
    : match === car.id
      ? '일치'
      : match === '?'
        ? '모름'
        : match === '!'
          ? '불일치'
          : '오답';
  return (
    '<article data-panel="' +
    tag +
    '"><h2><em>' +
    tag +
    '</em>' +
    name +
    '<small>' +
    score +
    '</small></h2>' +
    '<div class="photo">' +
    image +
    '</div><div class="bar"></div>' +
    '<div class="foot">' +
    line +
    '<div class="answers">' +
    results +
    (hidden ? '' : '<b class="verdict ' + (match === car.id ? '' : 'warn') + '">' + cue + '</b>') +
    '</div></div></article>'
  );
}
function opponent() {
  if (other >= 0 && other !== main) return other;
  const car = one(main);
  for (const value of [
    primaryAnswer(car, idx),
    ...(idx < 10 && mode !== 'visual' ? [car.samples.sound[idx]!.answer] : []),
    ...car.paired.map((_, i) => car.samples.sound[i]!.answer),
    ...car.samples.close.map((c) => c.answer),
  ]) {
    if (value !== car.id && index(value) >= 0) return index(value);
  }
  return (main + 1) % cars.length;
}
function render() {
  stop();
  get('status').textContent = '';
  const car = one(main);
  const idx2 = opponent();
  const names = cars.map((c, i) => option(i, hidden ? '표본 ' + (i + 1) : c.label));
  left.innerHTML = names.join('');
  left.value = String(main);
  right.innerHTML =
    option(-1, hidden ? '자동 비교' : autoName(car)) + names.filter((_, i) => i !== main).join('');
  right.value = String(other);
  get('mask').textContent = hidden ? '답 보기' : '이름 가리기';
  get('mask').setAttribute('aria-pressed', String(hidden));
  get('summary').hidden = hidden;
  for (const m of modes) m.setAttribute('aria-pressed', String(m.dataset.mode === mode));
  get('title').textContent = condition(idx);
  get('counter').textContent = String(idx + 1).padStart(2, '0') + ' / 18';
  get('match').textContent = hidden ? '' : tally(car);
  get('miss').hidden = hidden;
  cards.classList.toggle('track', idx >= 4 && idx < 8);
  const pair = [car, one(idx2)];
  if (reversed) pair.reverse();
  cards.innerHTML = layout(pair);
  for (const img of Array.from(cards.querySelectorAll('img'))) {
    img.onerror = () => {
      if (!img.isConnected) return;
      img.replaceWith('그림을 열 수 없습니다. 다른 표본을 선택하세요.');
    };
  }
  get('steps').innerHTML = Array.from({ length: 18 }, (_, i) => {
    const label =
      i < 10
        ? (mode === 'visual'
            ? ['앞', '뒤', '낮', '밤', '옆']
            : ['저속', '부분', '전가속', '타력', '통과'])[i >> 1] + String((i % 2) + 1)
        : i < 14
          ? '동계열' + (i - 9)
          : i < 16
            ? '윤곽' + (i - 13)
            : '가림' + (i - 15);
    return (
      '<button data-test="' +
      i +
      '" title="' +
      condition(i) +
      '" aria-pressed="' +
      (i === idx) +
      '" class="' +
      (!hidden && primaryAnswer(car, i) !== car.id ? 'risk' : '') +
      '">' +
      label +
      '</button>'
    );
  }).join('');
  get('explain').textContent = hidden
    ? '이름과 판정을 숨겼습니다.'
    : idx < 10
      ? '독립 표본 · 소리와 사진은 별도 기록입니다. 자동 판정만 집계했습니다.'
      : idx < 14
        ? '동계열 · 차종별 네 조건을 단독 비교합니다.'
        : '측면 반례 · 두 표본은 본 판정과 분리합니다.';
}
function autoName(car: Model) {
  const answer = primaryAnswer(car, idx);
  if (index(answer) >= 0 && answer !== car.id) return '오답 상대 · ' + label(answer);
  const sound = idx < 10 ? car.samples.sound[idx]?.answer : undefined;
  if (mode !== 'visual' && sound && index(sound) >= 0 && sound !== car.id)
    return '음향 오답 · ' + label(sound);
  return '참고 상대 · ' + one(opponent()).target;
}
function tally(car: Model) {
  const hits = (c: Single) => car.samples[c].filter((v) => v.answer === car.id).length;
  return 'V ' + hits('visual') + '/10　S ' + hits('sound') + '/10　동계열 ' + hits('close') + '/4';
}
function layout(pair: Model[]) {
  const a = panel(pair[0]!, 'A'),
    b = panel(pair[1]!, 'B');
  return a + b;
}
function select(n: number, focus = false) {
  idx = (n + 18) % 18;
  if (idx >= 14) mode = 'visual';
  else if (idx >= 10) mode = 'sound';
  render();
  if (focus)
    get('steps')
      .querySelector<HTMLButtonElement>('[data-test="' + idx + '"]')
      ?.focus();
}
function showTable(on: boolean) {
  stop();
  grid.hidden = !on;
  get('results').hidden = on;
  document.querySelector<HTMLElement>('.tools')!.hidden = on;
  get('summary').textContent = on ? '비교로 복귀' : '혼동표';
  get('mask').hidden = on;
  if (!on) {
    render();
    return;
  }
  const cols = matrix.columns;
  const idFor = (i: number) => (i === 18 ? '?' : i === 19 ? '≠' : String(i + 1).padStart(2, '0'));
  const heads = cols
    .map((id, i) => '<th title="' + encoded(label(id)) + '">' + idFor(i) + '</th>')
    .join('');
  const body = matrix.values[table].map((row, i) => {
    const name = one(i).target;
    const cells = row.map((n, j) => {
      if (!n) return '<td>·</td>';
      const text = name + ' → ' + label(cols[j]!) + ' ' + n;
      return (
        '<td><button data-row="' +
        i +
        '" data-col="' +
        j +
        '" class="' +
        (i === j ? 'right' : 'warn') +
        '" aria-label="' +
        encoded(text) +
        '" title="' +
        encoded(text) +
        '">' +
        n +
        '</button></td>'
      );
    });
    return '<tr><th>' + idFor(i) + '　' + encoded(name) + '</th>' + cells.join('') + '</tr>';
  });
  grid.innerHTML =
    '<nav>' +
    Object.entries(labels)
      .map(
        ([k, v]) =>
          '<button data-channel="' +
          k +
          '" aria-pressed="' +
          (k === table) +
          '">' +
          v +
          '</button>',
      )
      .join('') +
    '</nav><p>행은 대상, 열은 선택한 번호입니다. 숫자를 누르면 해당 조건이 열립니다.　? 모름　≠ 불일치</p>' +
    '<table><thead><tr><th>대상 / 답</th>' +
    heads +
    '</tr></thead><tbody>' +
    body.join('') +
    '</tbody></table>';
}
function jump(row: number, col: number) {
  const target = matrix.columns[col];
  const car = one(row);
  const pos =
    table === 'paired'
      ? car.paired.indexOf(target!)
      : car.samples[table].findIndex((m) => m.answer === target);
  if (pos < 0) return;
  const offset = { visual: 0, sound: 0, paired: 0, close: 10, silhouette: 14, covered: 16 };
  main = row;
  idx = pos + offset[table];
  mode =
    table === 'paired' ? 'paired' : table === 'sound' || table === 'close' ? 'sound' : 'visual';
  other = row !== col && col < cars.length ? col : -1;
  reversed = false;
  showTable(false);
  get('summary').focus();
}
function miss() {
  for (let offset = 1; offset <= cars.length * 14; offset++) {
    const pos = main * 14 + Math.min(idx, 13) + offset;
    const selected = one(Math.floor(pos / 14) % cars.length);
    const j = pos % 14;
    if (
      j < 10
        ? selected.paired[j] !== selected.id
        : selected.samples.close[j - 10]!.answer !== selected.id
    ) {
      main = index(selected.id);
      other = -1;
      mode = j < 10 ? 'paired' : 'sound';
      select(j);
      return;
    }
  }
}
left.onchange = () => {
  main = Number(left.value);
  other = -1;
  render();
};
right.onchange = () => {
  other = Number(right.value);
  render();
};
get('mask').onclick = () => {
  hidden = !hidden;
  render();
};
get('reverse').onclick = () => {
  reversed = !reversed;
  render();
};
get('summary').onclick = () => showTable(grid.hidden);
get('previous').onclick = () => select(idx - 1);
get('next').onclick = () => select(idx + 1);
get('miss').onclick = miss;
for (const tab of modes)
  tab.onclick = () => {
    mode = tab.dataset.mode as typeof mode;
    if ((idx >= 14 && mode !== 'visual') || (idx >= 10 && idx < 14 && mode !== 'sound'))
      idx = mode === 'visual' ? 4 : 0;
    render();
  };
document.addEventListener('click', (e) => {
  const button = (e.target as HTMLElement).closest('button');
  if (!button) return;
  const { clip, test, channel, row, col } = button.dataset;
  if (clip) void play(button);
  if (test) select(Number(test), true);
  if (channel) {
    table = channel as Matrix;
    showTable(true);
    grid.querySelector<HTMLButtonElement>('[aria-pressed=true]')?.focus();
  }
  if (row && col) jump(Number(row), Number(col));
});
document.addEventListener('keydown', (e) => {
  if (
    e.defaultPrevented ||
    e.ctrlKey ||
    e.altKey ||
    e.metaKey ||
    e.target instanceof HTMLSelectElement
  )
    return;
  if (e.key === 'Escape') {
    if (grid.hidden) stop();
    else showTable(false);
  }
  if (grid.hidden && e.key === 'ArrowLeft') {
    e.preventDefault();
    select(idx - 1, true);
  }
  if (grid.hidden && e.key === 'ArrowRight') {
    e.preventDefault();
    select(idx + 1, true);
  }
});
render();
