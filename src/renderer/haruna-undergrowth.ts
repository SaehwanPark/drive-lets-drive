import * as T from 'three';
import type { Canopy } from './haruna-canopy';
import { MeshLambertNodeMaterial, type Node } from 'three/webgpu';
import {
  normalViewGeometry,
  output,
  max,
  vec4,
  vec3,
  attribute,
  varying,
  positionWorld,
  mix,
  smoothstep as ramp,
  positionView,
  normalWorld,
} from 'three/tsl';
import type { Track } from '../shared/circuit/track';
import { openingEnd } from './haruna-opening';
import { cutFirst, cutLast } from '../shared/haruna-section';
import { SeededRng, smoothstep } from '../shared/math';
import type { Point, Disposable } from './mesh-batch';
import type { Hillside } from './haruna-earth';
import { transform } from './haruna-bank';
import { groundCover } from './haruna-coppice';
import { retaining, signClearance } from './haruna-contours';
import { hasDrain, inset } from './haruna-drain';
import { herb, plants, type Herb } from './haruna-herbs';

export type Furrow = readonly [
  kind: Herb | null,
  base: Point,
  scale: number,
  value: number,
  normal?: T.Vector3,
];
type Clump = { matrix: T.Matrix4; tint: T.Color };

export function undergrowth(
  track: Track,
  hill: Hillside,
  scene: T.Scene,
  resources: Disposable[],
  coping: Point[],
  power: Node<'float'>,
  canopy?: Canopy,
  growth: Furrow[] = [],
) {
  const rng = new SeededRng(188901);
  const clump = new T.Object3D();
  const up = new T.Vector3(0, 1, 0);
  const slope = new T.Quaternion();
  const patch = plants.flatMap((kind) =>
    [0, 1, 2].map((seed) => ({ kind, seed, cells: new Map<number, Clump[]>() })),
  );
  function place(kind: Herb | null, base: Point, scale: number, value: number, normal?: T.Vector3) {
    const [x, y, z] = base;
    const r = scale * rng.range(0.72, 1.16);
    clump.position.set(x, y, z);
    clump.scale.set(r, scale * rng.range(0.71, 1.12), r * rng.range(0.83, 1.14));
    clump.rotation.set(0, rng.range(-Math.PI, Math.PI), 0);
    if (normal) clump.quaternion.premultiply(slope.setFromUnitVectors(up, normal));
    clump.updateMatrix();
    const factor = rng.range(-1, 1);
    const tint = new T.Color(
      1 + 0.23 * factor,
      1 - 0.064 * factor,
      0.92 - 0.21 * factor,
    ).multiplyScalar(value * rng.range(0.63, 1.21));
    const k = Math.floor(x / 47) * 1024 + Math.floor(z / 47);
    const variant = Math.floor(rng.next() * 3);
    // A replaced sample still owns its random draws on the rest of the route.
    if (kind === null) return;
    const { cells } = patch[plants.indexOf(kind) * 3 + variant]!;
    if (!cells.has(k)) cells.set(k, []);
    cells.get(k)!.push({ matrix: clump.matrix.clone(), tint });
  }

  for (let i = cutFirst; i < openingEnd; i++)
    for (const side of [-1, 1]) {
      const at = transform(track, i, side);
      const wall = retaining(i + 0.5, side);
      const coping = inset(i, side);
      const drain = hasDrain(i, side);
      const swale = Math.cos(i * 0.183 + side * 1.81) + Math.sin(i * 0.853 + side * 2.3);
      const spent = Math.sin(i * 0.423 + side * 1.21) + 0.71 * Math.sin(i * 0.217);
      // Leave the slotted drain and covers free. A few short clumps take
      // hold at the seam. Roots on the road follow its actual bank.
      const along = drain ? 4 : 44;
      for (let j = 0; j < along; j++) {
        const s = ((j + rng.next()) * 3) / along;
        const growth = swale + Math.cos(i * 2.77 + s * 0.96 + side);
        if (rng.next() > (drain ? 0.232 : 0.847) + growth * 0.163) continue;
        const gap = drain ? rng.range(-0.698, -0.627) : rng.range(-0.52, 0.314);
        const size = (drain ? 0.22 : 0.76 + 0.147 * growth) * rng.range(0.42, 1.1);
        const base = gap < 0 ? at(gap, 0, s) : at(gap, -0.072, s);
        const cover = canopy && !drain ? groundCover(hill, i + s / 3, gap, base, true) : 1;
        place(
          spent + rng.range(-0.65, 0.96) > 1.05 ? 'straw' : 'sedge',
          base,
          size * cover,
          (0.86 + growth * 0.084) * cover ** 0.4,
        );
      }

      // Successive strips are irregular clusters, with short ground cover
      // growing through the post line and larger leaves behind it.
      const start = drain ? (coping ? 0.91 : 1.19 + 0.44 * wall) : 0.09;
      for (let j = 0; j < 43; j++) {
        const t = rng.next();
        const gap = start + t * t * 6.14;
        const [x, , z] = at(gap, 0, 3 * rng.next());
        const section = i < cutLast ? hill.survey(x, z) : hill.opening(x, z);
        if (!section) continue;
        const { gap: margin, reach, index } = section;
        if (margin < 0.02 || reach <= 0.03) continue;
        const y = hill.ground(x, z);
        const weight = Math.cos(x * 1.3 - z * 0.88) + Math.sin(0.63 * x + 0.83 * z) + swale * 0.46;
        const sun = 0.86 + 0.067 * weight - 0.17 * t;
        if (rng.next() > 0.86 + 0.27 * weight - 0.42 * t) continue;
        const fern = weight > 0.21 && t < 0.81;
        const kind: Herb =
          gap < 0.53
            ? spent > 1
              ? 'straw'
              : 'sedge'
            : fern && rng.next() > 0.47
              ? 'fern'
              : weight > -0.64 || t > 0.55
                ? 'bamboo'
                : 'straw';
        const size =
          (0.58 + 0.19 * weight + 0.34 * smoothstep(0.21, 1.16, gap)) * rng.range(0.63, 1.22);
        if (size <= 0.12) continue;
        const base: Point = [x, y, z];
        const growth = canopy ? groundCover(hill, index, margin, base, !drain) : 1;
        const cover = kind === 'bamboo' ? Math.min(1, growth) : growth;
        hill.foot(x, z, 0.74 * size * cover);
        place(kind, base, size * cover * signClearance(index, side, gap), sun);
      }
    }
  for (const p of coping) {
    const kind = rng.next() < 0.15 ? 'fern' : rng.next() < 0.17 ? 'straw' : 'sedge';
    const next = hill.opening(p[0], p[2]);
    const { index, gap } = next && next.gap < next.outskirts - 4 ? next : hill.survey(p[0], p[2]);
    const cover = canopy ? groundCover(hill, index, gap, p) : 1;
    place(kind, p, rng.range(0.29, 0.72) * cover, rng.range(0.53, 0.91));
  }
  for (const clump of growth) place(...clump);
  const mat = blades(power, 5.2, canopy);
  resources.push(mat);
  for (const [j, { kind, cells, seed }] of patch.entries()) {
    const geometry = herb(kind, 25101 + 43 * j + seed);
    resources.push(geometry);
    for (const group of cells.values()) {
      const mesh = new T.InstancedMesh(geometry, mat, group.length);
      mesh.name = 'Haruna undergrowth ' + kind;
      mesh.castShadow = mesh.receiveShadow = true;
      for (const [i, { matrix, tint }] of group.entries()) {
        mesh.setMatrixAt(i, matrix);
        mesh.setColorAt(i, tint);
      }
      scene.add(mesh);
      resources.push(mesh);
    }
  }
}

