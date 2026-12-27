import * as T from 'three';
import { CitySimulation } from '../../../src/core';
import {
  PHILLY_CITY_PACK,
  PHILLY_GRAPH as graph,
  PHILLY_WORLD_LAYOUT as world,
} from '../../../src/data/philly-city';
import { RendererController } from '../../../src/renderer';
import { waitingPlaces } from '../../../src/renderer/boarding';
import { VEHICLE_PRESETS } from '../../../src/shared/presets';
import { applyUpgradeLoadout } from '../../../src/shared/upgrades';
import { createInitialProgression } from '../../../src/shared/progression';
import { makeInput } from '../../headless/scenarios';
import { until, ensure } from '../load/check';
import '../../../src/hud/styles.css';

export async function pickup() {
  const host = document.querySelector('#canvas-root')!;
  const city = await CitySimulation.create({
    layout: world,
    roadGraph: graph,
    cityPack: PHILLY_CITY_PACK,
    seed: 71,
    presetId: 'ff_compact',
    startingProgression: { ...createInitialProgression(), license: 'issued' },
    drivingMode: 'Comfort',
    autoCycleTime: false,
    timeOfDay: 'midday',
    autoTroubles: false,
  });
  const r = await RendererController.create(
    host as HTMLElement,
    world,
    VEHICLE_PRESETS.ff_compact,
    graph,
  );
  r.setGraphics('quality');
  const passenger = waitingPlaces(graph, world).find((p) => p.anchor.id === 'anc_cc_city_hall_s')!;
  const a = passenger.anchor,
    edge = graph.edges[a.edgeIndex]!;
  const curb =
    edge.roadHalfWidthM - ((a.pos.x - edge.startX) * a.rightX + (a.pos.z - edge.startZ) * a.rightZ);
  const across = (p: { x: number; z: number }) =>
    (p.x - a.pos.x) * a.rightX + (p.z - a.pos.z) * a.rightZ;
  const right = new T.Vector3(a.rightX, 0, a.rightZ);
  const along = new T.Vector3(a.dirX, 0, a.dirZ);
  const still = makeInput();
  const { scene, vehicle } = r['built'],
    slot = r['media'];
  const mesh = scene.getObjectByName('Waiting passenger') as T.SkinnedMesh;
  const v = city.getVehicleSnapshot(),
    empty = new Float32Array(0);
  const backend = r['renderer'].backendName;
  ensure(
    backend === 'WebGPU' && devicePixelRatio === 1 && innerWidth === 1440 && innerHeight === 900,
    backend,
  );
  await until(() => !slot['pending'], 'Civic');
  ensure(slot.current?.id === 'ff_compact', 'Civic');
  city.sim.teleportToPose(a.pos.x, a.pos.z, Math.atan2(-a.dirX, -a.dirZ));
  ensure(
    city.spawnCall({
      tier: 'standard_vip',
      pickupAnchorId: a.id,
      dropoffAnchorId: 'anc_hw_market_ramp',
      autoAccept: true,
    }),
    'offer',
  );
  function frame() {
    r.renderFrame(v, 1, 1 / 60, 1000 / 60, 0, empty, empty, 0, {
      npcs: city.syncNpcRenderBuffer(),
      guidePoints: city.navigation.getGuidePoints(),
      curbZone: city.getCurbZoneVisual(),
      troubles: city.traffic.getActiveTroubles(),
      timeOfDay: 'midday',
      nav3dEnabled: true,
    });
    scene.updateMatrixWorld(true);
  }
  async function change(id: 'ff_exec' | 'awd_hatch', tuned: boolean) {
    const stock = VEHICLE_PRESETS[id];
    const preset = tuned
      ? applyUpgradeLoadout(stock, { suspension: 2, brakes: 2, turbo: 2, tires: 2 }).preset
      : stock;
    city.loadPreset(preset, false);
    r.applyPresetVisuals(preset);
    await until(() => !slot['pending'], id);
    ensure(slot.current?.id === id && city.sim.getPreset().id === id, 'preset ' + id);
    const root = vehicle.bodyTiltGroup.getObjectByName('Body');
    ensure(
      root && vehicle.bodyTiltGroup.children.filter((n) => n.name === 'Body').length === 1,
      'body',
    );
    // Seat the tyres without advancing the passenger clock between changes.
    for (let i = 0; i < 44; i++) city.sim.step(still);
    r.resetVisuals(v);
    frame();
    ensure(
      mesh?.visible && v.groundedWheels === 4,
      'curb ' + city.dispatch.getPhase() + ' ' + mesh?.visible + ' ' + v.groundedWheels,
    );
    const vertex = new T.Vector3();
    let body = -Infinity,
      door = -Infinity,
      grips = 0;
    const bound = (node: T.Object3D) => {
      if (!(node instanceof T.Mesh)) return;
      let far = -Infinity;
      for (let j = 0; j < node.geometry.attributes.position.count; j++) {
        node.getVertexPosition(j, vertex).applyMatrix4(node.matrixWorld);
        far = Math.max(far, across(vertex));
      }
      body = Math.max(far, body);
      if (/^(FrontSeam|RearSeam|Grip)/.test(node.name)) {
        door = Math.max(far, door);
        if (node.name.startsWith('Grip')) grips++;
      }
    };
    root.traverseVisible(bound);
    for (const p of vehicle.wheelPivots) p.traverseVisible(bound);
    let foot = Infinity;
    mesh.skeleton.update();
    for (let j = 0; j < mesh.geometry.attributes.position!.count; j++) {
      mesh.getVertexPosition(j, vertex).applyMatrix4(mesh.matrixWorld);
      foot = Math.min(foot, across(vertex));
    }
    const safe = across(passenger) - 0.792;
    const row = {
      id,
      tuned,
      grips,
      body,
      door,
      curb,
      foot,
      safe,
      tyres: v.groundedWheels,
      collisions: v.totalCollisions,
    };
    ensure(
      grips === 4 && door > 0 && body < curb && safe > curb && foot >= safe && !v.totalCollisions,
      JSON.stringify(row),
    );
    return row;
  }
  function view(side: boolean) {
    const camera = r['cameraRig'].camera.clone();
    camera.fov = 48;
    camera.updateProjectionMatrix();
    const target = new T.Vector3(a.pos.x, 0.88, a.pos.z)
      .addScaledVector(right, 1.33)
      .addScaledVector(along, -0.15);
    camera.position
      .copy(target)
      .addScaledVector(right, side ? 4.4 : 3.52)
      .addScaledVector(along, side ? 1.75 : -5.21);
    camera.position.y = side ? 3.97 : 1.77;
    camera.lookAt(target);
    r['renderer'].render(scene, camera);
  }
  function complete() {
    for (let i = 0; i < 600 && city.dispatch.getPhase() !== 'to_dropoff'; i++) city.step(still);
    frame();
    ensure(
      city.dispatch.getPhase() === 'to_dropoff' && !mesh.visible,
      'boarding ' + city.dispatch.getPhase(),
    );
    return {
      anchor: a.id,
      tick: v.tick,
      phase: city.dispatch.getPhase(),
      visible: mesh.visible,
      backend,
    };
  }
  return {
    controller: r,
    change,
    view,
    complete,
    dispose() {
      r.dispose();
      city.dispose();
    },
  };
}
