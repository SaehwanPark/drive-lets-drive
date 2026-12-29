import { MeshStandardNodeMaterial } from 'three/webgpu';
import { attribute, positionWorld, texture, vec3 } from 'three/tsl';
import * as THREE from 'three';
import type { RoadGraph, RoadNode } from '../shared/road-graph';
import { sidewalk, type Placement } from '../shared/street-border';
import type { CurbDef } from '../shared/world-layout';
import { plinth } from './block-design';
import { MeshBatch, type Disposable, type Point } from './mesh-batch';
import type { Night } from './shop-glass';
import { type StreetRange, streetRanges } from './street-range';

// The two bearings of a corner are measured from the same signal.
// Across goes from the traffic side of the kerb to the shop. Along
// increases away from the intersection on both sides of the street.
function leg(
  node: RoadNode,
  sx: number,
  sz: number,
  transverse: boolean,
  curbs: readonly CurbDef[],
) {
  const offset = (x: number, z: number) => {
    const u = sx * (x - node.x),
      v = sz * (z - node.z);
    return transverse ? ([v, u] as const) : ([u, v] as const);
  };
  for (const c of curbs) {
    if (Math.abs(Math.cos(c.yawRad)) < 0.999 && !transverse) continue;
    if (Math.abs(Math.sin(c.yawRad)) < 0.999 && transverse) continue;
    const [centre, mid] = offset(c.centerX, c.centerZ);
    const start = mid - c.halfLengthZ;
    if (centre < 0 || centre > 12 || start < 0 || start > 15) continue;
    const kerb = centre - c.halfWidthX;
    const width = 2 * c.halfWidthX;
    const back = kerb + width + sidewalk.width;
    const point = (u: number, y: number, v: number): Point => [
      node.x + sx * (transverse ? v : u),
      y,
      node.z + sz * (transverse ? u : v),
    ];
    const flip = transverse ? sx * sz > 0 : sx * sz < 0;
    return {
      kerb,
      width,
      back,
      start,
      height: c.heightM,
      end: mid + c.halfLengthZ,
      point,
      offset,
      flip,
    };
  }
}

type Leg = NonNullable<ReturnType<typeof leg>>;

function courses(batch: MeshBatch, leg: Leg) {
  const { point, flip } = leg;
  return (
    color: number,
    x0: number,
    y0: number,
    x1: number,
    y1: number,
    from: number,
    to: number,
  ) => {
    const a = flip ? to : from,
      b = flip ? from : to;
    batch.quad(color, point(x0, y0, a), point(x0, y0, b), point(x1, y1, b), point(x1, y1, a));
  };
}

function kerbstones(batch: MeshBatch, leg: Leg, from: number, to: number, drain: boolean) {
  const { kerb: x, width, height: h, point, flip } = leg;
  const strip = courses(batch, leg);
  const palette = [0xafa99c, 0xc9c1b2, 0xb9b3a6, 0xc3bcae, 0xb1ada6];
  const length = (to - from) / 3;
  // Square end faces and a small, continuous arris inside the original
  // tyre-support envelope. The black openings are iron inserts in the face.
  for (let i = 0; i < 3; i++) {
    const a = from + length * i,
      b = from + length * (i + 1);
    const stone = palette[(i + Math.floor(from)) % palette.length]!;
    const slot = drain && i === 1;
    strip(0x665c51, x, 0, x, 0.047, a, b);
    strip(slot ? 0x302f2d : stone, x, 0.047, x, h - 0.032, a, b - 0.018);
    strip(0x625e59, x, 0.047, x, h - 0.032, b - 0.018, b);
    strip(slot ? 0x534e47 : 0xe1d8c4, x, h - 0.032, x + 0.027, h, a, b);
    strip(slot ? 0x655d51 : stone, x + 0.027, h, x + width, h, a, b - 0.018);
    strip(0x726e68, x + 0.027, h, x + width, h, b - 0.018, b);
    strip(0x756e67, x + width, h, x + width, 0, a, b);
    if (slot) {
      // Recessed slots along the top catch the ambient sky two ways.
      for (let j = 1; j < 18; j++) {
        const v = a + (length * j) / 18;
        strip(0x25282a, x + 0.052, h + 0.001, x + width - 0.03, h + 0.001, v - 0.026, v + 0.026);
      }
    }
  }
  for (const v of [from, to]) {
    const forward = (v === from) !== flip;
    const a = forward ? x + width : x,
      b = forward ? x : x + width;
    batch.quad(
      0x938c7f,
      point(a, 0, v),
      point(b, 0, v),
      point(b, h - 0.016, v),
      point(a, h - 0.016, v),
    );
  }
}

function threshold(batch: MeshBatch, leg: Leg) {
  const strip = courses(batch, leg);
  const x = leg.kerb + leg.width + 0.227,
    y = sidewalk.height + 0.002;
  const start = leg.start + 0.363;
  strip(0x6b5145, x, y, x + 2.54, y, start, start + 0.773);
  // Two short fields of cast studs, set clear of the mast foot.
  for (let i = 0; i < 4; i++) {
    const u = x + 0.018 + i * 0.63;
    strip(
      i === 1 ? 0xaf704f : 0xb98158,
      u,
      y + 0.0015,
      u + 0.607,
      y + 0.0015,
      start + 0.024,
      start + 0.744,
    );
    for (let j = 0; j < 6; j++)
      for (let k = 0; k < 7; k++) {
        const cell = u + 0.03 + j * 0.1,
          v = start + 0.055 + k * 0.1;
        strip(0xd0a07c, cell, y + 0.0034, cell + 0.048, y + 0.0034, v, v + 0.046);
      }
  }
}

