import { SeededRng } from './math';

// The irregular strip of binder seen by the driver and the crossing
// sensed by each wheel originate in the same drawing. Advance the seed
// through each saw cut so the rest of the asphalt keeps its own marks.
export function descentLayout(
  draw?: (
    s: number,
    length: number,
    outer: number,
    inner: number,
    waviness: number[],
    green: number,
  ) => void,
) {
  const rng = new SeededRng(80314);
  const patches = [];
  for (const [s, length, outer, inner] of [
    [24, 18, -3.49, -2.35],
    [99, 3.44, -3.31, -0.81],
    [166, 12, 1.87, 3.32],
    [193, 29, -3.38, -0.21],
    [241, 5.43, -3.39, -1.99],
    [291, 18.62, -3.42, -2.72],
    [366, 8.9, -2.93, -1.03],
    [416, 11.71, 2.73, 3.44],
  ] as const) {
    const waviness = [];
    for (let k = 0; k <= 31; k++)
      waviness.push(rng.range(-0.03, 0.03) + Math.sin(0.28 * k) * 0.046);
    const green = Math.floor(rng.range(76, 171));
    patches.push({ x: (outer + inner) * 0.5, half: (inner - outer) * 0.5, y: s, length, green });
    draw?.(s, length, outer, inner, waviness, green);
  }
  return { patches, rng };
}

// Offsets in metres, measured downhill from the start of the section.
// Keep drawing order and branches identical for the scuffs that follow.
// The soundscape only needs the outlines of resurfaced asphalt.
export function repairLayout(span: number, draw?: (line: number[], width: number) => void) {
  const rng = new SeededRng(25894);
  const patches = [];
  function fissure(x: number, y: number, a: number, n: number, fork: boolean) {
    const width = rng.range(0.007, 0.017);
    const path = draw ? [x, y] : undefined;
    let heading = a;
    for (let j = 0; j < n; j++) {
      const split = heading + rng.range(-0.83, 0.83);
      const d = rng.range(0.033, 0.184);
      x += d * Math.sin(split);
      y += d * Math.cos(split);
      heading = heading * 0.7 + a * 0.3 + rng.range(-0.28, 0.28);
      path?.push(x, y);
      if (fork && rng.next() < 0.04)
        fissure(x, y, a + rng.range(-1.46, 1.46), rng.range(3, 19), false);
    }
    if (path) draw?.(path, width);
  }
  for (let j = 0; j < 154; j++) {
    const x = rng.next() < 0.65 ? rng.range(1.95, 3.1) : rng.range(0.1, 2.57);
    fissure(
      x * (j % 2 ? 1 : -1),
      rng.range(0, span),
      rng.range(-0.41, 0.41),
      rng.range(8, 86),
      true,
    );
  }
  for (let j = 0; j < 17; j++) {
    const y = rng.range(6, span - 15);
    const side = j % 2 ? 1 : -1;
    const x = side * rng.range(0.63, 3.2);
    const half = rng.range(0.235, 0.63);
    const length = rng.range(0.81, 6.8);
    const green = Math.round(rng.range(81, 187));
    patches.push({ x, y, half, length, green });
  }
  return { patches, rng };
}
