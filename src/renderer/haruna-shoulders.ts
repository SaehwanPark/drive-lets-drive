import grid from '../data/generated/haruna-shoulders.json';
import { smoothstep, lerp } from '../shared/math';
import { buried } from './haruna-spur';

// The coarse terrain uses exact 4 m lattice points. Neighbouring cells
// can meet at a common vertex across a bend. Look up one height per knot.
const key = (x: number, z: number) => x * 65536 + z;
const heights = new Map<number, number>();
for (const row of grid.rows) {
  const x = row[0]!,
    z = row[1]!;
  for (let i = 2; i < row.length; i++) heights.set(key(x + grid.step * (i - 2), z), row[i]! * 0.01);
}

// Retain the buried shelf where another arm passes close to these knots.
// Transition back to the distant relief inside the edge of the DEM strip,
// and retain the separate backing surface of the eastern ravine.
export function shoulders(x: number, z: number, y: number, d: number) {
  const dem = heights.get(key(x, z));
  const mix = smoothstep(2.5, 5.8, d) * smoothstep(62, 43, d);
  return buried(x, z, dem === undefined ? y : lerp(y, dem, mix));
}
