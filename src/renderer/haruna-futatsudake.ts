import * as T from 'three';
import { MeshLambertNodeMaterial } from 'three/webgpu';
import { attribute, positionView, smoothstep as fade } from 'three/tsl';
import { flank } from '../data/generated/haruna-ecotopes.json';
import { SeededRng, smoothstep } from '../shared/math';
import type { Plant } from './circuit-grove';
import { opaqueCoverage } from './foliage';
import { patch } from './haruna-ecotopes';
import type { Disposable } from './mesh-batch';

// The road's 8 m ecology strip ends well short of Futatsudake. Route each
// 16 m cell to its steepest lower neighbour on the surveyed flank only.
// The collar, sinks and flats terminate flow. No inferred channel or fill.
function catchment() {
  const { centimetres, west, north, step } = flank;
  const cols = 1 + (736 - 192) / step;
  const rows = 1 + (1024 - 544) / step;
  const height = Array.from(
    { length: cols * rows },
    (_, k) =>
      centimetres[(544 - north) / step + Math.floor(k / cols)]![(192 - west) / step + (k % cols)]! *
      0.01,
  );
  const cells = new Uint32Array(height.length).fill(1);
  const order = height.map((_, k) => k).sort((a, b) => height[b]! - height[a]!);
  for (const k of order) {
    if (k < cols || k >= height.length - cols || k % cols === 0 || k % cols === cols - 1) continue;
    let to = k,
      steepest = 0;
    for (let i = -1; i <= 1; i++)
      for (let j = -1; j <= 1; j++) {
        if (!i && !j) continue;
        const next = k + i + j * cols;
        const drop = (height[k]! - height[next]!) / Math.hypot(i, j);
        if (drop > steepest) {
          steepest = drop;
          to = next;
        }
      }
    if (to !== k) cells[to] = cells[to]! + cells[k]!;
  }
  return (x: number, z: number) => {
    const k = Math.round((x - 192) / step) + Math.round((z - 544) / step) * cols;
    const east = (height[k + 1]! - height[k - 1]!) / (2 * step);
    const south = (height[k + cols]! - height[k - cols]!) / (2 * step);
    const surround =
      (height[k - 2]! + height[k + 2]! + height[k - 2 * cols]! + height[k + 2 * cols]!) * 0.25;
    const exposed = smoothstep(0, 9, height[k]! - surround);
    const cliff = smoothstep(0.72, 1.35, Math.hypot(east, south));
    const hollow = smoothstep(0, 6, Math.log2(cells[k]!));
    return { east, south, exposed, cliff, hollow };
  };
}

// One crossed copse in ridgeCrown represents several leaders. Their
// distant lobes share that exact buried foot and never exceed its tip.
export function futatsudakeCrowns(trees: readonly Plant[]) {
  const sample = catchment();
  const points: number[] = [],
    colors: number[] = [],
    indices: number[] = [],
    weights: number[] = [];
  for (const {
    center: [x, y, z],
    size: [width, h, depth],
    yaw,
    color,
  } of trees) {
    const edge = Math.min(x - 288, 640 - x, z - 640, 928 - z);
    if (edge <= 0) continue;
    const weight = smoothstep(0, 48 + 16 * patch(x, z, 37), edge);
    const { east, south, exposed, cliff, hollow } = sample(x, z);
    const shelter = 0.14 * hollow - 0.21 * exposed - 0.17 * cliff;
    const spread = 1 + shelter;
    const rng = new SeededRng(Math.round(x * 1000) ^ Math.imul(Math.round(z * 1000), 7919));
    const tint = new T.Color(color);
    const vertex = (dx: number, rise: number, dz: number, light: number) => {
      points.push(x + dx, y + rise * h, z + dz);
      colors.push(tint.r * light, tint.g * light, tint.b * light);
      weights.push(weight);
      return weights.length - 1;
    };
    const foot = vertex(0, 0, 0, 0.12);
    const arms = Math.round(4 + 3 * shelter + rng.range(-0.8, 1.3));
    for (let j = 0; j <= arms; j++) {
      const azimuth = yaw + (j * 2 * Math.PI) / arms + rng.range(-0.32, 0.32);
      const reach = j === 0 ? 0 : rng.range(0.15, 0.25) * spread;
      const dx = width * reach * Math.cos(azimuth);
      const dz = depth * reach * Math.sin(azimuth);
      const radius = width * spread * (j === 0 ? 0.19 : rng.range(0.105, 0.185));
      // Let uphill sprays disappear into the bank, and shade the
      // overlapping skirts rather than darkening the whole mountainside.
      const top = j === 0 ? 1 - 0.09 * exposed : rng.range(0.69, 0.95) + 0.1 * shelter;
      const lit = rng.range(0.89, 1.36) * (1 - 0.25 * hollow);
      const peak = vertex(dx, top, dz, lit);
      const sides = 8;
      for (let i = 0; i < sides; i++) {
        const a = azimuth + ((i + rng.range(-0.24, 0.24)) * 2 * Math.PI) / sides;
        const r = radius * rng.range(0.73, 1.18);
        const u = r * Math.cos(a),
          v = r * Math.sin(a);
        const uphill = smoothstep(-3, 3, east * (dx + u) + south * (dz + v));
        vertex(
          dx + 0.59 * u,
          top - rng.range(0.025, 0.17),
          dz + 0.59 * v,
          lit * rng.range(0.52, 1),
        );
        vertex(dx + u, top - rng.range(0.21, 0.4), dz + v, 0.36 - 0.19 * uphill);
        const b = peak + 1 + i * 2,
          c = peak + 1 + ((i + 1) % sides) * 2;
        indices.push(peak, c, b, b, c, b + 1, c, c + 1, b + 1, foot, b + 1, c + 1);
      }
    }
  }
  const geometry = new T.BufferGeometry();
  geometry.setAttribute('position', new T.Float32BufferAttribute(points, 3));
  geometry.setAttribute('color', new T.Float32BufferAttribute(colors, 3));
  geometry.setAttribute('margin', new T.Float32BufferAttribute(weights, 1));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  return geometry;
}

export function installFutatsudake(
  trees: readonly Plant[],
  scene: T.Scene,
  resources: Disposable[],
) {
  const crowns = futatsudakeCrowns(trees);
  const material = new MeshLambertNodeMaterial({ vertexColors: true });
  // The leaf cards pass alpha 0.33 for the last time near 622 m. Take
  // over with solid foliage coverage before then, fading out inside the
  // sky dome. The ordinary scene fog and depth test still apply.
  const distance = positionView.length();
  const coverage = fade(548, 621, distance)
    .mul(fade(790, 832, distance).oneMinus())
    .mul(attribute('margin', 'float'));
  material.maskNode = coverage.greaterThan(0);
  material.opacityNode = coverage;
  opaqueCoverage(material);
  const mesh = new T.Mesh(crowns, material);
  mesh.name = 'Futatsudake crowns';
  scene.add(mesh);
  resources.push(crowns, material);
}
