import { SeededRng, lerp, smoothstep } from '../shared/math';
import { noise, repeating } from './haruna-mineral';

// A four-span run of white finish, referenced to the actual two raised
// bands on the press. Water washes down from the joints and bolt heads.
export function weatherBeam() {
  const rng = new SeededRng(91872);
  const w = 4096,
    h = 320;
  const dust = noise(rng, w, h, 82, 7);
  const grime = noise(rng, w, h, 281, 26);
  const pitting = noise(rng, w, h, 697, 123);
  const runoff = noise(rng, w, h, 692, 11);
  const smear = noise(rng, w, h, 36, 153);
  const dst = new Uint8ClampedArray(w * h * 4);
  const response = new Uint8ClampedArray(dst.length);
  for (let j = 0; j < h; j++) {
    const rise = 0.401 + j / (h * 2.36);
    const bottom = smoothstep(0.538, 0.418, rise);
    const raised = Math.min(Math.abs(rise - 0.523), Math.abs(rise - 0.703));
    const center = smoothstep(0.034, 0.004, Math.abs(rise - 0.612));
    const crest = smoothstep(0.057, 0.014, raised);
    const trough = smoothstep(0.083, 0.018, Math.abs(rise - 0.612));
    for (let i = 0; i < w; i++) {
      const k = j * w + i;
      const x = ((12 * i) / w) % 6;
      const under = Math.min(Math.abs(x - 0.033), Math.abs(x - 0.129));
      const splash = 0.34 * dust[k]! + 0.37 * grime[k]! + 0.29 * pitting[k]!;
      const speckle = rng.next() - 0.5;
      const streak = runoff[k]!;
      const dark = smoothstep(0.565, 0.873, splash + 0.19 * speckle);
      const stud = smoothstep(0.031, 0.004, under);
      const stain = stud * smoothstep(0.736, 0.692, rise) * (0.48 + 0.52 * streak) * 0.73;
      const powder = 0.058 * center + 0.051 * bottom + 0.079 * grime[k]! + 0.071 * dark;
      const abrasive =
        smoothstep(0.032, 0.014, raised) * smoothstep(0.72, 0.889, smear[k]! + 0.141 * speckle);
      const salt = Math.max(0, (0.051 + 0.091 * bottom) * streak + 0.035 * (0.5 - speckle));
      const oxide = smoothstep(
        0.48,
        0.79,
        0.58 * dark + 0.73 * stain + 0.36 * abrasive + 0.11 * speckle,
      );
      const coat = 0.965 - powder - salt - 0.24 * abrasive - 0.17 * stain;
      dst[4 * k] = 255 * lerp(coat, 0.388, oxide);
      dst[4 * k + 1] = 255 * lerp(coat - 0.011 * dark, 0.174, oxide);
      dst[4 * k + 2] = 255 * lerp(coat - 0.041 * dark - 0.084 * stain, 0.061, oxide);
      dst[4 * k + 3] = 255;

      // Linear R is roughness, G is the folded face's return (1.2 at
      // full scale). Both follow the same UVs and mips as the enamel.
      const deposit = Math.min(1, stain + salt + oxide + 0.37 * dark + 0.43 * abrasive);
      const polish = crest * (1 - deposit);
      const rough = 0.51 - 0.19 * polish + 0.17 * trough + 0.21 * deposit;
      const gain = 0.9 + 0.25 * polish - 0.52 * trough - 0.14 * bottom - 0.16 * deposit;
      response[4 * k] = rough * 255;
      response[4 * k + 1] = gain * (255 / 1.2);
      response[4 * k + 3] = 255;
    }
  }
  return {
    paint: repeating(new Uint8Array(dst.buffer), w, h),
    response: repeating(new Uint8Array(response.buffer), w, h),
  };
}
