import { StreetSound } from '../../../src/audio/streets';
import { TrafficSound } from '../../../src/audio/traffic-sound';
import type { NpcRenderBuffer } from '../../../src/shared/phase2-types';
import type { VehicleSnapshot } from '../../../src/shared/types';
import { PHILLY_GRAPH, PHILLY_WORLD_LAYOUT } from '../../../src/data/philly-city';
import { room } from './room';
export type Sample = { v: VehicleSnapshot; npcs: NpcRenderBuffer };
import { DriveSound } from '../../../src/audio/drive-sound';
import { DEFAULT_MIX } from '../../../src/shared/audio-mix';

import { ensure } from '../load/check';
import { pcm } from '../motor/trace';

export async function streetMix(frames: Sample[], plan: 'before' | 'room' | 'windows') {
  const space = { graph: PHILLY_GRAPH, masts: PHILLY_WORLD_LAYOUT.street!.signals };
  const count = frames.length * 2400;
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
  const sound = plan === 'before' ? undefined : new StreetSound(ctx, drive, traffic);
  const other = new TrafficSound(
    ctx,
    sound?.traffic.inlet ?? traffic,
    false,
    undefined,
    undefined,
    sound?.noise,
  );
  const motor = new DriveSound(
    ctx,
    sound?.engine.inlet ?? drive,
    road,
    undefined,
    undefined,
    'ff_compact',
  );
  await motor.installation!.source.prepare();
  ensure(motor.installation?.source['motor'], 'motor');
  const chamber = plan === 'room' ? room(ctx, sound!) : undefined;
  if (sound) {
    meters(sound.engine.wet, 1);
    meters(sound.traffic.wet, 2);
  }
  meters(traffic, 3);
  const events = [];
  for (const [j, { v, npcs }] of frames.entries()) {
    const t = j / 20;
    motor.update(v, t, false, 'chase');
    sound?.update(v, t, space, npcs);
    chamber?.(t);
    other.update(v, t, npcs);
    if (sound) {
      const { range, side, level, pass, pan, mast, click, switchSide } = sound.position;
      events.push({
        tick: v.tick,
        range: [...range],
        level: [...level],
        side: [...side],
        pass,
        pan,
        mast,
        click,
        switchSide,
      });
    }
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
  sound?.dispose();
  other.dispose();
  return { raw: pcm(mix), events, levels };
}