// Ground cover is a thicket of narrow, translucent blades. The lamp
// grazes it under the beam at the height of the rail. Return less of
// the incident light to the viewer as the lit leaves overlap.
export function blades(power: Node<'float'>, density: number, canopy?: Canopy) {
  const mat = new MeshLambertNodeMaterial({ vertexColors: true, side: T.DoubleSide });
  mat.normalNode = normalViewGeometry;
  const flux = max(output.r, max(output.g, output.b));
  if (canopy) {
    // An isolated blade can cover a sample without covering the pixel
    // centre. Interpolate pigment and shadow at a covered point to avoid
    // extrapolating the dark base past the bright tip (or vice versa).
    mat.vertexColors = false;
    const pigment = varying(attribute('color', 'vec3')).setInterpolation('perspective', 'centroid');
    mat.receivedShadowPositionNode = varying(positionWorld).setInterpolation(
      'perspective',
      'centroid',
    );
    const far = ramp(3, 22, positionView.length());
    const tuft = ramp(-0.23, 0.95, normalWorld.y);
    const hue = mix(vec3(0.57, 0.72, 0.76), vec3(0.93, 0.97, 0.85), tuft.mul(canopy.sky));
    canopy.shade(mat, pigment.mul(hue));
    // Fine blade tips stop glittering as individual fibres merge with the
    // mass of the clump. Retain the headlamp's separate grazing response.
    const peak = flux.mul(far.mul(1.54).add(0.74)).mul(canopy.night.oneMinus());
    mat.outputNode = vec4(output.rgb.div(peak.add(flux.mul(power).mul(density)).add(1)), output.a);
    return mat;
  }
  const escape = flux.mul(power).mul(density).add(1);
  mat.outputNode = vec4(output.rgb.div(escape), output.a);
  return mat;
}
