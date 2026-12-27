import { Slots } from './detail';
import { Winding, Aperture } from '../../../src/audio/motor/electric';
import { roadNoise } from '../../../src/audio/drive-sound';
import { pcm } from '../motor/trace';
import { Resonance } from './resonance';

export async function study(
  trace: number[][],
  key: 'winding' | 'resonance' | 'slots' | 'aperture',
) {
  const ctx = new OfflineAudioContext(2, trace.length * 400, 48000);
  const Model = { winding: Winding, resonance: Resonance, slots: Slots, aperture: Aperture }[key];
  const engine = new Model(ctx, ctx.destination, ctx.destination, roadNoise(ctx));
  for (const [i, r] of trace.entries()) {
    if (i % 2 === 0) continue;
    engine.update(
      { motorRpm: r[8]!, motorKW: r[9]!, regenKW: r[10]!, opening: r[11]! },
      r[3]! / 3.6,
      1,
      (i - 1) / 120,
    );
  }
  const result = await ctx.startRendering();
  return pcm(result);
}
