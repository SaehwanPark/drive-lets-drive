import { roadNoise } from '../../../src/audio/drive-sound';
import { Pulses } from './pulses';
import { Manifold, RacePlus as Plume } from '../../../src/audio/motor/one';
import { pcm } from '../motor/trace';

import { Ceramic } from './detail';
import { BankPair, Sprint as Casing } from '../../../src/audio/motor/sprint';
import { Open } from './open';
import { Turbulence } from './regeneration';
const types = {
  casing: Casing,
  turbulence: Turbulence,
  pair: BankPair,
  open: Open,
  pulses: Pulses,
  manifold: Manifold,
  plume: Plume,
  ceramic: Ceramic,
};
export type Type = keyof typeof types;
export async function study(trace: number[][], key: Type) {
  const ctx = new OfflineAudioContext(4, trace.length * 400, 48000);
  const mix = ctx.createChannelMerger(4);
  mix.connect(ctx.destination);
  const front = ctx.createGain(),
    bay = ctx.createGain(),
    rear = ctx.createGain();
  const unit = new types[key](ctx, front, bay, rear, roadNoise(ctx));
  // A narrow stereo image and a simultaneous pair of isolated front & rear stems.
  const stereo = ctx.createStereoPanner();
  stereo.pan.value = 0.16;
  const sides = ctx.createChannelSplitter(2);
  rear.connect(stereo);
  bay.connect(stereo);
  front.connect(stereo);
  stereo.connect(sides);
  sides.connect(mix, 0, 0);
  sides.connect(mix, 1, 1);
  front.connect(mix, 0, 2);
  rear.connect(mix, 0, 3);
  for (const [i, r] of trace.entries()) {
    if (i % 2 === 0) continue;
    unit.update(
      {
        frontKW: r[23]!,
        engineKW: r[21]!,
        crankKW: r[22]!,
        generatorKW: r[24]!,
        compressorKW: r[25]!,
        ventRad: r[27]!,
      },
      { motorRpm: r[8]!, regenKW: r[10]! },
      r[20]!,
      r[28]!,
      r[3]! / 3.6,
      1,
      (i - 1) / 120,
      r[7]!,
    );
  }
  const snd = await ctx.startRendering();
  const stereoPcm = pcm(snd);
  snd.copyToChannel(snd.getChannelData(2), 0);
  snd.copyToChannel(snd.getChannelData(3), 1);
  return { stereoPcm, stems: pcm(snd) };
}
