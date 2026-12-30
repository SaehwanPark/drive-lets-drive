import { findStored, saveValue, jsonValidator, type Validator } from './migrate-storage';
import { productId, recordBinding, storageKeys } from './shared/storage-keys';
import { originalRevision, recordAddress, recordRevision } from './shared/circuit/revisions';
import { battleChoice, raceChoice, type Contest } from './shared/circuit/contest';
import { formats, gridSizes } from './shared/circuit/grid';
import { isDrivingMode } from './shared/presets';
import { isUpgradeLoadout } from './shared/upgrades';
import { isCar } from './shared/fleet';
import { parseSetup, selectedCar, type Setup } from './shared/circuit/setup';
import type { Lap } from './shared/circuit/timing';
const key = productId + ':circuit:v1';
function validSetup(v: unknown) {
  if (!v || typeof v !== 'object') return false;
  const setup = parseSetup(v);
  return (
    (('id' in v && v.id === setup.id) || ('car' in v && v.car === setup.car)) &&
    (!('id' in v) || v.id === setup.id) &&
    (!('car' in v) || v.car === setup.car) &&
    (!('group' in v) || setup.group === v.group)
  );
}
const setupSlot = jsonValidator(validSetup);
const entrySlot = jsonValidator(
  (v) =>
    !!v &&
    typeof v === 'object' &&
    'car' in v &&
    'setup' in v &&
    'field' in v &&
    validSetup(v.setup) &&
    selectedCar(parseSetup(v.setup)) === v.car,
);
function read(k: string, valid: Validator): unknown {
  try {
    return JSON.parse(findStored(localStorage, k, valid).raw ?? 'null');
  } catch {
    return null;
  }
}
function write(k: string, value: unknown, valid: Validator) {
  try {
    saveValue(localStorage, k, JSON.stringify(value), valid);
    return true;
  } catch {
    return false;
  }
}
export function readSetup() {
  return parseSetup(read(key, setupSlot));
}
export function writeSetup(setup: Setup) {
  return write(key, { ...setup, ghost: setup.roadGhost !== 'off' }, setupSlot);
}
// Keep the last car and its field out of the solo setup and official results.
// A stored entry cannot select a rival, change rules or raise the lap cap.
function entryKey(kind: Contest['kind']) {
  return productId + ':circuit:' + kind + ':v1';
}
export function writeEntry(setup: Setup, contest: Contest) {
  const field =
    contest.kind === 'race'
      ? { count: contest.count, format: contest.format, opponents: contest.opponents }
      : contest.opponent;
  return write(entryKey(contest.kind), { car: selectedCar(setup), setup, field }, entrySlot);
}
export function readEntry(kind: Contest['kind']) {
  const value = read(entryKey(kind), entrySlot);
  if (
    !value ||
    typeof value !== 'object' ||
    !('car' in value) ||
    !('setup' in value) ||
    !('field' in value)
  )
    return null;
  const setup = parseSetup(value.setup);
  if (selectedCar(setup) !== value.car) return null;
  const f = value.field;
  let contest: Contest = kind === 'race' ? raceChoice(setup.id) : battleChoice;
  if (f && typeof f === 'object') {
    if (contest.kind === 'race' && 'count' in f && 'format' in f && 'opponents' in f) {
      const count = gridSizes.find((n) => n === f.count);
      const format = formats.find((t) => t === f.format);
      if (
        count &&
        format &&
        Array.isArray(f.opponents) &&
        f.opponents.length === 7 &&
        f.opponents.every(isCar)
      )
        contest = { ...contest, count, format, opponents: f.opponents };
    } else if (contest.kind === 'battle' && 'kind' in f) {
      if (
        f.kind === 'random' &&
        'seed' in f &&
        typeof f.seed === 'number' &&
        Number.isInteger(f.seed) &&
        f.seed >= 0 &&
        f.seed <= 0xffffffff
      )
        contest = { ...contest, opponent: { kind: 'random', seed: f.seed } };
      if (f.kind === 'class') contest = { ...contest, opponent: { kind: 'class' } };
      if (
        f.kind === 'open' &&
        'model' in f &&
        isCar(f.model) &&
        'mode' in f &&
        isDrivingMode(f.mode) &&
        'parts' in f &&
        isUpgradeLoadout(f.parts)
      )
        contest = {
          ...contest,
          opponent: { kind: 'open', model: f.model, mode: f.mode, parts: f.parts },
        };
    }
  }
  return { setup, contest };
}
// A moved or partially damaged record must not award a medal. Keep the
// original road-car JSON byte layout and scope the check to new keys only.
export function boundRecord(key: string) {
  return recordAddress(key)?.bound ?? false;
}
// Archive reads must not enter the migration, recovery or write paths.
export function activeRecord(key: string, bound?: boolean) {
  if (!key.startsWith(productId + ':')) return false;
  const address = recordAddress(key);
  if (!address || (bound !== undefined && address.bound !== bound)) return false;
  const current = recordRevision(address.car);
  return address.physics === current.physics && address.version === current.version;
}
function stamp(k: string, lap: Lap) {
  const text = JSON.stringify([recordBinding(k), lap.time, lap.splits, lap.trace]);
  let value = 2166136261;
  for (let i = 0; i < text.length; i++) value = Math.imul(value ^ text.charCodeAt(i), 16777619);
  return value >>> 0;
}
// Existing byte streams keep their old binding. Revised records also bind
// the samples to this exact split and distance trace, even in a time tie.
export function replayBinding(k: string, lap: Lap) {
  const address = recordAddress(k);
  if (!address) throw RangeError('Invalid lap key');
  if (!address.bound) return '';
  return originalRevision(address.car, address) ? k : k + ':trace:' + stamp(k, lap);
}
export function storedLap(k: string, lap: Lap) {
  return boundRecord(k) ? { ...lap, stamp: stamp(k, lap) } : lap;
}
export function sameLap(a: Lap, b: Lap) {
  return (
    a.time === b.time &&
    JSON.stringify(a.splits) === JSON.stringify(b.splits) &&
    JSON.stringify(a.trace) === JSON.stringify(b.trace)
  );
}
export function readLap(
  k: string,
  length: number,
  access: 'current' | 'archive' = 'current',
): Lap | null {
  if (access === 'current' && !activeRecord(k)) return null;
  let found: Lap | null = null;
  try {
    const valid = jsonValidator((data) => {
      found = parseLap(k, length, data);
      return found !== null;
    });
    if (access === 'archive') {
      // Do not copy or report a migration issue in the live session.
      for (const name of storageKeys(k)) {
        for (const source of [name, name + ':repair']) {
          const raw = localStorage.getItem(source);
          if (raw !== null && valid(raw)) return found;
        }
      }
    } else findStored(localStorage, k, valid);
  } catch {
    return null;
  }
  return found;
}
export function parseLap(k: string, length: number, data: unknown): Lap | null {
  if (
    !data ||
    typeof data !== 'object' ||
    !('time' in data) ||
    !('splits' in data) ||
    !('trace' in data)
  )
    return null;
  const { time, trace, splits } = data;
  if (
    typeof time !== 'number' ||
    !Number.isFinite(time) ||
    time < length / 100 ||
    !Array.isArray(trace) ||
    !Array.isArray(splits) ||
    splits.length !== 3 ||
    !splits.every((v) => Number.isFinite(v) && v > 0) ||
    Math.abs(splits[0] + splits[1] + splits[2] - time) > 0.001 ||
    trace.length !== Math.ceil(length / 10) + 1 ||
    trace[0] !== 0 ||
    trace.at(-1) !== time ||
    !trace.every((n, i) => Number.isFinite(n) && (!i || n > trace[i - 1]))
  )
    return null;
  const lap = { time, splits, trace };
  const address = recordAddress(k);
  if (!address) return null;
  if ('stamp' in data) {
    if (!address.bound || data.stamp !== stamp(k, lap)) return null;
  } else if (address.bound) return null;
  return lap;
}
export function writeLap(k: string, length: number, lap: Lap) {
  if (!activeRecord(k) || ('stamp' in lap && !parseLap(k, length, lap))) return false;
  const other = readLap(k, length);
  return other && other.time <= lap.time
    ? true
    : write(
        k,
        storedLap(k, lap),
        jsonValidator((v) => !!parseLap(k, length, v)),
      );
}
