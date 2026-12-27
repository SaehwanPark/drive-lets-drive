import { mountainPreset } from '../../../src/shared/mountain-cars';
import { parseTrack, reverseRoute, circuitLayout } from '../../../src/shared/circuit/track';
import { cameraViews, type DriveView } from '../../../src/shared/drive-view';
import { HeadlessSimulation } from '../../../src/core/simulation';
import { RendererController } from '../../../src/renderer';
import { DriveSound } from '../../../src/audio/drive-sound';
import { PassTerrain } from '../../../src/audio/pass/terrain';
import { Face } from './face';
import { Chamber } from './chamber';
import { makeInput } from '../../headless/scenarios';
import { pcm, type Example } from '../motor/trace';
import { ensure, until } from '../load/check';
import '../../../src/hud/styles.css';

import { Scatter } from '../../../src/audio/pass/scatter';
import { Courses } from './courses';
export const variants = { face: Face, chamber: Chamber, courses: Courses, scatter: Scatter };
type Plan = keyof typeof variants | 'dry';

export async function bench(id: Example, up: boolean) {
  const ref = parseTrack(await (await fetch('/circuits/haruna.json')).json(), 'haruna');
  const track = up ? reverseRoute(ref) : ref;
  const at = (k: number) => (up ? ref.points.length - 1 - k : k);
  const p = mountainPreset(id);
  const layout = circuitLayout(track, at(1909));
  const sim = await HeadlessSimulation.create({
    layout,
    seed: 71,
    presetId: p.id,
    drivingMode: 'Sport',
  });
  sim.loadPreset(p, true);
  const field = sim.createCircuitField([{ preset: p, mode: 'Sport' }]);
  const v = sim.getSnapshot();
  const r = await RendererController.create(document.querySelector('#canvas-root')!, layout, p);
  r.reserveInstruments(false);
  r.setGraphics('quality');
  await until(() => !r['media']['pending'], 'body');
  ensure(
    r['media'].current?.id === id && r['built'].scene.getObjectByName('Haruna bend frame'),
    'body and wall',
  );
  r.circuitTime = up ? 'late_night' : 'midday';
  const empty = new Float32Array(0),
    input = makeInput(0.18);
  function stage(k: number) {
    sim.loop.reset();
    field.stage(0, at(k), 0, 12);
    const trace: number[][] = [];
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
    return trace;
  }
  async function play(plan: Plan, view: DriveView, reserve = false) {
    const keys = reserve ? (up ? [2034, 1985] : [1917, 1977]) : [1909, 1981, 2040, 1940];
    const ctx = new OfflineAudioContext(2, keys.length * 168000, 48000);
    const room = plan === 'dry' ? undefined : new variants[plan](ctx, ctx.destination);
    const driver = new DriveSound(
      ctx,
      room?.input ?? ctx.destination,
      ctx.createGain(),
      undefined,
      p.mountain,
    );
    const engine = driver.installation!.source;
    await engine.prepare();
    ensure(engine['motor'], 'motor');
    const samples = [];
    const terrain = new PassTerrain(track);
    await r.view.select(view);
    for (const [j, k] of keys.entries()) {
      const trace = stage(k);
      const snapshot = {
        ...v,
        gear: 2,
        engineRpm: 4000,
        engineLoad: reserve ? 0.69 : 0.82,
        freelookYaw: 0,
      };
      terrain.sample(snapshot, view);
      ensure(Math.abs(terrain.station - k) < 0.7, 'station ' + terrain.station);
      for (let i = 0; i < 420; i += 2) {
        const now = (420 * j + i) / 120;
        snapshot.simTimeSec = now;
        room?.update(terrain, now);
        driver.update(snapshot, now, false, view);
      }
      r.resetVisuals(snapshot);
      for (let step = 0; step < 3; step++)
        r.renderFrame(snapshot, 1, 1 / 60, 1000 / 60, 1, empty, empty, 0);
      const eye = r['cameraRig'].camera.position.toArray();
      const jpg = r['renderer'].domElement.toDataURL('image/jpeg', 0.955).split(',')[1]!;
      samples.push({
        trace,
        eye,
        jpg,
        k,
        view,
        id,
        up,
        range: terrain.range,
        wall: terrain.wall,
        side: terrain.side,
        forest: terrain.trees,
        open: terrain.valley,
      });
    }
    const buffer = await ctx.startRendering();
    ensure(engine['motor'], 'processor');
    driver.installation!.dispose();
    room?.dispose();
    return { samples, raw: pcm(buffer) };
  }
  return {
    play,
    views: cameraViews,
    close() {
      r.dispose();
      sim.dispose();
    },
  };
}