// Recessed grey granite bands turn into the stone apron. Leave the
// setback around the actual junction clear for crossing, turning and light.
function setts(batch: MeshBatch, leg: Leg, start: number, end: number, wall: number) {
  const strip = courses(batch, leg);
  const from = leg.back + 0.018,
    to = wall - plinth.depth;
  if (to - from < 1 || end <= start) return;
  const palette = [0x8f8b82, 0x9d9b92, 0x99968e, 0x928f89, 0xa7a399, 0x98948a];
  const rows = Math.round((to - from) / 1.25);
  const count = Math.ceil((end - start) / 1.91);
  const step = (end - start) / count;
  for (let row = 0; row < rows; row++) {
    const x = from + ((to - from) * row) / rows;
    const next = from + ((to - from) * (row + 1)) / rows;
    for (let i = 0; i < count; i++) {
      const a = start + i * step;
      const tint = palette[(i * 7 + row * 13 + i * row) % palette.length]!;
      const border = row === 0 || row === rows - 1;
      strip(border ? 0x605e5c : tint, x, 0.003, next - 0.021, 0.003, a, a + step - 0.022);
      if (border) {
        const curb = row === 0 ? next - 0.234 : x + 0.122;
        strip(0xbcb3a1, curb, 0.0047, curb + 0.102, 0.0047, a, a + step - 0.022);
      }
    }
  }
}

export function cornerPaving(
  graph: RoadGraph,
  curbs: readonly CurbDef[],
  props: readonly Placement[],
) {
  const batch = new MeshBatch();
  const replaced = new Set<Placement>();
  const faces = graph.buildings.filter((b) => b.frontage && !b.yawRad);
  for (const node of graph.nodes) {
    if (!node.hasSignal) continue;
    const near = faces.filter(
      (b) =>
        Math.abs(b.centerX - node.x) - b.halfWidthX < 24 &&
        Math.abs(b.centerZ - node.z) - b.halfLengthZ < 24,
    );
    if (near.length !== 4) continue;
    for (const b of near) {
      const sx = Math.sign(b.centerX - node.x),
        sz = Math.sign(b.centerZ - node.z);
      const north = leg(node, sx, sz, false, curbs),
        east = leg(node, sx, sz, true, curbs);
      if (!north || !east) continue;
      const dx = Math.abs(b.centerX - node.x),
        dz = Math.abs(b.centerZ - node.z);
      for (const side of [north, east]) {
        const last = Math.min(side.end, side === north ? dz + b.halfLengthZ + plinth.depth : dx);
        for (const p of props) {
          if (
            Math.abs(p.size[1] - side.height) > 0.0001 ||
            Math.abs(p.size[0] - side.width) > 0.0001
          )
            continue;
          const [u, v] = side.offset(p.center[0], p.center[2]);
          if (Math.abs(u - side.kerb - side.width / 2) > 0.001 || v < side.start || v > last)
            continue;
          const drain = Math.floor((v - side.start) / p.size[2]) % 5 === 1;
          kerbstones(batch, side, v - p.size[2] / 2, v + p.size[2] / 2, drain);
          replaced.add(p);
        }
        threshold(batch, side);
      }
      const wallX = dx - b.halfWidthX,
        wallZ = dz - b.halfLengthZ;
      setts(batch, north, east.back + 0.018, dz + b.halfLengthZ + plinth.depth, wallX);
      setts(batch, east, wallX - plinth.depth, dx, wallZ);
      // A curved band turns behind the two open sidewalk ends. It lies
      // entirely on the apron, outside both straight physical kerbs.
      const radius = Math.max(1.4, north.start - east.back);
      const corner = (i: number, r: number) => {
        const theta = (i * Math.PI) / 32;
        return north.point(
          north.back + radius + 0.18 - r * Math.cos(theta),
          0.0056,
          east.back + radius + 0.18 - r * Math.sin(theta),
        );
      };
      for (let i = 0; i < 16; i++) {
        const a = north.flip ? i + 1 : i,
          b = north.flip ? i : i + 1;
        batch.quad(
          i % 3 === 1 ? 0xb4a794 : 0x796e61,
          corner(a, radius),
          corner(b, radius),
          corner(b, radius + 0.155),
          corner(a, radius + 0.155),
        );
      }
    }
  }
  return { batch, props: props.filter((p) => !replaced.has(p)) };
}

export function installPaving(
  batch: MeshBatch,
  group: THREE.Group,
  resources: Disposable[],
  range: StreetRange,
  grain: THREE.DataTexture | null,
  night: Night,
) {
  if (!batch.vertexCount) return;
  const material = range.surface(streetRanges.paving, { vertexColors: true, roughness: 0.835 });
  if (grain && night && material instanceof MeshStandardNodeMaterial) {
    material.vertexColors = false;
    const tone = attribute('color', 'vec3');
    const grit = texture(grain, positionWorld.xz.mul(0.152)).r;
    const weather = texture(grain, positionWorld.xz.mul(0.0281)).b;
    material.colorNode = tone.mul(grit.mul(0.37).add(weather.mul(0.28)).add(0.686));
    // The sky-facing arris receives a cool bounce independently of
    // display-window lamps and the traffic signal cycle.
    const sky = positionWorld.y.sub(sidewalk.height).mul(22).clamp();
    material.emissiveNode = tone
      .mul(sky)
      .mul(night)
      .mul(vec3(0.051, 0.067, 0.093));
  }
  const mesh = new THREE.Mesh(batch.build(), material);
  mesh.name = 'Dressed street corners';
  mesh.receiveShadow = true;
  group.add(mesh);
  resources.push(mesh.geometry, material);
}
