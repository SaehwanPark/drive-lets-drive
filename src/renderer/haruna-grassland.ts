import type { Track } from '../shared/circuit/track';
import { SeededRng, smoothstep } from '../shared/math';
import type { relief } from './circuit-relief';
import { transform } from './haruna-bank';
import { boundary, grassland, habitat, patch, regrowth } from './haruna-ecotopes';
import type { Placement } from './haruna-feeders';

type Grass = `${'Susuki' | 'Sedge' | 'Sasa'}${0 | 1}`;
type Plant = (part: Grass, at: Placement, tint: number, light: number) => void;
const first = 97,
  end = 131;

// Fade both the old low cover and the new colonies over the same two ends.
export function meadowShare(station: number) {
  return smoothstep(0, 11, station - first) * smoothstep(0, 14, end - station);
}

// Let the old ground cover show through dry openings and between the
// outermost drifts and the wood. Both layers follow the same broken margin.
export function westDrift(station: number, x: number, z: number, edge: number, wet: number) {
  const share = meadowShare(station);
  if (!share) return 0;
  const fringe = smoothstep(-12, -39, edge + 9 * patch(x, z, 13));
  const colony = 0.64 * patch(x, z, 9.6) + 0.36 * patch(x, z, 3.7);
  const dry = smoothstep(0.39, 0.15, wet);
  return share * fringe * smoothstep(-0.27, 0.34, colony - 0.19 * dry);
}

export function plantMeadow(track: Track, field: ReturnType<typeof relief>, plant: Plant) {
  const rng = new SeededRng(331107);
  const { ground } = field;
  for (let i = first; i < end; i++) {
    const at = transform(track, i, -1);
    const limit = boundary(i * 3, 1) * 1.18;
    for (let r = 6.15; r < limit;) {
      const pitch = 0.94 + 0.91 * smoothstep(19, 76, r);
      for (let j = 0; j < 3; j++) {
        const along = j + rng.next();
        const [x, , z] = at(r + pitch * rng.next(), 0, along);
        const { cross, open, edge } = grassland(x, z);
        const y = ground(x, z);
        if (cross >= 0 || !open || !Number.isFinite(y)) continue;

        const { runoff, wet, light, opening } = habitat(x, z);
        const share = westDrift(i + along / 3, x, z, edge, wet);
        if (rng.next() >= 0.62 * share) continue;
        const damp = smoothstep(0.34, 0.73, wet * 0.73 + runoff * 0.27);
        const plume = share > 0.26 && damp + 0.28 * patch(x, z, 4.6) < 0.9;
        const part: Grass = `${plume ? 'Susuki' : 'Sedge'}${rng.next() < 0.5 ? 0 : 1}`;
        const yaw = plume ? 0.65 * opening + rng.range(-0.54, 0.54) : rng.range(0, 6.28);
        const height =
          (plume ? 1.22 - 0.26 * damp : 0.68) * (0.48 + 0.56 * share) * rng.range(0.74, 1.11);
        const width = rng.range(0.84, 1.32) * (0.74 + 0.31 * share);
        const c = width * Math.cos(yaw),
          s = width * Math.sin(yaw);
        const dx = ground(x + 0.5, z) - ground(x - 0.5, z);
        const dz = ground(x, z + 0.5) - ground(x, z - 0.5);
        if (!Number.isFinite(dx + dz)) continue;
        const tint = damp > 0.65 ? 0xd3ebde : 0xfff7e6;
        const value = (0.86 + 0.52 * light + 0.13 * share) * rng.range(0.85, 1.18);
        plant(
          part,
          (u, v, w) => {
            const a = u * c - w * s,
              b = u * s + w * c;
            return [x + a, y - 0.04 + dx * a + dz * b + height * v, z + b];
          },
          tint,
          value,
        );
      }
      r += pitch;
    }
  }
}

// The eastern plot is treated as an open mosaic, not a second roadside
// hedge. Drainage, exposed ground and the existing walking trail break
// colonies in both directions. Keep the already accepted west unchanged.
export function eastMeadowShare(station: number, x: number, z: number) {
  const { cross, open, path } = grassland(x, z);
  const longitudinal = smoothstep(87, 110, station) * smoothstep(163, 126, station);
  if (cross < 8 || cross > 65 || !open || !longitudinal) return 0;
  const { wet, runoff, opening } = habitat(x, z);
  const mosaic = 0.62 * patch(x, z, 12.7) + 0.38 * patch(x, z, 4.1);
  const offRoad = smoothstep(8, 13, cross) * smoothstep(65, 43, cross);
  const pocket = smoothstep(-0.27, 0.49, mosaic + 0.34 * wet + 0.16 * runoff - 0.12 * opening);
  return open * longitudinal * offRoad * pocket * regrowth(8, path, 0).density;
}

export function plantEastMeadow(track: Track, field: ReturnType<typeof relief>, plant: Plant) {
  const rng = new SeededRng(500631);
  const { ground } = field;
  for (let i = 87; i < 163; i++) {
    const at = transform(track, i, 1);
    for (let r = 8; r < 61; r += rng.range(1.45, 2.08)) {
      const along = rng.range(0, 3);
      const [x, , z] = at(r + rng.range(-0.61, 0.61), 0, along);
      const share = eastMeadowShare(i + along / 3, x, z);
      const { path } = grassland(x, z);
      if (share < 0.08 || rng.next() > share * 0.88 || path < 2.1) continue;
      const { wet, runoff, light } = habitat(x, z);
      const damp = smoothstep(0.18, 0.53, 0.75 * wet + 0.25 * runoff);
      const bamboo = damp + 0.21 * patch(x, z, 3.2) > 0.41;
      const part: Grass = `${bamboo ? 'Sasa' : 'Sedge'}${rng.next() < 0.5 ? 0 : 1}`;
      const yaw = rng.range(0, 2 * Math.PI);
      const width = rng.range(0.72, 1.24) * (0.78 + 0.34 * share);
      const height =
        (bamboo ? 0.57 + damp * 0.25 : 0.41) * (0.54 + 0.56 * share) * rng.range(0.72, 1.16);
      const c = width * Math.cos(yaw),
        s = width * Math.sin(yaw);
      const y = ground(x, z);
      const dx = ground(x + 0.5, z) - ground(x - 0.5, z);
      const dz = ground(x, z + 0.5) - ground(x, z - 0.5);
      if (!Number.isFinite(y + dx + dz) || field.closest(x, z).d < 4) continue;
      const value = (0.75 + 0.33 * light + 0.09 * share) * rng.range(0.9, 1.12);
      plant(
        part,
        (u, v, w) => {
          const a = u * c - w * s,
            b = u * s + w * c;
          return [x + a, y - 0.045 + dx * a + dz * b + height * v, z + b];
        },
        bamboo ? 0xc2c5a0 : 0xe9d9b5,
        value,
      );
    }
  }
}
