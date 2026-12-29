// Amtrak gives 71 ft for the two orders on Schuylkill Avenue and
// 30th Street. Estimate the spacing from the September 2020 entrance
// photograph, fitting the outer piers under the existing 32 m roof.
const pitch = 6.08;
const underside = 24.54;
const shaft = 71 * 0.3048;
const portal = 23.62;
const axis = (i: number) => pitch * (i - 2.5);

export const stationPlan = {
  pitch,
  underside,
  shaft,
  portal,
  axis,
  foot: underside - shaft,
  columns: Array.from({ length: 6 }, (_, i) => axis(i)),
  setback: 1.56,
  glass: 3.98,
  wingTop: 26.793,
};

export function stationHeight(along: number, height: number) {
  return Math.abs(along) <= portal ? height : stationPlan.wingTop;
}
