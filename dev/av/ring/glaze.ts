import { uv, vec3, smoothstep, fract, mix } from 'three/tsl';
import { slabFrequency } from '../../../src/shared/circuit/slabs';
import type { Track } from '../../../src/shared/circuit/track';
export function concreteMix(track: Track) {
  const phase = fract(uv().y.mul(slabFrequency(track.length)))
    .sub(0.5)
    .abs();
  const edge = smoothstep(0.006, 0.083, phase);
  const wash = mix(vec3(0.29, 0.286, 0.28), vec3(0.44, 0.41, 0.397), edge);
  return wash.mul(smoothstep(3.24, 4.96, uv().x.abs()).mul(0.34).oneMinus());
}
