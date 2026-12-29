import * as THREE from 'three';
import { falloff } from './light-pools';
import { sidewalk } from '../shared/street-border';
import { river } from '../shared/venue-media.json';
import type { WorldLayout } from '../shared/world-layout';
import type { Span } from '../shared/river-span';
import { yardPaint, yardSurface, shoulder } from './training-yard';
import { occupied } from './skills-centre';
import { padMaterial } from './skills-surfaces';
import { loadRange, yardMarkers } from './braking-range';
import { modules } from './venue-kit';
import { MeshBatch, type Disposable } from './mesh-batch';
import { crossing } from './city-skyline';
import { SeededRng } from '../shared/math';

const pieces = [
  'Pier',
  'Side',
  'Cross',
  'Vault',
  'Lamp',
  'Lens',
  'Cone',
  'Hall',
  'Fence',
  'Tower',
  'Stack',
  'Cap',
] as const;
type Piece = (typeof pieces)[number];
type Kit = Record<Piece, THREE.BufferGeometry>;

class Instances {
  private readonly groups = new Map<Piece, THREE.Matrix4[]>();
  private readonly dummy = new THREE.Object3D();
  add(key: Piece, x: number, y: number, z: number, yaw = 0, sx = 1, sy = 1, sz = 1) {
    const list = this.groups.get(key) ?? [];
    this.dummy.position.set(x, y, z);
    this.dummy.rotation.y = yaw;
    this.dummy.scale.set(sx, sy, sz);
    this.dummy.updateMatrix();
    list.push(this.dummy.matrix.clone());
    this.groups.set(key, list);
  }
  install(kit: Kit, scene: THREE.Scene, owned: Disposable[]) {
    const lenses = new THREE.MeshBasicMaterial({ vertexColors: true });
    const iron = new THREE.MeshStandardMaterial({
      vertexColors: true,
      roughness: 0.459,
      metalness: 0.37,
      side: THREE.DoubleSide,
    });
    const buildings = new THREE.MeshStandardMaterial({
      vertexColors: true,
      roughness: 0.73,
      side: THREE.DoubleSide,
    });
    owned.push(lenses, iron, buildings);
    for (const [key, rows] of this.groups) {
      const geo = kit[key].clone();
      const m = new THREE.InstancedMesh(
        geo,
        key === 'Lens'
          ? lenses
          : ['Fence', 'Stack', 'Hall', 'Tower'].includes(key)
            ? buildings
            : iron,
        rows.length,
      );
      for (const [idx, mat] of rows.entries()) m.setMatrixAt(idx, mat);
      m.castShadow = m.receiveShadow = key !== 'Lens';
      m.name = key === 'Cross' ? 'Riveted bay' : key === 'Fence' ? 'Training yard' : 'River ' + key;
      scene.add(m);
      owned.push(geo, m);
    }
    return { lenses, iron };
  }
}

function bridge(deck: Span, places: Instances, backup?: MeshBatch) {
  const { pitch, bays, west, half, z } = deck;
  for (let j = 0; j <= bays; j++) {
    const x = west + j * pitch;
    places.add('Cross', x, 0, z, 0, 1, 1, half / 8.6);
    backup?.box(0x344858, [0.54, 0.74, half * 2], [x, 7.75, z]);
    if (j < bays) places.add('Vault', x + pitch / 2, 0, z, 0, pitch / 11.5, 1, half / 8.6);
    for (const side of [-1, 1]) {
      const bank = z + half * side;
      places.add('Pier', x, 0, bank);
      backup?.box(0x346368, [0.49, 6.92, 0.39], [x, 4.64, bank]);
      if (j < bays) {
        places.add('Side', x + pitch / 2, 0, bank, 0, pitch / 11.5);
        backup?.box(0x475d63, [pitch, 0.51, 0.39], [x + pitch / 2, 7.9, bank]);
      }
      for (const key of ['Lamp', 'Lens'] as const)
        places.add(key, x, 0, bank - 0.92 * side, side > 0 ? 0 : Math.PI);
    }
  }
}

