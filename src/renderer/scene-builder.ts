import type { RiverKit } from './river-kit';
import { streetDepth } from './street-depth';
import { perimeter, cutStone, QuayBeam } from './quay';
import { CircuitReflection } from './circuit-reflection';
import { configureShadow } from './sun-shadow';
import { groundMap, setts } from './civic-ground';
import { forecourt } from './plaza';
import { ChaseClearance } from './chase-clearance';
import type { Venue } from './venue-kit';
import type { Bend } from './haruna-kit';
import { CircuitBatches } from './circuit-batches';
import { landscape } from './circuit-landscape';
import { reverseRoute } from '../shared/circuit/track';
import { trackSide } from './circuit-pits';
import { buildCircuitRoad } from './circuit-road';
import * as THREE from 'three';
import type { VehiclePreset } from '../shared/presets';
import { SURFACES } from '../shared/surfaces';
import type { WorldLayout } from '../shared/world-layout';
import {
  createAsphaltTexture,
  createCobblestoneTexture,
  createSurfaceLabelTexture,
  createTrolleyRailTexture,
} from './textures';

import type { buildCoachwork } from './vehicle-coachwork';
import { buildVehicleMeshes, type BuiltVehicleMeshes } from './vehicle-rig';

export interface BuiltWhiteboxScene {
  readonly horizon: ReturnType<NonNullable<Venue['horizon']>> | undefined;
  readonly training: boolean;
  readonly siteLights: ((night: number) => void) | undefined;
  readonly quayBeam: QuayBeam | undefined;
  readonly skyline: CircuitReflection | undefined;
  readonly rear: ReturnType<typeof buildCircuitRoad>;
  readonly clearance: ChaseClearance;
  readonly batches: CircuitBatches | undefined;
  readonly forest: ReturnType<typeof landscape> | undefined;
  readonly scene: THREE.Scene;
  readonly ground: THREE.Material;
  readonly hemiLight: THREE.HemisphereLight;
  readonly sunLight: THREE.DirectionalLight;
  readonly fog: THREE.Fog;
  readonly vehicle: BuiltVehicleMeshes;
  readonly testBoxMesh: THREE.Mesh;
  readonly coneInstances: THREE.InstancedMesh;
  readonly dispose: () => void;
}

