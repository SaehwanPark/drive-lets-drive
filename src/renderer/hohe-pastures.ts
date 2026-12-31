import { Color } from 'three';
import { meadowTint } from './bocksberg-meadow';
import { clamp01, lerp, smoothstep } from '../shared/math';
import { passages } from '../shared/circuit/south-fields';
import type { Track } from '../shared/circuit/track';
import { villageBounds } from './south-farm';
import type { Survey } from './eifel-grid';
import { eifelForest } from './eifel-forest';
import type { relief } from './circuit-relief';
import {
  inside,
  distance,
  farmland,
  ridge,
  bocksberg,
  western,
  ash,
  foot,
  edge,
  spur,
  loft,
  descent,
} from './hohe-map';

type Field = ReturnType<typeof relief>;

// The 1960 sheet gives the woodland perimeter, not 1968 stem heights.
// Leave the two troughs grassed. A facing bank and a wet hollow have
// different stand heights and different amounts of regrowth.
export function cover(source: Survey): Survey {
  function sample(x: number, z: number) {
    const q = source.sample(x, z);
    if (!q) return;
    const patch = Math.sin(0.056 * x - 0.034 * z) + 0.83 * Math.cos(0.071 * z + 0.046 * x);
    const grain = Math.cos(0.29 * x + 0.06 * z) + Math.sin(0.37 * z - 0.16 * x);
    const u = x + patch * 5 + grain * 1.9,
      v = z + patch * 2.7 - grain * 3.2;
    if (v < 780 && inside(u, v, ridge)) return q;
    if (v > 754 && inside(u, v, farmland) && !inside(u, v, bocksberg)) {
      if (
        distance(x, z, foot) < 7 ||
        distance(x, z, spur) < 6 ||
        Math.hypot(x - loft[0], z - loft[1]) < 20
      )
        return q;
      const margin = Math.min(distance(x, z, western), distance(x, z, ash));
      const thicket = Math.min(distance(x, z, edge), distance(x, z, foot));
      if (margin < 11 + patch * 2 && patch + q.wet * 2 > 0.31) {
        q.height = 3.9 + 1.46 * patch + grain + 1.7 * q.wet;
        q.cover = 0.23 + 0.27 * q.wet;
      } else if (thicket < 9 && thicket > 4.6 && grain + patch > 0.33) {
        q.height = 2.6 + patch * 0.94 + grain * 0.8;
        q.cover = 0.31;
      }
      return q;
    }
    if (distance(x, z, descent) < 3.5) return q;
    const rise = (source.sample(x + 12, z + 8)?.y ?? q.y) - q.y;
    const sunny = clamp01(0.48 - rise * 0.104);
    const wind = clamp01((q.y - 111) / 43);
    const high = clamp01(
      0.57 + 0.23 * patch + 0.12 * grain + 0.31 * q.wet - 0.19 * sunny - 0.18 * wind,
    );
    q.height = 9.9 + 12.2 * high + 1.47 * patch;
    q.cover = 0.53 + 0.45 * high;
    if (Math.abs(patch) < 0.311 && grain < -0.49) {
      q.cover = 0.41;
      q.height = 3.7 - 0.73 * grain;
    }
    return q;
  }
  return { sample, contour: source.contour };
}

export function pastures(track: Track, source: Survey, previous: Survey['contour']) {
  const atlas = cover(source);
  const crossings = passages.map((i) => track.points[i]!);
  const anchor = track.points[0]!;
  const barn = source.sample(...loft)?.y;
  function contour(x: number, z: number, y: number, d: number) {
    const base = previous(x, z, y, d);
    if (d <= 7.1) return base;
    // Modern earthworks replace part of the old pits, return straight
    // and spectator hollow. Keep the authored profile through those works.
    const original = Math.max(smoothstep(780, 1210, z), smoothstep(1160, 1510, -x));
    if (original <= 0) return base;
    const q = source.sample(x, z);
    if (!q) return base;
    const weight = smoothstep(7.1, 26, d) * (1 - smoothstep(557, 624, d)) * original;
    // Seat the original building pads and approach on the measured slope.
    // Freezing the entire village would preserve a synthetic hill behind it.
    const land = villageBounds(x, z)
      ? previous(x, z, lerp(y, q.y, weight), d)
      : lerp(base, q.y, weight);
    const foundation =
      barn === undefined ? 0 : 1 - smoothstep(15.1, 25.6, Math.hypot(x - loft[0], z - loft[1]));
    return lerp(land, barn ?? q.y, foundation);
  }
  const forest = eifelForest(atlas, (_, x, z) => {
    const dx = x - anchor.x,
      dz = z - anchor.z;
    const s = dx * anchor.rz - dz * anchor.rx,
      r = dx * anchor.rx + dz * anchor.rz;
    if (s > -159 && s < 283 && Math.abs(r) < 59) return false;
    if (Math.hypot(x - loft[0], z - loft[1]) < 19) return false;
    return crossings.every(
      (p) =>
        Math.abs((x - p.x) * p.rx + (z - p.z) * p.rz) > 55 ||
        Math.abs((x - p.x) * p.rz - (z - p.z) * p.rx) > 16,
    );
  });
  return { forest, contour, atlas };
}

// Small fields share the fall of the ground. Drainage is a tint and
// regrowth cue, never a channel carved across a road.
export function crops(field: Field, survey: Survey) {
  const colors = field.geometry.getAttribute('color'),
    p = field.geometry.getAttribute('position');
  const pigment = new Color(),
    low = new Color(0x556c40),
    distant = new Color(0x879882);
  const tones = [0x848e47, 0xb1a866, 0x93a257, 0x9e9f53, 0x738a42, 0x8e944d, 0xb8ad6c];
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i),
      z = p.getZ(i);
    if (z < 815 || x > -405 || !inside(x, z, farmland) || inside(x, z, bocksberg)) continue;
    const q = survey.sample(x, z);
    if (!q || q.cover > 0.5) continue;
    const d = field.closest(x, z).d;
    if (d < 9) continue;
    const valley = x < -1590 ? distance(x, z, western) : distance(x, z, ash);
    const slope = z + 0.22 * x + 17 * Math.sin(0.015 * x);
    const row = Math.floor(slope / 93);
    const dx = x + 0.29 * z - 35 * row + 6 * Math.cos(z * 0.023);
    const patch = Math.floor(dx / 67) + row * 3;
    const grain = Math.cos(dx * 0.483) + 0.4 * Math.sin(z * 0.29);
    const wet = Math.max(0.68 * q.wet, 1 - smoothstep(2.5, 20, valley));
    pigment
      .setHex(tones[Math.abs(patch) % tones.length]!)
      .lerp(low, wet)
      .multiplyScalar(0.974 + 0.082 * grain + 0.047 * Math.sin(0.11 * z + 0.22 * x))
      .lerp(distant, 0.225 * smoothstep(25, 64, d));
    meadowTint(pigment, x, z, q.wet);
    const t = smoothstep(9, 26, d) * 0.881;
    colors.setXYZ(
      i,
      lerp(colors.getX(i), pigment.r, t),
      lerp(colors.getY(i), pigment.g, t),
      lerp(colors.getZ(i), pigment.b, t),
    );
  }
}
