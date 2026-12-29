import * as T from 'three';
import { MeshLambertNodeMaterial } from 'three/webgpu';
import { normalViewGeometry } from 'three/tsl';
import type { Track } from '../shared/circuit/track';
import type { grove } from './circuit-grove';
import type { Disposable } from './mesh-batch';
import type { linePoles } from './haruna-feeders';
import type { Hillside } from './haruna-earth';
import { seatRoots } from './haruna-roots';
import { woodland } from './haruna-woodland';
import type { Tree } from './haruna-coppice';
import { opaqueCoverage } from './foliage';
import { mineral } from './haruna-mineral';
import { leafTexture } from './haruna-leaf';
import { interception } from './haruna-skylight';
import type { Canopy } from './haruna-canopy';

export const forestParts = Array.from(
  { length: 17 },
  (_, i) => [`Wood${i}`, `Leaf${i}`] as const,
).flat();
export type GroveKit = Record<(typeof forestParts)[number], T.BufferGeometry>;

type Group = { matrix: T.Matrix4; wood: T.Color; leaf: T.Color };

// Shrubs have an extra bank of rounder, thicker leaves. Only the
// instance kit owns the modified UVs. Shared decoded geometry stays intact.
function foliage(geometry: T.BufferGeometry, index: number, resources: Disposable[]) {
  if (index < 14) return geometry;
  const geo = geometry.clone();
  const uv = geo.getAttribute('uv');
  for (let j = 0; j < uv.count; j++) {
    const v = uv.getY(j);
    uv.setY(j, 0.75 + (v % 0.25));
  }
  resources.push(geo);
  return geo;
}

export function plantForest(
  kit: GroveKit,
  track: Track,
  hill: Hillside,
  poles: ReturnType<typeof linePoles>,
  scene: T.Scene,
  resources: Disposable[],
  outside: Tree[],
  canopy?: Canopy,
) {
  const crowns: ReturnType<typeof grove> = {
    beech: [],
    fir: [],
    birch: [],
    spruce: [],
    hazel: [],
    scree: [],
    bracken: [],
  };
  const tree = new T.Object3D();
  const bins = Array.from({ length: 17 }, () => new Map<number, Group[]>());
  const local = woodland(
    hill,
    poles.filter((p) => p.local),
    track,
    !!canopy,
  );
  for (const { x, y, z, yaw, form, light, warm, wide, tall, deep, gold = 0 } of local.concat(
    outside,
  )) {
    const shrub = form >= 14,
      tallTree = form < 10;
    const fir = tallTree && form >= 6;
    hill.foot(x, z, (shrub ? 0.82 : tallTree ? 2.32 : 1.24) * wide);
    tree.position.set(x, y, z);
    tree.rotation.set(0, yaw, 0);
    tree.scale.set(wide, tall, deep);
    tree.updateMatrix();
    const leaf = new T.Color().setRGB(
      ((fir ? 1.16 : 0.978) + 0.118 * warm) * light,
      (fir ? 0.755 : 0.844) * light,
      ((fir ? 1.28 : 1.36) - 0.135 * warm) * light,
    );
    leaf.r *= 1 + 3.21 * gold;
    leaf.g *= 1 - 0.64 * gold * gold;
    leaf.b *= 1 - 0.79 * gold;
    const wood = new T.Color()
      .setRGB(1.13 + 0.12 * warm, 1.08, 1.06 - 0.06 * warm)
      .multiplyScalar(0.64 + 0.39 * light);
    const k = Math.floor(x / 64) * 1024 + Math.floor(z / 64);
    const group = bins[form]!;
    if (!group.has(k)) group.set(k, []);
    group.get(k)!.push({ matrix: tree.matrix.clone(), wood, leaf });

    // The reflection field uses physical extents, not a second rendered
    // copy of the trunk. Include the graded base height on both arms.
    const h = (shrub ? 1.84 : tallTree ? (fir ? 18.94 : 17.17) : 7.14) * tall;
    const w = (shrub ? 2.74 : tallTree ? (fir ? 10.86 : 13.62) : 6.34) * (wide + deep) * 0.5;
    crowns[shrub ? 'hazel' : fir ? 'fir' : tallTree ? 'beech' : 'birch'].push({
      center: [x, y, z],
      size: [w, h, w],
      yaw,
      color: leaf.getHex(),
    });
  }

  const grain = mineral(resources, 'bark');
  const timber = {
    vertexColors: true,
    map: grain,
    bumpMap: grain,
    bumpScale: 0.008,
    roughness: 0.92,
  };
  const bark = canopy?.bole(timber) ?? new T.MeshStandardMaterial(timber);
  const foliageMap = leafTexture();
  const leaves = new MeshLambertNodeMaterial({
    vertexColors: true,
    side: T.DoubleSide,
    map: foliageMap,
    alphaTest: 0.263,
  });
  leaves.normalNode = normalViewGeometry;
  canopy?.crown(leaves);
  opaqueCoverage(leaves);
  resources.push(bark, foliageMap, leaves);
  const light = canopy && interception();
  for (const [form, cells] of bins.entries()) {
    const skin = foliage(kit[`Leaf${form}`]!, form, resources);
    const absorb = light?.form(skin);
    const branch = seatRoots(kit[`Wood${form}`]!, form, cells, hill, scene, bark, resources);
    for (const group of cells.values()) {
      if (absorb) for (const item of group) absorb(item.matrix);
      for (const green of [true, false]) {
        const mesh = new T.InstancedMesh(
          green ? skin : branch,
          green ? leaves : bark,
          group.length,
        );
        mesh.name = (green ? 'Haruna foliage ' : 'Haruna wood ') + form;
        mesh.castShadow = mesh.receiveShadow = true;
        for (const [i, { matrix, wood, leaf }] of group.entries()) {
          mesh.setMatrixAt(i, matrix);
          mesh.setColorAt(i, green ? leaf : wood);
        }
        scene.add(mesh);
        resources.push(mesh);
      }
    }
  }
  if (canopy) light?.finish(canopy.map);
  return crowns;
}
