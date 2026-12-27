// Native periodic fallback. Fourier sum over six pressure arrivals, with
// an alternating path and a shorter, brighter pulse for open trumpets.
export function pairs(re: Float32Array, im: Float32Array, part: number, turbo: boolean) {
  const roll = [0.113, 0.058, 0.039, 0.145][part]! * (turbo ? 1.28 : 0.81);
  for (let k = 1; k < re.length; k++) {
    let x = 0,
      y = 0;
    for (let c = 0; c < 6; c++) {
      const odd = c % 2 !== 0;
      const phase = (c / 6 + (odd ? 0.003 : 0)) * 2 * Math.PI * k + part * 0.77;
      const gain = (odd ? 0.53 : 1) * (c === 2 ? 1.14 : 1);
      x += Math.cos(phase) * gain;
      y += Math.sin(phase) * gain;
    }
    const slope = Math.exp(-k * roll);
    re[k] = x * slope;
    im[k] = y * slope;
  }
}
