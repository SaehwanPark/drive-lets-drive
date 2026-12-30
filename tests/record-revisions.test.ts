import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { afterEach, expect, it, vi } from 'vitest';
import { archived, currentKey } from '../dev/drive/previous';
import { CircuitReplay } from '../src/circuit-replay';
import {
  activeRecord,
  boundRecord,
  parseLap,
  readLap,
  replayBinding,
  storedLap,
  writeLap,
} from '../src/circuit-store';
import { referenceFor } from '../src/data/circuit-references';
import { guideProfile } from '../src/data/guide-profile';
import {
  inspectPreviousBest,
  loadBoundBest,
  loadGhost,
  saveBoundBest,
  saveGhost,
} from '../src/ghost-store';
import { decodeGhost, encodeGhost, frameCount } from '../src/shared/circuit/ghost';
import * as revisions from '../src/shared/circuit/revisions';
import { circuitPreset, parseSetup, recordKey } from '../src/shared/circuit/setup';
import { parseTrack } from '../src/shared/circuit/track';
import { DEFAULT_SETTINGS as settings } from '../src/shared/driver-settings';
import { mountainKey } from '../src/shared/mountain';
import { previousId, productId } from '../src/shared/storage-keys';

const ff = parseSetup({ car: 'ff_compact' });
const gp = parseTrack(JSON.parse(readFileSync('public/circuits/gp.json', 'utf8')), 'gp');
const hill = parseTrack(JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')), 'haruna');
const original = revisions.recordRevision;
const fixtures = archived();
const road = fixtures.find((r) => r.car === ff.car && r.key.startsWith(previousId + ':lap:gp:'))!;
afterEach(() => {
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});

it.each([
  ['ff_exec', 17],
  ['rr_targa', 17],
  ['awd_hatch', 18],
  ['awd_rally', 18],
] as const)('isolates %s coast records from original P3 ghosts', (car, physics) => {
  const setup = parseSetup({ car });
  const key = recordKey(setup, 1, settings);
  expect(key).toContain(':' + physics + ':road:' + car + ':2:');
  expect(boundRecord(key)).toBe(true);
  const old = key.replace(':' + physics + ':road:' + car + ':2:', ':3:' + car + ':');
  expect(boundRecord(old)).toBe(false);
  expect(activeRecord(old)).toBe(false);
  expect(activeRecord(key)).toBe(true);
  expect(mountainKey(hill, car, settings)).toContain(':' + car + ':stock:2:Sport:' + physics + ':');
  expect(referenceFor(setup, 1)).toBeUndefined();
});

it('keeps the original addresses and isolates a change in either P or V across modes and AI', () => {
  const gc8 = parseSetup({ group: 'sports', sport: 'gc8' });
  const idr = parseSetup({ group: 'legends', legend: 'idr' });
  const old = currentKey(road.key);
  const current = recordKey(ff, 1, settings);
  expect(current).toBe(old.replace(':3:ff_compact:', ':7:road:ff_compact:2:'));
  expect(boundRecord(current)).toBe(true);
  expect(referenceFor(ff, 1)).toBeUndefined();
  expect(mountainKey(hill, ff.car, settings)).toContain(':stock:2:Sport:7:');
  expect(boundRecord(old)).toBe(false);
  expect(recordKey(gc8, 1, settings)).toContain(':8:sports:gc8:2:Sport:');
  expect(recordKey(idr, 1, settings)).toContain(':10:legends:idr:2:Sport:');
  expect(referenceFor({ ...ff, car: 'fr_coupe' }, 1)).toBeDefined();
  const changed = circuitPreset(ff);
  delete changed.drivetrain.overrunCc;
  expect(() => guideProfile(changed, 'Sport', settings.assists)).toThrow(/out of date/);
  const change = vi.spyOn(revisions, 'recordRevision');
  change.mockImplementation((car) =>
    car === 'ff_compact' ? { physics: 6, version: 1 } : original(car),
  );
  const key = recordKey(ff, 1, settings);
  expect(key).toBe(old.replace(':3:ff_compact:', ':6:road:ff_compact:1:'));
  expect(mountainKey(hill, ff.car, settings)).toContain(':ff_compact:stock:1:Sport:6:');
  expect(parseLap(old.replace(':3:', ':6:'), gp.length, road.record)).toBeNull();
  expect(parseLap(old.replace(':3:', ':03:'), gp.length, road.record)).toBeNull();
  expect(parseLap(key, gp.length, road.record)).toBeNull();
  expect(parseLap(old, gp.length, storedLap(key, road.record))).toBeNull();
  expect(referenceFor(ff, 1)).toBeUndefined();
  expect(() => guideProfile(circuitPreset(ff), 'Sport', settings.assists)).toThrow(/out of date/);
  expect(() => guideProfile(circuitPreset(idr), 'Sport', settings.assists)).not.toThrow();
  change.mockImplementation((car) => ({ ...revisions.originalSpec(car), version: 2 }));
  expect(recordKey(ff, 1, settings)).toContain(':3:road:ff_compact:2:Sport:');
  expect(recordKey(gc8, 1, settings)).toContain(':5:sports:gc8:2:Sport:');
  expect(recordKey(idr, 1, settings)).toContain(':4:legends:idr:2:Sport:');
  expect(mountainKey(hill, idr.legend, settings)).toContain(':idr:legends:2:Sport:4:');
  expect(referenceFor(idr, 1)).toBeUndefined();
  expect(() => guideProfile(circuitPreset(idr), 'Sport', settings.assists)).toThrow(/out of date/);
});

// A fresh in-memory origin. Queue IDB callbacks in transaction order and count
// writes separately so an identical but unnecessary archive copy also fails.
function origin() {
  const saves: { storage: Record<string, string> }[] = JSON.parse(
    gunzipSync(readFileSync('docs/data/drive/61a/saves.json.gz')).toString(),
  );
  const local = new Map(Object.entries(saves[2]!.storage));
  const db = new Map<string, unknown>();
  const writes: string[] = [];
  vi.stubGlobal('localStorage', {
    getItem: (k: string) => local.get(k) ?? null,
    setItem: (k: string, v: string) => {
      writes.push(k);
      local.set(k, v);
    },
  });
  vi.stubGlobal('indexedDB', {
    databases: () => [previousId, productId].map((id) => ({ name: id + '-replays' })),
    open(name: string) {
      const request = {
        onsuccess: () => {},
        result: {
          close: () => {},
          transaction(_: string, mode: string) {
            const tx = {
              oncomplete: () => {},
              objectStore: () => ({
                get(k: string) {
                  const read = {
                    result: structuredClone(db.get(name + '/' + k)),
                    onsuccess: () => {},
                  };
                  queueMicrotask(() => {
                    read.onsuccess();
                    tx.oncomplete();
                  });
                  return read;
                },
                put(v: unknown, k: string) {
                  expect(mode).toBe('readwrite');
                  writes.push(k);
                  db.set(name + '/' + k, structuredClone(v));
                },
              }),
            };
            return tx;
          },
        },
      };
      queueMicrotask(() => request.onsuccess());
      return request;
    },
  });
  return { local, db, writes };
}

it.each([
  ['ff_compact', 7],
  ['rr_classic', 9],
] as const)(
  'opens %s 61A without writes and restarts on the new road pair alone',
  async (car, physics) => {
    const setup = parseSetup({ car, mode: 'Sport' });
    const lap61 = fixtures.find((r) => r.car === car && r.key.startsWith(previousId + ':lap:gp:'))!;
    const { local, db, writes } = origin();
    const old = currentKey(lap61.key);
    const mountain = mountainKey(hill, car, settings).replace(
      ':stock:2:Sport:' + physics + ':',
      ':stock:1:Sport:3:',
    );
    for (const row of fixtures.filter(
      (r) => r.key.startsWith(previousId) && [old, mountain].includes(currentKey(r.key)),
    )) {
      const ghost = Uint8Array.from(Buffer.from(row.bytes, 'base64'));
      local.set(row.key, JSON.stringify(row.record));
      db.set(
        previousId + '-replays/' + row.key + (row.bound ? ':repair' : ''),
        row.bound ? { record: row.record, ghost } : ghost,
      );
    }
    const before = structuredClone({ local, db });
    const key = recordKey(setup, 1, settings);
    expect(key).toBe(old.replace(':3:' + car + ':', ':' + physics + ':road:' + car + ':2:'));
    expect(referenceFor(setup, 1)).toBeUndefined();
    expect(await inspectPreviousBest(old, gp.length)).toMatchObject({
      bound: false,
      time: lap61.record.time,
      hasReplay: true,
    });
    expect(await inspectPreviousBest(mountain, hill.length)).toMatchObject({
      bound: true,
      physics: 3,
      version: 1,
      hasReplay: true,
    });
    expect(readLap(old, gp.length)).toBeNull();
    expect(writeLap(old, gp.length, lap61.record)).toBe(false);
    expect(await loadBoundBest(key, gp.length)).toEqual({ lap: null, ghost: null });
    expect(writes).toEqual([]);

    const slot = productId + '-replays/' + key;
    const bytes = Uint8Array.from(Buffer.from(lap61.bytes, 'base64'));
    const legacy = decodeGhost(bytes, lap61.record.time)!;
    db.set(slot, { record: storedLap(key, lap61.record), ghost: bytes });
    expect((await loadBoundBest(key, gp.length)).ghost).toBeNull();
    expect(await loadGhost(key, legacy.time)).toBeNull();
    expect(await saveGhost(key, legacy)).toBe(false);
    expect(await saveGhost(old, legacy)).toBe(false);
    expect(new CircuitReplay(key, 'personal', legacy.time).loadingPersonal).toBe(false);
    // An independent, slower synthetic lap. A faster archive must never win.
    local.delete(key);
    db.delete(slot);
    const time = 225;
    const count = Math.ceil(gp.length / 10);
    const lap = {
      time,
      splits: [75, 75, 75],
      trace: Array.from({ length: count + 1 }, (_, i) => (time * i) / count),
    };
    const samples = new Int32Array(frameCount(time) * 7);
    for (let i = 6; i < samples.length; i += 7) samples[i] = 32767;
    const ghost = { time, samples };
    expect(writeLap(key, gp.length, lap)).toBe(true);
    expect(await saveBoundBest(key, gp.length, lap, ghost)).toBe(true);
    const restored = await loadBoundBest(key, gp.length);
    expect(restored.lap).toEqual(lap);
    expect(restored.ghost?.samples).toEqual(samples);
    const encoded = encodeGhost(ghost, replayBinding(key, lap));
    expect(
      decodeGhost(encoded, time, replayBinding(key.replace(productId, previousId), lap)),
    ).toBeTruthy();
    for (const other of [
      key.replace(':' + physics + ':road:', ':6:road:'),
      key.replace(car + ':2:', car + ':1:'),
    ]) {
      expect(parseLap(other, gp.length, storedLap(key, lap))).toBeNull();
      expect(decodeGhost(encoded, time, replayBinding(other, lap))).toBeNull();
      expect(writeLap(key, gp.length, storedLap(other, lap))).toBe(false);
      expect(await saveBoundBest(key, gp.length, storedLap(other, lap), ghost)).toBe(false);
    }
    const tie = { ...lap, splits: [74, 76, 75] };
    local.set(key, JSON.stringify(storedLap(key, tie)));
    expect(await loadBoundBest(key, gp.length)).toEqual({ lap: tie, ghost: null });
    expect(await saveBoundBest(key, gp.length, lap, ghost)).toBe(false);
    // The local and IDB records now match, but the samples came from a different trace.
    db.set(slot, { record: storedLap(key, tie), ghost: encoded });
    expect(await loadBoundBest(key, gp.length)).toEqual({ lap: tie, ghost: null });
    expect(new Set(writes)).toEqual(new Set([key]));
    expect(new Map([...local].filter(([k]) => k !== key))).toEqual(before.local);
    expect(new Map([...db].filter(([k]) => k !== slot))).toEqual(before.db);
  },
);

it.each([
  ['ff_compact', 3, 7, 2],
  ['rr_classic', 3, 9, 2],
  ['ae86', 5, 7, 2],
  ['nsx', 5, 7, 2],
  ['r32', 5, 8, 2],
  ['gc8', 5, 8, 2],
  ['evo6', 5, 8, 3],
] as const)(
  'keeps %s 61A read-only and restarts with only the new record and replay',
  async (car, oldPhysics, physics, version) => {
    const { local, db, writes } = origin();
    const row = fixtures.find((r) => r.car === car && r.key.includes(':mountain:'))!;
    const old = currentKey(row.key);
    const ghost = Uint8Array.from(Buffer.from(row.bytes, 'base64'));
    local.set(row.key, JSON.stringify(row.record));
    db.set(previousId + '-replays/' + row.key, { record: row.record, ghost });
    if (car === 'evo6') {
      // Intermediate P6 recordings already bound their splits and distance trace.
      const p6 = mountainKey(hill, car, settings, { physics: 6, version: 2 });
      const live = mountainKey(hill, car, settings);
      const { time, trace, splits } = row.record;
      const lap = { time, trace, splits };
      const record = storedLap(p6, lap);
      const bytes = encodeGhost(decodeGhost(ghost, time, old)!, replayBinding(p6, lap));
      local.set(p6, JSON.stringify(record));
      db.set(productId + '-replays/' + p6, { record, ghost: bytes });
      expect(await inspectPreviousBest(p6, hill.length)).toMatchObject({
        physics: 6,
        version: 2,
        time,
        hasReplay: true,
      });
      expect(writeLap(p6, hill.length, lap)).toBe(false);
      expect(await saveBoundBest(p6, hill.length, lap, null)).toBe(false);
      expect(await loadBoundBest(p6, hill.length)).toEqual({ lap: null, ghost: null });
      expect(parseLap(live, hill.length, record)).toBeNull();
      expect(decodeGhost(bytes, time, replayBinding(live, lap))).toBeNull();
      expect(decodeGhost(bytes, time, replayBinding(old, lap))).toBeNull();
    }
    const before = structuredClone({ local, db });
    const setup =
      oldPhysics === 3
        ? parseSetup({ car })
        : parseSetup({ group: 'sports', sport: car, sportGhost: 'ai' });
    if (oldPhysics !== 3) expect(setup.sportGhost).toBe('personal');
    expect(referenceFor(setup, 1)).toBeUndefined();
    expect(recordKey(setup, 1, settings)).toContain(
      ':' + physics + ':' + setup.group + ':' + car + ':' + version + ':Sport:',
    );
    const key = mountainKey(hill, car, settings);
    expect(key).toBe(
      old.replace(
        ':stock:1:Sport:' + oldPhysics + ':',
        ':stock:' + version + ':Sport:' + physics + ':',
      ),
    );
    expect(await inspectPreviousBest(old, hill.length)).toMatchObject({
      physics: oldPhysics,
      version: 1,
      time: row.record.time,
      hasReplay: true,
    });
    expect(readLap(old, hill.length)).toBeNull();
    expect(writeLap(old, hill.length, row.record)).toBe(false);
    expect(parseLap(key, hill.length, row.record)).toBeNull();
    expect(decodeGhost(ghost, row.record.time, replayBinding(key, row.record))).toBeNull();
    expect(await loadBoundBest(key, hill.length)).toEqual({ lap: null, ghost: null });
    expect(writes).toEqual([]);

    const time = 525;
    expect(row.record.time).toBeLessThan(time);
    const n = Math.ceil(hill.length / 10);
    const lap = {
      time,
      splits: [175, 175, 175],
      trace: Array.from({ length: n + 1 }, (_, i) => (time * i) / n),
    };
    const samples = new Int32Array(frameCount(time) * 7);
    for (let i = 6; i < samples.length; i += 7) samples[i] = 32767;
    expect(writeLap(key, hill.length, lap)).toBe(true);
    expect(await saveBoundBest(key, hill.length, lap, { time, samples })).toBe(true);
    expect(JSON.parse(local.get(key)!)).toEqual(storedLap(key, lap));
    expect(parseLap(old, hill.length, storedLap(key, lap))).toBeNull();
    const resumed = await loadBoundBest(key, hill.length);
    expect(resumed.lap).toEqual(lap);
    expect(resumed.ghost?.samples).toEqual(samples);
    expect(new Set(writes)).toEqual(new Set([key]));
    local.delete(key);
    db.delete(productId + '-replays/' + key);
    expect({ local, db }).toEqual(before);
  },
);

it.each([
  ['idr', 10, 2],
  ['one', 16, 4],
  ['evo', 16, 5],
] as const)(
  'keeps the 61A %s GP and synthetic Haruna P4 saves read-only and binds P%i independently',
  async (car, physics, version) => {
    const { local, db, writes } = origin();
    const row = fixtures.find((r) => r.car === car && r.key.startsWith(previousId + ':lap:gp:'))!;
    const setup = parseSetup({ group: 'legends', legend: car, id: 'gp' });
    const liveGP = recordKey(setup, gp.version, settings);
    const liveHill = mountainKey(hill, car, settings);
    const oldGP = currentKey(row.key);
    const oldHill = mountainKey(hill, car, settings, { physics: 4, version: 1 });
    expect(liveGP).toBe(
      oldGP.replace(`:4:legends:${car}:1:`, `:${physics}:legends:${car}:${version}:`),
    );
    expect(liveHill).toBe(
      oldHill.replace(':legends:1:Sport:4:', `:legends:${version}:Sport:${physics}:`),
    );
    const synthetic = (time: number, length: number) => {
      const n = Math.ceil(length / 10);
      const samples = new Int32Array(frameCount(time) * 7);
      for (let i = 6; i < samples.length; i += 7) samples[i] = 32767;
      return {
        lap: {
          time,
          splits: [time / 4, time / 4, time / 2],
          trace: Array.from({ length: n + 1 }, (_, i) => (time * i) / n),
        },
        ghost: { time, samples },
      };
    };
    const old = synthetic(360, hill.length);
    const h = { record: storedLap(oldHill, old.lap), ghost: encodeGhost(old.ghost, oldHill) };
    const g = { record: row.record, ghost: Uint8Array.from(Buffer.from(row.bytes, 'base64')) };
    local.set(row.key, JSON.stringify(g.record));
    db.set(previousId + '-replays/' + row.key, g);
    local.set(oldHill, JSON.stringify(h.record));
    db.set(productId + '-replays/' + oldHill, h);
    const priorRevisions: [number, number][] =
      car === 'one'
        ? [
            [11, 2],
            [12, 3],
          ]
        : car === 'evo'
          ? [
              [13, 2],
              [14, 3],
              [15, 4],
            ]
          : [];
    for (const [heldPhysics, heldVersion] of priorRevisions) {
      // Preserve intermediate drafts and the previous shipped revisions alike.
      const held = mountainKey(hill, car, settings, { physics: heldPhysics, version: heldVersion });
      const { lap, ghost } = synthetic(350, hill.length);
      const record = storedLap(held, lap);
      const bytes = encodeGhost(ghost, replayBinding(held, lap));
      local.set(held, JSON.stringify(record));
      db.set(productId + '-replays/' + held, { record, ghost: bytes });
      expect(await inspectPreviousBest(held, hill.length)).toMatchObject({
        physics: heldPhysics,
        version: heldVersion,
        hasReplay: true,
        time: 350,
      });
      expect(writeLap(held, hill.length, lap)).toBe(false);
      expect(await saveBoundBest(held, hill.length, lap, ghost)).toBe(false);
      expect(parseLap(liveHill, hill.length, record)).toBeNull();
      expect(decodeGhost(bytes, lap.time, replayBinding(liveHill, lap))).toBeNull();
    }
    const before = structuredClone({ local, db });
    for (const [key, live, length, prior, time] of [
      [oldGP, liveGP, gp.length, g, 150],
      [oldHill, liveHill, hill.length, h, 375],
    ] as const) {
      const { lap, ghost } = synthetic(time, length);
      expect(await inspectPreviousBest(key, length)).toMatchObject({
        physics: 4,
        version: 1,
        time: prior.record.time,
        hasReplay: true,
      });
      expect(readLap(key, length)).toBeNull();
      expect(writeLap(key, length, lap)).toBe(false);
      expect(await saveBoundBest(key, length, lap, ghost)).toBe(false);
      expect(await loadBoundBest(live, length)).toEqual({ lap: null, ghost: null });
      expect(parseLap(live, length, prior.record)).toBeNull();
      expect(
        decodeGhost(prior.ghost, prior.record.time, replayBinding(live, prior.record)),
      ).toBeNull();
      expect(writes).toEqual([]);
      expect(writeLap(live, length, lap)).toBe(true);
      expect(await saveBoundBest(live, length, lap, ghost)).toBe(true);
      const resumed = await loadBoundBest(live, length);
      expect(resumed.lap).toEqual(lap);
      expect(resumed.ghost?.samples).toEqual(ghost.samples);
      expect(new Set(writes)).toEqual(new Set([live]));
      local.delete(live);
      db.delete(productId + '-replays/' + live);
      writes.length = 0;
      expect({ local, db }).toEqual(before);
    }
    const staged = circuitPreset(setup);
    expect(referenceFor(setup, gp.version)).toBeUndefined();
    expect(guideProfile(staged, 'Sport', settings.assists).braking).toHaveLength(24);
    expect(() =>
      guideProfile({ ...staged, massKg: staged.massKg + 1 }, 'Sport', settings.assists),
    ).toThrow(/out of date/);
    expect(() => guideProfile(staged, 'Sport', { ...settings.assists, stability: 0 })).toThrow(
      /out of date/,
    );
  },
);
