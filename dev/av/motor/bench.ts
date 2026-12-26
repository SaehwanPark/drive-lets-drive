import { StrokeEngine } from '../../../src/audio/motor/engine';
import { measured } from '../../../src/audio/motor/trim';
import { plate } from './valve';
import { fixed, taper } from './trim';
import { mix } from './swap';
import { MotorControls } from '../../../src/audio/motor/controls';
import { Harmonics } from '../../../src/audio/motor/harmonics';
import { Pulse, registerMotor } from '../../../src/audio/motor/pulse';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import { pull, pcm, type Example } from './trace';

export type Rig =
  | 'pulse'
  | 'partials'
  | 'overlap'
  | 'valley'
  | 'running'
  | 'missing'
  | 'fixed'
  | 'taper'
  | 'plate'
  | 'map';
export async function bench(
  id: Example,
  kind: Rig,
  test: 'pull' | 'fixed' | 'pause' | 'reserve' | 'check',
) {
  const paused = test === 'pause';
  const ctx = new OfflineAudioContext(2, 48000 * (paused ? 9 : 8), 48000);
  const level = ctx.createGain();
  level.connect(ctx.destination);
  const spec = mountainPreset(id).mountain!;
  const ctrl = new MotorControls(spec);
  let failed = false;
  const calibration = kind === 'fixed' || kind === 'taper' || kind === 'plate' || kind === 'map';
  const mounted = kind === 'running' || kind === 'missing';
  const trim = ctx.createGain();
  trim.connect(level);
  if (kind === 'fixed') fixed(trim.gain);
  if (mounted) {
    const engine = new StrokeEngine(ctx, level, spec);
    const pending = engine.prepare();
    if (pending !== engine.prepare()) throw Error('Duplicate load');
    await pending;
    if (!!engine['motor'] !== (kind === 'running')) throw Error('Unexpected audio path ' + kind);
    engine.dispose();
  } else if (!calibration && kind !== 'partials') await registerMotor(ctx);
  const ready = test === 'fixed' ? 3.95 : id === 'r32' ? 2.8 : 5.28;
  const restart = mounted ? new StrokeEngine(ctx, trim, spec) : undefined;
  if (restart) {
    await restart.prepare();
    if (!!restart['motor'] !== (kind === 'running')) throw Error('Restart used wrong path');
  }
  const motor = mounted
    ? undefined
    : kind === 'overlap' || kind === 'valley'
      ? mix(
          ctx,
          level,
          ctrl,
          () => {
            failed = true;
          },
          ready,
          kind === 'overlap',
        )
      : kind === 'pulse'
        ? new Pulse(ctx, level, spec, () => {
            failed = true;
          })
        : new Harmonics(ctx, trim, spec);
  const trace = await pull(
    id,
    (v) => {
      if (v.tick % 2) return;
      const time = (v.tick - 2) / 120;
      const state =
        test === 'fixed'
          ? {
              simTimeSec: time,
              gear: 2,
              engineRpm: 4000,
              engineLoad: time >= 4 && time < 6 ? 0 : 1,
            }
          : v;
      const now = paused && time >= 4 ? time + 1 : time;
      ctrl.read(state);
      if (kind === 'taper') taper(trim.gain, ctrl, now);
      if (kind === 'plate') plate(trim.gain, ctrl, now);
      if (kind === 'map') measured(trim.gain, ctrl, now);
      motor?.update(ctrl, now);
      restart?.update(state, now);
    },
    test === 'check' ? 'check' : test === 'reserve',
  );
  if (paused) {
    level.gain.setTargetAtTime(0, 4, 0.016);
    level.gain.setTargetAtTime(1, 5, 0.016);
  }
  const buffer = await ctx.startRendering();
  motor?.dispose();
  restart?.dispose();
  if (failed) throw Error('processor failed');
  return { ...trace, bytes: pcm(buffer) };
}
