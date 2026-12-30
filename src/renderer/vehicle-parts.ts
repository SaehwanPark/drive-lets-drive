import * as THREE from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import { nightOptics, type MountainLight } from './haruna-optics';
import { passengerDoor, type PassengerDoor } from './passenger-door';
import { meuspathDriver } from './meuspath-driver';
import { schwedenkreuzDriver } from './schwedenkreuz-driver';
import { schwedenkreuzTrim } from './schwedenkreuz-trim';
import { galgenkopfDriver } from './galgenkopf-driver';
import { galgenkopfTrim } from './galgenkopf-trim';
import { flugplatzDriver } from './flugplatz-driver';
import { flugplatzTrim } from './flugplatz-trim';
import { hoheachtDriver } from './hoheacht-driver';
import { hoheachtTrim } from './hoheacht-trim';
import { finishGt2Carbon } from './gt2-carbon';
import { rearViews } from './skycrest-mirrors';
import { weissachDriver, weissachSpoiler } from './weissach-driver';
import { targaDriver, targaSpoiler } from './targa-driver';
import { gunmaDriver } from './gunma-driver';
import { wolfsburgDriver } from './wolfsburg-driver';
import { motomachiDriver, motomachiSkirt } from './motomachi-driver';
import { silviaDriver } from './silvia-driver';
import { saitamaDriver } from './saitama-driver';
import { tochigiDriver } from './tochigi-driver';
import { lancerDriver } from './lancer-driver';
import { imprezaDriver } from './impreza-driver';
import { truenoDriver } from './trueno-driver';
import { civicDriver } from './civic-driver';
import { skycrestDriver } from './skycrest-driver';
import { skycrestFinish } from './skycrest-finish';
import { vehicleFinish } from './coach-materials';
import { airBrake } from './air-brake';
import type { VehicleSnapshot } from '../shared/types';
import { lampLift } from './lamp-lift';
import type { Cockpit } from './cockpit';
import type { CarId } from '../shared/fleet';
import { mediaFor, readMedia, type VehicleMedia } from '../shared/vehicle-media';
import type { BuiltVehicleMeshes } from './vehicle-rig';
import type { ActiveRenderer } from './create-renderer';
import { decodeMaps, decodeModel, releaseModel, type SurfaceMaps } from './vehicle-decoder';

type Driver = ((inside: boolean, state?: Readonly<VehicleSnapshot>) => void) & {
  observeShift?: (state?: Readonly<VehicleSnapshot>, exposure?: number) => unknown;
};
type Assembly = readonly [string, (cabin: THREE.Object3D, wheel: THREE.Object3D) => Driver];
// Match both the public vehicle and the build tag. The archived pilot
// and the original donor bodies share IDs with their replacements.
const fitted: Partial<Record<CarId, Assembly>> = {
  ff_compact: ['civic-1991', civicDriver],
  ae86: ['trueno-1983', truenoDriver],
  gc8: ['impreza-1999', imprezaDriver],
  evo6: ['lancer-1999', lancerDriver],
  nsx: ['tochigi-1990', tochigiDriver],
  ff_exec: ['saitama-2003', saitamaDriver],
  fr_coupe: ['silvia-1999', silviaDriver],
  fr_grand: ['motomachi-1993', motomachiDriver],
  awd_hatch: ['wolfsburg-2016', wolfsburgDriver],
  awd_rally: ['gunma-2019', gunmaDriver],
  gt2: ['meuspath-2021', meuspathDriver],
  gt3: ['hoheacht-2026', hoheachtDriver],
  idr: ['flugplatz-2019', flugplatzDriver],
  one: ['galgenkopf-2024', galgenkopfDriver],
  evo: ['schwedenkreuz-2018', schwedenkreuzDriver],
  rr_classic: ['weissach-1992', weissachDriver],
  rr_targa: ['targa-2015', targaDriver],
};

