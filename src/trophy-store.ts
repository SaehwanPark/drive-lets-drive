import { findStored, putVerified } from './migrate-storage';
import { originalRevision, recordRevision } from './shared/circuit/revisions';
import { productId } from './shared/storage-keys';
import { fleet } from './shared/fleet';
import {
  readTrophy,
  trophy,
  trophyId,
  trophySlotId,
  trophyRoutes,
  type Trophy,
  type TrophyPlace,
} from './shared/trophies';

type Port = Pick<Storage, 'getItem' | 'setItem'> & Partial<Pick<Storage, 'length' | 'key'>>;
type Lock = <T>(work: () => T) => Promise<T>;
export const trophyPrefix = productId + ':trophies:v1:';
export const versionedPrefix = productId + ':trophies:v2:';
export interface Collection {
  readonly items: Trophy[];
  readonly damaged: number;
  readonly unavailable: boolean;
}

export type Receipt = 'first' | 'repeat' | 'duplicate' | 'failed';

// Detect accidental edits to an individual time or completion ID even when
// the summary and JSON shape still look plausible.
function checked(item: Trophy, slot?: string) {
  const body = slot ? { slot, ...item } : item;
  const data = JSON.stringify(body);
  let check = 2166136261;
  for (let i = 0; i < data.length; i++) check = Math.imul(check ^ data.charCodeAt(i), 16777619);
  return JSON.stringify({ ...body, check: check >>> 0 });
}
export function parseTrophySlot(raw: string, id: string) {
  try {
    const item = readTrophy(JSON.parse(raw));
    if (!item) return null;
    if (id.startsWith(versionedPrefix)) {
      const key = versionedPrefix + trophySlotId(item);
      if ((id === key + ':import' || (item.revision && id === key)) && checked(item, id) === raw)
        return item;
    } else if (!item.revision && trophyId(item) === id && checked(item) === raw) return item;
  } catch {
    // A malformed slot must not hide the other 89 cars and routes.
  }
  return null;
}

// Look up the existing revision slots by name. A name alone never authorizes a time.
function versionedKeys(storage: Port) {
  const groups = new Map<string, Set<string>>();
  for (let i = 0; i < (storage.length ?? 0); i++) {
    const key = storage.key?.(i);
    if (!key?.startsWith(versionedPrefix)) continue;
    const id = key.slice(versionedPrefix.length).split(':', 2).join(':');
    const keys = groups.get(id) ?? new Set<string>();
    keys.add(key.replace(/:repair$/, ''));
    groups.set(id, keys);
  }
  return groups;
}

function readSlot(storage: Port, primary: string) {
  const id = primary.startsWith(trophyPrefix) ? primary.slice(trophyPrefix.length) : primary;
  const { raw, key, damaged } = findStored(
    storage,
    primary,
    (value) => !!parseTrophySlot(value, id),
    false,
  );
  return {
    key,
    item: raw === null ? null : parseTrophySlot(raw, id),
    damaged: raw === null && damaged !== null,
  };
}

function readPlace(
  storage: Port,
  place: TrophyPlace,
  keys = versionedKeys(storage).get(trophyId(place)),
) {
  const id = trophyId(place);
  const live = recordRevision(place.car);
  const original = originalRevision(place.car, live);
  // v1 never recorded P/V. Even the initial collection census is read-only.
  const legacy = readSlot(storage, trophyPrefix + id);
  const slots = new Map<string, Trophy>();
  const owners = new Map<string, string>();
  let damaged = 0;
  const names = new Set(keys);
  if (!storage.key) {
    names.add(versionedPrefix + id + ':import');
    names.add(versionedPrefix + trophySlotId({ ...place, revision: live }));
  }
  for (const row of [legacy, ...Array.from(names, (k) => readSlot(storage, k))]) {
    if (row.damaged) damaged++;
    const item = row.item;
    if (!item) continue;
    const slot = trophySlotId(item);
    if (item.finishes.some(([fid]) => owners.has(fid) && owners.get(fid) !== slot)) {
      damaged++;
      continue;
    }
    const existing = slots.get(slot);
    try {
      slots.set(slot, existing ? trophy(item, [...existing.finishes, ...item.finishes]) : item);
      for (const [fid] of item.finishes) owners.set(fid, slot);
    } catch {
      damaged++;
    }
  }
  return { slots, owners, damaged, live, original, legacy };
}

