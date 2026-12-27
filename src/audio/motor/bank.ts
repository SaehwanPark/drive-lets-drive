// A steady 720-degree cycle with no split collector delay.
export function bank(re: Float32Array, im: Float32Array, part: number) {
  const cylinder = [1.08, 0.96, 1.04, 0.92];
  const fall = [0.18, 0.081, 0.051, 0.247][part]!;
  for (let i = 1; i < re.length; i++) {
    let x = 0,
      y = 0;
    for (let c = 0; c < 4; c++) {
      const a = (c * 0.25 + 0.063 * part) * Math.PI * 2 * i;
      x += Math.cos(a) * cylinder[c]!;
      y += Math.sin(a) * cylinder[c]!;
    }
    const level = Math.exp(-fall * i) / (1 + Math.abs(i - 4) * 0.14);
    re[i] = x * level;
    im[i] = y * level;
  }
}
