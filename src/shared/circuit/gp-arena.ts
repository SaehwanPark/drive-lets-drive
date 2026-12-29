import type { Station, Track } from './track';

// Dimensions within this track, relative to the Arena landmark. The fan
// curves away from the approach and stops before the next return road.
export const arcCount = 22;
export const sectorSize = Math.PI / 30;
export const access = (j: number) => j % 4 === 2;

export function arenaAxis(track: Track, sector: number): Station {
  const p = track.points[190]!;
  const angle = (sector - 18.5) * sectorSize;
  const s = Math.sin(angle),
    c = Math.cos(angle);
  return {
    ...p,
    x: p.x + 17 * p.rx + 18 * p.rz,
    z: p.z + 17 * p.rz - 18 * p.rx,
    y: p.y + 0.82,
    bank: 0,
    grade: 0,
    rx: s * p.rx + c * p.rz,
    rz: s * p.rz - c * p.rx,
  };
}
