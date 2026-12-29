import { cutFirst, cutLast, escarpmentSide, valleyBend } from './haruna-section';

// Downhill v1 segment indices. Signs address physical sides and stay fixed
// when the driver reverses direction. The original bend has its own kit.
export const faces: readonly (readonly [number, number, -1 | 1])[] = [
  [630, 693, -1],
  [729, 781, -1],
  [822, 872, 1],
  [980, 1023, -1],
  [1067, 1110, -1],
  [1177, 1202, 1],
  [1262, 1324, -1],
  [1408, 1449, -1],
  [1510, 1558, -1],
  [1621, 1668, -1],
  [1783, 1830, 1],
  [2126, 2170, -1],
  [2247, 2267, 1],
  [2283, 2304, -1],
  [2321, 2342, 1],
  [2365, 2422, -1],
  [2502, 2533, -1],
  [2558, 2580, -1],
  [2674, 2732, 1],
  [2808, 2833, 1],
  [2934, 2977, 1],
  [3010, 3054, 1],
  [3140, 3162, 1],
];
export const openingEnd = 2223;
export const meadowEnd = 465,
  villageApproach = 2911,
  // The approach is wooded until roofs appear at the last turn.
  villageStart = 3120;
export function outlook(i: number) {
  return (
    i < meadowEnd ||
    (i >= 906 && i < 959) ||
    (i >= 1352 && i < 1394) ||
    valleyBend(i) ||
    (i >= 2185 && i < 2208) ||
    (i >= 2581 && i < 2631) ||
    (i >= 2862 && i < villageApproach)
  );
}

// Assemble once. Rendering and acoustics consult the same profile without
// allocating, tracing a second centreline or sampling the opposite arm.
const sides = new Int8Array(3234);
for (const [a, b, side] of faces) sides.fill(side, a, b);
for (let i = cutFirst; i < cutLast; i++) sides[i] = escarpmentSide(i);
export function bankSide(i: number) {
  return sides[i] ?? 0;
}