/** Builds the Phase 0/1 whitebox test track with instanced markers, curbs, cones, and car rig. */
export function buildWhiteboxScene(
  layout: WorldLayout,
  initialPreset: VehiclePreset,
  backendName = 'WebGPU',
  coachwork?: typeof buildCoachwork,
  bend?: Bend,
  venue?: Venue,
  river?: RiverKit,
): BuiltWhiteboxScene {
  const useNodes = backendName !== 'WebGL2';
  // Flat attributes use the first vertex in WebGPU and the last in WebGL2.
  const groundCorner = backendName === 'WebGPU' ? 0 : 2;
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xdbeafe);
  const fog = new THREE.Fog(0xdbeafe, 150, 600);
  scene.fog = fog;

  const disposables: Array<{ dispose: () => void }> = [];

  // Hemisphere sky/ground bounce + single shadow-casting sun tracking player vehicle
  const hemiLight = new THREE.HemisphereLight(0xf8fafc, 0x64748b, 1.55);
  scene.add(hemiLight);

  const sunLight = new THREE.DirectionalLight(0xfffbeb, 2.1);
  sunLight.position.set(45, 75, 40);
  sunLight.castShadow = true;
  configureShadow(sunLight, useNodes);
  scene.add(sunLight);
  scene.add(sunLight.target);

  // Base ground texture scaled to world extent so 2x2km maps stay crisp
  const asphaltTex = layout.landmarks?.length ? groundMap('plaza') : createAsphaltTexture();
  const rep = Math.max(20, Math.round(layout.halfExtentM / 8));
  asphaltTex.repeat.set(rep, rep);
  disposables.push(asphaltTex);
  const floorGeom = new THREE.PlaneGeometry(layout.halfExtentM * 2, layout.halfExtentM * 2);
  floorGeom.rotateX(-Math.PI * 0.5);
  const course = layout.training && river;
  const special =
    course && (layout.baseSurface === 'cobblestone' || layout.baseSurface === 'trolley_rail')
      ? course.padMaterial(
          layout.baseSurface,
          layout.halfExtentM * 2,
          layout.halfExtentM * 2,
          disposables,
        )
      : undefined;
  const floorMat =
    special ??
    (course && useNodes && layout.baseSurface === 'asphalt'
      ? course.yardSurface(layout, disposables)
      : useNodes && layout.landmarks?.length && layout.street && layout.baseSurface === 'asphalt'
        ? forecourt(layout, asphaltTex, disposables)
        : new THREE.MeshStandardMaterial({
            map: asphaltTex,
            color: 0xffffff,
            roughness: 0.9,
            metalness: 0.04,
          }));
  if (layout.landmarks?.length) {
    floorMat.color.setRGB(0.957, 0.954, 0.944);
    asphaltTex.repeat.set(rep * 1.68, rep * 1.68);
  }
  if (course) course.shoulder(layout, scene, disposables);
  const floorMesh = new THREE.Mesh(floorGeom, floorMat);
  if (layout.street) streetDepth(floorMesh, 'ground');
  floorMesh.receiveShadow = true;
  const batches = layout.circuit ? new CircuitBatches() : undefined;
  const rear = layout.circuit
    ? buildCircuitRoad(
        layout.circuit,
        scene,
        disposables,
        batches!,
        useNodes,
        groundCorner,
        bend,
        venue,
      )
    : undefined;
  if (!layout.circuit) scene.add(floorMesh);
  disposables.push(floorGeom, floorMat);

  // Surface test pads (cobblestone / trolley rail)
  const cobbleTex = createCobblestoneTexture();
  const railTex = createTrolleyRailTexture();
  const cobbleMat =
    useNodes &&
    layout.landmarks?.length &&
    layout.surfacePads.some((p) => p.surface === 'cobblestone')
      ? setts(disposables)
      : new THREE.MeshStandardMaterial({
          map: cobbleTex,
          roughness: 0.92,
          metalness: 0.05,
        });
  const railMat = new THREE.MeshStandardMaterial({
    map: railTex,
    roughness: 0.38,
    metalness: 0.42,
  });
  disposables.push(cobbleTex, railTex, cobbleMat, railMat);
  if (!special && layout.baseSurface !== 'asphalt') {
    const map = layout.baseSurface === 'cobblestone' ? cobbleTex : railTex;
    map.repeat.copy(asphaltTex.repeat);
    floorMat.map = map;
  }

  const dummy = new THREE.Object3D();
  // City pads share the same UVs. Scale a unit plane per segment and issue
  // one draw for each material, preserving the per-pad visual yaw.
  const padGeom = new THREE.PlaneGeometry(1, 1);
  padGeom.rotateX(-Math.PI * 0.5);
  disposables.push(padGeom);
  for (const surface of ['cobblestone', 'trolley_rail'] as const) {
    if (surface === 'trolley_rail' && layout.street) continue;
    const pads = layout.surfacePads.filter((pad) => pad.surface === surface);
    if (!pads.length) continue;
    const size = pads[0]!;
    const custom = course
      ? course.padMaterial(surface, size.halfWidthX * 2, size.halfLengthZ * 2, disposables)
      : undefined;
    if (custom) disposables.push(custom);
    const mesh = new THREE.InstancedMesh(
      padGeom,
      custom ?? (surface === 'cobblestone' ? cobbleMat : railMat),
      pads.length,
    );
    if (layout.street) streetDepth(mesh, 'setts');
    for (const [i, pad] of pads.entries()) {
      dummy.position.set(pad.centerX, layout.street ? 0 : 0.012, pad.centerZ);
      dummy.rotation.set(0, pad.yawRad ?? 0, 0);
      dummy.scale.set(pad.halfWidthX * 2, 1, pad.halfLengthZ * 2);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
    }
    mesh.receiveShadow = true;
    scene.add(mesh);
    disposables.push(mesh);
  }

  // Painted entry signs only on whitebox track pads (keep city roads clean)
  if (!layout.landmarks?.length) {
    for (const pad of layout.surfacePads) {
      const surfDef = SURFACES[pad.surface];
      const labelTex = createSurfaceLabelTexture(pad.label, surfDef.badgeColorCss);
      const signGeom = new THREE.PlaneGeometry(Math.min(pad.halfWidthX * 1.4, 16), 3.6);
      signGeom.rotateX(-Math.PI * 0.5);
      const signMat = new THREE.MeshBasicMaterial({ map: labelTex, transparent: true });
      const signMesh = new THREE.Mesh(signGeom, signMat);
      if (course) {
        // Stencil on the left return lane, parallel to the driver's view.
        signMesh.scale.set(0.48, 1, 0.49);
        signMesh.rotation.y = Math.PI / 2;
        signMesh.position.set(pad.centerX + pad.halfWidthX - 1.6, 0.02, pad.centerZ + 13.8);
      } else signMesh.position.set(pad.centerX, 0.02, pad.centerZ + pad.halfLengthZ - 4);
      scene.add(signMesh);
      disposables.push(labelTex, signGeom, signMat);
    }
  }

  const color = new THREE.Color();
  // City stripes are cut around the embedded rail grooves in buildRoadway.
  if (!layout.street) {
    const markerGeom = new THREE.PlaneGeometry(1, 1);
    markerGeom.rotateX(-Math.PI * 0.5);
    const markerMat =
      course && useNodes
        ? course.yardPaint(disposables)
        : new THREE.MeshBasicMaterial({ color: 0xffffff });
    const paint = course ? course.yardMarkers(layout) : layout.laneMarkers;
    const markerMesh = new THREE.InstancedMesh(markerGeom, markerMat, paint.length);
    for (let i = 0; i < paint.length; i += 1) {
      const m = paint[i];
      if (!m) continue;
      dummy.position.set(m.x, 0.016, m.z);
      dummy.rotation.set(0, m.yawRad, 0);
      dummy.scale.set(m.halfWidthX * 2, 1, m.halfLengthZ * 2);
      dummy.updateMatrix();
      markerMesh.setMatrixAt(i, dummy.matrix);
      color.setHex(m.colorHex);
      markerMesh.setColorAt(i, color);
    }
    markerMesh.instanceMatrix.needsUpdate = true;
    if (markerMesh.instanceColor) markerMesh.instanceColor.needsUpdate = true;
    scene.add(markerMesh);
    disposables.push(markerMesh, markerGeom, markerMat);
  }

  // Physics still streams individual wall segments. Their static visual
  // transforms can share a mesh even when many chunks fit in an ultrawide view.
  const barrierGeom = new THREE.BoxGeometry(1, 1, 1);
  disposables.push(barrierGeom);
  const kerbs = layout.street
    ? []
    : layout.curbs.map((w) => ({
        center: [w.centerX, w.heightM * 0.5, w.centerZ] as const,
        size: [w.halfWidthX * 2, w.heightM, w.halfLengthZ * 2] as const,
        yaw: w.yawRad,
        color: 0xf97316,
      }));
  const quayBeam = layout.street && useNodes ? new QuayBeam() : undefined;
  for (const [segments, roughness, castShadow] of [
    [kerbs, 0.72, true],
    [perimeter(layout.walls), 0.85, !!layout.street],
  ] as const) {
    if (!segments.length) continue;
    const wall = course && useNodes && segments !== kerbs;
    const material = wall
      ? course.yardWall(disposables)
      : quayBeam
        ? cutStone(disposables, roughness, quayBeam)
        : new THREE.MeshStandardMaterial({ roughness });
    const mesh = new THREE.InstancedMesh(barrierGeom, material, segments.length);
    for (const [i, segment] of segments.entries()) {
      dummy.position.set(...segment.center);
      dummy.rotation.set(0, segment.yaw, 0);
      dummy.scale.set(...segment.size);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
      if (!wall) mesh.setColorAt(i, color.setHex(segment.color));
    }
    mesh.receiveShadow = true;
    mesh.castShadow = castShadow;
    scene.add(mesh);
    disposables.push(mesh, material);
  }

  // Instanced destructible cones (1 draw call!)
  const model = course ? course.cone : undefined;
  const coneGeom = model?.clone() ?? new THREE.ConeGeometry(0.22, 0.72, 10);
  const coneMat = new THREE.MeshStandardMaterial({
    color: model ? 0xffffff : 0xff5a1f,
    vertexColors: !!model,
    roughness: 0.51,
  });
  const coneInstances = new THREE.InstancedMesh(coneGeom, coneMat, layout.cones.length);
  coneInstances.castShadow = true;
  coneInstances.receiveShadow = true;
  coneInstances.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  coneInstances.frustumCulled = false;
  scene.add(coneInstances);
  disposables.push(coneInstances, coneGeom, coneMat);

  // Phase 0 physics verification box (falls at 120Hz right near spawn)
  const boxGeom = new THREE.BoxGeometry(1, 1, 1);
  const boxMat = new THREE.MeshStandardMaterial({
    color: 0xeab308,
    roughness: 0.45,
    metalness: 0.1,
  });
  const testBoxMesh = new THREE.Mesh(boxGeom, boxMat);
  testBoxMesh.castShadow = true;
  testBoxMesh.receiveShadow = true;
  testBoxMesh.position.set(
    layout.testBoxSpawnPos.x,
    layout.testBoxSpawnPos.y,
    layout.testBoxSpawnPos.z,
  );
  if (!layout.circuit) scene.add(testBoxMesh);
  disposables.push(boxGeom, boxMat);

  // Player vehicle rig
  const track = layout.circuit;
  const skyline =
    useNodes && track && track.id !== 'lab' ? new CircuitReflection(track) : undefined;
  if (skyline) disposables.push(skyline.field);
  const vehicle = buildVehicleMeshes(
    initialPreset,
    disposables,
    !!track,
    !!(skyline || (layout.street && useNodes)),
    coachwork,
  );
  scene.add(vehicle.root);

  // The two driving directions share the same physical treeline and buildings.
  const country =
    track?.id === 'haruna' && track.direction === 'reverse' ? reverseRoute(track) : track;
  const horizon = groundCorner === 0 ? venue?.horizon?.() : undefined;
  const forest =
    country && country.id !== 'lab'
      ? landscape(
          country,
          scene,
          disposables,
          batches!,
          useNodes,
          skyline,
          groundCorner,
          bend,
          venue,
          horizon,
        )
      : undefined;
  const clearance = new ChaseClearance(layout);
  if (track?.closed && track.id !== 'lab')
    trackSide(track, scene, disposables, batches!, skyline, clearance, venue);
  return {
    horizon,
    training: !!layout.training,
    siteLights: river?.install(layout, scene, disposables) ?? venue?.light,
    quayBeam,
    rear,
    skyline,
    clearance,
    forest,
    batches,
    scene,
    ground: floorMat,
    hemiLight,
    sunLight,
    fog,
    vehicle,
    testBoxMesh,
    coneInstances,
    dispose() {
      for (const item of disposables) {
        item.dispose();
      }
    },
  };
}