function yards(places: Instances, edge: number, hasLookout: boolean, hasSchool: boolean) {
  const rng = new SeededRng(75211);
  for (let i = 0; i < 4; i++) {
    const angle = (i * Math.PI) / 2,
      c = Math.cos(angle),
      s = Math.sin(angle);
    const site = (name: Piece, x: number, d: number, size = 1) =>
      places.add(name, c * x - s * d, 0, -s * x - c * d, angle, 1, size, 1);
    for (let j = -31; j <= 31; j++) site('Fence', j * 12, edge + 0.32);
    for (let j = -5; j <= 5; j++) {
      const mast = rng.range(0.96, 1.36);
      if (
        (!hasLookout || i !== 0 || (j !== 2 && j !== 3)) &&
        !(hasSchool && occupied(i, j * 71 + 24, 2))
      )
        site('Tower', j * 71 + 24, edge + 4.1, mast);
      const h = rng.range(0.9, 1.57);
      const k = rng.range(394, 421);
      if ((i + j) % 3 !== 1 && !(hasLookout && i === 0 && j === 3)) {
        for (const x of [j * 70 - 16, j * 70 + 16])
          if (!hasSchool || !occupied(i, x, 17)) site('Hall', x, k, h);
      }
    }
    for (let j = -1; j <= 1; j++)
      site('Stack', j * 216 + rng.range(-50, 50), edge + 68, rng.range(1.1, 1.68));
  }
}

function install(
  kit: Kit | undefined,
  range: Awaited<ReturnType<typeof loadRange>> | undefined,
  layout: WorldLayout,
  scene: THREE.Scene,
  owned: Disposable[],
) {
  const places = new Instances();
  const lights = range?.install(layout, scene, owned);
  if (layout.training) {
    if (kit) yards(places, layout.halfExtentM, !!range?.lookout, !!range?.school);
  } else {
    const backup = kit ? undefined : new MeshBatch();
    for (const span of layout.street?.spans ?? []) bridge(span, places, backup);
    if (backup?.vertexCount) {
      const m = new THREE.Mesh(
        backup.build(),
        new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.66 }),
      );
      m.castShadow = m.receiveShadow = true;
      m.name = 'Spare bridge';
      scene.add(m);
      owned.push(m.geometry, m.material);
    }
    const w = layout.waterZones?.[0];
    if (kit && w) {
      const a = crossing(w, layout.halfExtentM);
      for (const sign of [-1, 1])
        for (const side of [-1, 1]) {
          places.add(
            'Cap',
            w.x + sign * a.span,
            a.lampHeight,
            a.z + side * a.offset,
            0,
            1.45,
            1.53,
            1.45,
          );
          places.add('Cap', w.x + sign * 1.75 * a.span, a.lampHeight, a.z + side * a.offset);
        }
    }
  }
  if (!kit) return lights;
  const { lenses, iron } = places.install(kit, scene, owned);
  const cast = layout.street?.spans.length
    ? poolLight(layout.street.spans, scene, owned)
    : undefined;
  return (night: number) => {
    lenses.color.setScalar(0.62 + night * 4.55);
    iron.emissive.setHex(0x254659).multiplyScalar(0.236 * night);
    cast?.(night);
    lights?.(night);
  };
}
export type RiverKit = Awaited<ReturnType<typeof loadRiver>>;
export async function loadRiver(training = false) {
  const [file, range] = await Promise.all([
    modules(river, pieces).catch(() => undefined),
    training ? loadRange().catch(() => undefined) : undefined,
  ]);
  return {
    padMaterial,
    yardPaint,
    yardMarkers,
    yardSurface,
    shoulder,
    dispose() {
      file?.dispose();
      range?.dispose();
    },
    cone: file?.pieces.Cone,
    install: install.bind(undefined, file?.pieces, range),
  };
}

// A pair of lanterns hangs inside each portal. Cut the pool at the
// parapet, keep the ground decal below the car and diffuse the glass.
function poolLight(spans: readonly Span[], scene: THREE.Scene, owned: Disposable[]) {
  const map = falloff(7.7);
  const pool = new THREE.MeshBasicMaterial({
    map,
    color: 0xffac57,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
  });
  const haze = new THREE.SpriteMaterial({
    map,
    color: 0xffbe6d,
    transparent: true,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  });
  const ground = new THREE.PlaneGeometry(11.13, 7.08).rotateX(-Math.PI / 2);
  const apron = new THREE.PlaneGeometry(10.8, 3.61).rotateX(-Math.PI / 2);
  owned.push(map, pool, haze, ground, apron);
  for (const span of spans) {
    for (let j = 0; j <= span.bays; j++) {
      const x = span.west + span.pitch * j;
      for (const s of [-1, 1]) {
        const bank = span.z + span.half * s;
        const light = new THREE.Sprite(haze);
        light.position.set(x, 5.46, bank - s * 0.92);
        light.scale.set(2.58, 2.88, 1);
        const tile = new THREE.Mesh(ground, pool);
        tile.position.set(x, 0.039, bank - 3.57 * s);
        const walk = new THREE.Mesh(apron, pool);
        walk.position.set(x, sidewalk.height + 0.006, bank - 2.04 * s);
        scene.add(light, tile);
        if (span.half < 9) scene.add(walk);
      }
    }
  }
  return (night: number) => {
    pool.opacity = night * 0.259;
    haze.opacity = night * 0.38;
  };
}
