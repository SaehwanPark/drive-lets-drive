import { mountainPreset } from '../../../src/shared/mountain-cars';
import { parseTrack, reverseRoute, circuitLayout } from '../../../src/shared/circuit/track';
import { HeadlessSimulation } from '../../../src/core/simulation';
import { CircuitField } from '../../../src/core/competition/field';
import { RendererController } from '../../../src/renderer';
import { ensure, until, tick } from '../load/check';
import '../../../src/hud/styles.css';

export async function traverse(up: boolean) {
  const ref = parseTrack(await (await fetch('/circuits/haruna.json')).json(), 'haruna');
  const track = up ? reverseRoute(ref) : ref;
  const at = (k: number) => (up ? ref.points.length - 1 - k : k);
  const start = at(up ? 2076 : 1882),
    end = at(up ? 1884 : 2074);
  const p = mountainPreset(up ? 'nsx' : 'r32');
  const layout = circuitLayout(track, start);
  const sim = await HeadlessSimulation.create({
    layout,
    seed: 71,
    presetId: p.id,
    drivingMode: 'Sport',
  });
  sim.loadPreset(p, true);
  const speed = 12;
  const field = new CircuitField(sim, track, [{ preset: p, mode: 'Sport', start, speed }], 71);
  const c = field.cars[0]!,
    v = c.state;
  const r = await RendererController.create(document.querySelector('#canvas-root')!, layout, p);
  r.reserveInstruments(false);
  r.setGraphics('quality');
  await until(() => !r['media']['pending'], 'body');
  ensure(r['media'].current?.id === p.mountain!.id, 'loaded');
  const empty = new Float32Array(0);
  r.circuitTime = up ? 'late_night' : 'midday';
  r.resetVisuals(v);
  const frames: number[][] = [],
    trace: number[][] = [],
    stills: { [key: string]: string } = {};
  const sites = [1889, 1909, 1940, 1965, 1976, 1981, 1986, 1995, 2021, 2044, 2069];
  function advance() {
    field.roll(speed);
    return [
      v.tick,
      c.loc.index,
      c.loc.s,
      v.position.x,
      v.position.y,
      v.position.z,
      v.rotation.x,
      v.rotation.y,
      v.rotation.z,
      v.rotation.w,
      v.gear,
      v.engineRpm,
      v.speedKmh,
      v.groundedWheels,
      v.totalCollisions,
    ];
  }
  try {
    while (c.loc.index < end) {
      ensure(trace.length < 7800, 'stalled');
      for (let j = 0; j < 8; j++) trace.push(advance());
      r.renderFrame(v, 1, 8 / 120, 8000 / 120, 1, empty, empty, 0);
      const i = at(c.loc.index);
      frames.push([trace.length, i, ...r['cameraRig'].camera.position.toArray()]);
      if (sites.includes(i) && !stills[i])
        stills[i] = r['renderer'].domElement.toDataURL('image/jpeg', 0.94).split(',')[1]!;
      if (frames.length % 12 === 0) await tick();
    }
    ensure(Object.keys(stills).length === sites.length, 'crossings');
    field.reset();
    r.resetVisuals(v);
    for (const row of trace) {
      const replay = advance();
      ensure(
        replay.every((n, i) => n === row[i]),
        'diverged ' + JSON.stringify({ row, replay }),
      );
    }
    return {
      trace,
      frames,
      stills,
      fitted: !!r['built'].scene.getObjectByName('Haruna bend rail'),
    };
  } finally {
    r.dispose();
    sim.dispose();
  }
}
