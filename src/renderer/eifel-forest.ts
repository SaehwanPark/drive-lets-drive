import { Color } from 'three';
import { SeededRng, clamp, lerp, smoothstep } from '../shared/math';
import type { Track } from '../shared/circuit/track';
import { emptyGrove, type Plant, type Species } from './circuit-grove';
import type { relief } from './circuit-relief';
import type { Survey, Profile } from './eifel-grid';

type Field = ReturnType<typeof relief>;
type Site = (track: Track, x: number, z: number, profile: Profile) => boolean;
type Choice = { kind: Species; w: number; h: number; tint: number };

// A return above bare ground is a structure until the venue rules allow a
// plant. Pick a stand, then vary its individuals along the light and wet edge.
function tree(q: Profile, x: number, z: number, near: boolean, rng: SeededRng): Choice | undefined {
  const outer = q.cover < 0.51;
  if (q.height < 2.4 || rng.next() > Math.min(1, 0.19 + q.cover * 1.62)) return;
  const height = clamp(q.height * rng.range(0.88, 1.12), 2.2, 32.9);
  if (height < 5.3 && near)
    return {
      kind: 'hazel',
      h: height,
      w: height * rng.range(1.31, 1.97),
      tint: q.wet > 0.2 ? 0x728550 : 0x889251,
    };
  const patch = Math.sin(x * 0.032 + z * 0.015) + 0.69 * Math.cos(z * 0.061 - x * 0.036);
  const conifer =
    patch + 0.11 * (height - 17) + rng.range(-0.61, 0.61) > 0.33 + q.wet * 0.7 + (outer ? 0.53 : 0);
  if (conifer)
    return {
      kind: near ? 'spruce' : 'fir',
      h: height,
      w: Math.min(21, height * rng.range(0.81, 1.28)),
      tint: rng.next() < 0.68 ? 0x64806c : 0x5c7872,
    };
  const gold = outer && patch < -0.7;
  return {
    kind: near ? 'birch' : 'beech',
    h: height,
    w: Math.min(24, height * rng.range(0.85, 1.38)),
    tint: gold ? 0xad9b52 : q.wet > 0.27 ? 0x789265 : patch < 0.15 ? 0x919f5d : 0x849759,
  };
}

function paint(field: Field, survey: Survey) {
  const colour = field.geometry.getAttribute('color'),
    p = field.geometry.getAttribute('position'),
    normal = field.geometry.getAttribute('normal');
  const turf = new Color(),
    foot = new Color(0x596543),
    shade = new Color(0x314036),
    haze = new Color(0x6d858b),
    soil = new Color(0x968771);
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i),
      z = p.getZ(i);
    const q = survey.sample(x, z);
    if (!q) continue;
    const closed = smoothstep(0.13, 0.84, q.cover);
    const pitch = 1 - normal.getY(i);
    const fieldStripe = Math.cos(0.073 * x - 0.126 * z) + Math.sin(0.14 * x + 0.168 * z);
    const warm = normal.getZ(i) * 0.76 - normal.getX(i) * 0.39;
    turf
      .setHex(warm > 0.185 ? 0x9b924a : 0x89924d)
      .lerp(foot, q.wet * 0.92)
      .lerp(soil, smoothstep(0.065, 0.27, pitch) * 0.77)
      .lerp(shade, 0.78 * closed)
      .multiplyScalar(1 + fieldStripe * 0.083 + warm * 0.143);
    // Colour the land below the crop. The scene fog still handles actual
    // camera distance and the night palette, including after recovery.
    turf.lerp(haze, 0.13 * closed);
    colour.setXYZ(i, turf.r, turf.g, turf.b);
  }
}

// Scatter directly on indexed triangles. A distant 32 m cell can support
// several unequal crowns, each rooted on its own triangle including fan joins.
export function eifelForest(survey: Survey, site: Site) {
  return function populate(track: Track, field: Field) {
    const stands = emptyGrove();
    paint(field, survey);
    const rng = new SeededRng(52026);
    const idx = field.geometry.index!,
      p = field.geometry.getAttribute('position');
    const color = new Color();
    const canopy = new Color(0x809696);
    for (let i = 0; i < idx.count; i += 3) {
      const a = idx.getX(i),
        b = idx.getX(i + 1),
        c = idx.getX(i + 2);
      const x0 = p.getX(a),
        y0 = p.getY(a),
        z0 = p.getZ(a);
      const ux = p.getX(b) - x0,
        uz = p.getZ(b) - z0,
        vx = p.getX(c) - x0,
        vz = p.getZ(c) - z0;
      const area = 0.5 * Math.abs(ux * vz - uz * vx);
      const close = area <= 32.01;
      const count = Math.floor(area / (close ? 46 : 231) + rng.next());
      for (let n = 0; n < count; n++) {
        const u = Math.sqrt(rng.next()),
          v = rng.next() * u;
        const x = x0 + ux * (u - v) + vx * v,
          z = z0 + uz * (u - v) + vz * v;
        const q = survey.sample(x, z);
        if (!q || q.cover < 0.058 || !site(track, x, z, q)) continue;
        const d = close ? field.closest(x, z).d : 64;
        const choice = tree(q, x, z, d < 55, rng);
        if (!choice || d < 0.48 * choice.w + 3.45) continue;
        const { w, h, kind, tint } = choice;
        const y = y0 + (p.getY(b) - y0) * (u - v) + (p.getY(c) - y0) * v;
        const veil = lerp(0.013, 0.195, smoothstep(30, 64, d)) * (close ? 0.6 : 1);
        color.setHex(tint).multiplyScalar(rng.range(0.78, 1.13)).lerp(canopy, veil);
        const plant: Plant = {
          center: [x, y - (d < 55 ? 0.14 : clamp(h * 0.058, 0.39, 1.32)), z],
          size: [w, h, w],
          color: color.getHex(),
          yaw: rng.range(0, 2 * Math.PI),
        };
        stands[kind].push(plant);
        if (d < 55 && q.cover < 0.69 && kind !== 'hazel' && rng.next() < 0.66) {
          const bushHeight = rng.range(1.58, 3.83);
          stands.hazel.push({
            center: [x, y - 0.22, z],
            size: [w * 0.796, bushHeight, w * 0.83],
            yaw: plant.yaw + 2,
            color: q.wet > 0.18 ? 0x698249 : 0x829652,
          });
        }
      }
    }
    return stands;
  };
}
