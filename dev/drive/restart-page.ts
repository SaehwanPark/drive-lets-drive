import { activeRecord, readLap, writeLap, replayBinding, sameLap } from '../../src/circuit-store';
import { CircuitReplay } from '../../src/circuit-replay';
import { loadBoundBest, saveBoundBest, loadGhost } from '../../src/ghost-store';
import { recordHistory } from '../../src/record-history';
import { guideProfile } from '../../src/data/guide-profile';
import { referenceFor } from '../../src/data/circuit-references';
import { parseSetup, recordKey, circuitPreset } from '../../src/shared/circuit/setup';
import { recordRevision, recordAddress, originalSpec } from '../../src/shared/circuit/revisions';
import { parseTrack } from '../../src/shared/circuit/track';
import { LapClock } from '../../src/shared/circuit/timing';
import { decodeGhost, encodeGhost, frameCount } from '../../src/shared/circuit/ghost';
import { mountainKey } from '../../src/shared/mountain';
import { STOCK_ASSISTS } from '../../src/shared/driver-settings';
import { productId, previousId } from '../../src/shared/storage-keys';
import { SettingsStore } from '../../src/settings-store';
import { ProgressionStore } from '../../src/progression-store';
import { RivalStore } from '../../src/mountain-rival-store';
import { trophy, trophySummary } from '../../src/shared/trophies';
import { trophies } from '../../src/trophy-store';
import type { VehicleSnapshot } from '../../src/shared/types';

function check(value: unknown, message: string): asserts value {
  if (!value) throw Error(message);
}
export function sample(length: number, time: number, id: number) {
  const count = Math.ceil(length / 10);
  const lap = {
    time,
    splits: [time / 3, time / 3, time / 3],
    trace: Array.from({ length: count + 1 }, (_, i) => (time * i) / count),
  };
  const samples = new Int32Array(frameCount(time) * 7);
  for (let i = 0; i < samples.length; i += 7) {
    samples[i] = id + i;
    samples[i + 6] = 32767;
  }
  return { lap, ghost: { time, samples } };
}
// Count even no-op rewrites during archive inspection. Restore the methods
// before the actual record save or before propagating a failed assertion.
async function probe(stage: 'archive' | 'write' | 'restart') {
  if (stage === 'write') return inspect(stage);
  const writes: string[] = [];
  const restore: Array<() => void> = [];
  for (const [proto, names] of [
    [Storage.prototype, ['setItem', 'removeItem', 'clear']],
    [IDBObjectStore.prototype, ['put', 'add', 'delete', 'clear']],
  ] as const) {
    for (const name of names) {
      const descriptor = Object.getOwnPropertyDescriptor(proto, name)!;
      Object.defineProperty(proto, name, {
        ...descriptor,
        value: new Proxy(descriptor.value, {
          apply(target, self, args) {
            writes.push(name);
            return Reflect.apply(target, self, args);
          },
        }),
      });
      restore.push(() => Object.defineProperty(proto, name, descriptor));
    }
  }
  try {
    const result = await inspect(stage);
    check(!writes.length, 'unexpected writes ' + writes);
    return result;
  } finally {
    for (const reset of restore) reset();
  }
}
async function inspect(stage: 'archive' | 'write' | 'restart') {
  const gp = parseTrack(await (await fetch('./circuits/gp.json')).json(), 'gp');
  const hill = parseTrack(await (await fetch('./circuits/haruna.json')).json(), 'haruna');
  const rows = [];
  const settings = new SettingsStore(() => localStorage).current;
  check(
    settings.muted &&
      settings.scheme === 'keyboard' &&
      settings.mouse === 75 &&
      settings.keyboard === 100,
    'settings',
  );
  const progress = new ProgressionStore(() => localStorage).load();
  check(
    progress.license === 'issued' &&
      progress.ownedVehicleIds.includes('rr_classic') &&
      progress.upgradesByVehicle.ff_compact.turbo === 1,
    'city',
  );
  const after = stage !== 'archive';
  for (const [i, car] of (
    ['ff_exec', 'gc8', 'one', 'awd_hatch', 'gc8', 'one'] as const
  ).entries()) {
    const mountain = i >= 3,
      route = mountain ? 'down' : 'gp',
      track = mountain ? hill : gp;
    const setup = parseSetup({
      id: 'gp',
      group: car === 'one' ? 'legends' : car === 'gc8' ? 'sports' : 'road',
      car,
      legend: car,
      sport: car,
    });
    const key = mountain ? mountainKey(hill, car, settings) : recordKey(setup, 1, settings);
    const revision = recordRevision(car),
      orig = originalSpec(car);
    const old = mountain
      ? mountainKey(hill, car, settings, orig)
      : key.replace(
          ':' + revision.physics + ':' + setup.group + ':' + car + ':' + revision.version + ':',
          setup.group === 'road'
            ? ':3:' + car + ':'
            : ':' + orig.physics + ':' + setup.group + ':' + car + ':1:',
        );
    const addr = recordAddress(key);
    check(addr?.car === car && addr.bound && activeRecord(key) && !activeRecord(old), key);
    const history = await recordHistory({ car, route });
    const prior = history.runs[0];
    check(
      !history.incomplete &&
        history.runs.length === 1 &&
        prior &&
        'hasReplay' in prior &&
        prior.hasReplay &&
        prior.physics === orig.physics &&
        prior.version === 1,
      old + JSON.stringify(history),
    );
    const length = track.length;
    const { lap, ghost } = sample(length, mountain ? 600 : 300, i + 1);
    check(
      prior.seconds < lap.time &&
        !readLap(old, length) &&
        !writeLap(old, length, lap) &&
        !(await loadGhost(old, prior.seconds)) &&
        !(await loadBoundBest(old, length)).ghost,
      old,
    );
    const guide = guideProfile(circuitPreset(setup), 'Sport', STOCK_ASSISTS);
    check(guide.launch > 0 && guide.lateral.length && guide.braking.length, 'guide');
    const ref = mountain ? undefined : referenceFor(setup, gp.version);
    check(!ref, 'old AI catalog');
    const before = await loadBoundBest(key, length);
    if (stage !== 'restart') check(!before.lap && !before.ghost && !readLap(key, length), key);
    if (stage === 'write') {
      check(
        writeLap(key, length, lap) && (await saveBoundBest(key, length, lap, ghost)),
        'write ' + key,
      );
    }
    const { lap: best, ghost: restored } = await loadBoundBest(key, length);
    const replay = new CircuitReplay(key, 'personal', best?.time, ref, restored);
    const clock = new LapClock(track, 0);
    clock.lap = 1;
    clock.best = best;
    const position = { x: 0, y: 0, z: 0 },
      rotation = { ...position, w: 1 };
    replay.tick(
      {
        position,
        prevPosition: position,
        rotation,
        prevRotation: rotation,
        tick: 1,
      } as VehicleSnapshot,
      clock,
    );
    check(
      after
        ? best &&
            sameLap(best, lap) &&
            replay.lap?.samples.length === ghost.samples.length &&
            ghost.samples.every((n, j) => replay.lap!.samples[j] === n)
        : !best && !replay.lap,
      'playback ' + key,
    );
    replay.select('ai');
    check(replay.failed && !replay.available && !replay.lap, 'AI');
    const bytes = encodeGhost(ghost, replayBinding(old, lap));
    check(!decodeGhost(bytes, lap.time, replayBinding(key, lap)), 'cross revision');
    rows.push({
      old: old.replace(productId, previousId),
      seconds: prior.seconds,
      check: prior.check,
      key,
      ...addr,
      launch: guide.launch,
      personal: best?.time ?? null,
      frames: restored ? restored.samples.length / 7 : 0,
      ai: replay.available,
    });
  }
  const place = { route: 'gp', car: 'ff_exec' } as const,
    revision = recordRevision(place.car);
  const rivals = new RivalStore(hill, settings);
  if (stage === 'write') {
    const series = rivals.last!;
    check(series.settle(series.begin(), { decision: 'pass', winner: 1 }), 'duel');
    rivals.save(series);
    check(
      (await trophies.save(
        trophy({ ...place, revision }, [['b'.repeat(32), 1900000000000, 300]]),
      )) === 'repeat',
      'trophy',
    );
  }
  const summary = trophySummary(trophies.read().items, place, revision);
  check(
    summary.previous.length === 1 &&
      summary.count === (after ? 2 : 1) &&
      summary.current?.bestSeconds === (after ? 300 : undefined),
    'summary',
  );
  const saved = new RivalStore(hill, settings);
  check(saved.previousLegs === 1 && saved.last?.score.join() === (after ? '1,1' : '1,0'), 'resume');
  return {
    rows,
    score: saved.last.score,
    previousLegs: saved.previousLegs,
    completions: summary.count,
    current: summary.current?.bestSeconds ?? null,
    input: [settings.scheme, settings.keyboard, settings.mouse],
    license: progress.license,
    owned: progress.ownedVehicleIds,
    turbo: progress.upgradesByVehicle.ff_compact.turbo,
  };
}
declare global {
  interface Window {
    snapshot: typeof snapshot;
    probe: typeof probe;
  }
}

