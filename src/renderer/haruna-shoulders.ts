import grid from '../data/generated/haruna-shoulders.json';
import { smoothstep, lerp } from '../shared/math';
import { buried } from './haruna-spur';

const key = (x: number, z: number) => x * 65536 + z;
function catalogue({ rows, step }: { rows: number[][]; step: number }) {
  const heights = new Map<number, number>();
  for (const row of rows) {
    const x = row[0]!,
      z = row[1]!;
    for (let i = 2; i < row.length; i++) heights.set(key(x + step * (i - 2), z), row[i]! * 0.01);
  }
  return heights;
}
const heights = catalogue(grid);
const skyline = catalogue(grid.skyline);
const { step, frame } = grid.skyline;

export function basin(x: number, z: number) {
  const dx = x - frame[0]!,
    dz = z - frame[1]!;
  return { along: dx * frame[2]! + dz * frame[3]!, cross: dz * frame[2]! - dx * frame[3]! };
}

// Across the plateau use a broader, lower resolution survey. Feather
// missing and outer samples back to the undisturbed distant mountains.
function summit(x: number, z: number, y: number) {
  const { along, cross } = basin(x, z);
  const weight =
    smoothstep(-748, -558, along) *
    smoothstep(1650, 1400, along) *
    smoothstep(-814, -749, cross) *
    smoothstep(596, 491, cross);
  if (!weight) return y;
  const a = Math.floor(x / step) * step,
    b = Math.floor(z / step) * step;
  const u = (x - a) / step,
    v = (z - b) / step;
  const row = (j: number) =>
    lerp(skyline.get(key(a, j)) ?? y, skyline.get(key(a + step, j)) ?? y, u);
  return lerp(y, lerp(row(b), row(b + step), v), weight);
}

// The inner 4 m survey continues to define both sides of every bend.
// Preserve the buried shelf next to a return arm and the separate
// backing surface of the eastern ravine.
export function shoulders(x: number, z: number, y: number, d: number) {
  const dem = heights.get(key(x, z));
  const mix = smoothstep(2.5, 5.8, d) * smoothstep(62, 43, d);
  const back = d > 43 ? summit(x, z, y) : y;
  return buried(x, z, dem === undefined ? back : lerp(back, dem, mix));
}
