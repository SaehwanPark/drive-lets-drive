import { cutFirst, cutLast, escarpmentSide, valleyBend } from './haruna-section';

// Downhill v1 segment indices. Signs address physical sides and stay fixed
// when the driver reverses direction. The original bend has its own kit.
export const faces: readonly (readonly [number, number, -1 | 1])[] = [
  [603, 650, 1],
  [729, 781, -1],
  [822, 872, 1],
  [1004, 1060, -1],
  [1172, 1215, 1],
  [1262, 1324, -1],
  [1408, 1449, -1],
  [1510, 1558, 1],
  [1621, 1684, 1],
  [1783, 1830, -1],
  [2126, 2170, -1],
  [2223, 2256, 1],
  [2303, 2345, -1],
  [2390, 2454, 1],
  [2530, 2574, -1],
  [2674, 2732, 1],
  [2808, 2851, -1],
];
export const openingEnd = 2223;
export const meadowEnd = 465,
  villageStart = 2911;
export function outlook(i: number) {
  return (
    i < meadowEnd ||
    (i >= 906 && i < 959) ||
    (i >= 1352 && i < 1394) ||
    valleyBend(i) ||
    (i >= 2185 && i < 2208) ||
    (i >= 2581 && i < 2631) ||
    (i >= 2862 && i < villageStart)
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
