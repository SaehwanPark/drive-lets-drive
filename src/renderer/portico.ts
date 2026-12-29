import { eastStair, museumSide, galleryRoof } from './museum';
import * as THREE from 'three';
import type { LandmarkDef } from '../shared/city-pack';
import { MeshBatch, type Point } from './mesh-batch';
import { panels } from './portico-atlas';
import { stationPlan } from './station-plan';
import { stationFront, stationRoof } from './station-front';

type Panel = keyof typeof panels;
type Marks = Map<number, Panel | 'groove'>;
export type Face = ReturnType<typeof elevation>;

// Local x reads left to right from the street. Positive z faces the driver.
function elevation(
  lm: LandmarkDef,
  side: number,
  wall: MeshBatch,
  glow: MeshBatch,
  marks: Marks,
  across = 0,
  back = 0,
) {
  const angle = (side * Math.PI) / 2;
  const c = Math.round(Math.cos(angle)),
    s = Math.round(Math.sin(angle));
  const span = side % 2 ? lm.halfLengthZ : lm.halfWidthX;
  const depth = side % 2 ? lm.halfWidthX : lm.halfLengthZ;
  function pos(x: number, y: number, z: number): Point {
    return [
      c * (x + across) + s * (depth + z - back),
      y,
      c * (depth + z - back) - s * (x + across),
    ];
  }
  function box(
    ink: number,
    w: number,
    h: number,
    d: number,
    x: number,
    y: number,
    z: number,
    batch = wall,
  ) {
    batch.box(ink, side % 2 ? [d, h, w] : [w, h, d], pos(x, y, z));
  }
  function art(tile: Panel, ink: number, w: number, h: number, x: number, y: number, z: number) {
    marks.set(wall.vertexCount, tile);
    const a = x - w / 2,
      b = x + w / 2,
      low = y - h / 2,
      high = y + h / 2;
    wall.quad(ink, pos(a, low, z), pos(b, low, z), pos(b, high, z), pos(a, high, z));
  }
  const station = lm.kind === 'station_30th';
  return {
    pos,
    box,
    art,
    marks,
    angle,
    span,
    wall,
    station,
    glow,
    base: station ? stationPlan.foot : 3.454,
    stone: station ? 0xd3cdc1 : 0xdab07f,
    edge: station ? 0xe4ded3 : 0xf2d499,
    recess: station ? 0x767679 : 0x895939,
  };
}

function column(f: Face, x: number, top: number) {
  const { pos, wall, stone, edge, recess, box, base, station } = f;
  const z = station ? -stationPlan.setback : -1.56,
    radius = station ? 1.036 : 0.813;
  const foot = base + 1.25;
  const height = top - foot - 1.31;
  box(stone, 2.58 * radius, 0.941, 2.58 * radius, x, base + 0.47, z);
  for (const [y, r, h, ink] of [
    [base + 0.928, 1.24, 0.172, recess],
    [base + 1.071, 1.225, 0.242, edge],
    [base + 1.226, 1.116, 0.17, stone],
    [top - 1.346, 1, 0.222, edge],
    [top - 1.143, 1.027, 0.203, recess],
  ] as const)
    wall.add(
      new THREE.CylinderGeometry(radius * r, radius * r, h, 16).translate(...pos(x, y, z)),
      ink,
    );
  const shaft = new THREE.CylinderGeometry(radius * 0.9, radius, height, 32, 1, true);
  const vertices = shaft.getAttribute('position');
  for (let i = 0; i < vertices.count; i++) {
    if ((i % 33) % 2) {
      vertices.setX(i, vertices.getX(i) * 0.944);
      vertices.setZ(i, vertices.getZ(i) * 0.944);
    }
  }
  const fluted = shaft.toNonIndexed();
  const index = shaft.index;
  if (!index) throw Error('Column fluting requires indexed cylinder rings');
  for (let i = 0; i < index.count; i++)
    if ((index.getX(i) % 33) % 2) f.marks.set(wall.vertexCount + i, 'groove');
  fluted.computeVertexNormals();
  wall.add(fluted.translate(...pos(x, foot + height / 2, z)), stone);
  shaft.dispose();
  wall.add(
    new THREE.CylinderGeometry(radius * 1.41, radius, 0.861, 12).translate(
      ...pos(x, top - 0.663, z),
    ),
    edge,
  );
  box(stone, 2.94 * radius, 0.248, 2.93 * radius, x, top - 0.118, z);
  for (const k of [-1, 1]) {
    wall.add(
      new THREE.CylinderGeometry(0.316, 0.316, 0.64, 10)
        .rotateX(Math.PI / 2)
        .rotateY(f.angle)
        .translate(...pos(x + k * radius, top - 0.547, z + radius)),
      stone,
    );
    box(recess, 0.142, 0.375, 0.13, x + k * radius * 0.58, top - 0.652, z + radius * 1.213);
  }
  box(0xffcd85, 1.56 * radius, 0.082, 0.087, x, base + 0.233, z + 1.31 * radius, f.glow);
}

// The texture spans the paving below each entrance.
function apron(f: Face, width: number) {
  const { wall, pos } = f;
  const half = width * 0.75;
  const run = width * 0.337;
  f.marks.set(wall.vertexCount, 'forecourt');
  wall.quad(
    0xffffff,
    pos(-half, 0.009, run),
    pos(half, 0.009, run),
    pos(half, 0.009, 0),
    pos(-half, 0.009, 0),
  );
}
export function portico(lm: LandmarkDef, glow: MeshBatch) {
  const wall = new MeshBatch();
  const marks: Marks = new Map();
  const station = lm.kind === 'station_30th';
  for (let i = 0; i < 4; i++) {
    const f = elevation(lm, i, wall, glow, marks);
    if (!station) {
      apron(f, i === 0 ? 26.91 : 11.46);
      if (i === 0) {
        eastStair(f, (axis, setback) => elevation(lm, 0, wall, glow, marks, axis, setback), column);
        galleryRoof(f);
      } else museumSide(f, i === 2);
      continue;
    }
    stationFront(f);
    apron(f, f.span > 30 ? 24.32 : 11.46);
    if (f.span > 30) for (const x of stationPlan.columns) column(f, x, stationPlan.underside);
  }
  if (station) stationRoof(lm, wall);
  const g = wall.build();
  const p = g.getAttribute('position');
  const uv = new THREE.Float32BufferAttribute(new Float32Array(p.count * 2), 2);
  for (let i = 0; i < p.count; i++) {
    const tile = marks.get(i);
    if (!tile || tile === 'groove') {
      uv.setXY(i, tile ? 0.95 : 0.986, 1 - Math.min(0.973, Math.abs(p.getY(i) - 3.7) / 18 + 0.016));
      continue;
    }
    const [x, y, width, height] = panels[tile];
    for (const [k, corner] of [0, 1, 2, 0, 2, 3].entries()) {
      const right = corner === 1 || corner === 2;
      uv.setXY(
        i + k,
        (x + (right ? width - 3 : 3)) / 2048,
        1 - (y + (corner < 2 ? height - 3 : 3)) / 1024,
      );
    }
    i += 5;
  }
  g.setAttribute('uv', uv);
  return g;
}
