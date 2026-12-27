import { mountainPreset } from '../../../src/shared/mountain-cars';
import { parseTrack, reverseRoute, circuitLayout } from '../../../src/shared/circuit/track';
import type { DriveView } from '../../../src/shared/drive-view';
import { HeadlessSimulation } from '../../../src/core/simulation';
import { CircuitField } from '../../../src/core/competition/field';
import { RendererController } from '../../../src/renderer';
import { DriveSound } from '../../../src/audio/drive-sound';
import { TrafficSound } from '../../../src/audio/traffic-sound';
import { PassSound } from '../../../src/audio/pass/sound';
import { Scatter } from '../../../src/audio/pass/scatter';
import { Mean } from './mean';
import { Granite } from './granite';
import { ensure, until } from '../load/check';
import { pcm } from '../motor/trace';
import '../../../src/hud/styles.css';

export async function roll(up: boolean, woods = false) {
  const ref = parseTrack(await (await fetch('/circuits/haruna.json')).json(), 'haruna');
  const track = up ? reverseRoute(ref) : ref;
  const at = (k: number) => (up ? ref.points.length - 1 - k : k);
  const start = at(up ? 2076 : 1882),
    end = at(up ? 1884 : 2074);
  const p = mountainPreset(up ? 'nsx' : 'r32'),
    q = mountainPreset(up ? 'r32' : 'nsx');
  const layout = circuitLayout(track, start);
  const sim = await HeadlessSimulation.create({
    layout,
    seed: 71,
    presetId: p.id,
    drivingMode: 'Sport',
  });
  sim.loadPreset(p, true);
  const speed = 12;
  const field = new CircuitField(
    sim,
    track,
    [p, q].map((preset, j) => ({ preset, mode: 'Sport', start: start + j * 3, speed })),
    71,
  );
  const c = field.cars[0]!,
    v = c.state,
    rival = field.cars[1]!.state;
  const r = await RendererController.create(document.querySelector('#canvas-root')!, layout, p);
  r.reserveInstruments(false);
  r.setGraphics('quality');
  await r.showField(field.cars);
  await until(() => !r['media']['pending'] && !r['rivals'][0]!['media']['pending'], 'ready');
  r.circuitTime = up ? 'late_night' : 'midday';
  r.resetVisuals(v);
  const stills: Record<string, string> = {},
    trace: number[][] = [],
    poses: number[][] = [];
  const empty = new Float32Array(0);
  const ctx = new OfflineAudioContext(8, 48000 * 50, 48000);
  const out = ctx.createChannelMerger(8);
  out.connect(ctx.destination);
  function pair(i: number) {
    const bus = ctx.createGain();
    const split = ctx.createChannelSplitter(2);
    bus.connect(split);
    split.connect(out, 0, i);
    split.connect(out, 1, i + 1);
    return bus;
  }
  const a = pair(0),
    b = pair(2),
    own = ctx.createGain(),
    other = ctx.createGain();
  a.gain.value = b.gain.value = 0.65;
  own.connect(a);
  if (!woods) own.connect(b);
  const pass = new PassSound(ctx, own, a, track, 1);
  const alt = woods ? new Mean(ctx, b, false) : new Granite(ctx, b);
  const local = woods ? new Mean(ctx, b) : undefined;
  const car = ctx.createGain();
  car.connect(pass.engine.input);
  if (local) car.connect(local.input);
  other.connect(pass.traffic.input);
  other.connect(alt.input);
  const drive = new DriveSound(ctx, car, ctx.createGain(), undefined, p.mountain);
  const street = new TrafficSound(ctx, other, true, field.sound);
  const sources = [drive.installation!.source, street['rivals']![0]!.source];
  await Promise.all(sources.map((e) => e.prepare()));
  const before = sources.map((e) => e['motor']);
  ensure(before.every(Boolean), 'engine source');
  const tone = ctx.createOscillator(),
    level = ctx.createGain();
  tone.frequency.value = 200;
  level.gain.value = 0.12;
  const checks = [
    new Scatter(ctx, pair(4), false),
    woods ? new Mean(ctx, pair(6), false) : new Granite(ctx, pair(6)),
  ];
  tone.connect(level);
  for (const t of checks) level.connect(t.input);
  tone.start();
  const events: { at: number; k: number; view: DriveView; back: boolean }[] = [];
  const visits = new Set<number>();
  const sites = [1889, 1909, 1926, 1940, 1964, 1976, 1981, 1998, 2021, 2044, 2069];
  const cycle: DriveView[] = [
    'chase',
    'cockpit',
    'hood',
    'cockpit',
    'chase',
    'hood',
    'cockpit',
    'chase',
    'cockpit',
    'hood',
    'chase',
  ];
  try {
    while (c.loc.index < end) {
      ensure(trace.length < 5900, 'stalled');
      for (let j = 0; j < 8; j++) {
        field.roll(speed);
        trace.push([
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
        ]);
        if (j % 2 === 0) continue;
        const k = at(c.loc.index);
        const change = sites.includes(k) && !visits.has(k);
        if (change) {
          const view = cycle[events.length]!,
            back = events.length === 3 || events.length === 8;
          visits.add(k);
          await r.view.select(view);
          r.view.rear = back;
          events.push({ at: trace.length - 2, k, view, back });
        }
        const time = (trace.length - 2) / 120;
        const view = r.view.mode,
          back = r.view.rear;
        pass.update(v, time, view, back, field.sound);
        const t = pass.terrain;
        alt.update(t, time);
        local?.update(t, time);
        for (const check of checks) check.update(t, time);
        drive.update(v, time, false, view, back);
        street.update(v, time, field.sound, view, back, pass.weights);
        ensure(
          !v.totalCollisions && !rival.totalCollisions && pass.weights[0]! > 0.99,
          'drive ' + k,
        );
        poses.push([
          trace.length,
          t.station,
          t.range,
          t.side,
          t.wall,
          t.trees,
          t.valley,
          pass.weights[0]!,
          rival.engineRpm,
          rival.position.x,
          rival.position.z,
          ...(local ? [t.stone, t.leftRange, t.rightRange] : []),
        ]);
        if (change || j === 7) {
          r.renderFrame(v, 1, 1 / 60, 1000 / 60, 1, empty, empty, 0);
          if (change)
            stills[k] = r['renderer'].domElement.toDataURL('image/jpeg', 0.95).split(',')[1]!;
        }
      }
    }
    const audio = await ctx.startRendering();
    ensure(sources.every((e, i) => e['motor'] === before[i]) && events.length === 11, 'retrigger');
    const size = trace.length * 400;
    return {
      info: { stills, trace, poses, events, size },
      chunk(pair: number, from: number) {
        const buf = ctx.createBuffer(2, Math.min(size - from, 4 * 48000), 48000);
        for (let c = 0; c < 2; c++)
          buf
            .getChannelData(c)
            .set(audio.getChannelData(pair * 2 + c).subarray(from, from + buf.length));
        return pcm(buf);
      },
    };
  } finally {
    drive.installation!.dispose();
    street.dispose();
    pass.dispose();
    alt.dispose();
    local?.dispose();
    for (const t of checks) t.dispose();
    r.dispose();
    sim.dispose();
  }
}
