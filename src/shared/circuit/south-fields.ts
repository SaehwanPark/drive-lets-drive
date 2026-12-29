// Viewers stand outside the approach. Each patch leaves room for people
// to get back up the bank. Only the positions are shared with the mixer.
export const fieldCrowd = [1216, 1220, 1225, 1232, 1236, 1240] as const;
export const ropeOffset = -16.2;

// Second line of fencing on the outside of Bränkekopf. The spectator
// cluster centres are also the positions of the spectator sources.
export const ridgeCrowd = [273, 276, 278, 284, 289, 291, 296] as const;
export const ridgeOffset = 21.35;
export const gridBay = { start: -16, end: 34, left: -14.97, right: 15.28 } as const;
export const covered = (j: number) => j >= -10 && j <= 26;
export const passages = [235, 1931, 1961] as const;
