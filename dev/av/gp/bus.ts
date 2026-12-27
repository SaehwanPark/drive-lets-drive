import type { Point } from './grid';
import { CircuitEffects } from '../../../src/audio/circuit-effects';
import { DriveSound } from '../../../src/audio/drive-sound';
import { TrafficSound } from '../../../src/audio/traffic-sound';
import { motorSpec } from '../../../src/audio/motor/spec';
import { PitFront, PitSend } from '../../../src/audio/gp-pits';
import { Arcade } from './arcade';
import { createNpcRenderBuffer } from '../../../src/shared/phase2-types';
import { DEFAULT_MIX } from '../../../src/shared/audio-mix';
import { firingHz } from '../../../src/shared/street-engines';
import { yawFromQuat } from '../../../src/shared/math';
import { parseTrack } from '../../../src/shared/circuit/track';
import { ensure } from '../load/check';
import { pcm } from '../motor/trace';

export async function pitSound(frames: Point[], plan: 'arcade' | 'gallery' | 'before') {
  const track = parseTrack(await (await fetch('/circuits/gp.json')).json(), 'gp');
  const count = frames.length * 1600;
  const ctx = new OfflineAudioContext(8, count, 48000);
  const output = ctx.createChannelMerger(8);
  output.connect(ctx.destination);
  function meters(node: AudioNode, n: number) {
    const pair = ctx.createChannelSplitter(2);
    node.connect(pair);
    pair.connect(output, 0, n * 2);
    pair.connect(output, 1, n * 2 + 1);
  }
  const sum = ctx.createGain();
  sum.gain.value = DEFAULT_MIX.master;
  const ceiling = ctx.createDynamicsCompressor();
  ceiling.threshold.value = -2;
  ceiling.ratio.value = 18;
  ceiling.knee.value = 1;
  ceiling.attack.value = 0.001;
  ceiling.release.value = 0.12;
  sum.connect(ceiling);
  meters(ceiling, 0);
  function channel(level: number) {
    const send = ctx.createGain();
    send.gain.value = level;
    send.connect(sum);
    return send;
  }
  const drive = channel(DEFAULT_MIX.drive);
  const road = channel(DEFAULT_MIX.drive);
  const traffic = channel(DEFAULT_MIX.traffic);
  const crowd = channel(DEFAULT_MIX.traffic);
  meters(crowd, 2);
  meters(traffic, 3);
  const Room = plan === 'arcade' ? Arcade : PitSend;
  const first = new Room(ctx, drive, 1),
    second = new Room(ctx, traffic, 0.68);
  meters(first.wet, 1);
  const wall = new PitFront(track);
  const effects = new CircuitEffects(ctx, road, crowd, track);
  const powertrains = frames[0]!.poses.slice(1);
  const cars = {
    ...createNpcRenderBuffer(7),
    count: 7,
    models: Array.from({ length: 7 }, () => undefined),
    powertrains,
    firingHz: new Float32Array(7),
  };
  const rivals = new TrafficSound(
    ctx,
    second.input,
    true,
    cars,
    motorSpec(undefined, undefined, 'ff_compact'),
  );
  const motor = new DriveSound(ctx, first.input, road, undefined, undefined, 'ff_compact');
  const units = [motor.installation, ...rivals['rivals']!];
  await Promise.all([effects.ready, ...units.map((u) => u?.source.prepare())]);
  ensure(units.length === 8 && units.every((u) => u?.source['motor']), '8 active engines');
  ensure(effects['audience'], 'stand');
  const events = [];
  for (const [j, row] of frames.entries()) {
    const t = j / 30,
      v = row.poses[0]!;
    for (let i = 0; i < 7; i++) {
      const o = (powertrains[i] = row.poses[i + 1]!);
      cars.id[i] = i + 1;
      cars.posX[i] = o.position.x;
      cars.posY[i] = o.position.y;
      cars.posZ[i] = o.position.z;
      cars.yawRad[i] = yawFromQuat(o.rotation);
      cars.speedMs[i] = o.speedMs;
      cars.firingHz[i] = firingHz(o);
    }
    motor.update(v, t, effects.hasTyre, 'chase');
    wall.follow(v, false);
    if (plan === 'before') wall.gain = 0;
    first.update(wall, t, 'chase');
    second.update(wall, t, 'chase');
    rivals.update(v, t, cars);
    effects.update(v, t, cars);
    const previous = frames[j - 1];
    if (previous && row.tick === previous.tick + 4 && previous.poses[0]!.gear !== v.gear)
      effects.shift(v.gear > previous.poses[0]!.gear, t);
    if (j % 6 === 0)
      events.push([row.tick, row.distances[0], row.rank[0], wall.gain, wall.pan, wall.range]);
  }
  const rendered = await ctx.startRendering();
  const mix = ctx.createBuffer(2, count, 48000);
  for (let c = 0; c < 2; c++) mix.copyToChannel(rendered.getChannelData(c), c);
  const levels = [];
  for (let i = 0; i < count; i += 4800) {
    const energy = [];
    for (let ch = 0; ch < 8; ch++) {
      const samples = rendered.getChannelData(ch);
      let e = 0;
      for (let n = i; n < Math.min(i + 4800, count); n++) e += samples[n]! ** 2;
      ensure(Number.isFinite(e), 'signal');
      energy.push(e);
    }
    levels.push(energy);
  }
  motor.installation!.dispose();
  rivals.dispose();
  effects.dispose();
  first.dispose();
  second.dispose();
  return { raw: pcm(mix), events, levels };
}
