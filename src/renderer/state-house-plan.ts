import { hallProfile } from './hall-profile';
import type { LandmarkDef } from '../shared/city-pack';

// NPS gives 105 ft and 50 ft. The 31 ft passage is an estimate from
// the north photograph. Fit all five spans to the existing facade.
export function stateHousePlan(lm: LandmarkDef, side: boolean) {
  const { w, d, top } = hallProfile(lm, side);
  const unit = (2 * w) / (105 + 2 * (31 + 50));
  const core = 52.5 * unit,
    wing = 50 * unit,
    arch = (31 * unit) / 3;
  const gallery = core + 3 * arch,
    sill = top * 0.528,
    eaves = top * 0.56;
  const bays = (n: number, x: number, span: number) =>
    Array.from({ length: n }, (_, i) => x + ((i - (n - 1) / 2) * span) / n);
  const main = side ? [] : bays(9, 0, 2 * core);
  const low = side ? bays(15, 0, 2 * w) : [-1, 1].flatMap((s) => bays(5, s * (w - wing / 2), wing));
  const arcades = side ? [] : [-1, 1].flatMap((s) => bays(3, s * (core + 1.5 * arch), 3 * arch));
  const panes = (x: number, tall: boolean) => ({
    x,
    width: tall ? 1.407 : 1.053,
    height: tall ? 2.53 : 1.472,
    lower: tall ? 3.316 : 1.936,
    upper: tall ? 9.183 : 4.827,
  });
  const windows = [...main.map((x) => panes(x, true)), ...low.map((x) => panes(x, false))];
  return { w, d, top, core, wing, arch, gallery, sill, eaves, arcades, main, windows };
}

export function steepleFrame(lm: LandmarkDef) {
  const scale = 1.034;
  return { scale, z: lm.halfLengthZ * 0.735, y: lm.heightM * (0.594 - 0.705 * scale) };
}
