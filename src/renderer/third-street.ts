import { old } from '../shared/venue-media.json';
import type { BlockDesign } from './block-design';
import { section } from './market-east';
import { bankFront } from './old-addresses';
import { modules } from './venue-kit';
import { faceOf, StreetParts } from './street-kit';

const pieces = [
  'Landing',
  'Hatch',
  'Flight',
  'Wick',
  'Lamp',
  'Granite',
  'Shutter',
  'Corbel',
] as const;
type Fitting = (typeof pieces)[number];
export function oldModules() {
  return modules(old, pieces);
}

export function thirdStreet(blocks: readonly BlockDesign[]) {
  const fittings = new StreetParts<Fitting>();
  for (const b of blocks) {
    if (!b.old) continue;
    const { kind, faces } = b.old;
    for (const side of faces) {
      const { yaw, at } = faceOf(b, side);
      const { columns, pitch, floors, rise, axis, level } = section(b, side);
      const stone = kind === 'bank';
      const stairs = stone
        ? bankFront.stop + 1.5
        : kind === 'press'
          ? 3 * (1 + ((b.seed + side) % 4)) + 1.5
          : -1;
      if (stairs > 0) {
        const x = axis(stairs);
        const scale = Math.min(1, pitch / 2.22);
        for (let k = 0; k < floors; k++) {
          const center = at(x, level(k + 0.161), 0.265);
          fittings.add('Landing', center, yaw, [scale, 1, 1]);
          if (k === 0) fittings.add('Hatch', center, yaw, [scale, 1, 1]);
          if (k + 1 < floors) fittings.add('Flight', center, yaw, [scale, rise / 3.8, 1]);
        }
      }
      if (stone) {
        for (let i = bankFront.start; i < bankFront.stop; i++) {
          const centre = at(axis(i + 0.5), level(floors - 0.45), 0.01);
          fittings.add('Granite', centre, yaw, [pitch / 2.25, (rise * 0.228) / 0.663, 1]);
        }
        for (let j = bankFront.start; j <= bankFront.stop; j++) {
          fittings.add('Corbel', at(axis(j), b.heightM - 0.149, 0.057), yaw);
        }
      }
      for (let i = 1; i < columns; i++) {
        if (stairs > 0 && Math.abs(i - stairs) < 1.61) continue;
        if (stone && i >= bankFront.start && i <= bankFront.stop) continue;
        if ((i + b.seed + side) % 5 === 0) {
          const atPier = at(axis(i), 4.95, 0.148);
          for (const key of ['Lamp', 'Wick'] as const) fittings.add(key, atPier, yaw);
        }
        if (kind !== 'merchant' || (i + b.seed + side) % 8 > 2) continue;
        const x = axis(i + 0.5);
        for (const sign of [-1, 1])
          for (let j = 0; j < floors; j++) {
            const center = at(x + sign * pitch * 0.39, level(j + 0.498), 0.004);
            fittings.add('Shutter', center, yaw, [pitch / 2.52, rise * 0.269, 1]);
          }
      }
    }
  }
  return fittings;
}
