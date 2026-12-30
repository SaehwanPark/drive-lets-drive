import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { afterEach, expect, it, vi } from 'vitest';
import { archived, currentKey } from '../dev/drive/previous';
import { recordHistory } from '../src/record-history';
import { storedLap } from '../src/circuit-store';
import { FIXED_DT } from '../src/shared/types';
import { DriveTrophy } from '../src/drive-trophy';
import { CleanRun } from '../src/shared/circuit/clean-run';
import { TrophyStore, versionedPrefix, trophies } from '../src/trophy-store';
import { trophy, trophyCount, trophySummary } from '../src/shared/trophies';
import { decodeBackup, encodeBackup } from '../src/shared/save-backup';
import { RivalStore } from '../src/mountain-rival-store';
import * as revisions from '../src/shared/circuit/revisions';
import { parseTrack } from '../src/shared/circuit/track';
import { DEFAULT_SETTINGS } from '../src/shared/driver-settings';
import { RivalSeries } from '../src/shared/mountain-rivals';
import { previousId, productId } from '../src/shared/storage-keys';

const fixture: { storage: Record<string, string>; backup: string } = JSON.parse(
  gunzipSync(readFileSync('docs/data/drive/61a/saves.json.gz')).toString(),
)[2];
const track = parseTrack(JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')), 'haruna');

function disk(initial: Record<string, string> = fixture.storage) {
  const data = new Map(Object.entries(initial));
  const port = {
    get length() {
      return data.size;
    },
    key: (i: number) => [...data.keys()][i] ?? null,
    getItem: (key: string) => data.get(key) ?? null,
    setItem: vi.fn((key: string, raw: string) => {
      data.set(key, raw);
    }),
  };
  vi.stubGlobal('localStorage', port);
  return { data, port };
}

afterEach(() => {
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});

it('resumes the 61A pair through the Evo-only change and then both AWD revisions', () => {
  const { data, port } = disk();
  const previous = vi
    .spyOn(revisions, 'recordRevision')
    .mockImplementation((car) =>
      car === 'evo6' ? { physics: 6, version: 2 } : revisions.originalSpec(car),
    );
  const before = new RivalStore(track, DEFAULT_SETTINGS);
  const series = before.last!;
  expect(before.previousLegs).toBe(1);
  expect(series.score).toEqual([1, 0]);
  const leg = series.begin();
  expect(leg).toMatchObject({ index: 1, uphill: false, duel: { leader: 0, opponent: 'evo6' } });
  expect(port.setItem).not.toHaveBeenCalled();
  series.settle(leg, { decision: 'pass', winner: 1 });
  before.save(series);
  expect(before.temporary).toBe(false);
  const [key, raw] = port.setItem.mock.calls[0]!;
  expect(key).toContain(':gc8:5:1:evo6:6:2');
  expect(JSON.parse(raw).legs[0][1]).toContain(':evo6:stock:1:Sport:5:');
  expect(JSON.parse(raw).legs[1][1]).toContain(':evo6:stock:2:Sport:6:');
  const next = new RivalStore(track, DEFAULT_SETTINGS);
  expect(next.previousLegs).toBe(1);
  expect(next.last?.score).toEqual([1, 1]);
  expect(next.last?.begin()).toMatchObject({ index: 2, uphill: true, duel: { leader: 1 } });
  previous.mockRestore();
  port.setItem.mockClear();
  const live = new RivalStore(track, DEFAULT_SETTINGS);
  expect(live.previousLegs).toBe(2);
  expect(port.setItem).not.toHaveBeenCalled();
  const continued = live.last!;
  expect(continued.settle(continued.begin(), { decision: 'pass', winner: 0 })).toBe(true);
  live.save(continued);
  const [current, saved] = port.setItem.mock.calls[0]!;
  expect(current).toContain(':gc8:8:2:evo6:8:3');
  expect(data.get(key)).toBe(raw);
  expect(JSON.parse(saved).legs.slice(0, 2)).toEqual(JSON.parse(raw).legs);
  expect(JSON.parse(saved).legs[2][1]).toContain(':reverse:full:evo6:stock:3:Sport:8:');
  const restarted = new RivalStore(track, DEFAULT_SETTINGS);
  expect(restarted.previousLegs).toBe(2);
  expect(restarted.last?.score).toEqual([2, 1]);
  data.delete(current);
  data.delete(key);
  data.set(key.replace('evo6:6:2', 'evo6:6:3'), raw);
  expect(new RivalStore(track, DEFAULT_SETTINGS)).toMatchObject({ last: null, unverified: true });
  for (const [name, value] of Object.entries(fixture.storage)) expect(data.get(name)).toBe(value);
});

it('leaves an unmatched v1 available under its original controls even after a new series', () => {
  const key = productId + ':mountain-rivals:v1';
  const raw = fixture.storage[previousId + ':mountain-rivals:v1']!;
  const { data } = disk({ [key]: raw });
  const settings = { ...DEFAULT_SETTINGS, mouse: 76 };
  const store = new RivalStore(track, settings);
  expect(store).toMatchObject({ last: null, unverified: true });
  const other = new RivalSeries('nsx', 'r32', 'midday');
  other.settle(other.begin(), { decision: 'swap', winner: -1 });
  store.save(other);
  expect(data.get(key)).toBe(raw);
  expect(data.size).toBe(2);
  expect(new RivalStore(track, settings).last?.car).toBe('nsx');
  expect(new RivalStore(track, DEFAULT_SETTINGS).last?.score).toEqual([1, 0]);
});

it('keeps the unknown 61A trophy out of both PBs and restores each completion only once', async () => {
  const { data, port } = disk();
  const store = new TrophyStore(
    () => port,
    async (work) => work(),
  );
  const source = await decodeBackup(fixture.backup);
  if (!source.ok || !source.trophies) throw Error('Missing 61A trophies');
  const place = { route: 'gp', car: 'ff_compact' } as const;
  const old = source.trophies.find((t) => t.car === place.car)!;
  const original = { physics: 3, version: 1 };
  const revision = { physics: 6, version: 2 };
  const current = vi.spyOn(revisions, 'recordRevision').mockReturnValue(revision);
  const summary = () => trophySummary(store.read().items, place, revision);
  expect(summary()).toMatchObject({ current: undefined, previous: [old], count: 1 });
  expect(port.setItem).not.toHaveBeenCalled();
  const a = trophy({ ...place, revision: original }, [['a'.repeat(32), old.firstAt + 1, 235]]);
  const b = trophy({ ...place, revision }, [['b'.repeat(32), old.firstAt + 2, 240]]);
  current.mockReturnValue(original);
  expect(await store.save(a)).toBe('repeat');
  const firstKey = versionedPrefix + 'gp:ff_compact:3:1';
  const raw = data.get(firstKey)!;
  current.mockReturnValue(revision);
  expect(await store.save(b)).toBe('repeat');
  expect(summary()).toMatchObject({
    current: b,
    count: 3,
    firstAt: old.firstAt,
    previous: [old, a],
  });
  const backup = store.backup().items;
  expect(trophyCount(backup)).toBe(3);
  const text = await encodeBackup(source.progress, backup);
  expect(JSON.parse(text).version).toBe(4);
  const restored = await decodeBackup(text);
  if (!restored.ok || !restored.trophies) throw Error('Cannot restore v4');
  expect(await encodeBackup(source.progress, backup, '1.82')).toBe(fixture.backup);
  const writes = port.setItem.mock.calls.length;
  for (const file of [source.trophies, restored.trophies, restored.trophies])
    expect(await store.merge(file)).toBe(true);
  expect(port.setItem).toHaveBeenCalledTimes(writes);
  const c = trophy(place, [...old.finishes, ['c'.repeat(32), old.firstAt + 3, 205]]);
  expect(await store.merge([c])).toBe(true);
  expect(await store.merge([c])).toBe(true);
  expect(summary()).toMatchObject({ current: b, count: 4, previous: [c, a] });
  expect(await store.merge([trophy({ ...place, revision }, old.finishes)])).toBe(false);
  expect(data.get(firstKey)).toBe(raw);
  for (const [name, value] of Object.entries(fixture.storage)) expect(data.get(name)).toBe(value);
  data.set(versionedPrefix + 'gp:ff_compact:6:2', raw);
  expect(store.read().damaged).toBe(1);
  expect(summary().current).toBeUndefined();
});

it('lists only the requested direction and different version, including a pending lap and round trip', async () => {
  const sample = archived().find((row) => row.car === 'gc8' && row.key.includes(':mountain:'))!;
  const key = sample.key;
  const trip = key + ':round-trip:v1';
  const up = key.replace(':forward:', ':reverse:');
  const time = 510;
  const size = Math.ceil(track.length / 10);
  const uphill = storedLap(currentKey(up), {
    time,
    splits: [170, 170, 170],
    trace: Array.from({ length: size + 1 }, (_, i) => (i * time) / size),
  });
  const initial = {
    [up + ':repair']: JSON.stringify(uphill),
    [trip]: JSON.stringify({ key: trip, down: 60000, up: 65000, total: 125000 }),
    [key.replace('stock:1:', 'stock:2:')]: '{current}',
    [key.replace(':keyboard:', ':mouse_steer:')]: '{broken}',
    [key.replace(':gc8:', ':evo6:')]: '{other car}',
  };
  const { port } = disk(initial);
  const read = vi.spyOn(port, 'getItem');
  const pending = JSON.stringify({
    record: sample.record,
    data: Buffer.from(sample.bytes, 'base64').toString('latin1'),
  });
  vi.stubGlobal('sessionStorage', {
    length: 1,
    key: () => key,
    getItem: (k: string) => (k === key ? pending : null),
  });
  vi.stubGlobal('indexedDB', { databases: async () => [] });
  vi.stubGlobal(
    'fetch',
    async () => new Response(readFileSync('public/circuits/haruna.json', 'utf8')),
  );
  vi.spyOn(revisions, 'recordRevision').mockReturnValue({ physics: 5, version: 2 });
  const down = await recordHistory({ car: 'gc8', route: 'down' });
  expect(down.incomplete).toBe(false);
  expect(down.runs).toHaveLength(3);
  expect(down.runs).toContainEqual(
    expect.objectContaining({
      seconds: sample.record.time,
      check: 'bound',
      hasReplay: true,
      route: 'down',
      version: 1,
    }),
  );
  expect(down.runs).toContainEqual(
    expect.objectContaining({ seconds: 125000 * FIXED_DT, check: 'trip' }),
  );
  expect(down.runs).toContainEqual(
    expect.objectContaining({ seconds: null, check: 'unverified', scheme: 'mouse_steer' }),
  );
  expect(
    read.mock.calls.every(
      ([name]) =>
        !name.includes(':evo6:') && !name.includes(':stock:2:') && !name.includes(':reverse:'),
    ),
  ).toBe(true);
  expect((await recordHistory({ car: 'gc8', route: 'up' })).runs).toMatchObject([
    { seconds: 510, check: 'bound', route: 'up', hasReplay: false },
  ]);
  expect(port.setItem).not.toHaveBeenCalled();
});

it('opens the shipped collection without migrating unknown times and binds a new finish at capture', async () => {
  const { port, data } = disk();
  vi.stubGlobal('navigator', {
    locks: { request: async (_key: string, save: () => unknown) => save() },
  });
  const place = { route: 'gp', car: 'ff_compact' } as const;
  const summary = () => trophySummary(trophies.read().items, place, { physics: 7, version: 2 });
  expect(summary()).toMatchObject({ count: 1, current: undefined });
  expect(port.setItem).not.toHaveBeenCalled();
  const run = new CleanRun();
  const claim = new DriveTrophy(run, place);
  run.begin(0);
  run.finish(28800, 28800);
  const saved = new Promise<void>((done) => {
    const off = trophies.subscribe(() => {
      off();
      done();
    });
  });
  claim.capture();
  await saved;
  expect(claim.receipt).toBe('repeat');
  expect(port.setItem).toHaveBeenCalledTimes(1);
  expect([...data.keys()].at(-1)).toBe(versionedPrefix + 'gp:ff_compact:7:2');
  expect(summary()).toMatchObject({
    count: 2,
    current: { count: 1, bestSeconds: 240 },
    previous: [{ count: 1 }],
  });
  for (const [key, value] of Object.entries(fixture.storage)) expect(data.get(key)).toBe(value);
});

it.each([
  ['idr', 10, 2],
  ['one', 12, 3],
  ['evo', 13, 2],
] as const)(
  'keeps P4 %s leg and trophy history while only the new leg and best use P%i',
  async (car, physics, version) => {
    const { data, port } = disk({});
    const place = { route: 'north', car } as const;
    const stock = revisions.originalSpec(car),
      current = revisions.recordRevision(car);
    const original = vi
      .spyOn(revisions, 'recordRevision')
      .mockImplementation(revisions.originalSpec);
    const prior = new RivalStore(track, DEFAULT_SETTINGS);
    const rally = new RivalSeries(car, 'gt3', 'midday');
    expect(rally.settle(rally.begin(), { decision: 'pass', winner: 0 })).toBe(true);
    prior.save(rally);
    const store = new TrophyStore(
      () => port,
      async (work) => work(),
    );
    const first = trophy({ ...place, revision: stock }, [['1'.repeat(32), 1700000000000, 420]]);
    expect(await store.save(first)).toBe('first');
    const saved = new Map(data);
    original.mockRestore();
    port.setItem.mockClear();
    const live = new RivalStore(track, DEFAULT_SETTINGS);
    expect(live.previousLegs).toBe(1);
    expect(live.last?.score).toEqual([1, 0]);
    expect(trophySummary(store.read().items, place, current)).toMatchObject({
      current: undefined,
      previous: [first],
    });
    expect(port.setItem).not.toHaveBeenCalled();
    const next = live.last!;
    expect(next.settle(next.begin(), { decision: 'pass', winner: 1 })).toBe(true);
    live.save(next);
    const [key, record] = port.setItem.mock.calls[0]!;
    expect(key).toContain(`:${car}:${physics}:${version}:gt3:4:1`);
    expect(JSON.parse(record).legs[0][0]).toContain(`:${car}:legends:1:Sport:4:`);
    expect(JSON.parse(record).legs[1][0]).toContain(`:${car}:legends:${version}:Sport:${physics}:`);
    const latest = trophy({ ...place, revision: current }, [['2'.repeat(32), 1700000001000, 430]]);
    expect(await store.save(latest)).toBe('repeat');
    expect(trophySummary(store.read().items, place, current)).toMatchObject({
      current: latest,
      previous: [first],
      count: 2,
    });
    for (const [k, v] of saved) expect(data.get(k)).toBe(v);
  },
);
