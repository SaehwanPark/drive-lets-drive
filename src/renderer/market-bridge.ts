import type { RoadGraph } from '../shared/road-graph';
import type { WorldLayout, WallDef } from '../shared/world-layout';
import type { Placement } from '../shared/street-border';
import { stationPlan } from './station-plan';
import { StreetParts } from './street-kit';

export const bridgeNames = [
  'Balusters',
  'Standard',
  'Globes',
  'Lantern',
  'Opal',
  'Leaves',
  'Transom',
] as const;
type Piece = (typeof bridgeNames)[number];
type Parts = StreetParts<Piece>;

// Take the actual runs between lamp and junction cuts. A broken light
// must not leave a short replacement stone rail across its opening.
function deckRails(graph: RoadGraph, layout: WorldLayout) {
  const deck = graph.edges.filter(
    (e) => e.district === 'highway' && e.streetName === 'Market St' && e.dirX > 0.999,
  );
  return (
    layout.street?.borders.rails.filter((r) =>
      deck.some(
        (e) =>
          r.centerX >= e.startX &&
          r.centerX < e.startX + e.lengthM &&
          Math.abs(Math.abs(r.centerZ - e.startZ) - e.roadHalfWidthM - 0.55) < 0.001 &&
          Math.abs(r.yawRad - e.yawRad) < 0.001,
      ),
    ) ?? []
  );
}

function railCourse(p: Parts, badges: Placement[], r: WallDef) {
  const { halfLengthZ, centerX, centerZ, halfWidthX, heightM } = r;
  const count = Math.max(2, Math.round((2 * halfLengthZ) / 3.75));
  const pitch = (2 * halfLengthZ) / count;
  const start = centerX - halfLengthZ;
  const side = Math.sign(centerZ);
  for (let i = 0; i < count; i++) {
    const x = start + i * pitch;
    p.add(
      'Balusters',
      [x + pitch * 0.5, 0, centerZ],
      0,
      [pitch / 3.75, heightM / 1.08, halfWidthX / 0.225],
      i % 3 === 0 ? 0xfff8f0 : 0xffffff,
    );
    if (i % 2)
      badges.push({
        center: [x, 0.758, centerZ - side * 0.209],
        size: [0.021, 0.092, 0.238],
        yaw: r.yawRad,
        color: 0xffc34f,
      });
    if (i === 3 || i === count - 3)
      for (const key of ['Standard', 'Globes'] as const) p.add(key, [x, heightM, centerZ], 0);
  }
}

function markers(p: Parts, wall: WallDef) {
  const step = (wall.halfLengthZ * 2) / 3;
  for (const i of [-1, 0, 1]) {
    for (const key of ['Lantern', 'Opal'] as const)
      p.add(key, [wall.centerX + i * step, wall.heightM, wall.centerZ], 0, [1, 0.86, 0.5]);
  }
}

function entrance(p: Parts, layout: WorldLayout) {
  const lm = layout.landmarks?.find((l) => l.kind === 'station_30th');
  if (!lm) return;
  const { underside, setback, columns, foot, pitch, glass } = stationPlan;
  for (const side of [-1, 1]) {
    const yaw = (side * Math.PI) / 2;
    const x = lm.x + side * lm.halfWidthX;
    for (const at of columns)
      p.add('Leaves', [x - side * setback, underside - 1.319, lm.z - side * at], yaw);
    for (let i = -2; i <= 2; i++)
      for (let j = -1; j <= 1; j++)
        p.add(
          'Transom',
          [x - side * (glass - 0.195), foot + 1.015, lm.z - side * (i * pitch + (j * pitch) / 3)],
          yaw,
          [1.144, 1.139, 1],
        );
  }
}

export type MarketBridge = ReturnType<typeof marketBridge>;
export function marketBridge(graph: RoadGraph, layout: WorldLayout) {
  const rails = deckRails(graph, layout);
  const quay =
    layout.street?.rivers[0]?.walls.filter(
      (w) => Math.abs(w.centerZ) < 19 && Math.abs(Math.cos(w.yawRad)) < 0.001 && w.halfLengthZ > 30,
    ) ?? [];
  const fittings = new StreetParts<Piece>();
  const badges: Placement[] = [];
  for (const r of rails) railCourse(fittings, badges, r);
  for (const w of quay) markers(fittings, w);
  entrance(fittings, layout);
  // Swap solid infill for turned stone and put the reflectors on the
  // new piers. Leave kerbs, raised walks and all other roads alone.
  function substitute(entries: readonly Placement[]) {
    const keep = entries.filter((e) => {
      const [x, , z] = e.center;
      const slab = e.size[0] === 0.45 && (e.size[1] === 1 || e.size[1] === 0.08);
      const marker = e.color === 0xffc34f && e.size[0] === 0.032;
      if (!slab && !marker) return true;
      return !rails.some(
        (r) =>
          Math.abs(r.centerZ - z) <= r.halfWidthX &&
          Math.abs(x - r.centerX) < r.halfLengthZ &&
          Math.abs(e.yaw - r.yawRad) < 0.001,
      );
    });
    return [...keep, ...badges];
  }
  return { rails, quay, fittings, substitute };
}
