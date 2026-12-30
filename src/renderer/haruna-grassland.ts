import type { Track } from '../shared/circuit/track';
import { SeededRng, smoothstep } from '../shared/math';
import type { relief } from './circuit-relief';
import { transform } from './haruna-bank';
import { boundary, grassland, habitat, patch } from './haruna-ecotopes';
import type { Placement } from './haruna-feeders';

type Grass = `${'Sasa' | 'Susuki' | 'Sedge'}${0 | 1}`;
type Plant = (part: Grass, at: Placement, tint: number, light: number) => void;
const first = 97,
  end = 131;

// Fade both the old low cover and the new colonies over the same two ends.
export function meadowShare(station: number) {
  return smoothstep(0, 6, Math.min(station - first, end - station));
}

// The mowing study identifies dominants on each side, not individual plants.
// Openings follow broad changes of site. Short shoots fill the margins of
// each patch without extending a hedge along the road or the walking track.
export function plantMeadow(track: Track, field: ReturnType<typeof relief>, plant: Plant) {
  const rng = new SeededRng(331107);
  const { ground } = field;
  for (let i = first; i < end; i++) {
    for (const side of [-1, 1]) {
      const at = transform(track, i, side);
      const limit = boundary(i * 3, side < 0 ? 1 : 2) * 1.18;
      for (let r = 6.15; r < limit;) {
        const pitch = 0.94 + 0.91 * smoothstep(19, 76, r);
        for (let j = 0; j < 3; j++) {
          const along = j + rng.next();
          const [x, , z] = at(r + pitch * rng.next(), 0, along);
          const { path, open, edge } = grassland(x, z);
          const y = ground(x, z);
          if (path < 1.94 || !open || !Number.isFinite(y)) continue;

          const { runoff, wet, light, opening } = habitat(x, z);
          const mass = smoothstep(
            -0.41,
            0.49,
            0.62 * patch(x, z, 9.6) + 0.38 * patch(x, z, 3.7) + 0.2 * opening,
          );
          const share = meadowShare(i + along / 3);
          if (rng.next() > share * open * (0.14 + 0.84 * mass)) continue;

          const shade = smoothstep(-21, 5, edge);
          const damp = smoothstep(0.34, 0.73, wet * 0.73 + runoff * 0.27);
          const regrowth = smoothstep(1.36, 4.25, path);
          const short = regrowth < 0.52 || mass < 0.23 || damp + 0.33 * patch(x, z, 4.6) > 1;
          const plume = side < 0 && shade + 0.38 * damp < 0.86 && !short;
          const part: Grass = `${short ? 'Sedge' : plume ? 'Susuki' : 'Sasa'}${rng.next() < 0.5 ? 0 : 1}`;

          // Tall silver heads share the same lean across a drift. Bamboo
          // fans overlap in two broader tiers, damp hollows retain low blades.
          const yaw = plume ? 0.65 * opening + rng.range(-0.54, 0.54) : rng.range(0, 6.28);
          const height =
            (short ? 0.75 : plume ? 1.49 - 0.34 * damp : 1.08 + 0.29 * damp) *
            (0.61 + 0.52 * mass) *
            (0.52 + 0.48 * regrowth) *
            (1 - 0.3 * shade) *
            rng.range(0.78, 1.16);
          const width = Math.min(
            (path - 1.31) / 1.42,
            rng.range(0.96, 1.47) * (0.85 + 0.35 * mass),
          );
          const c = width * Math.cos(yaw),
            s = width * Math.sin(yaw);
          const dx = ground(x + 0.5, z) - ground(x - 0.5, z);
          const dz = ground(x, z + 0.5) - ground(x, z - 0.5);
          if (!Number.isFinite(dx + dz)) continue;
          const tint = damp > 0.65 || shade > 0.48 ? 0xd3ebde : plume ? 0xfff7e6 : 0xf4ffd4;
          const value = (0.86 + 0.52 * light + 0.13 * mass - 0.32 * shade) * rng.range(0.85, 1.18);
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
}
