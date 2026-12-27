import { StreetSound } from '../../../src/audio/streets';
import { Cues } from '../../../src/audio/cues';
import { box } from './stone';
import { gates } from '../../../src/data/skills-course';
import { PHILLY_GRAPH, PHILLY_WORLD_LAYOUT } from '../../../src/data/philly-city';
import type { Point } from './route';
import { DriveSound } from '../../../src/audio/drive-sound';
import { DEFAULT_MIX } from '../../../src/shared/audio-mix';

import { ensure } from '../load/check';
import { pcm } from '../motor/trace';

export async function crossingMix(frames: Point[], plan: 'before' | 'stone' | 'steel') {
  const space = {
    graph: PHILLY_GRAPH,
    masts: PHILLY_WORLD_LAYOUT.street!.signals,
    spans: plan === 'before' ? [] : PHILLY_WORLD_LAYOUT.street!.spans,
  };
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

  const guidance = channel(DEFAULT_MIX.guidance);
  const cues = new Cues(ctx, guidance, road);
  const sound = new StreetSound(ctx, drive, traffic);
  const countKnocks = plan === 'stone' ? box(ctx, sound, cues) : undefined;
  const motor = new DriveSound(ctx, sound.engine.inlet, road, undefined, undefined, 'ff_compact');
  await motor.installation!.source.prepare();
  ensure(motor.installation?.source['motor'], 'motor');
  meters(sound.engine.wet, 1);
  meters(guidance, 2);
  meters(drive, 3);
  const events = [];
  let duck = false;
  for (const [i, { v, gate }] of frames.entries()) {
    const t = i / 20,
      prev = frames[i - 1]?.gate;
    let cue;
    if (gate !== undefined && prev !== undefined && gate === prev + 1 && plan !== 'before') {
      const a = gates[prev]!,
        b = gates[gate]!;
      cue = countKnocks ? countKnocks(a, b, t) : cues.exercise(v, a, b, t);
    }
    if (duck !== t < cues.quietUntil) {
      duck = !duck;
      drive.gain.setTargetAtTime(DEFAULT_MIX.drive * (duck ? 0.48 : 1), t, duck ? 0.016 : 0.24);
    }
    motor.update(v, t, false, 'chase');
    sound.update(v, t, gate === undefined ? space : undefined);
    const { deck, rib } = sound.position;
    events.push({ tick: v.tick, t, gate, deck, rib, cue, x: v.position.x, z: v.position.z });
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
  sound.dispose();
  cues.panel.dispose();
  return { raw: pcm(mix), events, levels };
}
