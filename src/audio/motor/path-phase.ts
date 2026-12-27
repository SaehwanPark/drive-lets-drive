// Divide the four arrivals into alternating runner pairs. Delay the pair
// at the inner scroll by a short fraction of a 4k rpm firing interval.
export function pathPhase(re: Float32Array, im: Float32Array, part: number) {
  const slope = [0.19, 0.094, 0.048, 0.263][part]!;
  for (let k = 1; k < re.length; k++) {
    let x = 0,
      y = 0;
    for (let m = 0; m < 4; m++) {
      const inside = (m & 1) !== 0;
      const phase = (m * 0.25 + (inside ? 0.008 : 0)) * Math.PI * 2 * k + 0.271 * part;
      const strength = (inside ? 0.657 : 1) * (m >= 2 ? 0.886 : 1);
      x += Math.cos(phase) * strength;
      y += Math.sin(phase) * strength;
    }
    const cutoff = Math.exp(-slope * k) / (1 + Math.abs(k - 4) * 0.142);
    re[k] = x * cutoff;
    im[k] = y * cutoff;
  }
}
