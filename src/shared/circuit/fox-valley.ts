import { smoothstep, lerp } from '../math';
// Stations run from the Aremberg exit to the blind left after compression.
// Surveyed road heights stay fixed. These are estimated bank heights above
// the wall at a distance of 28 m, and the spruce fraction on either side.
const crossSections = [
  [3790, 1, -2, 0.31, 0.27],
  [3910, 6, -4, 0.53, 0.26],
  [4020, 10, -4, 0.82, 0.09],
  [4100, 8, -6, 0.93, 0.16],
  [4240, 4, -3, 0.53, 0.31],
  [4300, 1, 2, 0.42, 0.54],
  [4390, -2, 6, 0.23, 0.53],
  [4490, -1, 8, 0.12, 0.23],
  [4620, 6, 7, 0.21, 0.13],
  [4690, 8, 4, 0.15, 0.22],
  [4770, 9, 7, 0.48, 0.32],
  [4830, 7, 11, 0.55, 0.21],
  [4920, 3, 8, 0.43, 0.33],
  [5020, 1, 0, 0.37, 0.42],
] as const;

export function shoulderAt(s: number, sign: number) {
  const k = sign < 0 ? 1 : 2,
    leaf = sign < 0 ? 3 : 4;
  let i = 1;
  while (i < crossSections.length - 1 && s > crossSections[i]![0]) i++;
  const a = crossSections[i - 1]!,
    b = crossSections[i]!,
    f = smoothstep(a[0], b[0], s);
  return { height: lerp(a[k], b[k], f), needles: lerp(a[leaf], b[leaf], f) };
}
