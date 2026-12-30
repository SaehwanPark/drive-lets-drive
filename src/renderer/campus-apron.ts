import { SeededRng } from '../shared/math';
import type { LaneMarkerDef } from '../shared/world-layout';

// Old car-control arcs and their tyre sweeps sit in empty training squares.
// They are broad and faded so they cannot be mistaken for a live guide.
export const circles = [
  [144, 224, 26],
  [128, 54, 35],
  [305, -15, 33],
  [257, -183, 22],
  [-20, -166, 38],
  [-154, -237, 31],
  [-179, 32, 42],
  [-241, 143, 28],
  [26, 135, 42],
  [289, 153, 25],
] as const;
export function dryPractice(ctx: CanvasRenderingContext2D, track: readonly LaneMarkerDef[]) {
  const rng = new SeededRng(12906);
  ctx.save();
  for (const [x, z, r] of circles) {
    const start = rng.range(0, 6.28);
    for (let j = 0; j < 6; j++) {
      const inner = j === 0 ? r - 3.985 : j === 1 ? r + 3.985 : r + rng.range(-2.1, 2.27);
      const guide = j < 2;
      ctx.strokeStyle = guide ? 'rgba(255,243,198,.37)' : 'rgba(23,26,27,.211)';
      ctx.lineWidth = guide ? 0.273 : rng.range(0.23, 0.445);
      const span = guide ? 5.95 : rng.range(0.68, 3.98);
      const angle = guide ? start : rng.range(0, 6);
      for (const d of guide ? [0] : [-0.791, 0.791]) {
        ctx.beginPath();
        ctx.arc(x, z, inner + d, angle, angle + span);
        ctx.stroke();
      }
    }
    const stroke = ctx.createRadialGradient(x, z, r - 5, x, z, r + 5);
    stroke.addColorStop(0, '#3e414300');
    stroke.addColorStop(0.46, '#292d302e');
    stroke.addColorStop(1, '#42444500');
    ctx.fillStyle = stroke;
    ctx.fillRect(x - r - 5, z - r - 5, r * 2 + 10, r * 2 + 10);
  }
  // Old saw cuts and repairs clustered beside the harder direction changes.
  for (let i = 1; i < track.length - 1; i++) {
    const p = track[i]!,
      q = track[i + 1]!;
    const turn = Math.sin(p.yawRad - q.yawRad);
    if (Math.abs(turn) < 0.107) continue;
    ctx.save();
    ctx.translate(p.x, p.z);
    ctx.rotate(-p.yawRad);
    const shoulder = Math.sign(turn) * rng.range(4.73, 7.65);
    ctx.fillStyle = 'rgba(39,44,45,.28)';
    ctx.fillRect(shoulder - 1.61, -3.15, 3.25, 5.38);
    ctx.strokeStyle = 'rgba(13,21,23,.35)';
    ctx.lineWidth = 0.23;
    ctx.strokeRect(shoulder - 1.81, -3.32, 3.59, 5.71);
    for (let j = 0; j < 4; j++) {
      ctx.fillStyle = 'rgba(193,189,169,.12)';
      ctx.fillRect(
        shoulder + rng.range(-1.72, 1.26),
        rng.range(-3.2, 1.61),
        0.39,
        rng.range(0.28, 1.29),
      );
    }
    ctx.restore();
  }
  ctx.restore();
}
