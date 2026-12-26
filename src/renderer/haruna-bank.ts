import { clamp01, SeededRng } from '../shared/math';
import { edge } from '../shared/circuit/ribbon';
import type { Track } from '../shared/circuit/track';
import { cutFirst, cutLast, escarpmentSide, valleyBend } from '../shared/haruna-section';
import { offset } from './circuit-location';
import type { relief } from './circuit-relief';
import { MeshBatch, type Point } from './mesh-batch';
import type { RoadLayer } from './haruna-mesh';

export function transform(track: Track, i: number, side: number) {
  const a = track.points[i]!,
    b = track.points[i + 1]!;
  const s = edge(a, 4 * side),
    t = edge(b, 4 * side);
  return (x: number, y: number, z: number): Point => {
    const u = z / 3,
      k = 1 - u;
    const p = s + x * side,
      q = t + x * side;
    return [
      (a.x + a.rx * p) * k + (b.x + b.rx * q) * u,
      (a.y + a.bank * p) * k + (b.y + b.bank * q) * u + y,
      (a.z + a.rz * p) * k + (b.z + b.rz * q) * u,
    ];
  };
}
export function cutHeight(i: number) {
  const d = i < 1981 ? Math.min(i - cutFirst, 1926 - i) : Math.min(i - 2021, cutLast - i);
  return 0.061 + clamp01(d / 5) * (0.98 + 0.13 * Math.cos(i * 0.24) + 0.045 * Math.sin(i * 0.61));
}

export function mantle(track: Track, field: ReturnType<typeof relief>, steep: boolean) {
  const rock = new MeshBatch();
  for (const side of [-1, 1]) {
    let last: Point[] | undefined;
    for (let i = cutFirst - 5; i <= cutLast + 5; i++) {
      const p = track.points[i]!;
      function foot(d: number, h: number) {
        return offset(p, edge(p, side * 4) + d * side, h);
      }
      const live = clamp01(Math.min(i - cutFirst + 5, cutLast + 5 - i) / 5);
      const wall = escarpmentSide(i) === side || escarpmentSide(i - 1) === side;
      const drop = wall ? cutHeight(i) : 0;
      const crown = drop * (steep ? 6.89 : 6.37);
      const reach = steep ? 4.28 : 3.18;
      const [x, , z] = foot(10, 0);
      const free = field.closest(x, z).d;
      const spread = Math.max(6.1, Math.min(12.8, free + 2.1));
      const [u, , v] = foot(spread, 0);
      const end = field.ground(u, v) - p.y;
      const wave = 0.32 * Math.sin(i * 1.3) + 0.16 * Math.cos(i * 3.1);
      const step = live * (0.23 + wave) - 0.45 * (1 - live);
      const row = [
        foot(0.18, -0.14),
        foot(1.06, -0.046),
        foot(1.3, step - 0.11),
        foot(reach - 0.15, wall ? crown - 0.12 : step),
        foot(4.86, wall ? crown + wave + 0.18 : step + wave),
        foot((spread + 4.86) / 2, Math.max(end + 0.23, 0.55 * crown + 0.41 * end) + wave),
        foot(spread, end - 1.55),
        foot(spread, end - 9),
      ];
      if (last) {
        for (let j = 1; j < row.length; j++) {
          const c = j < 3 ? 0x524c3e : j < 5 ? 0x5a612b : j === 5 ? 0x656137 : 0x575337;
          rock.quad(c, last[j - 1]!, row[j - 1]!, row[j]!, last[j]!);
        }
      }
      last = row;
    }
  }
  return rock;
}

export function plantBend(track: Track, bark: RoadLayer, crown: RoadLayer, steep: boolean) {
  const rng = new SeededRng(178);
  for (const side of [-1, 1]) {
    for (let i = cutFirst + 1; i < cutLast - 1; i++) {
      if (escarpmentSide(i) || valleyBend(i)) continue;
      if (rng.next() > (steep ? 0.35 : 0.38 + 0.2 * Math.sin(i * 0.52))) continue;
      const p = track.points[i]!;
      const at = offset(p, edge(p, side * 4) + side * rng.range(2, 3.4), -0.21, rng.range(-1, 1));
      const angle = rng.range(0, Math.PI * 2),
        height = rng.range(0.91, 1.67),
        span = rng.range(0.78, 1.28);
      const cos = Math.cos(angle) * span,
        sin = Math.sin(angle) * span;
      const place = (x: number, y: number, z: number): Point => [
        at[0] + cos * x + sin * z,
        at[1] + y * height,
        at[2] - sin * x + cos * z,
      ];
      const n = rng.next() > (steep ? 0.35 : 0.38 + 0.2 * Math.sin(i * 0.52)) ? 0 : 1;
      bark.add(n ? 'Trunk1' : 'Trunk0', place, 0xffffff, rng.range(0.98, 1.33));
      const group = Math.sin(i * 0.28) + Math.cos(0.14 * i + side);
      const tint = steep
        ? group > 0.45
          ? 0x80986b
          : 0x729385
        : group > 1.18
          ? 0xf26424
          : group > 0.63
            ? 0xf5be58
            : 0x91a44a;
      crown.add(n ? 'Crown1' : 'Crown0', place, tint, rng.range(1.32, 2.56));
    }
  }
}
