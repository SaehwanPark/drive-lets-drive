import { edge } from './ribbon';
import type { Track } from './track';

// Centre each clearing on the outside of the approach. The five-metre
// terrace behind the catch fence is also the source for spectator sound.
export const visits = [
  [2257, 7, 1],
  [4437, 9, -1],
  [4481, 6, -1],
  [4642, 5, 1],
] as const;
export function* visitors({ points }: Track) {
  for (const [start, count, side] of visits) {
    for (let k = 0; k < count; k++) {
      const i = start + k * 3,
        p = points[i];
      if (!p) continue;
      const r = edge(p, 4 * side) + side * 8.3;
      yield {
        i,
        p,
        side,
        x: p.x + p.rx * r,
        z: p.z + p.rz * r,
        first: k === 0,
        last: k === count - 1,
        camp: start === 4437 || start === 4481,
      };
    }
  }
}

export const crossings = [
  [1242, 'Postweg', 3.1],
  [6168, 'Antonius', 6.6],
] as const;
export const watchPosts = [705, 1279, 1548, 2377, 3742, 4419, 4629, 5583, 6252];
// Keep views into Adenau between the approach, the overbridge and the exit.
export const noiseScreens = [
  [2458, 2474, 1],
  [2484, 2490, -1],
  [2496, 2507, 1],
  [2506, 2513, -1],
] as const;
