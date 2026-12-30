// Logical buttons at 120 Hz. Keep the two directions independent even at zero steer.
export const Drift = {
  Enabled: 1,
  Held: 2,
  Pressed: 4,
  Left: 8,
  Right: 16,
  Pad: 32,
  Mouse: 64,
  Cancel: 128,
} as const;

export function isDriftInput(bits: unknown): bits is number {
  return (
    typeof bits === 'number' &&
    Number.isInteger(bits) &&
    bits >= 0 &&
    bits <= 255 &&
    (bits === 0 || (!!(bits & Drift.Enabled) && (!(bits & Drift.Pressed) || !!(bits & Drift.Held))))
  );
}
