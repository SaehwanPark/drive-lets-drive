import type { RoadGraph } from '../shared/road-graph';
import { elevation, windowCount, type BlockDesign } from './block-design';

// Resolve the two real street fronts once, independently of the active
// dispatch and the set of buildings streamed around the moving camera.
export function northPlaza(graph: RoadGraph, blocks: readonly BlockDesign[]) {
  const stop = graph.curbAnchors.find((a) => a.id === 'anc_cc_city_hall_n');
  if (!stop) return;
  const street = graph.edges[stop.edgeIndex]!;
  if (street.dirX !== 0 || street.dirZ >= 0) return;
  const z = stop.pos.z;

  function side(sign: number) {
    let nearest = -1;
    let distance = street.lengthM / 2;
    for (const [i, b] of blocks.entries()) {
      if (b.yawRad || Math.abs(b.centerZ - z) >= b.halfLengthZ) continue;
      const gap = sign * (b.centerX - street.startX) - b.halfWidthX;
      if (gap < street.roadHalfWidthM || gap >= distance) continue;
      nearest = i;
      distance = gap;
    }
    const wall = blocks[nearest];
    if (!wall) return;
    const { tint, floors, bottom } = elevation(wall, nearest, true);
    const length = wall.halfLengthZ * 2;
    return {
      sign,
      x: wall.centerX - sign * wall.halfWidthX,
      z: wall.centerZ,
      half: wall.halfLengthZ,
      height: wall.heightM,
      tint,
      bays: windowCount(wall, length) / length,
      storeys: floors / (wall.heightM - bottom),
    };
  }

  const west = side(-1);
  const east = side(1);
  if (!west || !east) return;
  return { west, east, start: street.startZ, end: street.endZ };
}

export type NorthPlaza = NonNullable<ReturnType<typeof northPlaza>>;
