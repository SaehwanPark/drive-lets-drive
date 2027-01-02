import { productId } from './storage-keys';
import { recordRevision } from './circuit/revisions';
import { isLegend } from './fleet';
import type { GuideOptions } from './circuit/guide';
import { STOCK_ASSISTS, type DriverSettings } from './driver-settings';
import type { MountainCar } from './mountain-cars';
import type { Track } from './circuit/track';
import type { TimeOfDay } from './phase2-types';

export interface MountainDuel {
  rule: 'classic' | 'breakaway';
  leader: 0 | 1;
  opponent: MountainCar | null;
}
export interface MountainSetup {
  guidance?: GuideOptions;
  duel?: MountainDuel | null;
  drill: Drill | null;
  /** Explicit unranked full-course drift support selection. */
  driftFree?: boolean;
  uphill: boolean;
  car: MountainCar;
  time: TimeOfDay;
}

export function recoveryPoint(track: Track, index: number) {
  let safe = 10;
  for (const i of track.recovery) {
    if (i > index) break;
    if (i > safe && track.points[i]!.s < track.length) safe = i;
  }
  return safe;
}

export const drills = ['entry', 'complex', 'switchbacks'] as const;
export type Drill = (typeof drills)[number];
export function drillLabel(drill: Drill, en: boolean) {
  return (
    en ? ['Fast entry', 'Linked turns', 'Switchbacks'] : ['고속 진입', '복합 코너', '연속 헤어핀']
  )[drills.indexOf(drill)]!;
}
export function mountainSection(track: Track, drill: Drill | null) {
  const up = track.direction === 'reverse';
  const L = track.length;
  switch (drill) {
    case 'entry':
      return { name: drill, from: up ? L - 2030 : 0, to: up ? L - 680 : 1850 };
    case 'complex':
      return { name: drill, from: up ? L - 5100 : 3020, to: up ? L - 3850 : 4350 };
    case 'switchbacks':
      return { name: drill, from: up ? L - 7520 : 6340, to: up ? L - 6340 : 7520 };
    default:
      return { name: 'Full', from: 0, to: L };
  }
}
export function mountainKey(
  track: Track,
  car: MountainCar,
  settings: DriverSettings,
  spec = recordRevision(car),
) {
  const fixed = isLegend(car);
  return [
    productId,
    'mountain',
    track.id,
    track.version,
    track.direction,
    'full',
    car,
    fixed ? 'legends' : 'stock',
    spec.version,
    'Sport',
    spec.physics,
    STOCK_ASSISTS.response,
    STOCK_ASSISTS.countersteer,
    STOCK_ASSISTS.stability,
    settings.scheme,
    settings.keyboard,
    settings.mouse,
  ].join(':');
}
