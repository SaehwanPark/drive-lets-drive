import * as T from 'three';
import type { TimeOfDay } from '../../../src/shared/phase2-types';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import { circuitLayout, TrackPosition } from '../../../src/shared/circuit/track';
import { HeadlessSimulation } from '../../../src/core/simulation';
import { RendererController } from '../../../src/renderer';
import { makeInput } from '../../headless/scenarios';
import { straight } from '../../legends/straight';
import { ensure, until, tick } from '../load/check';
import '../../../src/hud/styles.css';

export type Sample = 'r32' | 'nsx';
export async function bench(id: Sample, stage: TimeOfDay, style: string) {
  const presets = [mountainPreset(id), mountainPreset(id === 'r32' ? 'nsx' : 'r32')];
  const p = presets[0]!;
  const track = straight(false, 5);
  const index = style.startsWith('reverse') ? 1180 : 80;
  const layout = circuitLayout(track, index);
  const sim = await HeadlessSimulation.create({
    layout,
    seed: 71,
    presetId: p.id,
    drivingMode: 'Sport',
  });
  sim.loadPreset(p, true);
  const field = sim.createCircuitField(presets.map((preset) => ({ preset, mode: 'Sport' })));
  const cars = presets.map((spec, i) => {
    field.stage(i, index + 2 * i, 0, 16.6666667);
    const state = field.snapshots[i]!;
    const loc = new TrackPosition(track, index + 2 * i);
    loc.update(state.position);
    return { spec, state, loc };
  });
  const v = cars[0]!.state,
    lead = cars[1]!.state;
  const r = await RendererController.create(document.querySelector('#canvas-root')!, layout, p);
  r.setGraphics('quality');
  r.circuitTime = stage;
  r.reserveInstruments(false);
  const { vehicle, scene } = r['built'],
    target = r['renderer'],
    rig = r['cameraRig'],
    slot = r['media'];
  await r.showField(cars);
  const rival = r['rivals'][0]!;
  await until(() => !slot['pending'], 'driver');
  ensure(slot.current?.id === id, 'driver media');
  const saved = vehicle.plateMesh.material.map;
  vehicle.plateMesh.material.map = null;
  vehicle.plateMesh.material.color.setHex(0xaba99f);
  const other = rival['media'];
  await until(() => !other['pending'], 'rival');
  const model = other.current;
  ensure(model && model.parts.id === (id === 'r32' ? 'nsx' : 'r32'), 'rival media');
  const art = model.vehicle;
  const tag = art.plateMesh.material;
  const original = tag.map;
  tag.map = null;
  tag.color.setHex(0xaba99f);
  r.resetVisuals(v);
  const empty = new Float32Array(0);
  const cv = document.createElement('canvas');
  cv.width = innerWidth;
  cv.height = innerHeight;
  const ctx = cv.getContext('2d')!;
  const trace: number[][] = [];
  function paint(camera = rig.camera, png = false) {
    target.render(scene, camera);
    ctx.drawImage(target.domElement, 0, 0, cv.width, cv.height);
    return cv.toDataURL(png ? 'image/png' : 'image/jpeg', 0.96).split(',')[1]!;
  }
  function frame() {
    r.renderFrame(v, 1, 1 / 60, 1000 / 60, 1, empty, empty, 0);
    ensure(
      !rival['shell'].visible &&
        rival.wheelDetail === 0 &&
        !r['rivalWheels']!['mesh'].visible &&
        model!.group.visible,
      'double rig',
    );
  }
  function advance(brake = false) {
    field.step([makeInput(0), makeInput(0, brake ? 1 : 0)]);
    for (const car of cars) {
      const s = car.state;
      car.loc.update(s.position);
      ensure(!s.totalCollisions, 'unexpected collision');
      trace.push([
        s.tick,
        s.position.x,
        s.position.y,
        s.position.z,
        s.speedKmh,
        s.gear,
        +s.brakingLightsOn,
      ]);
    }
  }
  function distance() {
    return Math.hypot(v.position.x - lead.position.x, v.position.z - lead.position.z);
  }
  function angle(x: number, y: number, z: number, at = v) {
    const a = new T.PerspectiveCamera(30, innerWidth / innerHeight, 0.03, 1000);
    a.position.set(x, y, z).applyQuaternion(at.rotation).add(at.position);
    a.lookAt(new T.Vector3().copy(at.position).add(new T.Vector3(0, 0.12, 0)));
    return paint(a);
  }
  const { wheelRadius } = await import('../../../src/shared/presets');
  const { rearIntensity } = await import('../../../src/renderer/vehicle-rig');
  async function follow() {
    const photos: Record<string, string> = {};
    const phases: {
      name: string;
      x: number;
      y: number;
      lights: (number[] | null)[];
      tick: number;
      braking: boolean;
      value: number;
      spacing: number;
      touches: number[];
      driver: number[];
    }[] = [];
    async function snapshot(name: string) {
      await tick();
      frame();
      const braking = lead.brakingLightsOn;
      const expected = rearIntensity(braking, r['glow']);

      const value = art.brakeMat.emissiveIntensity;
      ensure(expected === value, 'misrouted brake signal');
      const q = new T.Vector3().copy(lead.position).project(rig.camera);
      const x = Math.round(cv.width * (1 + q.x) * 0.5),
        y = Math.round(cv.height * (1 - q.y) * 0.5);
      function extract(tag: string) {
        photos[name + tag] = paint(rig.camera, true);
      }
      await tick();
      extract('');
      art.brakeMat.emissiveIntensity = rearIntensity(!braking, r['glow']);

      model!.parts.animate();
      await tick();
      extract('-control');
      art.brakeMat.emissiveIntensity = value;

      model!.parts.animate();
      const touches = art.wheelPivots.map(
        (p, i) => p.getWorldPosition(new T.Vector3()).y - wheelRadius(rival.car.spec, i),
      );
      const driver = vehicle.wheelPivots.map(
        (p, i) => p.getWorldPosition(new T.Vector3()).y - wheelRadius(cars[0]!.spec, i),
      );
      const lights = ['L', 'R'].map((k) => {
        const part = art.bodyTiltGroup.getObjectByName('Brake_' + k);
        if (!part) return null;
        const pt = new T.Box3().setFromObject(part).getCenter(new T.Vector3()).project(rig.camera);
        return [cv.width * (1 + pt.x) * 0.5, cv.height * (1 - pt.y) * 0.5];
      });
      phases.push({
        name,
        x,
        y,
        lights,
        tick: lead.tick,
        braking,
        value,
        spacing: distance(),
        touches,
        driver,
      });
    }
    ensure(distance() === 10, 'spacing');
    await snapshot('before');
    photos.driver = angle(-4.57, 1.23, 5.57);
    photos.side = angle(6.35, 0.96, 3.2, lead);
    photos.rear = angle(-4.57, 1.23, 5.57, lead);
    while (!lead.brakingLightsOn && lead.tick < 24) advance(true);
    ensure(lead.brakingLightsOn, 'no onset');
    await snapshot('on');
    for (let i = 0; i < 6; i++) advance(true);
    while (lead.brakingLightsOn && lead.tick < 48) advance();
    ensure(!lead.brakingLightsOn, 'no release');
    await snapshot('off');
    await r.view.select('cockpit', 64);
    frame();
    photos.inside = paint();
    return { photos, meta: { trace, phases, backend: target.backendName } };
  }
  async function lamp() {
    const media: Record<string, string> = {};
    frame();
    for (const x of [0, 1, 0]) {
      const tag = x ? 'hazard' : media.clear ? 'off' : 'clear';
      art.hazardMat.emissiveIntensity = x * 2.8;
      model!.parts.animate();
      await tick();
      media[tag] = angle(0.42, 0.22, 4.72, lead);
      media[tag + '-side'] = angle(5.23, 0.78, -4.21, lead);
      media[tag + '-main'] = paint(rig.camera, true);
    }

    return media;
  }
  // Read the submitted game frame immediately. Rendering the same pose for
  // the reference picture must never conceal one frame of brake latency.
  async function pulse() {
    const samples = [];
    for (const expected of [false, true, false, true, false]) {
      if (samples.length) advance(expected);
      await tick();
      frame();
      ensure(lead.brakingLightsOn === expected, 'wrong switch tick');
      ctx.drawImage(target.domElement, 0, 0, cv.width, cv.height);
      const colors = ['L', 'R'].map((k) => {
        const lens = art.bodyTiltGroup.getObjectByName('Brake_' + k)!;
        const p = new T.Box3().setFromObject(lens).getCenter(new T.Vector3()).project(rig.camera);
        const x = Math.floor(cv.width * (1 + p.x) * 0.5),
          y = Math.floor(cv.height * (1 - p.y) * 0.5);
        const crop = ctx.getImageData(x - 5, y - 3, 11, 7);
        const rgb = [0, 0, 0];
        for (let j = 0; j < crop.data.length; j += 4)
          for (let c = 0; c < 3; c++) rgb[c] = rgb[c]! + crop.data[j + c]!;
        return rgb.map((sum) => sum / 77);
      });
      samples.push({ tick: lead.tick, expected, colors });
    }
    return samples;
  }
  return {
    pulse,
    lamp,
    follow,
    close() {
      vehicle.plateMesh.material.map = saved;
      tag.map = original;
      r.dispose();
      sim.dispose();
    },
  };
}
