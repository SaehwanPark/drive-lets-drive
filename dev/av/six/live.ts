import { mountainPreset } from '../../../src/shared/mountain-cars';
import { DriveSound } from '../../../src/audio/drive-sound';
import { pcm, pull, type Example } from '../motor/trace';
import { ensure } from '../load/check';

export async function ride(id: Example, offline: boolean) {
  const ctx = new OfflineAudioContext(2, 8 * 48000, 48000);
  const drive = new DriveSound(
    ctx,
    ctx.destination,
    ctx.createGain(),
    undefined,
    mountainPreset(id).mountain,
  );
  const engine = drive.installation!.source;
  await engine.prepare();
  ensure(!!engine['motor'] !== offline, 'worklet state');
  const result = await pull(id, (v) => {
    if (!(v.tick % 2)) drive.update(v, (v.tick - 2) / 120, false, 'chase');
  });
  const audio = await ctx.startRendering();
  ensure(!!engine['motor'] !== offline, 'render state');
  drive.installation!.dispose();
  ensure(!engine.voices, 'disposal');
  return { ...result, raw: pcm(audio) };
}
