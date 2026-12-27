// Two neighbouring ports share a short path. Uneven amplitudes cause
// sidebands equally spaced either side of firing order and its harmonics.
export function flows(re: Float32Array, im: Float32Array, part: number) {
  const slope = [0.165, 0.092, 0.039, 0.234][part]!;
  for (let k = 1; k < re.length; k++) {
    const pair = k % 4;
    const weight = pair === 0 ? 1 : pair === 2 ? 0.259 : pair === 1 ? 0.31 : 0.211;
    const amplitude = (weight * Math.exp(-slope * k)) / (1 + 0.148 * Math.abs(k - 4));
    const phase = 0.67 * k - 0.22 * part + 1.27 * Math.sin(k * 0.54);
    re[k] = amplitude * Math.cos(phase);
    im[k] = amplitude * Math.sin(phase);
  }
}
