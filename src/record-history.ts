import { activeRecord } from './circuit-store';
import { inspectPreviousBest } from './ghost-store';
import { tripSuffix, tripValidator } from './mountain-trip';
import { archiveKeys } from './replay-database';
import { recordAddress } from './shared/circuit/revisions';
import { parseTrack } from './shared/circuit/track';
import { CONTROL_SCHEMES, isDriverAssists, isResponsePercent } from './shared/driver-settings';
import { isDrivingMode, isVehicleId } from './shared/presets';
import type { PreviousRun, RecordConditions, RecordHistory } from './shared/record-history';
import { productId, storageIds, storageKeys } from './shared/storage-keys';
import { trophyMode, type TrophyPlace } from './shared/trophies';
import { FIXED_DT } from './shared/types';
import { isUpgradeLoadout } from './shared/upgrades';

function field(s: string | undefined) {
  const n = Number(s);
  return Number.isSafeInteger(n) && String(n) === s ? n : NaN;
}

function conditions(key: string, place: TrophyPlace, roundTrip: boolean): RecordConditions | null {
  const address = recordAddress(key);
  if (!address || address.car !== place.car || activeRecord(key)) return null;
  const { car, physics, version } = address;
  const fields = key.split(':');
  const courseVersion = field(fields[3]);
  const scheme = CONTROL_SCHEMES.find((s) => s === fields.at(-3));
  const keyboard = field(fields.at(-2)),
    mouse = field(fields.at(-1));
  if (!(courseVersion > 0) || !scheme || !isResponsePercent(keyboard) || !isResponsePercent(mouse))
    return null;
  const common = {
    car,
    route: place.route,
    physics,
    version,
    courseVersion,
    scheme,
    keyboard,
    mouse,
    roundTrip,
  };
  const mountain = fields[1] === 'mountain';
  if (
    mountain &&
    (fields[4] !== (place.route === 'up' ? 'reverse' : 'forward') ||
      fields.slice(11, 14).join(':') !== '100:100:100')
  )
    return null;
  if (roundTrip && place.route !== 'down') return null;
  if (mountain || !isVehicleId(car))
    return { ...common, mode: 'Sport', parts: null, assists: null };
  const mode = fields.at(-11);
  const [suspension, turbo, tires, brakes, response, countersteer, stability] = fields
    .slice(-10, -3)
    .map(field);
  const parts = { suspension, turbo, tires, brakes };
  const assists = { response, countersteer, stability };
  if (!isDrivingMode(mode) || !isUpgradeLoadout(parts) || !isDriverAssists(assists)) return null;
  return { ...common, mode, parts, assists };
}

function previousTrip(key: string, length: number) {
  const valid = tripValidator(key, length / 100 / FIXED_DT);
  for (const name of storageKeys(key)) {
    for (const source of [name, name + ':repair']) {
      const raw = localStorage.getItem(source);
      if (raw !== null && valid(raw)) return Number(JSON.parse(raw).total) * FIXED_DT;
    }
  }
  return null;
}

// Only names are scanned. Read bodies for the requested car/course on demand,
// without starting a session or touching the live comparison and recovery paths.
export async function recordHistory(place: TrophyPlace): Promise<RecordHistory> {
  const mountain = trophyMode(place) === 'mountain';
  const course = mountain ? 'haruna' : place.route;
  const prefix = (mountain ? ':mountain:' : ':lap:') + course + ':';
  const candidates = new Map<string, RecordConditions>();
  let incomplete = false;
  function visit(name: string) {
    const product = storageIds.find((id) => name.startsWith(id + prefix));
    if (!product || !name.includes(':' + place.car + ':')) return;
    const key = productId + name.slice(product.length).replace(/:repair$/, '');
    if (candidates.has(key)) return;
    const trip = key.endsWith(tripSuffix);
    const meta = conditions(trip ? key.slice(0, -tripSuffix.length) : key, place, trip);
    if (meta) candidates.set(key, meta);
  }
  for (const store of mountain
    ? (['localStorage', 'sessionStorage'] as const)
    : (['localStorage'] as const)) {
    try {
      const port = globalThis[store];
      for (let i = 0; i < port.length; i++) visit(port.key(i) ?? '');
    } catch {
      incomplete = true;
    }
  }
  if (!(await archiveKeys(visit))) incomplete = true;
  const runs: PreviousRun[] = [];
  if (!candidates.size) return { runs, incomplete };
  const response = await fetch('./circuits/' + course + '.json', {
    signal: AbortSignal.timeout(10000),
  });
  if (!response.ok) throw Error('Missing course');
  const track = parseTrack(await response.json(), course);
  for (const [key, meta] of candidates) {
    if (meta.courseVersion === track.version) {
      if (meta.roundTrip) {
        const seconds = previousTrip(key, track.length);
        if (seconds !== null) {
          runs.push({ ...meta, seconds, check: 'trip' });
          continue;
        }
      } else {
        const lap = await inspectPreviousBest(key, track.length);
        if (lap) {
          runs.push({
            ...meta,
            seconds: lap.time,
            check: lap.bound ? 'bound' : 'unbound',
            hasReplay: lap.hasReplay,
          });
          continue;
        }
      }
    }
    runs.push({ ...meta, seconds: null, check: 'unverified' });
  }
  return { runs, incomplete };
}
