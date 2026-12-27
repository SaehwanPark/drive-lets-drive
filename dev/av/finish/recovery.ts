import {
  circuitLayout,
  parseTrack,
  reverseRoute,
  TrackPosition,
} from '../../../src/shared/circuit/track';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import { authoredBody } from '../../../src/shared/vehicle-media';
import { Sprite } from 'three';
import { HeadlessSimulation } from '../../../src/core/simulation';
import { RendererController } from '../../../src/renderer';
import { makeInput } from '../../headless/scenarios';
import { clearance } from '../cars/floor';
import { ensure, until, tick, inspect } from '../load/check';
import type { Sample } from './lab';
import '../../../src/hud/styles.css';

export async function recovery(
  id: Sample | 'gc8' | 'evo6' | 'ae86' | 'gt2' | 'gt3',
  rivalId?: 'gc8' | 'evo6' | 'ae86' | 'gt2' | 'gt3',
) {
  const other = rivalId ?? (id === 'nsx' ? 'r32' : 'nsx');
  const track = reverseRoute(
    parseTrack(await (await fetch('/circuits/haruna.json')).json(), 'haruna'),
  );
  const first = 3075;
  let second = first + 1;
  while (track.points[second]!.s - track.points[first]!.s < 9.9) second++;
  const layout = circuitLayout(track, first);
  const presets = [mountainPreset(id), mountainPreset(other)];
  const player = presets[0]!;
  const sim = await HeadlessSimulation.create({
    layout,
    seed: 71,
    presetId: player.id,
    drivingMode: 'Sport',
  });
  sim.loadPreset(player, true);
  const field = sim.createCircuitField(presets.map((preset) => ({ preset, mode: 'Sport' })));
  const cars = presets.map((spec, i) => {
    const index = i ? second : first;
    field.stage(i, index, 0, 10);
    const state = field.snapshots[i]!;
    const loc = new TrackPosition(track, index);
    loc.update(state.position);
    return { spec, state, loc };
  });
  const v = cars[0]!.state,
    lead = cars[1]!.state;
  const r = await RendererController.create(
    document.querySelector('#canvas-root')!,
    layout,
    player,
  );
  const car = r['built'].vehicle;
  const driver = r['media'];
  r.setGraphics('quality');
  r.circuitTime = 'late_night';
  const renderer = r['renderer'];
  const original = window.fetch;
  type Fault = 'wrong' | 'short' | 'late' | 'normal';
  let fault: Fault = 'wrong';
  const attempts: string[] = [];
  let release: undefined | (() => void);
  let pending: AbortSignal | null | undefined;
  window.fetch = async (input, init) => {
    if (!String(input).endsWith(authoredBody(other)!.shell.path)) return original(input, init);
    attempts.push(fault);
    if (fault === 'wrong') return original('/' + authoredBody(id)!.shell.path, init);
    if (fault === 'short') return new Response(new Uint8Array([12, 13, 14]));
    if (fault === 'late') {
      const data = await (await original(input, init)).arrayBuffer();
      pending = init?.signal;
      await new Promise<void>((resolve) => {
        release = resolve;
      });
      return new Response(data);
    }
    return original(input, init);
  };
  await r.showField(cars);
  const rival = r['rivals'][0]!;
  const slot = rival['media'];
  const empty = new Float32Array(0);
  const settle = () => until(() => !driver['pending'] && !slot['pending'], 'model');
  const cv = document.createElement('canvas');
  cv.width = 1440;
  cv.height = 900;
  function frame(dt = 1 / 60) {
    r.renderFrame(v, 1, dt, dt * 1000, 1, empty, empty, 0);
    const loaded = !!slot.current;
    ensure(
      rival['shell'].visible !== loaded && r['rivalWheels']!['mesh'].visible !== loaded,
      'duplicate body/wheels',
    );
    ensure(driver.current?.id === id, 'lost driver');
  }
  function photo() {
    cv.getContext('2d')!.drawImage(renderer.domElement, 0, 0, 1440, 900);
    return cv.toDataURL('image/jpeg', 0.97).split(',')[1]!;
  }
  function move(stop: boolean) {
    field.step([makeInput(0), makeInput(0, +stop)]);
    for (const c of cars) c.loc.update(c.state.position);
  }
  const trace: number[][] = [];
  function capture() {
    const active = slot.current;
    ensure(active, 'unloaded');
    const model = active.vehicle;
    trace.push([
      v.tick,
      lead.tick,
      v.speedKmh,
      lead.speedKmh,
      car.brakeMat.emissiveIntensity,
      model.brakeMat.emissiveIntensity,
      ...[car, model].map((m) => m.bodyTiltGroup.getObjectByName('Lift_L')?.rotation.x ?? -1),
    ]);
  }
  await settle();
  const current = driver.current;
  const license = car.plateMesh.material.map;
  ensure(slot['failed'] && !slot.current, 'wrong model');
  frame();
  const camera = r['cameraRig'].camera;
  const pose = () => [...camera.matrixWorld.elements, ...camera.projectionMatrix.elements];
  fault = 'short';
  r.resetVisuals(v);
  await settle();
  ensure(slot['failed'] && !slot.current, 'short model');
  frame();
  const fallback = photo();
  const eye = pose();
  fault = 'normal';
  r.resetVisuals(v);
  await settle();
  const active = (() => rival['media'].current)();
  ensure(active?.parts.id === other, 'retry');
  const model = active.vehicle;
  ensure(current === driver.current && license === car.plateMesh.material.map, 'driver replaced');
  ensure(
    license !== model.plateMesh.material.map &&
      car.brakeMat !== model.brakeMat &&
      car.glassMat !== model.glassMat,
    'shared surfaces',
  );
  ensure(
    car.bodyMat.color.getHex() === player.bodyColorHex &&
      model.bodyMat.color.getHex() === cars[1]!.spec.bodyColorHex,
    'swapped coat',
  );
  const releaseCar = inspect(model, 'whole', !!cars[1]!.spec.track);
  function lamps(root: typeof car, expected: Sample | 'gc8' | 'evo6' | 'ae86' | 'gt2' | 'gt3') {
    const list: Sprite[] = [];
    root.bodyTiltGroup.traverse((o) => {
      if (o instanceof Sprite && o.name === 'Tail scatter') list.push(o);
    });
    ensure(
      list.length === (expected === 'r32' ? 4 : 2),
      'physical lens count ' + expected + ' ' + list.length,
    );
    const material = list[0]!.material;
    ensure(list.every((o) => o.material === material) && material.map, 'lens ownership');
    let freed = 0;
    material.addEventListener('dispose', () => freed++);
    material.map.addEventListener('dispose', () => freed++);
    return { list, material, released: () => freed === 2 && list.every((o) => !o.parent) };
  }
  const local = lamps(car, id),
    remote = lamps(model, other);
  ensure(local.material !== remote.material, 'lighting crossfeed');
  const driverSurfaces = [
    car.bodyMat,
    car.brakeMat,
    car.glassMat,
    car.hazardMat,
    car.headMat,
    car.reverseMat,
    car.plateMesh.material,
  ];
  let disposed = 0;
  for (const material of driverSurfaces) material.addEventListener('dispose', () => disposed++);
  frame();
  const loaded = photo();
  ensure(
    pose().every((a, i) => Math.abs(a - eye[i]!) < 1e-8),
    'camera mismatch',
  );
  const gap = clearance(track, second, model, cars[1]!.spec);
  const spacing = track.points[second]!.s - track.points[first]!.s;
  capture();
  move(true);
  frame();
  capture();
  const gap1 = clearance(track, second, model, cars[1]!.spec);
  ensure(
    !v.brakingLightsOn && lead.brakingLightsOn && model.brakeMat.emissiveIntensity === 2.6,
    'crossed brake',
  );
  for (let i = 0; i < 4; i++) {
    move(true);
    move(true);
    frame(0.1);
    capture();
  }
  r.circuitTime = 'midday';
  for (let i = 0; i < 5; i++) {
    move(false);
    move(false);
    frame(0.1);
    capture();
  }
  ensure(!lead.brakingLightsOn && model.brakeMat.emissiveIntensity < 0.5, 'stuck brake');
  function checkLift(night: boolean) {
    for (const [modelRoot, code] of [
      [car, id],
      [model, other],
    ] as const) {
      const angle = code === 'nsx' ? 0.47 : code === 'ae86' ? 0.586 : undefined;
      for (const side of ['L', 'R']) {
        const arm = modelRoot.bodyTiltGroup.getObjectByName('Lift_' + side);
        ensure(
          angle === undefined ? !arm : arm?.rotation.x === (night ? angle : 0),
          'popup travel ' + code + ' ' + side,
        );
      }
    }
  }
  checkLift(false);
  const day = photo();
  ensure(!local.material.visible && !remote.material.visible, 'daytime scatter');
  r.circuitTime = 'late_night';
  for (let i = 0; i < 5; i++) {
    move(false);
    move(false);
    frame(0.1);
    capture();
  }
  checkLift(true);
  ensure(!v.totalCollisions && !lead.totalCollisions, 'contact');
  ensure(local.material.visible && remote.material.visible, 'missing night scatter');
  const flaps: number[][] = [];
  const poses: Record<string, string> = {};
  if (id === 'gt2' || id === 'gt3') {
    for (let i = 0; i < 2; i++) field.stage(i, i ? second : first, 0, 30);
    // Only one vehicle brakes. Reverse the role after a full return.
    for (const who of [1, 0]) {
      for (let j = 0; j < 40; j++) {
        const stop = j < 17;
        for (let t = 0; t < 2; t++)
          field.step([makeInput(0, +(who === 0 && stop)), makeInput(0, +(who === 1 && stop))]);
        for (const c of cars) c.loc.update(c.state.position);
        frame(1 / 60);
        const moving = who === 0 ? id === 'gt3' : other === 'gt3';
        const wing = (id === 'gt3' ? car : model).bodyTiltGroup.getObjectByName('FlapPivot');
        ensure(
          wing && !(id === 'gt3' ? model : car).bodyTiltGroup.getObjectByName('FlapPivot'),
          'flap installation',
        );
        ensure(
          lead.speedKmh > 55 && v.speedKmh > 55 && !v.totalCollisions && !lead.totalCollisions,
          'flap trial speed',
        );
        flaps.push([
          v.tick,
          who,
          j,
          v.speedKmh,
          lead.speedKmh,
          +v.brakingLightsOn,
          +lead.brakingLightsOn,
          wing.rotation.x,
        ]);
        if (!moving || j === 39) ensure(Math.abs(wing.rotation.x) < 1e-7, 'crossed or stuck flap');
        if (moving && j === 16)
          ensure(Math.abs(wing.rotation.x + 0.52) < 1e-7, 'incomplete extension');
        if (moving && [0, 7, 16, 26, 39].includes(j)) poses['flap' + j] = photo();
      }
    }
  }
  const count = [local.list.length, remote.list.length];
  const group = active.group;
  fault = 'late';
  rival.load(r['built'].scene, {
    renderer,
    sky: r['sky'],
    skyline: r['built'].skyline,
    passLight: r['passLight'],
  });
  const released = releaseCar();
  ensure(remote.released() && !local.released(), 'scatter lifetime');
  ensure(!disposed, 'rival released driver materials');
  ensure(!group.parent, 'orphan rig');
  await until(() => !!release, 'delayed transfer');
  frame();
  const backend = renderer.backendName;
  r.dispose();
  ensure(local.released(), 'orphan player optics');
  ensure(disposed === driverSurfaces.length, 'driver release');
  release!();
  await tick();
  await tick();
  ensure(pending?.aborted && !slot.current && !group.parent, 'late attachment');
  window.fetch = original;
  sim.dispose();
  return {
    info: { backend, count, spacing, gap, gap1, trace, released, attempts, eye, flaps },
    photos: { fallback, loaded, day, ...poses },
  };
}
