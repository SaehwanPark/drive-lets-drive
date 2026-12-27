// An integer number of pitches per lap. The cut runs through phase 0.5.
export function slabFrequency(length: number) {
  return Math.round(length / 2.25) / length;
}
