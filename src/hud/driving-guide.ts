import type { DriverSettings } from '../shared/driver-settings';

type Recovery = 'recover' | 'restart' | 'trip' | 'withdraw';
export type GuideMode =
  | { kind: 'mountain'; driftPractice?: boolean; recovery: Recovery; ghost?: boolean }
  | { kind: 'circuit'; recovery: Exclude<Recovery, 'trip'>; ghost: boolean }
  | { kind: 'city'; dispatch: boolean; garage: boolean }
  | { kind: 'practice' | 'skills' | 'road' };

export interface Binding {
  action: string;
  keyboard: string;
  pad?: string | undefined;
}

const recoveryLabels = {
  recover: ['가까운 지점으로 복귀', 'Recover nearby'],
  restart: ['다시 시작', 'Restart'],
  trip: ['왕복 재시작', 'Restart round trip'],
  withdraw: ['복구 시 실격', 'Recovery disqualifies'],
  respawn: ['출발점으로 복귀', 'Return to start'],
} as const;

// Only the active session owns shortcuts beyond InputAdapter's shared bindings.
export function drivingBindings(
  mode: GuideMode,
  settings: Pick<DriverSettings, 'language' | 'scheme'> &
    Partial<Pick<DriverSettings, 'driftEnabled' | 'driftKey'>>,
  canShift: boolean,
) {
  const en = settings.language === 'en';
  const t = (ko: string, english: string) => (en ? english : ko);
  const circuit = mode.kind === 'circuit';
  const course = circuit || mode.kind === 'mountain';
  const recovery = course ? mode.recovery : mode.kind === 'city' ? 'respawn' : 'restart';
  const drive: Binding[] = [
    { action: t('가속', 'Accelerate'), keyboard: 'W / ↑', pad: 'RT' },
    { action: t('제동 · 후진', 'Brake / reverse'), keyboard: 'S / ↓', pad: 'LT' },
    { action: t('조향', 'Steer'), keyboard: 'A D / ← →', pad: t('왼쪽 스틱', 'Left stick') },
    { action: t('핸드브레이크', 'Handbrake'), keyboard: 'Space', pad: 'A / B' },
  ];
  if (settings.driftKey)
    drive.push({
      action:
        mode.kind === 'mountain' && mode.driftPractice
          ? t('관성 드리프트 보조 · 직접 페달', 'Inertia drift assist · manual pedals')
          : t('드리프트 입력', 'Drift input') + (settings.driftEnabled ? '' : ' · OFF'),
      keyboard: settings.driftKey.slice(3) + ' + ← / →',
    });
  if (canShift)
    drive.push({
      action: t('전진 단 내림 / 올림 요청', 'Forward gears · down / up'),
      keyboard: 'Q / E',
    });
  drive.push(
    { action: recoveryLabels[recovery][en ? 1 : 0], keyboard: 'R', pad: circuit ? 'Y' : undefined },
    { action: t('일시정지 · 계속', 'Pause / resume'), keyboard: 'Esc / P', pad: 'Start' },
  );
  if (circuit)
    drive.push({
      action: mode.recovery === 'withdraw' ? t('기권', 'Retire') : t('서킷 메뉴', 'Circuit menu'),
      keyboard: '—',
      pad: 'Back',
    });
  if (mode.kind === 'practice' || mode.kind === 'city')
    drive.push({ action: t('주행 모드', 'Driving mode'), keyboard: '1 / 2 / 3' });
  if (mode.kind === 'city') {
    if (mode.dispatch)
      drive.push({ action: t('호출 · 수락', 'Request / accept fare'), keyboard: 'F' });
    if (mode.garage) drive.push({ action: t('차고', 'Garage'), keyboard: 'G' });
  }
  const view: Binding[] = [
    { action: t('시점 전환', 'Cycle camera'), keyboard: 'V', pad: 'LB' },
    { action: t('후방 보기 · 길게', 'Look back · hold'), keyboard: 'Z', pad: 'L3' },
    { action: t('운전석 시야각 − / +', 'Cockpit FOV − / +'), keyboard: '[ / ]' },
    { action: t('운전석 시야각 초기화', 'Reset cockpit FOV'), keyboard: '\\' },
    { action: t('화면 계기', 'Instruments'), keyboard: 'I' },
    { action: t('음소거', 'Mute'), keyboard: 'M', pad: circuit ? 'R3' : undefined },
  ];
  if (course) {
    view.push(
      { action: t('코스 지도', 'Course map'), keyboard: 'K' },
      { action: t('코너 안내', 'Corner guide'), keyboard: 'N', pad: circuit ? 'RB' : undefined },
    );
    if (mode.ghost)
      view.push({
        action: circuit ? t('고스트 전환', 'Cycle ghost') : t('개인 고스트', 'Personal ghost'),
        keyboard: 'G',
        pad: circuit ? 'X' : undefined,
      });
  } else if (mode.kind === 'city') {
    view.push({ action: t('입력 방식 전환', 'Cycle controls'), keyboard: 'C' });
    if (mode.garage)
      view.push(
        { action: t('도로 안내', 'Route guide'), keyboard: 'N' },
        { action: t('시간대 변경', 'Time of day'), keyboard: 'L' },
      );
  }
  if (mode.kind === 'practice')
    view.push({ action: t('시간대 변경', 'Time of day'), keyboard: 'L' });
  const mouse =
    settings.scheme === 'mouse_steer'
      ? t(
          '마우스 조향 · 도로에서 왼쪽 버튼으로 좌우 드래그, 포인터 잠금 시 좌우 이동',
          'Steer by dragging left or right with the left button on the road. Move freely when locked.',
        )
      : settings.scheme === 'mouse_freelook'
        ? t(
            '자유 시점 · 도로에서 왼쪽 또는 오른쪽 버튼으로 드래그',
            'Look around by dragging on the road with the left or right button.',
          )
        : null;
  return { drive, view, mouse };
}