function writeSlot(storage: Port, addition: Trophy): Receipt {
  const { slots, owners, live, original, legacy } = readPlace(storage, addition);
  const id = trophySlotId(addition);
  const existing = slots.get(id);
  if (addition.finishes.some(([fid]) => owners.has(fid) && owners.get(fid) !== id)) return 'failed';
  if (
    existing &&
    trophy(existing, [...existing.finishes, ...addition.finishes]).count === existing.count
  )
    return 'duplicate';

  // Never append to an old time bucket. Import only unseen finishes, leaving
  // the source in place even when the same file is restored a second time.
  const fresh = addition.finishes.filter(([fid]) => !owners.has(fid));
  const active =
    addition.revision?.physics === live.physics && addition.revision.version === live.version;
  const firstLegacy = !addition.revision && original && !legacy.item && !slots.size;
  const primary = firstLegacy
    ? trophyPrefix + id
    : versionedPrefix + id + (active ? '' : ':import');
  const { key, item } = readSlot(storage, primary);
  if (!key) return 'failed';
  const combined = trophy(addition, [...(item?.finishes ?? []), ...fresh]);
  putVerified(storage, key, checked(combined, firstLegacy ? undefined : primary));
  return slots.size ? 'repeat' : 'first';
}

// Only the browser adapter needs Web Locks. Each holder re-reads the latest
// slot before appending, including when another tab gained the same trophy.
export class TrophyStore {
  private readonly pending = new Map<Trophy, ((status: Receipt) => void) | undefined>();
  private readonly listeners = new Set<() => void>();

  constructor(
    private readonly storage: () => Port,
    private readonly lock: Lock,
  ) {}

  get unsaved() {
    return this.pending.size;
  }

  subscribe(listener: () => void) {
    this.listeners.add(listener);
    return () => {
      this.listeners.delete(listener);
    };
  }
  private changed() {
    for (const listener of this.listeners) listener();
  }

  read(): Collection {
    let damaged = 0;
    const items: Trophy[] = [];
    try {
      const storage = this.storage();
      const groups = versionedKeys(storage);
      for (const route of trophyRoutes)
        for (const car of fleet) {
          const place = { route, car };
          const rows = readPlace(storage, place, groups.get(trophyId(place)) ?? new Set());
          items.push(...rows.slots.values());
          damaged += rows.damaged;
        }
    } catch {
      return { items, damaged, unavailable: true };
    }
    return { items, damaged, unavailable: false };
  }

  async save(result: Trophy, notify?: (status: Receipt) => void): Promise<Receipt> {
    let receipt: Receipt;
    try {
      receipt = await this.lock(() => writeSlot(this.storage(), result));
    } catch {
      receipt = 'failed';
    }
    if (receipt === 'failed') this.pending.set(result, notify);
    else this.pending.delete(result);
    notify?.(receipt);
    this.changed();
    return receipt;
  }

  async retry() {
    for (const [result, notify] of [...this.pending]) await this.save(result, notify);
    return this.unsaved === 0;
  }

  // Merges are additive. A partially written file can be retried from the
  // beginning without replacing newer results or restoring city progress twice.
  async merge(items: readonly Trophy[]) {
    if (!items.length) return true;
    try {
      return await this.lock(() => {
        const storage = this.storage();
        for (const result of items) if (writeSlot(storage, result) === 'failed') return false;
        return true;
      });
    } catch {
      return false;
    } finally {
      this.changed();
    }
  }

  backup() {
    const current = this.read();

    const slots = new Map(current.items.map((item) => [trophySlotId(item), item]));
    for (const result of this.pending.keys()) {
      const id = trophySlotId(result);
      const item = slots.get(id);
      slots.set(id, item ? trophy(item, [...item.finishes, ...result.finishes]) : result);
    }
    return { ...current, items: [...slots.values()] };
  }
}

export const trophies = new TrophyStore(
  () => localStorage,
  (work) => navigator.locks.request(trophyPrefix, work),
);
