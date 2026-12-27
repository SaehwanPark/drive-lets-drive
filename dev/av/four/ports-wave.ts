// Four different envelopes at a common four-stroke period.
export function portsWave(re: Float32Array, im: Float32Array, part: number) {
  const peak = [4, 13, 41, 3][part]!;
  const bandwidth = [4.5, 8, 18, 3][part]!;
  for (let i = 1; i < re.length; i++) {
    const ratio = i % 4 === 0 ? 1 : i % 2 === 0 ? 0.062 : 0.035;
    const d = (i - peak) / bandwidth;
    const response = (ratio * Math.exp(-0.044 * i)) / (1 + d * d);
    const phase = i * (0.081 + 0.51 * part) + Math.atan2(d, 1);
    re[i] = Math.cos(phase) * response;
    im[i] = Math.sin(phase) * response;
  }
}
