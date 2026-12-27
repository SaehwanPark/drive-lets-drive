import { DriveSound } from '../../../src/audio/drive-sound';
import { pull, pcm } from './trace';

export async function original(id: Parameters<typeof pull>[0]) {
  const ctx = new OfflineAudioContext(2, 48000 * 8, 48000);
  const motor = new DriveSound(ctx, ctx.destination, ctx.createGain());
  const ticks = await pull(id, (v) => {
    if (!(v.tick % 2)) motor.update(v, (v.tick - 2) / 120);
  });
  return { ...ticks, bytes: pcm(await ctx.startRendering()) };
}
