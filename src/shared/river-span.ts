import type { RoadGraph } from './road-graph';
import type { WallDef } from './world-layout';
import { clamp01 } from './math';

export interface Span {
  readonly west: number;
  readonly east: number;
  readonly z: number;
  readonly half: number;
  readonly bays: number;
  readonly pitch: number;
}

// Keep both rows of supports over the actual masonry. At Vine, the
// diagonal on-ramp cuts the south wall and must remain open to traffic.
export function trussSpans(graph: RoadGraph, walls: readonly WallDef[]) {
  const out: Span[] = [];
  for (const id of ['ew_0_3_0_f', 'ew_0_2_1_f']) {
    const road = graph.edges.find((e) => e.id === id);
    if (!road || road.dirX !== 1) continue;
    const z = road.startZ,
      half = road.roadHalfWidthM + (road.district === 'highway' ? 8 : 4);
    const bank = (s: number) =>
      walls.filter(
        (w) => Math.abs(w.centerZ - z - half * s) < 0.01 && Math.abs(Math.cos(w.yawRad)) < 1e-6,
      );
    for (const left of bank(-1))
      for (const right of bank(1)) {
        const a = Math.max(left.centerX - left.halfLengthZ, right.centerX - right.halfLengthZ);
        const east =
          Math.min(left.centerX + left.halfLengthZ, right.centerX + right.halfLengthZ) - 0.45;
        const run = east - a - 0.45;
        if (run < 27) continue;
        const bays = Math.round(run / 11.5);
        const pitch = Math.min(run / bays, 11.5);
        out.push({ west: east - bays * pitch, east, z, half, bays, pitch });
      }
  }
  return out;
}

export function deckCover(span: Span, x: number, z: number) {
  return (
    clamp01(Math.min(x - span.west, span.east - x) * 0.29 + 0.5) *
    clamp01((span.half - Math.abs(z - span.z)) * 0.54 + 0.5)
  );
}
