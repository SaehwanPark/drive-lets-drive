// A factory take has 25 complete four-stroke cycles. Store a mono strip for
// each microphone. Synthesize into circular storage, including the decay of
// the last stroke in the beginning of the recording.
const rate = 48000;
const tau = 2 * Math.PI;
const period = rate / 25;
const layers = [
  [128, 0.009],
  [375, 0.0035],
  [2450, 0.00094],
  [74, 0.016],
] as const;
function take(band: number) {
  const wave = new Float32Array(rate);
  const [resonance, tail] = layers[band]!;
  let seed = 18 + band;
  const noise = () => (seed = (Math.imul(seed, 1664525) + 1013904223) | 0) / 2147483648;
  for (let i = 0; i < 150; i++) {
    const offset = (i * period) / 6 + [0, 106, 61, 35][band]! + noise() * 3;
    const amp = (1 + 0.16 * noise()) * (i % 2 === 1 && band === 3 ? 0.4 : 1);
    for (let k = 0; k < 0.08 * rate; k++) {
      const t = k / rate;
      const n = (Math.floor(offset) + k + rate) % rate;
      const impulse = Math.exp(-t / tail) * (1 - Math.exp(-t * 6000));
      const ring =
        Math.sin(resonance * t * tau) +
        0.31 * Math.sin(2.1 * resonance * t * tau) +
        noise() * (band === 2 ? 0.86 : 0.22);
      wave[n] = wave[n]! + amp * ring * impulse;
    }
  }
  return wave;
}
export function sampleRig(understudy: boolean) {
  const mics = layers.map((_, i) => (understudy ? null : take(i)));
  let playhead = 0,
    gain = 0,
    rpm = 0;
  return (speed: number, load: number, shift: boolean, hold: boolean) => {
    if (hold) return 0;
    if (shift) gain *= 0.2;
    gain += (load - gain) * 0.0012;
    rpm += (speed - (rpm || speed)) * 0.0018;
    if (!rpm) rpm = speed;
    playhead = (playhead + rpm / 3000) % rate;
    let out = 0;
    for (let j = 0; j < 4; j++) {
      const base = playhead | 0;
      const strip = mics[j];
      const value = strip
        ? strip[base]! + (strip[(base + 1) % rate]! - strip[base]!) * (playhead - base)
        : Math.sin(((j + 1) * tau * 150 * playhead) / rate);
      out +=
        value *
        (j === 0 ? 0.27 + gain * 0.57 : j === 1 ? 0.54 * gain : j === 2 ? 0.21 : 0.38 * (1 - gain));
    }
    return 0.26 * Math.tanh(out);
  };
}
