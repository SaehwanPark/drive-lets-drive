import { SeededRng } from './math';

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
