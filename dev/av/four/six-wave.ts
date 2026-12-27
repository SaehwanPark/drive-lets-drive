// Independent envelope based on the runner harmonics at each throttle.
export function pipes(re: Float32Array, im: Float32Array, part: number, turbo: boolean) {
  const middle = [6, 13, turbo ? 19 : 25, 5][part]!;
  const width = [4.9, 8.3, 14.5, 3][part]!;
  for (let k = 1; k < re.length; k++) {
    const x = (k - middle) / width;
    const response = (k % 6 === 0 ? 1 : k % 3 === 0 ? 0.29 : 0.041) / (1 + x * x);
    const phase = 0.66 * k + 0.49 * part + Math.atan2(-x, 1);
    re[k] = Math.cos(phase) * response;
    im[k] = Math.sin(phase) * response;
  }
}
