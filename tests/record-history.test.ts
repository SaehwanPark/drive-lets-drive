import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { afterEach, expect, it, vi } from 'vitest';
import { TrophyStore, versionedPrefix } from '../src/trophy-store';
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

it('keeps the 61A rival leg and both identities across a change to just the opponent', () => {
  const { data, port } = disk();
  vi.spyOn(revisions, 'recordRevision').mockImplementation((car) =>
    car === 'evo6' ? { physics: 5, version: 2 } : revisions.originalSpec(car),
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
  expect(key).toContain(':gc8:5:1:evo6:5:2');
  expect(JSON.parse(raw).legs[0][1]).toContain(':evo6:stock:1:Sport:5:');
  expect(JSON.parse(raw).legs[1][1]).toContain(':evo6:stock:2:Sport:5:');
  const next = new RivalStore(track, DEFAULT_SETTINGS);
  expect(next.previousLegs).toBe(1);
  expect(next.last?.score).toEqual([1, 1]);
  expect(next.last?.begin()).toMatchObject({ index: 2, uphill: true, duel: { leader: 1 } });
  data.delete(key);
  data.set(key.replace('evo6:5:2', 'evo6:5:3'), raw);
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
