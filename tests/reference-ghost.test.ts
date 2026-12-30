import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { courses, parseSetup } from '../src/shared/circuit/setup';
import { legends } from '../src/shared/circuit/legends';
import { referenceFor, verifiedReference } from '../src/data/circuit-references';
import { VEHICLE_PRESET_ORDER } from '../src/shared/presets';
import archivedLegends from '../src/data/generated/legend-references.json';
import archived from '../src/data/generated/road-references.json';
import { encodeGhost } from '../src/shared/circuit/ghost';

it('replays all 39 verified laps and rejects swapped, damaged and mistimed ghosts', async () => {
  const names = new Set<string>();
  let other = new ArrayBuffer(0);
  for (const legend of legends) {
    const reports: {
      id: string;
      seed: number;
      device: string;
      valid: number;
      ghost: string;
      results: { time: number; fault: unknown }[];
    }[] = JSON.parse(readFileSync('docs/data/legends/' + legend + '/runs.json', 'utf8'));
    for (const { id } of courses) {
      const s = parseSetup({ group: 'legends', id, legend });
      const live = referenceFor(s, 1);
      const ref = archivedLegends[`${id}:1:4:legends:${legend}:1`];
      if (legend === 'idr' || legend === 'one' || legend === 'evo') expect(live).toBeUndefined();
      else expect(live).toEqual(ref);
      names.add(ref.file);
      expect(referenceFor(s, 2)).toBeUndefined();
      expect(referenceFor({ ...s, group: 'road' }, 1)?.file).not.toBe(ref.file);
      expect(referenceFor({ ...s, attack: false }, 1)).toBeUndefined();
      const record = reports.find(
        (r) => r.device === 'analog' && r.seed === ref.seed && r.id === id,
      )!;
      expect(record.valid).toBe(1);
      expect(record.results[0]).toMatchObject({ time: ref.time, fault: null });
      expect(record.ghost).toBe(ref.sha256);
      const bytes = Uint8Array.from(readFileSync('public/circuits/ghosts/' + ref.file));
      const lap = await verifiedReference(ref, bytes.buffer);
      expect(lap?.time).toBe(ref.time);
      expect(Buffer.from(encodeGhost(lap!)).equals(bytes)).toBe(true);
      expect(
        await verifiedReference({ ...ref, time: ref.time + 0.000001 }, bytes.buffer),
      ).toBeNull();
      expect(await verifiedReference(ref, other)).toBeNull();
      other = bytes.buffer.slice(0);
      bytes[38] = bytes[38]! ^ 1;
      expect(await verifiedReference(ref, bytes.buffer)).toBeNull();
    }
  }
  for (const car of VEHICLE_PRESET_ORDER)
    for (const { id } of courses) {
      const s = parseSetup({ car, id, mode: 'Comfort' });
      const old = archived[`${id}:1:3:road:${car}:Comfort:stock:1`];
      const ref = referenceFor(s, 1);
      if (car === 'ff_compact' || car === 'rr_classic') {
        expect(ref).toBeUndefined();
        expect(
          referenceFor({ ...s, mode: 'Sport', parts: { ...s.parts, turbo: 2 } }, 1),
        ).toBeUndefined();
        const bytes = Uint8Array.from(readFileSync('public/circuits/ghosts/' + old.file));
        expect((await verifiedReference(old, bytes.buffer))?.time).toBe(old.time);
        names.add(old.file);
        continue;
      }
      if (!ref) throw Error('Missing compatible lap');
      expect(ref.file).toBe(id + '-' + car + '.bin');
      names.add(ref.file);
      expect(referenceFor({ ...s, mode: 'Sport', parts: { ...s.parts, turbo: 2 } }, 1)).toEqual(
        ref,
      );
      expect(referenceFor({ ...s, attack: false }, 1)).toBeUndefined();
      expect(referenceFor({ ...s, practice: 0 }, 1)).toBeUndefined();
      expect(referenceFor(s, 2)).toBeUndefined();
      const bytes = Uint8Array.from(readFileSync('public/circuits/ghosts/' + ref.file));
      const lap = await verifiedReference(ref, bytes.buffer);
      expect(lap?.time).toBe(ref.time);
      expect(Buffer.from(encodeGhost(lap!)).equals(bytes)).toBe(true);
      expect(await verifiedReference(ref, other)).toBeNull();
      other = bytes.buffer.slice(0);
      bytes[38] = bytes[38]! ^ 1;
      expect(await verifiedReference(ref, bytes.buffer)).toBeNull();
    }
  expect(names.size).toBe(39);
});
