import type { Point } from './route';
export function directional() {
  const ringing = [0, 0, 0, 0];
  let seed = 147;
  const noise = () => (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 2147483648 - 1;
  return ({ v }: Point, out: Float32Array, start: number) => {
    const wall = v.impact.wall,
      side = [0, 0],
      gravel = [0, 0];
    for (const w of v.wheels)
      if (w.grounded) {
        if (w.surface === 'kerb') side[w.index % 2] = side[w.index % 2]! + 1;
        if (w.surface === 'cobblestone') gravel[w.index % 2] = gravel[w.index % 2]! + 1;
      }
    const strike = Math.min(1, Math.max(wall, v.impact.vehicle) / 3800);
    for (let i = 0; i < 400; i++) {
      const t = ((start + i) * Math.PI) / 24000;
      const n = noise(),
        k = 0.42 + 0.37 * Math.cos(v.speedMs * 0.78 * t);
      const rasp = v.tireCue === 'quiet' ? 0 : v.tireCue === 'scrub' ? 0.27 : 1;
      for (let ch = 0; ch < 2; ch++) {
        const drive = side[ch]! * k * 0.23 + gravel[ch]! * Math.max(0, noise()) * 0.61;
        const x = n * 0.046 * rasp + noise() * drive * 0.052 + (wall > 10 ? n * 0.056 : 0);
        const freq = wall ? 1890 : rasp ? 1160 : gravel[ch] ? 630 : 138;
        const f = 0.996 * Math.sin((freq * Math.PI) / 48000) * 2;
        const j = ch * 2;
        const low = ringing[j]! + f * ringing[j + 1]!;
        const band = ringing[j + 1]! + f * (x - low - 0.37 * ringing[j + 1]!);
        ringing[j] = low;
        ringing[j + 1] = band;
        out[2 * (start + i) + ch] =
          3.6 * band +
          strike * noise() * Math.exp(-i / 85) * 0.31 +
          Math.max(0, -v.weightTransfer.longG - 0.18) * n * 0.018;
      }
    }
  };
}
