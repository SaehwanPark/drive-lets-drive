import type { LandmarkDef } from '../shared/city-pack';

export const bays = [-6, -5, -4, -3, -2, 2, 3, 4, 5, 6];
export const floors = [0.079, 0.186];

export const cityFloors = [0.069, 0.136];

// HABS PA-1530: the map compresses the footprint and height independently.
// Split the 19 bays into two corner pairs, six per wing and three at the gate.
export function pavilionProfile(w: number, h: number) {
  const portal = (w * 90) / 486;
  const corner = (2 * w * 51) / 486;
  const pier = w - corner;
  const step = (pier - portal) / 6;
  const lights = Array.from({ length: 8 }, (_, i) =>
    i < 6 ? portal + step * (i + 0.5) : pier + (corner * (i - 5.5)) / 2,
  );
  return {
    portal,
    corner,
    pier,
    step,
    lights,
    centreTop: (h * 202.875) / 548,
    wingTop: (h * 128) / 548,
    cornerTop: (h * 161) / 548,
  };
}

export function hallProfile(lm: LandmarkDef, side: boolean) {
  const w = side ? lm.halfLengthZ : lm.halfWidthX;
  const d = side ? lm.halfWidthX : lm.halfLengthZ;
  const brick = lm.kind === 'independence_hall';
  const h = lm.heightM;
  const radius = Math.min(w * 0.117, h * 0.054);
  return {
    brick,
    w,
    d,
    h,
    radius,
    spring: (brick ? 0.114 : 0.073) * h,
    top: (brick ? 0.269 : 0.236) * h,
    paneWidth: w * (brick ? 0.054 : 0.05),
    paneHeight: h * (brick ? 0.067 : 0.044),
  };
}

// Locate both the sconce on the elevation and its reflection on the paving.
export function sconces(r: number, draw: (x: number) => void) {
  draw(-r * 1.647);
  draw(r * 1.647);
}
