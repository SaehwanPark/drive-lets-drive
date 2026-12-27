import { TIME_STAGE_META } from '../../../src/shared/time-cycle';
import { circuitLayout, parseTrack, reverseRoute } from '../../../src/shared/circuit/track';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import { HeadlessSimulation } from '../../../src/core/simulation';
import { RendererController } from '../../../src/renderer';
import { ensure, until, tick } from '../load/check';
import { makeInput } from '../../headless/scenarios';
import '../../../src/hud/styles.css';

import { mount, type Plan } from './sketch';
export async function route(up: boolean, plan: Plan) {
  const id = 'r32';
  const ref = parseTrack(await (await fetch('/circuits/haruna.json')).json(), 'haruna');
  const track = up ? reverseRoute(ref) : ref;
  const at = (k: number) => (up ? ref.points.length - 1 - k : k);
  const p = mountainPreset(id);
  const layout = circuitLayout(track, at(191));
  const sim = await HeadlessSimulation.create({
    layout,
    seed: 71,
    presetId: p.id,
    drivingMode: 'Sport',
  });
  sim.loadPreset(p, true);
  const physics = sim.createCircuitField([{ preset: p, mode: 'Sport' }]);
  const input = makeInput(0.18);
  const v = sim.getSnapshot();
  const r = await RendererController.create(document.querySelector('#canvas-root')!, layout, p);
  r.setGraphics('quality');
  r.reserveInstruments(false);
  const slot = r['media'];
  await until(() => !slot['pending'], 'body');
  ensure(slot.current?.id === id, 'car');
  const empty = new Float32Array(0);
  const beam = r['headlights']!;
  if (plan !== 'full' && plan !== 'gap') beam.castShadow = false;
  const remove = mount(r['built'].scene, ref, plan);
  async function still(k: number, night: boolean) {
    await tick();
    r['lightStage'] = undefined;
    sim.loop.reset();
    physics.stage(0, at(k), 0, 12);
    const trace: number[][] = [];
    r.circuitTime = night ? 'late_night' : 'midday';
    r.resetVisuals(v);
    for (let i = 0; i < 12; i++) {
      sim.step(input);
      trace.push([
        v.tick,
        v.position.x,
        v.position.y,
        v.position.z,
        v.rotation.x,
        v.rotation.y,
        v.rotation.z,
        v.rotation.w,
        v.speedKmh,
        v.engineRpm,
        v.gear,
        v.groundedWheels,
      ]);
    }
    ensure(v.totalCollisions === 0 && v.groundedWheels === 4, 'stance ' + k);
    if (plan === 'ray') {
      const p = track.points[at(k)]!;
      let range = 142;
      for (let n = at(k) + 1; n < track.points.length; n++) {
        const q = track.points[n]!,
          distance = q.s - p.s;
        if (distance > range) break;
        const r = Math.abs((q.x - p.x) * p.rx + (q.z - p.z) * p.rz);
        if (r > 5.22) {
          range = distance + 11;
          break;
        }
      }
      beam.distance = range;
    }
    r.renderFrame(v, 1, 1 / 60, 1000 / 60, 1, empty, empty, 0);
    const glow = r['glow'];
    ensure(
      Math.abs(glow - TIME_STAGE_META[r.circuitTime].lighting.nightGlowFactor) < 1e-6,
      'light ramp',
    );
    const jpg = r['renderer'].domElement.toDataURL('image/jpeg', 0.96).split(',')[1]!;
    const scene = r['built'].scene;
    const rolling: string[] = [];
    if (k === 2433) {
      ensure(beam.castShadow && beam.shadow.map, 'shadow projection');
      for (let step = 0; step < 36; step++) {
        sim.step(input);
        if (step % 6 !== 5) continue;
        await tick();
        r.renderFrame(v, 1, 1 / 20, 50, 1, empty, empty, 0);
        ensure(!v.totalCollisions && v.groundedWheels === 4, 'corner sweep');
        if (step % 18 === 17)
          rolling.push(r['renderer'].domElement.toDataURL('image/jpeg', 0.95).split(',')[1]!);
      }
    }
    return {
      jpg,
      rolling,
      meta: {
        shadow: !!beam.shadow.map,
        k,
        up,
        id,
        night,
        glow,
        trace,
        eye: r['cameraRig'].camera.position.toArray(),
        patches: r['built'].vehicle.tyreShadows.geometry.drawRange.count / 6,
        bend: !!scene.getObjectByName('Haruna bend rail'),
        ridge: !!scene.getObjectByName('Haruna landscape slope'),
        backend: r['renderer'].backendName,
      },
    };
  }
  function close() {
    remove();
    r.dispose();
    sim.dispose();
  }
  return { still, close };
}
