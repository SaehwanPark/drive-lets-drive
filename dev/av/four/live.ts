import { mountainPreset, type MountainCar } from '../../../src/shared/mountain-cars';
import { DriveSound } from '../../../src/audio/drive-sound';
import { pcm, pull } from '../motor/trace';
import { ensure } from '../load/check';
import { pairs } from '../../../src/audio/motor/six-wave';
import { pipes } from './six-wave';
import { pathPhase } from '../../../src/audio/motor/path-phase';
import { bank } from '../../../src/audio/motor/bank';
import { portsWave } from './ports-wave';
import { progression } from './progression';
import { spacing } from './spacing';
import { flows } from '../../../src/audio/motor/flows';

export type Native = 'spacing' | 'flows' | 'native' | 'fitted';
export async function ride(id: MountainCar, version: Native, fixed: boolean) {
  const ctx = new OfflineAudioContext(2, 8 * 48000, 48000);
  const create = ctx.createPeriodicWave.bind(ctx);
  let index = 0;
  if (version === 'spacing' || version === 'flows') {
    const build =
      id === 'ae86'
        ? version === 'spacing'
          ? bank
          : portsWave
        : id === 'evo6'
          ? version === 'spacing'
            ? pathPhase
            : progression
          : version === 'spacing'
            ? spacing
            : flows;
    ctx.createPeriodicWave = (real, imag, options) => {
      const x = new Float32Array(real),
        y = new Float32Array(imag);
      if (x.length === 193) {
        if (id === 'gt2' || id === 'gt3')
          (version === 'spacing' ? pairs : pipes)(x, y, index++, id === 'gt2');
        else build(x, y, index++);
      }
      return create(x, y, options);
    };
  }
  const drive = new DriveSound(
    ctx,
    ctx.destination,
    ctx.createGain(),
    mountainPreset(id).track?.model,
    mountainPreset(id).mountain,
  );
  if (version === 'spacing' || version === 'flows') ensure(index === 4, 'native parts');
  const engine = drive.installation!.source;
  await engine.prepare();
  const live = version === 'fitted';
  ensure(!!engine['motor'] === live, 'worklet state');
  const result = await pull(id, (v) => {
    if (!(v.tick % 2)) {
      const now = (v.tick - 2) / 120;
      if (fixed)
        drive.installation!.local(
          { ...v, gear: 2, engineRpm: 4000, engineLoad: now < 4 || now >= 6 ? 1 : 0 },
          now,
          'chase',
          false,
        );
      else drive.update(v, now, false, 'chase');
    }
  });
  const audio = await ctx.startRendering();
  ensure(!!engine['motor'] === live, 'render state');
  drive.installation!.dispose();
  ensure(!engine.voices, 'disposal');
  return { ...result, raw: pcm(audio) };
}
