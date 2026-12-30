import { saveValue } from './migrate-storage';
import { recordBinding, productId, storageKeys } from './shared/storage-keys';
import { originalSpec, recordAddress, recordRevision } from './shared/circuit/revisions';
import { times } from './shared/circuit/setup';
import type { Track } from './shared/circuit/track';
import type { DriverSettings } from './shared/driver-settings';
import { mountainKey } from './shared/mountain';
import { isCar } from './shared/fleet';
import { RivalSeries } from './shared/mountain-rivals';

const legacy = productId + ':mountain-rivals:v1';
type Pair = readonly [player: string, opponent: string];

function checksum(value: unknown) {
  const text = JSON.stringify(value);
  let stamp = 2166136261;
  for (let i = 0; i < text.length; i++) stamp = Math.imul(stamp ^ text.charCodeAt(i), 16777619);
  return stamp >>> 0;
}

function same(a: Pair, b: Pair) {
  return a[0] === b[0] && a[1] === b[1];
}

interface Saved {
  series: RivalSeries;
  legs: Pair[];
  sequence: number;
  raw: string;
}

// v1 stored a single checksum, with neither input settings nor revisions in its body.
// Verify only the original pair under the selected controls. A new series with other
// controls must not consume the old slot (including its repair copy).
export class RivalStore {
  last: RivalSeries | null = null;
  temporary = false;
  unverified = false;
  private legs: Pair[] = [];
  private saved: Saved | undefined;
  private readonly prefix: string;
  constructor(
    private track: Track,
    private settings: DriverSettings,
  ) {
    this.prefix = [
      productId,
      'mountain-rivals',
      'v2',
      track.id,
      track.version,
      settings.scheme,
      settings.keyboard,
      settings.mouse,
      '',
    ].join(':');
    try {
      this.saved = this.read();
      this.last = this.saved?.series ?? null;
      this.legs = this.saved?.legs ?? [];
    } catch {
      this.temporary = true;
    }
  }

  get previousLegs() {
    if (!this.last) return 0;
    const series = this.last;
    return this.legs.filter((keys, i) => !same(keys, this.pair(series, i))).length;
  }

  // The series anchor is the downhill course. Legs 3 and 4 run uphill.
  private road(index: number): Track {
    return index < 2 ? this.track : { ...this.track, direction: 'reverse' };
  }

  private pair({ car, opponent }: RivalSeries, index = 0, revision = recordRevision): Pair {
    const track = this.road(index);
    return [
      mountainKey(track, car, this.settings, revision(car)),
      mountainKey(track, opponent, this.settings, revision(opponent)),
    ];
  }

  private address(pair: Pair) {
    return (
      this.prefix +
      pair
        .map((key) => {
          const { car, physics, version } = recordAddress(key)!;
          return [car, physics, version].join(':');
        })
        .join(':')
    );
  }

  private validPair(value: unknown, series: RivalSeries, index = 0): value is Pair {
    return (
      Array.isArray(value) &&
      value.length === 2 &&
      [series.car, series.opponent].every((car, i) => {
        const key = value[i];
        const spec = typeof key === 'string' && recordAddress(key);
        return spec && key === mountainKey(this.road(index), car, this.settings, spec);
      })
    );
  }

  private parse(key: string, raw: string): Saved | undefined {
    try {
      if (!raw || raw.length > 4096) return;
      const { car, opponent, time, results, check, legs, sequence, pair } = JSON.parse(raw);
      if (
        !isCar(car) ||
        !isCar(opponent) ||
        !times.includes(time) ||
        !Array.isArray(results) ||
        results.length > 4
      )
        return;
      const series = new RivalSeries(car, opponent, time);
      for (const r of results) {
        if (series.result || !r || r.decision === 'both' || !series.settle(series.begin(), r))
          return;
      }
      if (key === legacy) {
        const original = this.pair(series, 0, originalSpec);
        if (check !== checksum([...original.map(recordBinding), time, series.results])) return;
        return {
          series,
          legs: series.results.map((_, i) => this.pair(series, i, originalSpec)),
          sequence: 0,
          raw,
        };
      }
      if (
        !Number.isSafeInteger(sequence) ||
        sequence < 1 ||
        !this.validPair(pair, series) ||
        this.address(pair) !== key ||
        !Array.isArray(legs) ||
        legs.length !== results.length ||
        !legs.every((entry, i) => this.validPair(entry, series, i)) ||
        check !== checksum([key, sequence, pair, time, series.results, legs])
      )
        return;
      return { series, legs, sequence, raw };
    } catch {
      return;
    }
  }

  private read() {
    let latest: Saved | undefined;
    let found = false;
    for (let i = 0; i < localStorage.length; i++) {
      const name = localStorage.key(i);
      if (!name?.startsWith(this.prefix)) continue;
      found = true;
      const raw = localStorage.getItem(name);
      const candidate = raw && this.parse(name.replace(/:repair$/, ''), raw);
      if (candidate && (!latest || candidate.sequence > latest.sequence)) latest = candidate;
    }
    if (latest) return latest;
    if (!found) {
      for (const name of storageKeys(legacy)) {
        for (const key of [name, name + ':repair']) {
          const raw = localStorage.getItem(key);
          if (raw === null) continue;
          found = true;
          const prior = this.parse(legacy, raw);
          if (prior) return prior;
        }
      }
    }
    this.unverified = found;
    return undefined;
  }

  save(series: RivalSeries) {
    if (this.last !== series) {
      const prior = this.last;
      if (prior?.result === null) {
        if (
          prior.car !== series.car ||
          prior.opponent !== series.opponent ||
          prior.time !== series.time ||
          prior.results.some(
            (r, i) =>
              r.decision !== series.results[i]?.decision || r.winner !== series.results[i]?.winner,
          )
        ) {
          this.temporary = true;
          return;
        }
      } else this.legs = [];
    }
    this.last = series;
    const { car, opponent, time, results } = series;
    const pair = this.pair(series);
    const legs = this.legs.slice();
    while (legs.length < results.length) legs.push(this.pair(series, legs.length));
    this.legs = legs;
    try {
      if (this.read()?.raw !== this.saved?.raw) throw Error('Series changed in another tab');
      const key = this.address(pair);
      const sequence = (this.saved?.sequence ?? 0) + 1;
      if (!Number.isSafeInteger(sequence)) throw Error('Invalid series sequence');
      const check = checksum([key, sequence, pair, time, results, legs]);
      const raw = JSON.stringify({ car, opponent, time, results, sequence, pair, legs, check });
      saveValue(localStorage, key, raw, (value) => !!this.parse(key, value));
      this.saved = { series, legs, sequence, raw };
      this.temporary = false;
    } catch {
      this.temporary = true;
    }
  }
}

export interface RivalMatch {
  series: RivalSeries;
  leg: ReturnType<RivalSeries['begin']>;
  store: RivalStore;
  next: () => void;
}
