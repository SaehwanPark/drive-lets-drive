import { MotorControls } from '../../../src/audio/motor/controls';
import { Harmonics } from '../../../src/audio/motor/harmonics';
import { Pulse, registerMotor } from '../../../src/audio/motor/pulse';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import { pcm } from './trace';

export async function dynamometer(primary: boolean) {
  const spec = mountainPreset('r32').mountain!;
  const ctx = new OfflineAudioContext(2, 32 * 48000, 48000);
  const ctrl = new MotorControls(spec);
  if (primary) await registerMotor(ctx);
  let fail = false;
  const voice = primary
    ? new Pulse(ctx, ctx.destination, spec, () => {
        fail = true;
      })
    : new Harmonics(ctx, ctx.destination, spec);
  let t = 0;
  for (const engineLoad of [0, 0.4, 0.7, 1])
    for (let engineRpm = 1000; engineRpm <= 8000; engineRpm += 1000) {
      ctrl.read({ engineLoad, engineRpm, gear: 3, simTimeSec: t });
      voice.update(ctrl, t++);
    }
  const audio = await ctx.startRendering();
  voice.dispose();
  if (fail) throw Error('Processor stopped');
  return pcm(audio);
}
