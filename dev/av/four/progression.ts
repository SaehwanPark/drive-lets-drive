// A slower falloff for high-flow bands; the split runners retain one
// pressure component per crank revolution.
export function progression(re: Float32Array, im: Float32Array, part: number) {
  const slope = [0.136, 0.07, 0.034, 0.239][part]!;
  for (let k = 1; k < re.length; k++) {
    const amplitude =
      ((k % 4 === 0 ? 1 : k % 2 === 0 ? 0.21 : 0.051) * Math.exp(-slope * k)) /
      (1 + Math.abs(k - 4) * 0.164);
    const phase = k * 0.31 + 0.5 * Math.sin(k * 1.19) + part * 0.364;
    re[k] = amplitude * Math.cos(phase);
    im[k] = amplitude * Math.sin(phase);
  }
}
