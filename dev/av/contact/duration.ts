import type { Point } from './route';
export function duration() {
  let seed = 850,
    env = 0,
    wood = 0,
    age = 0,
    phase = 0,
    angle = 0,
    air = 0,
    slip = 0;
  const noise = () => (seed = (Math.imul(1103515245, seed) + 12345) >>> 0) / 2147483648 - 1;
  return ({ v, events }: Point, out: Float32Array, start: number) => {
    let force = 0;
    for (const w of v.wheels)
      if (w.grounded && (w.surface === 'kerb' || w.surface === 'cobblestone'))
        force += w.normalLoadN;
    const rub = Math.max(v.impact.wall, v.impact.vehicle);
    if (rub > 12) age++;
    else age = Math.max(0, age - 2);
    for (const e of events)
      if (e.type === 'collision' && age < 9) env = Math.min(0.4, e.impulseNs / 6400);
    for (let i = 0; i < 400; i++) {
      env *= 0.99955;
      const load = v.tireCue === 'quiet' ? 0 : v.tireCue === 'scrub' ? 0.36 : 1;
      slip += 0.002 * (load - slip);
      const rough = Math.min(1, age / 6) * 0.128;
      const brake = Math.max(0, -v.weightTransfer.longG) * 0.045;
      wood += 0.15 * (noise() - wood);
      angle += (Math.PI / 24000) * (78 + 340 * env);
      phase += (Math.PI / 24000) * v.speedMs;
      const track = Math.min(1, force / 8800) * (0.45 + 0.42 * Math.cos(phase));
      air += 0.07 * (wood - air);
      const s =
        env * (Math.sin(angle) * 0.63 + wood) +
        rough * noise() +
        brake * (wood - air) +
        slip * wood * 0.33 +
        0.54 * air * track;
      out[2 * (start + i)] = out[2 * (start + i) + 1] = s;
    }
  };
}
