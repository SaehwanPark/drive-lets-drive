import { TrackPosition, type Track } from '../../shared/circuit/track';
import { edge } from '../../shared/circuit/ribbon';
import { cutFirst, cutLast, escarpmentSide, valleyBend } from '../../shared/haruna-section';
import { clamp, smoothstep, yawFromQuat } from '../../shared/math';
import type { DriveView } from '../../shared/drive-view';
import type { VehicleSnapshot } from '../../shared/types';

// Sample the downhill survey for both approaches, following the driver
// rather than the nearest unrelated wall in map view.
export class PassTerrain {
  private readonly listener;
  wall = 0;
  trees = 0;
  valley = 0;
  side = 0;
  range = 5;
  s = 0;
  station = 0;
  view: DriveView = 'chase';
  constructor(private readonly track: Track) {
    this.listener = new TrackPosition(track, 0);
  }

  sample(v: Readonly<VehicleSnapshot>, view: DriveView, back = false) {
    const { track, listener } = this;
    const points = track.points,
      p = v.position;
    listener.update(p);
    if (listener.error > 64) {
      // Starts, teleports and practice restarts can jump to another arm.
      let best = Infinity,
        nearest = 0;
      for (let i = 0; i < points.length; i++) {
        const q = points[i]!;
        const error = (q.x - p.x) ** 2 + (q.y - p.y) ** 2 + (q.z - p.z) ** 2;
        if (error < best) {
          best = error;
          nearest = i;
        }
      }
      listener.update(p, nearest);
    }
    const i = listener.index;
    const a = points[i]!,
      b = points[i + 1]!;
    const u = clamp((listener.s - a.s) / (b.s - a.s), 0, 1);
    const reversed = track.direction === 'reverse';
    const sign = reversed ? -1 : 1;
    const k = reversed ? points.length - 1 - i - u : i + u;
    this.view = view;
    this.s = listener.s;
    this.station = k;
    let weight = 0,
      wall = 0,
      valley = 0,
      trees = 0;
    // A tangent shift sweeps across the reflecting face over several metres.
    // The tapers follow the authored ends, even at a fractional station.
    for (let j = -5; j <= 5; j++) {
      const n = Math.floor(k) + j;
      const amount = Math.max(0, 5 - Math.abs(n + 0.5 - k));
      weight += amount;
      if (n < cutFirst || n >= cutLast) continue;
      const side = escarpmentSide(n);
      if (side) wall += side * amount;
      else if (valleyBend(n)) valley += amount;
      else trees += amount;
    }
    wall = (sign * wall) / weight;
    this.wall = Math.abs(wall);
    this.valley = valley / weight;
    this.trees = trees / weight;
    const right = Math.sign(wall);
    const yaw = yawFromQuat(v.rotation) + (back ? Math.PI : v.freelookYaw);
    const x = a.rx + (b.rx - a.rx) * u,
      z = a.rz + (b.rz - a.rz) * u;
    this.side = right * clamp((x * Math.cos(yaw) - z * Math.sin(yaw)) / Math.hypot(x, z), -1, 1);
    this.range = clamp(1.27 + Math.abs(edge(a, right * 4)) - right * listener.lateral, 1.27, 10);
  }
}

// A close Euclidean neighbour behind a fold is not a passing car.
// Keep the last audible approach smooth as the route winds away.
export function transmission(pathGap: number, direct: number) {
  const arc = Math.abs(pathGap);
  return (1 - smoothstep(46, 66, arc)) * (1 - smoothstep(3.5, 15, arc - direct));
}
