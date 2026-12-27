import type { Spot } from './drive';
import { CircuitEffects } from '../../../src/audio/circuit-effects';
import { DriveSound } from '../../../src/audio/drive-sound';
import { DEFAULT_MIX } from '../../../src/shared/audio-mix';
import { parseTrack } from '../../../src/shared/circuit/track';
import { ensure } from '../load/check';
import { pcm } from '../motor/trace';

export async function slabs(frames: Spot[], plan: 'before' | 'box' | 'axles') {
  const track = parseTrack(await (await fetch('/circuits/north.json')).json(), 'north');
  const count = frames.length * 800;
  const ctx = new OfflineAudioContext(4, count, 48000);
  const output = ctx.createChannelMerger(4);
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

  meters(road, 1);
  const effects = new CircuitEffects(ctx, road, channel(DEFAULT_MIX.traffic), track);
  const motor = new DriveSound(
    ctx,
    drive,
    road,
    undefined,
    undefined,
    'ff_compact',
    plan === 'before' ? undefined : track,
  );
  await Promise.all([effects.ready, motor.installation!.source.prepare()]);
  ensure(motor.installation?.source['motor'], 'engine');
  const events = [];
  for (const [j, row] of frames.entries()) {
    const v = row.state;
    const t = j / 60;
    motor.update(v, t, effects.hasTyre, 'chase');
    effects.update(v, t);
    if (j && v.gear !== frames[j - 1]!.state.gear)
      effects.shift(v.gear > frames[j - 1]!.state.gear, t);
    const hits = motor['joints']?.pickup.pressure;
    if (hits?.some((h) => h > 0))
      events.push({
        tick: v.tick,
        distance: row.distance,
        pressure: Array.from(hits),
        surface: v.dominantSurface,
      });
  }
  const rendered = await ctx.startRendering();
  const mix = ctx.createBuffer(2, count, 48000);
  for (let c = 0; c < 2; c++) mix.copyToChannel(rendered.getChannelData(c), c);
  const levels = [];
  for (let i = 0; i < count; i += 4800) {
    const energy = [];
    for (let ch = 0; ch < 4; ch++) {
      const samples = rendered.getChannelData(ch);
      let e = 0;
      for (let n = i; n < Math.min(i + 4800, count); n++) e += samples[n]! ** 2;
      ensure(Number.isFinite(e), 'signal');
      energy.push(e);
    }
    levels.push(energy);
  }
  motor.installation!.dispose();
  effects.dispose();
  return { raw: pcm(mix), events, levels };
}
