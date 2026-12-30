import type { Track } from '../shared/circuit/track';
import { SeededRng, smoothstep } from '../shared/math';
import type { relief } from './circuit-relief';
import { transform } from './haruna-bank';
import { boundary, grassland, habitat, patch } from './haruna-ecotopes';
import type { Placement } from './haruna-feeders';

type Grass = `${'Susuki' | 'Sedge'}${0 | 1}`;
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