async function snapshot() {
  const hash = async (b: Uint8Array<ArrayBuffer>) =>
    Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', b)), (n) =>
      n.toString(16).padStart(2, '0'),
    ).join('');
  const digest = (value: string) => hash(new TextEncoder().encode(value));
  const map: Record<string, string> = {};
  if (sessionStorage.length) throw Error('pending');
  for (const k of Object.keys(localStorage).sort()) map[k] = await digest(localStorage.getItem(k)!);
  for (const { name } of await indexedDB.databases()) {
    const db = await new Promise<IDBDatabase>((resolve, reject) => {
      const r = indexedDB.open(name!);
      r.onsuccess = () => resolve(r.result);
      r.onerror = () => reject(r.error);
    });
    const store = db.transaction('laps', 'readonly').objectStore('laps');
    const keys = store.getAllKeys(),
      values = store.getAll();
    await new Promise<void>((resolve, reject) => {
      store.transaction.oncomplete = () => resolve();
      store.transaction.onabort = () => reject(Error(name));
    });
    db.close();
    for (const [i, k] of keys.result.entries()) {
      const value = values.result[i];
      map[name + '/laps/' + k] = await digest(
        JSON.stringify([value.record ?? null, await hash(value.ghost ?? value)]),
      );
    }
  }
  return map;
}
if (
  typeof window !== 'undefined' &&
  location.origin === 'http://127.0.0.1:47891' &&
  document.title === 'isolated'
) {
  window.snapshot = snapshot;
  window.probe = probe;
}
