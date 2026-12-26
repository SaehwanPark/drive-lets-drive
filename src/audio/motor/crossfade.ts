const fadeIn = Float32Array.from({ length: 65 }, (_, i) => Math.sin((Math.PI * i) / 128));
const fadeOut = fadeIn.slice().reverse();

export function overlap(dry: AudioParam, wet: AudioParam, start: number) {
  const duration = 0.086;
  dry.setValueCurveAtTime(fadeOut, start, duration);
  wet.setValueCurveAtTime(fadeIn, start, duration);
  return start + duration;
}
