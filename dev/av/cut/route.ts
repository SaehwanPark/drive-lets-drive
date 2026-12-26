import { TIME_STAGE_META } from '../../../src/shared/time-cycle';
import { Vector3 } from 'three';
import { clearance } from '../cars/floor';
import { sight } from './sight';
import { circuitLayout, parseTrack, reverseRoute } from '../../../src/shared/circuit/track';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import { HeadlessSimulation } from '../../../src/core/simulation';
import { RendererController } from '../../../src/renderer';
import { ensure, until } from '../load/check';
import { makeInput } from '../../headless/scenarios';
import { edge } from '../../../src/shared/circuit/ribbon';
import { offset } from '../../../src/renderer/circuit-location';
import '../../../src/hud/styles.css';

export async function route(up: boolean, id: 'r32' | 'nsx') {
  const ref = parseTrack(await (await fetch('/circuits/haruna.json')).json(), 'haruna');
  const track = up ? reverseRoute(ref) : ref;
  const at = (k: number) => (up ? ref.points.length - 1 - k : k);
  const p = mountainPreset(id);
  const layout = circuitLayout(track, at(1981));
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
  const rig = r['cameraRig'];
  function project(point: readonly number[]) {
    const x = new Vector3().fromArray(point).project(rig.camera);
    return [((x.x + 1) * innerWidth) / 2, ((1 - x.y) * innerHeight) / 2, x.z];
  }
  const mirror = ref.points[1981]!;
  const glass = offset(mirror, edge(mirror, 4) + 0.51, 3.02);
  const visibility = sight(r['renderer'], r['built'].scene, rig.camera, track);
  function still(k: number, night: boolean) {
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
    for (let j = 0; j < 3; j++) r.renderFrame(v, 1, 1 / 60, 1000 / 60, 1, empty, empty, 0);
    const glow = r['glow'];
    ensure(
      Math.abs(glow - TIME_STAGE_META[r.circuitTime].lighting.nightGlowFactor) < 1e-6,
      'light ramp',
    );
    const jpg = r['renderer'].domElement.toDataURL('image/jpeg', 0.96).split(',')[1]!;
    const road = [];
    for (let i = 3; i <= 23; i++) {
      const q = track.points[at(k) + i]!;
      road.push([-3, 0, 3].map((x) => project(offset(q, x, 0.2))));
    }
    return {
      jpg,
      meta: {
        k,
        up,
        id,
        night,
        glow,
        trace,
        eye: rig.camera.position.toArray(),
        mirror: project(glass),
        miss: clearance(track, at(k), r['built'].vehicle, p),
        patches: r['built'].vehicle.tyreShadows.geometry.drawRange.count / 6,
        mask: visibility.measure(at(k), project(glass)),
        road,
        fitted: !!r['built'].scene.getObjectByName('Haruna bend rail'),
        backend: r['renderer'].backendName,
      },
    };
  }
  function close() {
    visibility.dispose();
    r.dispose();
    sim.dispose();
  }
  return { still, close };
}
