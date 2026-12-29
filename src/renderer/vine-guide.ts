import * as T from 'three';
import type { RoadGraph } from '../shared/road-graph';
import type { WallDef } from '../shared/world-layout';
import { MeshBatch, type Disposable } from './mesh-batch';
import { streetRanges, type StreetRange } from './street-range';
import { createCanvas } from './textures';

const locations = [
  { approach: 'ns_0_3_0_r', distance: 58, first: true },
  { approach: 'i676_ramp_w_0_f', distance: 135, first: false },
] as const;
const width = 7.68,
  height = 2.56,
  bottom = 5.56;

// A stanchion rests on a solid length of rail, clear of all openings.
// Only the northbound/eastbound approach sees the lettering.
export function guideSites(graph: RoadGraph, rails: readonly WallDef[]) {
  return locations.flatMap(({ approach, distance, first }) => {
    const e = graph.edges.find((road) => road.id === approach);
    if (!e || e.lengthM <= distance) return [];
    const x = e.startX + distance * e.dirX;
    const z = e.startZ + distance * e.dirZ;
    const half = e.roadHalfWidthM + 0.55;
    const footing = (side: number) => {
      return rails.find((r) => {
        const dx = x + e.rightX * half * side - r.centerX;
        const dz = z + e.rightZ * half * side - r.centerZ;
        return (
          Math.abs(dx * Math.cos(r.yawRad) - dz * Math.sin(r.yawRad)) + 0.18 < r.halfWidthX &&
          Math.abs(dx * Math.sin(r.yawRad) + dz * Math.cos(r.yawRad)) + 0.21 < r.halfLengthZ
        );
      });
    };
    const left = footing(-1);
    const right = footing(1);
    if (!left || !right) return [];
    return [{ x, z, half, yaw: e.yawRad, first, offset: first ? 3.93 : 0.65, left, right }];
  });
}
type Site = ReturnType<typeof guideSites>[number];

function truss({ half, left, right, offset }: Site) {
  const frame = new MeshBatch();
  const y = bottom + height * 0.5;
  for (const side of [-1, 1]) {
    const base = (side < 0 ? left : right).heightM;
    const x = half * side;
    frame.box(0x6f797a, [0.36, 0.12, 0.42], [x, base + 0.06, 0]);
    frame.box(0xb7bbba, [0.275, y + 0.6 - base, 0.29], [x, (base + y + 0.6) / 2, 0], 0.045);
    frame.box(0x7c827f, [0.325, 0.08, 0.365], [x, y + 0.61, 0]);
    for (const face of [-1, 1]) {
      frame.box(0x969e9f, [half * 2, 0.105, 0.113], [0, y + side * 0.48, face * 0.198]);
    }
  }
  const count = Math.round(half * 1.5);
  const step = (half * 2) / count;
  for (let i = 0; i < count; i++) {
    const brace = new T.BoxGeometry(Math.hypot(step, 0.96), 0.077, 0.079);
    brace.rotateZ(Math.atan2((i % 2 ? -1 : 1) * 0.96, step));
    frame.add(brace.translate(-half + (i + 0.5) * step, y, 0.19), 0x889598);
    frame.box(0x808984, [0.084, 0.082, 0.49], [-half + i * step, y + (i % 2 ? 0.48 : -0.48), 0]);
  }
  for (let i = -3; i <= 3; i++) {
    frame.box(0x747f82, [0.065, height - 0.094, 0.124], [offset + i * 1.17, y, 0.308]);
  }
  frame.box(0xb2bbba, [width, height, 0.068], [offset, y, 0.398]);
  return frame.build();
}

function board(first: boolean) {
  const { canvas, ctx } = createCanvas(1152);
  canvas.height = 384;
  const base = ctx.createLinearGradient(0, 0, 0, 384);
  base.addColorStop(0, '#06563f');
  base.addColorStop(0.65, '#00694d');
  base.addColorStop(1, '#00593e');
  ctx.fillStyle = base;
  ctx.fillRect(0, 0, 1152, 384);
  ctx.strokeStyle = ctx.fillStyle = '#fbfcef';
  ctx.lineWidth = 9;
  ctx.beginPath();
  ctx.roundRect(16, 16, 1120, 352, 26);
  ctx.stroke();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  const label = (name: string, x: number, y: number, size: number, max: number) => {
    ctx.font = 'bold ' + size + 'px Arial, sans-serif';
    ctx.fillText(name, x, y, max);
  };
  const arrow = (x: number, y: number, angle: number) => {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(angle);
    ctx.fill(new Path2D('M-16 64 H16 V-6 L55 8 V-18 L0 -75 L-55 -18 V8 L-16 -6 Z'));
    ctx.restore();
  };
  if (first) {
    ctx.fillRect(572, 16, 8, 352);
    label('30th St', 294, 114, 119, 448);
    label('I-676', 856, 114, 136, 466);
    arrow(294, 268, 0);
    arrow(856, 268, Math.PI / 5);
  } else {
    label('I-676', 234, 109, 124, 332);
    label('Vine St Expy', 749, 109, 107, 656);
    label('WEST', 350, 270, 92, 273);
    label('EAST', 804, 270, 92, 273);
    arrow(124, 263, -Math.PI / 2);
    arrow(1028, 263, Math.PI / 2);
  }
  const map = new T.CanvasTexture(canvas);
  map.colorSpace = T.SRGBColorSpace;
  map.anisotropy = 4;
  return map;
}

export function vineGuide(
  graph: RoadGraph,
  rails: readonly WallDef[],
  group: T.Group,
  range: StreetRange,
  owned: Disposable[],
) {
  for (const site of guideSites(graph, rails)) {
    const metal = range.surface(streetRanges.signal, {
      vertexColors: true,
      roughness: 0.61,
      metalness: 0.25,
    });
    const map = board(site.first);
    const sheet = range.surface(streetRanges.signal, {
      map,
      roughness: 0.8,
      emissiveMap: map,
      emissive: 0x8a968d,
    });
    const back = new T.Mesh(truss(site), metal);
    back.position.set(site.x, 0, site.z);
    back.rotation.y = site.yaw;
    back.castShadow = back.receiveShadow = true;
    const face = new T.Mesh(new T.PlaneGeometry(width, height), sheet);
    face.position.set(site.offset, bottom + height / 2, 0.437);
    back.add(face);
    group.add(back);
    owned.push(metal, sheet, back.geometry, face.geometry, map);
  }
}
