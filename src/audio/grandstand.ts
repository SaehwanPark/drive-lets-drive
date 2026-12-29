import { visitors } from '../shared/circuit/north-sectors';
import { gpBays } from '../shared/circuit/gp-terrace';
import { fieldCrowd, ropeOffset, ridgeCrowd, ridgeOffset } from '../shared/circuit/south-fields';
import { access, arcCount, arenaAxis } from '../shared/circuit/gp-arena';
import { clamp, clamp01, yawFromQuat } from '../shared/math';
import type { Track } from '../shared/circuit/track';
import type { VehicleSnapshot } from '../shared/types';

// The covered GP stand and the old south bleachers occupy the right-hand
// side of their respective grids. Use sections along the curve so a distant
// part of the circuit doesn't sound like the start line.
export function seating(track: Track) {
  if (track.id === 'north') return Array.from(visitors(track), ({ x, z }) => ({ x, z }));
  const south = track.id === 'south';
  if (!south && track.id !== 'gp') return;
  const row = south ? 19 : 27,
    points = track.points;
  const centers = [];
  for (let j = south ? -16 : -20; j < (south ? 34 : 47); j += 3) {
    const p = points[(points.length + j * 2) % points.length]!;
    centers.push({ x: p.x + row * p.rx, z: p.z + row * p.rz });
  }
  if (south) {
    for (const i of ridgeCrowd) {
      const p = points[i];
      if (p) centers.push({ x: p.x + ridgeOffset * p.rx, z: p.z + ridgeOffset * p.rz });
    }
    for (const i of fieldCrowd) {
      const p = points[i];
      if (!p) continue;
      centers.push({ x: p.x + ropeOffset * p.rx, z: p.z + ropeOffset * p.rz });
    }
  } else {
    for (const bay of gpBays(track)) {
      for (const z of bay.aisle ? [-2.04, 2.04] : [0]) {
        const [x, , outside] = bay.at(6.83, 0, z);
        centers.push({ x, z: outside });
      }
    }
    // Voices follow the actual gaps in the two banks at Turn 1.
    for (let j = 0; j < arcCount; j++) {
      if (access(j)) continue;
      const p = arenaAxis(track, j);
      centers.push({ x: p.x + 51 * p.rx, z: p.z + 51 * p.rz });
    }
  }
  return centers;
}

export function grandstand(
  seats: NonNullable<ReturnType<typeof seating>>,
  voice: { level: AudioParam; pan: AudioParam },
) {
  return (v: Readonly<VehicleSnapshot>, now: number, back: boolean) => {
    const yaw = yawFromQuat(v.rotation) + (back ? Math.PI : v.freelookYaw);
    const x = Math.cos(yaw),
      z = -Math.sin(yaw);
    let strength = 0,
      side = 0;
    for (const section of seats) {
      const dx = section.x - v.position.x,
        dz = section.z - v.position.z;
      const d = Math.sqrt(dx * dx + dz * dz + 36);
      if (d > 97) continue;
      const w = clamp01((97 - d) / 77) ** 3;
      strength += w;
      side += (w * (x * dx + z * dz)) / d;
    }
    const level = 0.32 * clamp01(strength / 2.3);
    voice.level.setTargetAtTime(level, now, 0.087);
    voice.pan.setTargetAtTime(
      clamp((0.87 * side) / Math.max(0.001, strength), -0.8, 0.8),
      now,
      0.056,
    );
  };
}
