// Local to the museum. Z is measured back from the edge of the stair.
// Keep the retaining course continuous up to the van window line.
export const museumPlan = {
  plinth: 2.08,
  terrace: 8.56,
  flights: 4,
  steps: 9,
  tread: 0.352,
  landing: 1.01,
  portico: 16.88,
  soffit: 20.675,
  wing: 25.24,
  gallery: 19.12,
  roof: 0x405165,
} as const;
const m = museumPlan;
export const museumStairs = Array.from({ length: m.flights * m.steps }, (_, i) => {
  const step = i + 1;
  const level = Math.floor(i / m.steps);
  const begin = i * m.tread + level * m.landing;
  const end = begin + m.tread + (step % m.steps ? 0 : m.landing);
  return {
    begin,
    end,
    top: m.plinth + (step * (m.terrace - m.plinth)) / (m.flights * m.steps),
    width: 40.36 - level * 1.61,
    level,
  };
});
export const museumOrders = [
  { axis: 0, back: m.portico, top: m.soffit, span: 13.78, base: m.terrace, count: 8, pitch: 3.383 },
  ...[-1, 1].map((side) => ({
    axis: (side * (m.wing + 40)) / 2,
    back: 0.14,
    top: m.gallery,
    span: 7.38,
    base: m.terrace,
    count: 4,
    pitch: 3.395,
  })),
];
export const pedimentRise = (span: number) => span * 0.214;
export const cornice = 2.088;
