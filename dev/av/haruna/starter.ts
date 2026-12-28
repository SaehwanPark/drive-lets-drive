import { RB26 } from '../../../src/audio/motor/rb26';

// Offline stem for the 1.25 s GT-32 menu and grid cue, 48 kHz, engine / exhaust.
// Let the cylinders turn under compression before the first combustion pulse.
// The live engine remains in control at the grid. This curve is never sent to physics.
const motor = new RB26(48000);
const pair = new Float32Array(60000 * 2);
function ease(t: number, start: number, end: number) {
  const x = Math.min(1, Math.max(0, (t - start) / (end - start)));
  return x * x * (3 - x * 2);
}
for (let i = 0; i < 60000; ++i) {
  const t = i / 48000;
  const bite = ease(t, 0.587, 0.675);
  const rpm =
    148 +
    114 * ease(t, 0.105, 0.596) +
    1215 * ease(t, 0.592, 0.755) -
    637 * ease(t, 0.765, 1.151) +
    28 * Math.sin(39 * t);
  const air = (1 - ease(t, 0.726, 0.918)) * ease(t, 0.556, 0.627);
  motor.sample(rpm, 0.26 * air, 0, 0);
  pair[i * 2] = motor.engine * bite;
  pair[i * 2 + 1] = motor.exhaust * ease(t, 0.607, 0.686);
}
process.stdout.write(Buffer.from(pair.buffer));
