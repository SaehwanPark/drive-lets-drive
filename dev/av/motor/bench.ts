import { MotorControls } from '../../../src/audio/motor/controls';
import { Harmonics } from '../../../src/audio/motor/harmonics';
import { Pulse, registerMotor } from '../../../src/audio/motor/pulse';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import { pull, pcm, type Example } from './trace';

export type Rig = 'pulse' | 'partials';
export async function bench(id: Example, kind: Rig, test: 'pull' | 'fixed' | 'pause' | 'reserve') {
  const paused = test === 'pause';
  const ctx = new OfflineAudioContext(2, 48000 * (paused ? 9 : 8), 48000);
  const level = ctx.createGain();
  level.connect(ctx.destination);
  const spec = mountainPreset(id).mountain!;
  const ctrl = new MotorControls(spec);
  let failed = false;
  if (kind === 'pulse') await registerMotor(ctx);
  const motor =
    kind === 'pulse'
      ? new Pulse(ctx, level, spec, () => {
          failed = true;
        })
      : new Harmonics(ctx, level, spec);
  const trace = await pull(
    id,
    (v) => {
      if (v.tick % 2) return;
      const time = (v.tick - 2) / 120;
      if (test === 'fixed')
        ctrl.read({
          simTimeSec: time,
          gear: 2,
          engineRpm: 4000,
          engineLoad: time >= 4 && time < 6 ? 0 : 1,
        });
      else ctrl.read(v);
      motor.update(ctrl, paused && time >= 4 ? time + 1 : time);
    },
    test === 'reserve',
  );
  if (paused) {
    level.gain.setTargetAtTime(0, 4, 0.016);
    level.gain.setTargetAtTime(1, 5, 0.016);
  }
  const buffer = await ctx.startRendering();
  motor.dispose();
  if (failed) throw Error('processor failed');
  return { ...trace, bytes: pcm(buffer) };
}
