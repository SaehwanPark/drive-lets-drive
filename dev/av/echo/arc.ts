import { smoothstep } from '../../../src/shared/math';

// A close Euclidean neighbour behind a fold is not a passing car.
// Keep the last audible approach smooth as the route winds away.
export function transmission(pathGap: number, direct: number) {
  const arc = Math.abs(pathGap);
  return (1 - smoothstep(46, 66, arc)) * (1 - smoothstep(3.5, 15, arc - direct));
}
