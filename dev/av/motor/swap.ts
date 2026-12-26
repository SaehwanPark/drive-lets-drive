import { Harmonics } from '../../../src/audio/motor/harmonics';
import { Pulse } from '../../../src/audio/motor/pulse';
import type { MotorControls } from '../../../src/audio/motor/controls';
import { overlap } from '../../../src/audio/motor/crossfade';
import { valley } from './valley';

export function mix(
  ctx: BaseAudioContext,
  into: AudioNode,
  signals: MotorControls,
  fail: () => void,
  ready: number,
  immediate: boolean,
) {
  const dry = ctx.createGain(),
    wet = ctx.createGain();
  dry.connect(into);
  wet.connect(into);
  const native = new Harmonics(ctx, dry, signals.spec);
  const worklet = new Pulse(ctx, wet, signals.spec, fail);
  wet.gain.value = 0;
  let done = false;
  return {
    update(c: MotorControls, now: number) {
      native.update(c, now);
      worklet.update(c, now);
      if (done || now < ready) return;
      if (immediate) overlap(dry.gain, wet.gain, now);
      else if (c.load < 0.18 || now >= ready + 1.6) valley(dry.gain, wet.gain, now);
      else return;
      done = true;
    },
    dispose() {
      if (!done) throw Error('Never attached');
      native.dispose();
      worklet.dispose();
    },
  };
}
