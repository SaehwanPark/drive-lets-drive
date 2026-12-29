import type { RoadGraph } from '../shared/road-graph';
import type { LandmarkDef } from '../shared/city-pack';
import type { WorldLayout } from '../shared/world-layout';
import { landmarkParts } from '../shared/landmark-parts';
import { museumStairs, museumOrders, pedimentRise, cornice } from './museum-plan';
import { StreetParts } from './street-kit';
import type { BufferGeometry } from 'three';
import { sidewalk, type Placement } from '../shared/street-border';

export const fabrics = ['Weave', 'Bands', 'Grid'] as const;
export const parkNames = [
  ...fabrics,
  'Flambeau',
  'Flames',
  'Palmette',
  'Spout',
  'Archivolt',
  'Beads',
] as const;
export type ParkKit = Record<(typeof parkNames)[number], BufferGeometry>;
type Part = Exclude<(typeof parkNames)[number], (typeof fabrics)[number]>;
type Fittings = StreetParts<Part>;

export function sortFlags(graph: RoadGraph, street: NonNullable<WorldLayout['street']>) {
  // Only the diagonal boulevard and the Logan approaches carry the woven panels.
  // Keep every original pole association, including both sides of one-way roads.
  const route = graph.edges.filter((e) => /^(parkway_|logan_)/.test(e.id));
  const ordinary: Placement[] = [];
  const cloth = new Map<(typeof fabrics)[number], Placement[]>(fabrics.map((key) => [key, []]));
  let i = 0;
  for (const flag of street.flags) {
    if (
      !route.some((e) => {
        const x = flag.center[0] - e.startX,
          z = flag.center[2] - e.startZ;
        const along = x * e.dirX + z * e.dirZ;
        return (
          along >= 0 &&
          along <= e.lengthM &&
          Math.abs(Math.abs(x * e.rightX + z * e.rightZ) - e.roadHalfWidthM - sidewalk.poleOffset) <
            0.001
        );
      })
    ) {
      ordinary.push(flag);
      continue;
    }
    const fabric = fabrics[((i % 4 === 3 ? 1 : 0) + i + Math.floor(i / 8)) % 3]!;
    cloth.get(fabric)!.push({ ...flag, color: i % 5 === 2 ? 0xffffdd : 0xffffff });
    i++;
  }
  return { cloth, ordinary };
}

function entrance(parts: Fittings, lm: LandmarkDef) {
  const face = lm.z + lm.halfLengthZ;
  for (const order of museumOrders) {
    const y = order.top + cornice;
    const s = order.axis === 0 ? 1 : 0.684;
    const center = lm.x + order.axis;
    parts.add('Palmette', [center, y + pedimentRise(order.span) + 0.241, face - order.back], 0, [
      s,
      s,
      s,
    ]);
    for (const side of [-1, 1]) {
      const a = s * 0.551;
      parts.add(
        'Palmette',
        [center + side * (order.span - 0.41), y + 0.307, face - order.back],
        0,
        [a, a, a],
      );
    }
  }
  for (const step of museumStairs) {
    if (step.end - step.begin < 1) continue;
    for (const side of [-1, 1]) {
      const x = lm.x + side * (step.width / 2 + 0.4);
      for (const key of ['Flambeau', 'Flames'] as const)
        parts.add(key, [x, step.top + 1.18, face - (step.begin + step.end) / 2], 0);
    }
  }
}

function clubs(parts: Fittings, lm: LandmarkDef) {
  for (const [i, h] of landmarkParts(lm).entries()) {
    const x = lm.x + h.width / 2;
    // The actual stone spring line and 94 px mid-radius in boat-bays.ts.
    const u = h.length / 960,
      v = h.height / 416;
    const sx = (94 * u) / 2.116,
      sy = (94 * v) / 2.116;
    for (const n of [-1, 0, 1]) {
      if (i % 3 === 1 && n) continue;
      const z = lm.z + h.z + n * 286 * u;
      for (const key of ['Archivolt', 'Beads'] as const) {
        const tint = key === 'Beads' ? (i % 2 ? 0xdfecff : 0x85acff) : 0xffffff;
        parts.add(key, [x + 0.009, 140 * v, z], Math.PI / 2, [sx, sy, 1], tint);
      }
    }
  }
}

export const loganRing = 4.21;
export const loganAngles = Array.from({ length: 8 }, (_, i) => (i * Math.PI) / 4);
export function parkFittings(layout: WorldLayout) {
  const parts = new StreetParts<Part>();
  for (const lm of layout.landmarks ?? []) {
    if (lm.kind === 'art_museum') entrance(parts, lm);
    if (lm.kind === 'boathouse_row') clubs(parts, lm);
  }
  const square = layout.parkZones?.find((p) => p.id === 'park_logan');
  if (square)
    for (const yaw of loganAngles) {
      parts.add(
        'Spout',
        [square.x - Math.sin(yaw) * loganRing, 0.026, square.z - Math.cos(yaw) * loganRing],
        yaw,
      );
    }
  return { parts, square };
}
