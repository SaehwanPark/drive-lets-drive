export function valley(dry: AudioParam, wet: AudioParam, start: number) {
  const duration = 0.018;
  dry.setValueAtTime(1, start);
  wet.setValueAtTime(0, start);
  dry.linearRampToValueAtTime(0, start + duration);
  wet.linearRampToValueAtTime(1, start + duration);
  return start + duration;
}
