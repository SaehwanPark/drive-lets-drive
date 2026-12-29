import type { Track, Station } from '../shared/circuit/track';
import { SeededRng, lerp } from '../shared/math';
import { gridBay, covered } from '../shared/circuit/south-fields';
import { offset } from './circuit-location';
import type { RoadLayer } from './haruna-mesh';
import type { CircuitReflection } from './circuit-reflection';
import type { Point } from './mesh-batch';

export const parts = [
  'Bracket',
  'Bulb',
  'Cantilever',
  'Carmine',
  'Clerestory',
  'Dial',
  'Direction',
  'Enamel',
  'Garage',
  'Gold',
  'Green',
  'Hornbeam',
  'Hurdle',
  'Pane',
  'Perched',
  'Photographer',
  'Pivot',
  'Reader',
  'Scoreboard',
  'Stair',
  'Telephone',
  'Truss',
  'Watcher',
  'Workbench',
] as const;
type Row = RoadLayer<(typeof parts)[number]>;
export type Build = { shell: Row; glass: Row; glow: Row };

// Each bay follows both surveyed ends. The upper story of race control
// bridges four adjacent plinths with its own long continuous glazing.
function courseSection(a: Station, b: Station, span: number, opposite = false) {
  return (x: number, h: number, z: number): Point => {
    const r = opposite ? x : gridBay.left - x;
    const t = 0.5 + z / span;
    const one = offset(a, r, h),
      two = offset(b, r, h);
    return [lerp(one[0], two[0], t), lerp(one[1], two[1], t), lerp(one[2], two[2], t)];
  };
}
export function timekeeping(
  { points }: Track,
  { shell, glass, glow }: Build,
  sky?: CircuitReflection,
) {
  const rng = new SeededRng(680824);
  const colors = [0xf0ce8f, 0xa1c2df, 0xfffeea, 0xe88260, 0xb8aabc];
  for (let j: number = gridBay.start; j < gridBay.end; j++) {
    const i = 2 * j;
    const p = points.at(i)!,
      a = points.at(i - 1)!,
      b = points.at(i + 1)!;
    const at = courseSection(a, b, 6.4);
    shell.add('Bracket', (x, y, z) => offset(p, gridBay.left - x, y, z));
    if (j === -4) shell.add('Stair', at);
    else if (j === -3) {
      const terrace = courseSection(a, points[1]!, 25.6);
      shell.add('Direction', terrace);
      glass.add('Clerestory', terrace);
    } else if (j > 0 || j < -4) {
      const shade = rng.range(0.81, 1.03);
      shell.add('Garage', at, 0xffffff, shade);
      shell.add((['Carmine', 'Green', 'Gold'] as const)[Math.floor((j + 16) / 4) % 3]!, at);
      if (j % 7 !== 2) glow.add('Bulb', at, 0xffecdd, rng.range(0.23, 0.71));
      if (rng.next() < 0.62) shell.add('Workbench', at, 0xffffff, shade);
      if (j === 21) {
        const clock = (x: number, y: number, z: number) => at(x + 3.46, y + 3.34, z);
        shell.add('Scoreboard', clock);
        glow.add('Dial', clock);
        sky?.building(p, -18.43, 11.67, 0, 4.9, 16.9, 4.5);
      } else {
        const density = rng.next();
        for (let k = 0; k < 6; k++) {
          if (rng.next() > 0.18 + 0.63 * density) continue;
          const s = rng.range(0.87, 1.06),
            d = (k - 2.5) * 0.98 + rng.range(-0.13, 0.13);
          const tint = colors[Math.floor(rng.next() * colors.length)]!;
          if (rng.next() < 0.34) {
            shell.add('Perched', (x, y, z) => at(s * x, 4.21 + s * y, d + s * z), tint);
          } else {
            const depth = rng.range(0.49, 1.42);
            shell.add(
              rng.next() < 0.3 ? 'Reader' : 'Watcher',
              (x, y, z) => at(depth - s * z, 3.39 + s * y, d + s * x),
              tint,
            );
          }
        }
      }
    }
    const h = j >= -3 && j <= 0 ? 9.88 : 4.12;
    sky?.building(p, -20.43, h * 0.5, 0, 10.8, h, 6.414);
    if (covered(j)) {
      const section = courseSection(a, b, 6.4, true);
      shell.add('Cantilever', section);
      shell.add('Truss', section);
      if (!covered(j + 1)) shell.add('Truss', (x, y, z) => section(x, y, z + 6));
      sky?.building(p, 20.5, 9.4, 0, 11.94, 1.45, 6.42);
    }
  }
}