// The legacy vehicle owns the contact solver, signal materials and view
// switches. Attach only the replacement surfaces and wheel assemblies.
export function parts(
  root: THREE.Group,
  vehicle: BuiltVehicleMeshes,
  expected: CarId = 'fr_coupe',
  strict = true,
  light?: MountainLight,
  city: boolean | 'bay' = false,
) {
  function node(name: string) {
    const part = root.getObjectByName(name);
    if (!part) throw Error('Missing vehicle part ' + name);
    return part;
  }
  const coupe = node('Coupe');
  if (coupe.userData.model !== expected) throw Error('Wrong vehicle');
  const skycrest = expected === 'r32' && coupe.userData.build === 'skycrest-1989';
  const entry = fitted[expected];
  const makeDriver = entry && entry[0] === coupe.userData.build ? entry[1] : undefined;
  let releaseTwill: (() => void) | undefined;
  const body = node('Body');
  const spoiler =
    makeDriver === weissachDriver
      ? weissachSpoiler(node('Tailplane'))
      : makeDriver === targaDriver
        ? targaSpoiler(node('Tailplane'))
        : undefined;
  const skirt = makeDriver === motomachiDriver ? motomachiSkirt(node('AirDam')) : undefined;
  const lift = lampLift(body, strict && (expected === 'nsx' || expected === 'ae86'));
  const flap = airBrake(body, strict && expected === 'gt3');
  const hasDRS = expected === 'idr' || expected === 'one' || expected === 'evo';
  const drag = hasDRS ? body.getObjectByName('DragPivot') : undefined;
  const vents: THREE.Object3D[] = [];
  if (hasDRS && (strict || drag)) {
    if (!drag?.getObjectByName('MainPlane')) throw Error('Missing DRS linkage');
    if (expected === 'evo') {
      const pin = node('DiffuserPivot');
      if (!pin.getObjectByName('DiffuserEdge')) throw Error('Disconnected front diffuser');
      vents.push(pin);
    }
    if (expected === 'one') {
      for (const side of ['L', 'R']) {
        for (let i = 0; i < 5; i++) {
          const pin = node('Vent' + side + i);
          if (!pin.getObjectByName('Vane' + side + i)) throw Error('Disconnected louvre');
          vents.push(pin);
        }
      }
    }
  }
  const Facestock =
    vehicle.brakeMat instanceof MeshStandardNodeMaterial
      ? MeshStandardNodeMaterial
      : THREE.MeshStandardMaterial;
  const plate = skycrest
    ? new THREE.Mesh(
        vehicle.plateMesh.geometry,
        new Facestock({
          map: vehicle.plateMesh.material.map,
          roughness: 0.442,
          metalness: 0.103,
        }),
      )
    : vehicle.plateMesh.clone();
  const bounds = new THREE.Box3().setFromObject(node('Registration'));
  bounds.getCenter(plate.position);
  plate.position.z = bounds.max.z + 0.001;
  plate.scale.set(
    (bounds.max.x - bounds.min.x) / plate.geometry.parameters.width,
    (bounds.max.y - bounds.min.y) / plate.geometry.parameters.height,
    1,
  );
  // The rear plate follows the 13.2 degree slope of the pressed recess.
  if (skycrest) {
    plate.position.set(0, 0.463 - 0.9963544117647058, 2.2685);
    plate.rotation.x = -Math.atan(0.235);
    plate.scale.set(
      0.323 / plate.geometry.parameters.width,
      0.162 / plate.geometry.parameters.height,
      1,
    );
  }
  const wheels = ['FL', 'FR', 'RL', 'RR'].map((id, i) => {
    const steer = node('Steer_' + id),
      spin = node('Spin_' + id);
    if (spin.parent !== steer) throw Error('Disconnected wheel');
    return { steer, spin, pivot: vehicle.wheelPivots[i]!, base: vehicle.wheelSpinners[i]! };
  });
  const materials = new Map<string, THREE.Material>([
    ['Paint', vehicle.bodyMat],
    ['Glass', vehicle.glassMat],
    ['Stop', vehicle.brakeMat],
    ['Head', vehicle.headMat],
    ['Indicator', vehicle.hazardMat],
    ['Reverse', vehicle.reverseMat],
  ]);
  const borrowed = new Map<THREE.Mesh, THREE.Material>();
  const original = new Map<THREE.Object3D, boolean>();
  let paint: THREE.MeshStandardMaterial | undefined;
  let metal: THREE.MeshStandardMaterial | undefined;
  root.traverse((mesh) => {
    if (!(mesh instanceof THREE.Mesh)) return;
    const material: THREE.Material = mesh.material;
    mesh.castShadow = mesh.receiveShadow = true;
    if (material.name === 'Paint' && material instanceof THREE.MeshStandardMaterial)
      paint = material;
    if (material.name === 'Ground' && material instanceof THREE.MeshStandardMaterial)
      metal = material;
    const live = materials.get(material.name);
    if (live) {
      if (live.vertexColors && !mesh.geometry.hasAttribute('color')) {
        const count = mesh.geometry.getAttribute('position').count;
        mesh.geometry.setAttribute(
          'color',
          new THREE.BufferAttribute(new Float32Array(count * 3).fill(1), 3),
        );
      }
      borrowed.set(mesh, material);
    }
  });
  if (skycrest && !paint) throw Error('Missing body finish');
  if (!metal) throw Error('Missing surface layer');
  const ground: THREE.MeshStandardMaterial = metal;
  let maps: SurfaceMaps | undefined;
  function hide(part: THREE.Object3D) {
    original.set(part, part.visible);
    part.visible = false;
  }
  const cabin = root.getObjectByName('Cabin');
  const parent = cabin?.parent;
  const trim = cabin?.getObjectByName('InnerTrim');
  if (trim) trim.visible = !!makeDriver;
  const wheel = cabin?.getObjectByName('Handwheel');
  const loadPointer = expected === 'fr_coupe' ? cabin?.getObjectByName('LoadPointer') : undefined;
  if (cabin && (!parent || !wheel)) throw Error('Missing driver assembly');
  const drive = skycrest && cabin && wheel ? skycrestDriver(cabin, wheel) : undefined;
  const driver = cabin && wheel ? makeDriver?.(cabin, wheel) : undefined;
  let door: PassengerDoor | undefined;
  let installed: Cockpit | undefined;
  let mirrors: ReturnType<typeof rearViews> | undefined;
  let mirrorLight = 0;
  let optics: ReturnType<typeof nightOptics> | undefined;
  let film: ReturnType<typeof vehicleFinish | typeof skycrestFinish> | undefined;
  function display(inside?: Cockpit) {
    if (!cabin || !wheel || !parent || installed === inside) return;
    if (installed) {
      mirrors?.restore();
      installed.useStock();
      parent.add(cabin);
    }
    if (trim) trim.visible = !!makeDriver || !!inside;
    if (inside) {
      if (skycrest || makeDriver) mirrors ??= rearViews(cabin);
      inside.useModel(cabin, wheel);
    }
    installed = inside;
  }
  function animate(inside?: Cockpit, lights?: boolean, dt = 0, state?: Readonly<VehicleSnapshot>) {
    if (state) flap?.(state, dt);
    skirt?.(state, dt);
    spoiler?.(state, dt);
    // Indicate normalized engine load on the pillar. No pressure estimate
    // is written to suspension or powertrain state.
    if (loadPointer && state)
      loadPointer.rotation.z = 3.92 - Math.max(0, Math.min(1, state.engineLoad)) * 4.7;
    // The active wing follows the existing electric drive, including its
    // brake override. The procedural fallback has its own hidden pivot.
    if (drag && state?.track?.electric) drag.rotation.x = -state.track.electric.wingRad;
    if (state?.track?.hybrid)
      for (let i = 0; i < vents.length; i++) vents[i]!.rotation.x = -state.track.hybrid.ventRad;
    if (lights !== undefined) lift?.(lights, dt);
    display(inside);
    drive?.(!!inside, state, light?.reflection?.amount ?? 0);
    driver?.(!!inside, state);
    for (let i = 0; i < 4; i++) {
      const w = wheels[i]!;
      w.spin.rotation.x = w.base.rotation.x;
    }
    film?.update(!!inside);
  }
  return {
    id: expected,
    observeShift: skirt
      ? (v?: Readonly<VehicleSnapshot>) => {
          if (!v) skirt();
          return driver?.observeShift?.(v);
        }
      : (drive?.observeShift ?? driver?.observeShift),
    get door() {
      return door;
    },
    finish(textures: SurfaceMaps) {
      maps = textures;
      ground.map = textures.grain;
      ground.roughnessMap = textures.finish;
      ground.needsUpdate = true;
    },
    attach() {
      if (expected === 'gt2' && coupe.userData.build === 'meuspath-2021')
        releaseTwill ??= finishGt2Carbon(coupe);
      if (expected === 'gt3' && coupe.userData.build === 'hoheacht-2026')
        releaseTwill ??= hoheachtTrim(coupe);
      if (makeDriver === schwedenkreuzDriver) releaseTwill ??= schwedenkreuzTrim(coupe);
      if (makeDriver === galgenkopfDriver) releaseTwill ??= galgenkopfTrim(coupe);
      if (makeDriver === flugplatzDriver) releaseTwill ??= flugplatzTrim(coupe);
      for (const [mesh, source] of borrowed) mesh.material = materials.get(source.name)!;
      for (const part of vehicle.bodyTiltGroup.children) hide(part);
      body.add(plate);
      vehicle.bodyTiltGroup.add(body);
      for (const { steer, pivot, base } of wheels) {
        hide(base);
        steer.position.set(0, 0, 0);
        // The parent scales the fallback reference tyre; the new axle
        // already has authored dimensions in metres.
        steer.scale.set(1, 1, 1).divide(pivot.scale);
        pivot.add(steer);
      }
      if (cabin) {
        film =
          skycrest && paint
            ? skycrestFinish(
                vehicle,
                body,
                paint,
                plate.material,
                city === 'bay' ? 'bay' : light?.reflection?.optics,
              )
            : vehicleFinish(vehicle, body);
        film.apply();
        if (city) door = passengerDoor(body);
        if (light) optics = nightOptics(vehicle, body, light, skycrest);
      }
      animate();
    },
    animate,
    reflect(renderer: ActiveRenderer, scene: THREE.Scene, view: THREE.PerspectiveCamera) {
      if (installed) mirrors?.render(renderer, scene, view, mirrorLight);
    },
    observe(glow: number) {
      mirrorLight = glow * (light?.reflection?.amount ?? 0);
      film?.illuminate(glow);
      optics?.update(glow);
      return !!optics;
    },
    dispose() {
      skirt?.();
      spoiler?.();
      door?.dispose();
      optics?.dispose();
      display();
      mirrors?.dispose();
      film?.dispose();
      releaseTwill?.();
      for (const [part, visible] of original) part.visible = visible;
      for (const [mesh, source] of borrowed) mesh.material = source;
      plate.removeFromParent();
      if (skycrest) plate.material.dispose();
      coupe.add(body);
      for (const w of wheels) coupe.add(w.steer);
      maps?.grain.dispose();
      maps?.finish.dispose();
      releaseModel(root);
    },
  };
}
export type VehicleParts = ReturnType<typeof parts>;

export async function prepareVehicle(
  media: Pick<VehicleMedia, 'shell' | 'grain' | 'finish'>,
  vehicle: BuiltVehicleMeshes,
  renderer: Pick<ActiveRenderer, 'detectTextures'>,
  signal: AbortSignal,
  id: CarId,
  light?: MountainLight,
  city: boolean | 'bay' = false,
) {
  const [geometry, color, roughness] = await Promise.all([
    readMedia(media.shell, signal),
    readMedia(media.grain, signal),
    readMedia(media.finish, signal),
  ]);
  const root = await decodeModel(geometry);
  try {
    signal.throwIfAborted();
    if (
      media.shell.path !== mediaFor(id)?.shell.path &&
      !root.getObjectByName('Cabin')?.getObjectByName('InnerTrim')
    )
      throw Error('Missing cockpit');
    const prepared = parts(root, vehicle, id, true, light, city);
    prepared.finish(await decodeMaps(renderer, color, roughness, signal));
    return prepared;
  } catch (error) {
    releaseModel(root);
    throw error;
  }
}
