import { mountainPreset } from '../../../src/shared/mountain-cars';
import { circuitLayout, parseTrack, reverseRoute } from '../../../src/shared/circuit/track';
import { HeadlessSimulation } from '../../../src/core/simulation';
import { CircuitField } from '../../../src/core/competition/field';
import { RendererController } from '../../../src/renderer';
import { DriveSound } from '../../../src/audio/drive-sound';
import { TrafficSound } from '../../../src/audio/traffic-sound';
import { CircuitEffects } from '../../../src/audio/circuit-effects';
import { PassSound } from '../../../src/audio/pass/sound';
import { ensure, until } from '../load/check';
import { pcm } from '../motor/trace';
import { transmission } from './arc';
import { live } from './live';
import { Granite } from './granite';
import { Scatter } from '../../../src/audio/pass/scatter';
import '../../../src/hud/styles.css';

const places = [
  ['above', 1909, 2050, 'chase', 0],
  ['below', 1940, 2023, 'cockpit', 0],
  ['opposite', 1965, 1995, 'hood', 0],
  ['turn', 1972, 1988, 'chase', 0],
  ['exit', 1974, 1986, 'cockpit', 0],
  ['curve', 1962, 1977, 'chase', 0],
  ['long', 1906, 1924, 'hood', 0],
  ['near', 2037, 2050, 'chase', 0],
  ['left', 1909, 1909, 'chase', -1.7],
  ['right', 1909, 1909, 'chase', 1.7],
  ['rear', 1909, 1909, 'cockpit', 1.7],
] as const;
export async function arm(up: boolean) {
  const ref = parseTrack(await (await fetch('/circuits/haruna.json')).json(), 'haruna');
  const track = up ? reverseRoute(ref) : ref;
  const at = (k: number) => (up ? ref.points.length - 1 - k : k);
  const p = mountainPreset(up ? 'nsx' : 'r32'),
    other = mountainPreset(up ? 'r32' : 'nsx');
  const layout = circuitLayout(track, at(1909));
  const sim = await HeadlessSimulation.create({
    layout,
    presetId: p.id,
    seed: 71,
    drivingMode: 'Sport',
  });
  sim.loadPreset(p, true);
  const field = new CircuitField(
    sim,
    track,
    [p, other].map((preset, i) => ({
      preset,
      mode: 'Sport',
      start: at(1909 + i * 3),
      speed: 14 + i * 5,
    })),
    71,
  );
  const v = field.cars[0]!.state,
    w = field.cars[1]!.state,
    cars = field.sound;
  const r = await RendererController.create(document.querySelector('#canvas-root')!, layout, p);
  r.setGraphics('quality');
  r.reserveInstruments(false);
  r.circuitTime = up ? 'late_night' : 'midday';
  await r.showField(field.cars);
  const local = r['media'],
    rival = r['rivals'][0]!['media'];
  await until(() => !local['pending'] && !rival['pending'], 'models');
  ensure(
    local.current?.id === p.mountain!.id && rival.current?.parts.id === other.mountain!.id,
    'both cars',
  );
  const empty = new Float32Array(0);
  async function setup(j: number) {
    const [key, a, b, view, lateral] = places[j]!;
    const rear = key === 'rear';
    field.entries[0]!.start = at(up ? b : a);
    field.entries[1]!.start = at(up ? a : b) - (rear ? 2 : 0);
    field.entries[0]!.lateral = -lateral;
    field.entries[1]!.lateral = lateral;
    field.reset();
    const trace = [];
    for (let t = 0; t < 12; t++) {
      field.roll(16);
      trace.push([
        v.tick,
        v.position.x,
        v.position.y,
        v.position.z,
        v.engineRpm,
        w.position.x,
        w.position.y,
        w.position.z,
        w.engineRpm,
        cars.routeMetres![0],
      ]);
    }
    ensure(
      !v.totalCollisions && !w.totalCollisions && cars.routeMetres![0] === field.cars[1]!.loc.s,
      'position',
    );
    await r.view.select(view);
    r.view.rear = rear;
    r.resetVisuals(v);
    for (let t = 0; t < 4; t++) r.renderFrame(v, 1, 1 / 60, 1000 / 60, 1, empty, empty, 0);
    const jpg = r['renderer'].domElement.toDataURL('image/jpeg', 0.95).split(',')[1]!;
    const d = Math.hypot(v.position.x - w.position.x, v.position.z - w.position.z);
    return {
      key,
      jpg,
      trace,
      d,
      arc: Math.abs(field.cars[0]!.loc.s - cars.routeMetres![0]!),
      view,
      rear,
    };
  }
  async function record(plan: 'arc' | 'sight' | 'dry' | 'mirror' | 'granite') {
    const ctx = new OfflineAudioContext(4, 168000, 48000);
    const merge = ctx.createChannelMerger(4);
    merge.connect(ctx.destination);
    function stem(i: number) {
      const split = ctx.createChannelSplitter(2);
      split.connect(merge, 0, i);
      split.connect(merge, 1, i + 1);
      return split;
    }
    const own = stem(0),
      away = stem(2);
    const room = new PassSound(ctx, own, away, track, 1);
    const original = plan === 'arc' || plan === 'sight';
    const alternate = original
      ? new Scatter(ctx, away)
      : plan === 'granite'
        ? new Granite(ctx, away)
        : undefined;
    const target = plan === 'dry' ? away : (alternate?.input ?? room.traffic.input);
    const driver = new DriveSound(
      ctx,
      plan === 'dry' ? own : room.engine.input,
      ctx.createGain(),
      undefined,
      p.mountain,
    );
    const traffic = new TrafficSound(ctx, target, true, cars);
    const fx = new CircuitEffects(ctx, ctx.createGain(), target);
    const engines = [driver.installation!.source, traffic['rivals']![0]!.source];
    await Promise.all([fx.ready, ...engines.map((e) => e.prepare())]);
    ensure(fx.voices === 4 && engines.every((e) => e['motor']), 'four samples, two motors');
    const view = r.view.mode,
      back = r.view.rear;
    for (let i = 0; i < 420; i += 2) {
      const now = i / 120;
      room.update(v, now, view, back, cars);
      const t = room.terrain;
      alternate?.update(t, now);
      if (plan === 'arc')
        room.weights[0] = transmission(
          cars.routeMetres![0]! - t.s,
          Math.hypot(cars.posX[0]! - v.position.x, cars.posZ[0]! - v.position.z),
        );
      if (plan === 'dry') room.weights[0] = 1;
      driver.update(v, now, false, view, back);
      traffic.update(v, now, cars, view, back, room.weights);
      fx.update(v, now, cars, room.weights, !original && plan !== 'dry' && back);
    }
    const audio = await ctx.startRendering();
    const mix = ctx.createBuffer(2, 144000, 48000);
    const levels = [];
    for (let ch = 0; ch < 2; ch++) {
      const x = audio.getChannelData(ch).subarray(24000),
        y = audio.getChannelData(ch + 2).subarray(24000);
      const out = mix.getChannelData(ch);
      const rms = (a: Float32Array) => Math.sqrt(a.reduce((s, n) => s + n * n, 0) / a.length);
      for (let i = 0; i < out.length; i++) out[i] = 0.6 * x[i]! + 0.6 * y[i]!;
      levels.push([rms(x), rms(y), y.reduce((m, n) => Math.max(m, Math.abs(n)), 0)]);
    }
    const selected = traffic['selection'].indices[0];
    const wake = fx['wake']!.level.value;
    ensure(
      engines.every((e) => e['motor']),
      'engines',
    );
    traffic.dispose();
    driver.installation!.dispose();
    fx.dispose();
    alternate?.dispose();
    room.dispose();
    return { pcm: pcm(mix), levels, weight: room.weights[0], selected, wake };
  }
  return {
    live: () => live(field, r),
    count: places.length,
    setup,
    record,
    close() {
      r.dispose();
      sim.dispose();
    },
  };
}
