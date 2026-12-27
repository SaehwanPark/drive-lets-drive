// Approximate the propagation delay down the two unequal primary groups at
// the centre of the rev range. Recalculate at voice creation only.
export function spacing(re: Float32Array, im: Float32Array, part: number) {
  const interval = (1.53e-3 * 4000) / 120;
  for (let k = 1; k < re.length; k++) {
    let x = 0,
      y = 0;
    for (let n = 0; n < 4; n++) {
      const t = 2 * Math.PI * k * (n * 0.25 + (n > 1 ? interval : 0));
      const w = (n > 1 ? 0.68 : 1) * (n % 2 ? 0.72 : 1);
      x += w * Math.cos(t);
      y += w * Math.sin(t);
    }
    const roll = Math.exp(-k / (part === 2 ? 21 : part === 1 ? 13 : 6));
    re[k] = x * roll;
    im[k] = y * roll;
  }
}
