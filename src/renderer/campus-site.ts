// Local X follows the wall. Depth is measured from its outer face.
// From North round to the West, South and East, local +Z faces the pad.
export type Site = [x: number, z: number, yaw?: number];
export type Lot = {
  side: number;
  x: number;
  depth: number;
  half: number;
  front: number;
  back: number;
};
type Wing = 'Seminar' | 'Landing' | 'Bay';
type Works = 'Hall' | 'Tower' | 'Repair' | 'Reservoir';
export function locate(side: number, x: number, edge: number, depth: number): Site {
  const yaw = (side * Math.PI) / 2;
  const c = Math.cos(yaw),
    s = Math.sin(yaw),
    d = edge + depth;
  return [c * x - s * d, -s * x - c * d, yaw];
}

export function frontage(edge: number) {
  const sites: Record<Wing, Site[]> = { Seminar: [], Landing: [], Bay: [] };
  for (const sign of [-1, 1]) {
    sites.Seminar.push(
      locate(0, 76 + sign * 13, edge, 11.5),
      locate(0, 76 + sign * 27, edge, 11.5),
      locate(1, 331 + sign * 13, edge, 11.5),
    );
    for (const gap of [24, 32]) sites.Bay.push(locate(1, 331 + sign * gap, edge, 11.5));
    for (const gap of [4, 12, 20]) sites.Bay.push(locate(0, -135 + sign * gap, edge, 11.5));
  }
  sites.Landing.push(locate(0, 76, edge, 11.5), locate(1, 331, edge, 11.5));
  return sites;
}

// Enclose the complete elevations, including the existing access stairs,
// classroom roofs, the brakes observation tower and two outer floodlights.
export const schoolLots: Lot[] = [
  { side: 0, x: 76, depth: 11.5, half: 34.04, front: 9.34, back: 6.62 },
  { side: 0, x: -135, depth: 11.5, half: 24.04, front: 8.13, back: 6.55 },
  { side: 1, x: 331, depth: 11.5, half: 36.04, front: 9.34, back: 6.62 },
  { side: 0, x: 210, depth: 12, half: 39.03, front: 6.69, back: 13.53 },
  ...[164, 256].map((x) => ({ side: 0, x, depth: 4.6, half: 4.53, front: 2.27, back: 0.67 })),
];
const sizes: Record<Works, [number, number, number]> = {
  Hall: [16.08, 1.35, 18.86],
  Tower: [3.82, 0.8, 0.47],
  Repair: [7.53, 5.65, 5.26],
  Reservoir: [4.15, 4.87, 4.87],
};
export function workshops() {
  const sites: (Lot & { name: Works; height: number })[] = [];
  function put(name: Works, side: number, x: number, depth: number, height = 1) {
    const [half, front, back] = sizes[name];
    sites.push({ name, side, x, depth, height, half, front, back });
  }
  // One service yard behind the wash bays. The workshop stands back
  // from the doors. A through lane separates the tank from the carts.
  put('Repair', 0, -169, 14);
  put('Repair', 0, -185.25, 14);
  put('Reservoir', 0, -181, 32);
  put('Repair', 3, 54, 19);
  for (const [side, x, d, h] of [
    [0, -281, 39, 0.92],
    [0, 318, 52, 0.76],
    [1, 212, 32, 0.86],
    [1, -143, 41, 0.77],
    [2, 68, 48, 0.83],
    [2, 101, 48, 0.83],
    [3, -236, 39, 0.87],
    [3, -201, 41, 0.91],
  ] as const)
    put('Hall', side, x, d, h);
  // Site masts at exits and work bays. Keep the open pad free of uprights.
  for (const [side, locations] of [
    [0, [-232, -104, 25, 132, 307]],
    [1, [-251, -28, 167, 275]],
    [2, [-252, -43, 132, 281]],
    [3, [-274, -145, 31, 149, 300]],
  ] as const)
    for (const x of locations) put('Tower', side, x, 5.3, side === 0 ? 0.94 : 0.86);
  return sites;
}

export const buildings: readonly Lot[] = [...schoolLots, ...workshops()];

export function clearLot(side: number, x: number, d: number, r: number) {
  return buildings.every((b) => {
    if (b.side !== side) return true;
    const along = Math.max(0, Math.abs(x - b.x) - b.half);
    const outward = Math.max(0, b.depth - b.front - d, d - b.depth - b.back);
    return along * along + outward * outward > r * r;
  });
}
