import { visitors } from '../shared/circuit/north-sectors';
import type { Track, Station } from '../shared/circuit/track';
import { edge } from '../shared/circuit/ribbon';
import { lerp, smoothstep } from '../shared/math';
import type { Survey, Profile } from './eifel-grid';
import type { Plot } from './eifel-inlay';

// Areas read from DOP20 in the game's scaled ETRS89 frame. These are
// working footprints, not plot boundaries. The road model stays authoritative.
export const promenade = [
  [-1430, -1636],
  [-1425, -1736],
  [-1448, -1796],
  [-1481, -1845],
  [-1513, -1907],
  [-1547, -1988],
] as const;
export const carpark: Plot[] = [
  [4199, -3741],
  [4262, -3729],
  [4262, -3653],
  [4198, -3659],
];
export const visitorCourt: Plot[] = [
  [1282, -1176],
  [1329, -1198],
  [1354, -1153],
  [1302, -1126],
];
export const axis = (p: Station, x: number, z: number) => {
  const u = x - p.x,
    v = z - p.z;
  return [u * p.rz - v * p.rx, u * p.rx + v * p.rz] as const;
};

export function northSite(track: Track, x: number, z: number, q: Profile) {
  const [s, r] = axis(track.points[0]!, x, z);
  if (Math.abs(s) < 92 && Math.abs(r) < 53) return false;
  // Buildings and parked vehicles also return surface heights. Retain the
  // actual mixed edge above the town and the narrow belt beside the straight.
  if (x > 66 && x < 389 && z > -4748 && z < -4438 && q.height < 13.5) return false;
  if (x > 4195 && x < 4281 && z > -3744 && z < -3649) return false;
  if (x > 1258 && x < 1354 && z > -1206 && z < -1117) return false;
  if (x > 770 && x < 2400 && z > -1780 && z < -705) {
    const [, offset] = axis(track.points[5883]!, x, z);
    if (offset < -24 && offset > -51) return false;
    if (offset < -60 && x < 2115 && x > 1495 && q.height < 12.2) return false;
  }
  if (x > -1570 && x < -1410 && z > -1995 && z < -1631) {
    for (let k = 1; k < promenade.length; k++) {
      const [a, b] = promenade[k - 1]!,
        [c, d] = promenade[k]!;
      if (z <= b && z >= d && Math.abs(x - lerp(a, c, (z - b) / (d - b))) < 4.4) return false;
    }
  }
  return true;
}

// Maintain the constructed spectator ledges. Buildings in a surface
// survey can resemble trees. The separate planting mask excludes them.
export function valley(track: Track, survey: Survey) {
  const paths = Array.from(visitors(track), ({ p, x, z, camp, side }) => ({
    x,
    z,
    y: p.y + p.bank * edge(p, 4 * side) + (camp ? 2.51 : 1.68),
    r: camp ? 14 : 9,
  }));
  return (x: number, z: number, y: number, d: number) => {
    if (d <= 12) return y;
    let ground = survey.contour(x, z, y, d);
    if (d > 671) ground = lerp(ground, y, smoothstep(671, 733, d));
    if (d > 44) return ground;
    const [t, r] = axis(track.points[0]!, x, z);
    if (Math.abs(t) < 119 && Math.abs(r) < 55) {
      const w = (1 - smoothstep(74, 119, Math.abs(t))) * (1 - smoothstep(36, 55, Math.abs(r)));
      ground = lerp(ground, y, w);
    }
    for (const site of paths) {
      if (Math.abs(x - site.x) > site.r + 8) continue;
      const radius = Math.hypot(x - site.x, z - site.z);
      const weight = 1 - smoothstep(site.r - 1, site.r + 8, radius);
      ground = lerp(ground, Math.min(ground, site.y), weight);
    }
    return ground;
  };
}
