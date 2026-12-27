import type { StreetSound } from '../../../src/audio/streets';
import type { Cues, Target } from '../../../src/audio/cues';
// Treat a span as a single masonry box with three long echoes. At the
// yard prefer counted knocks over a pitch bend indicating the next action.
export function box(ctx: BaseAudioContext, sound: StreetSound, cues: Cues) {
  const nodes = [0.052, 0.093, 0.144].map((delay, i) => {
    const d = ctx.createDelay(0.2);
    d.delayTime.value = delay;
    const gain = ctx.createGain();
    gain.gain.value = 0;
    const pan = ctx.createStereoPanner();
    pan.pan.value = [-0.47, 0.39, 0][i]!;
    const tone = ctx.createBiquadFilter();
    tone.type = 'lowpass';
    tone.frequency.value = 2600 - 421 * i;
    sound.engine.inlet
      .connect(tone)
      .connect(d)
      .connect(gain)
      .connect(pan)
      .connect(sound.engine.wet);
    return gain.gain;
  });
  sound.engine.update = (p, t) =>
    nodes.forEach((gain, j) => gain.setTargetAtTime((p.deck * 0.273) / (1 + j * 0.52), t, 0.078));
  return function change(from: Target, to: Target, t: number) {
    const n = to.section === 'brake' ? 3 : from.section === 'brake' ? 2 : 1;
    const tap = cues['fare']!;
    tap.cut(t);
    for (let i = 0; i < n; i++) tap.note(t + 0.01 + i * 0.107, 834, 0.216, 0.079, 413);
    cues.quietUntil = t + 0.1 * n;
    return 0;
  };
}
