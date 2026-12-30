import { isCar, type CarId } from './fleet';
import type { Revision } from './circuit/revisions';

export const trophyRoutes = ['gp', 'north', 'south', 'down', 'up'] as const;
export type TrophyRoute = (typeof trophyRoutes)[number];
export interface TrophyPlace {
  readonly route: TrophyRoute;
  readonly car: CarId;
}

// Keep the original results so importing the same file, or a file containing
// both old and new laps, always gives the same totals.
export type Finish = readonly [id: string, at: number, seconds: number];
export interface TrophyRecord extends TrophyPlace {
  // Older completions have no recoverable physics or vehicle identity.
  readonly revision?: Revision;
}
export interface Trophy extends TrophyRecord {
  readonly firstAt: number;
  readonly firstSeconds: number;
  readonly bestSeconds: number;
  readonly count: number;
  readonly finishes: readonly Finish[];
}

export function trophyId(place: TrophyPlace) {
  return place.route + ':' + place.car;
}

export function trophySlotId(place: TrophyRecord) {
  const r = place.revision;
  return trophyId(place) + (r ? ':' + r.physics + ':' + r.version : '');
}

export function trophyCount(items: readonly Trophy[]) {
  return new Set(items.map(trophyId)).size;
}

export function trophySummary(items: readonly Trophy[], place: TrophyPlace, revision: Revision) {
  const matches = items.filter((item) => trophyId(item) === trophyId(place));
  const current = matches.find(
    (t) => t.revision?.physics === revision.physics && t.revision.version === revision.version,
  );
  const ids = new Set(matches.flatMap((t) => t.finishes.map(([id]) => id)));
  return {
    count: ids.size,
    firstAt: matches.length ? Math.min(...matches.map((t) => t.firstAt)) : null,
    current,
    previous: matches.filter((t) => t !== current),
  };
}

function validRevision(value: unknown): value is Revision {
  return (
    !!value &&
    typeof value === 'object' &&
    'physics' in value &&
    'version' in value &&
    typeof value.physics === 'number' &&
    Number.isSafeInteger(value.physics) &&
    value.physics > 0 &&
    typeof value.version === 'number' &&
    Number.isSafeInteger(value.version) &&
    value.version > 0
  );
}

function validFinish(value: unknown): value is Finish {
  if (!Array.isArray(value) || value.length !== 3) return false;
  const [id, at, seconds] = value;
  return (
    typeof id === 'string' &&
    /^[0-9a-f]{32}$/.test(id) &&
    Number.isSafeInteger(at) &&
    at > 0 &&
    at <= 8640000000000000 &&
    Number.isFinite(seconds) &&
    seconds > 0
  );
}

export function trophy({ route, car, revision }: TrophyRecord, results: readonly Finish[]): Trophy {
  if (revision !== undefined && !validRevision(revision)) throw Error('Invalid trophy revision');
  if (!trophyRoutes.includes(route) || !isCar(car) || !results.length)
    throw Error('Invalid trophy');
  const unique = new Map<string, Finish>();
  for (const result of results) {
    if (!validFinish(result)) throw Error('Invalid finish');
    const old = unique.get(result[0]);
    if (old && (old[1] !== result[1] || old[2] !== result[2])) throw Error('Conflicting finish');
    if (!old) unique.set(result[0], result);
  }
  // The existing result stays first on a clock tie, even if the new ID sorts earlier.
  const finishes = [...unique.values()].sort((a, b) => a[1] - b[1]);
  const [, firstAt, firstSeconds] = finishes[0]!;
  let bestSeconds = firstSeconds;
  for (const finish of finishes) bestSeconds = Math.min(bestSeconds, finish[2]);
  return {
    route,
    car,
    ...(revision ? { revision: { physics: revision.physics, version: revision.version } } : {}),
    firstAt,
    firstSeconds,
    bestSeconds,
    count: finishes.length,
    finishes,
  };
}

export function readTrophy(input: unknown): Trophy | null {
  if (
    !input ||
    typeof input !== 'object' ||
    !('route' in input) ||
    !('car' in input) ||
    !('finishes' in input) ||
    !Array.isArray(input.finishes) ||
    !('firstAt' in input) ||
    !('firstSeconds' in input) ||
    !('bestSeconds' in input) ||
    !('count' in input) ||
    !isCar(input.car)
  )
    return null;
  const route = trophyRoutes.find((id) => id === input.route);
  if (!route) return null;
  try {
    const revision = 'revision' in input ? input.revision : undefined;
    if (revision !== undefined && !validRevision(revision)) return null;
    const item = trophy(
      { route, car: input.car, ...(revision ? { revision } : {}) },
      input.finishes,
    );
    return item.count === input.finishes.length &&
      item.count === input.count &&
      item.firstAt === input.firstAt &&
      item.firstSeconds === input.firstSeconds &&
      item.bestSeconds === input.bestSeconds
      ? item
      : null;
  } catch {
    return null;
  }
}

export function readCollection(data: unknown): Trophy[] | null {
  if (!Array.isArray(data)) return null;
  const items = new Map<string, Trophy>();
  const finishes = new Set<string>();
  for (const raw of data) {
    const item = readTrophy(raw);
    if (!item || items.has(trophySlotId(item))) return null;
    for (const [id] of item.finishes) {
      const key = trophyId(item) + ':' + id;
      if (finishes.has(key)) return null;
      finishes.add(key);
    }
    items.set(trophySlotId(item), item);
  }
  return [...items.values()];
}

export interface TrophySelection extends TrophyPlace {
  readonly oneRoute: boolean;
  readonly oneCar: boolean;
}

export function trophyMode({ route }: TrophyPlace) {
  return route === 'up' || route === 'down' ? 'mountain' : 'circuit';
}
