import { trophies } from '../../../src/trophy-store';
import { trophyId, type Trophy } from '../../../src/shared/trophies';
import { CleanRun } from '../../../src/shared/circuit/clean-run';
import { DriveTrophy } from '../../../src/drive-trophy';
import { ensure, until } from '../load/check';

export async function fill(set: Trophy[]) {
  const [spot, ...old] = set;
  const result = new CleanRun();
  const live = new DriveTrophy(result, spot!);
  result.begin(0);
  result.finish(18942, 18942);
  live.capture();
  live.capture();
  await until(() => live.receipt !== 'saving', 'save');
  ensure(live.status === 'first' && live.earned, 'no award');
  live.restart();
  ensure(!live.earned && live.status !== 'first', 'old receipt');
  for (const item of old) ensure((await trophies.save(item)) === 'first', trophyId(item));
  return read();
}
export function read() {
  const { items, damaged, unavailable } = trophies.read();
  ensure(!damaged && !unavailable, 'trophy store');
  return items;
}
