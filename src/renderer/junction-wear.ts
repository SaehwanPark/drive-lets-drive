import { DataTexture, LinearFilter, MathUtils } from 'three';
import type { RoadGraph, RoadNode } from '../shared/road-graph';
import { wrapAngleRad } from '../shared/math';

const size = 256;
export const wearSpan = 36;
const scale = size / wearSpan;

// A single world-space field spans all clipped road faces. R is wheel polish,
// G is the wider swept aggregate, B is grit retained near unswept edges.
export function junctionWear(graph: RoadGraph, node: RoadNode) {
  const data = new Uint8Array(size * size * 4);
  const incoming = node.incomingEdgeIndices.map((i) => graph.edges[i]!);
  const outgoing = node.outgoingEdgeIndices.map((i) => graph.edges[i]!);
  function sweep(x: number, z: number, strength: number) {
    const u = (x - node.x) * scale + size / 2 - 0.5;
    const v = (z - node.z) * scale + size / 2 - 0.5;
    const radius = 1.65 * scale;
    for (let j = Math.ceil(v - radius); j <= v + radius; j++) {
      for (let i = Math.ceil(u - radius); i <= u + radius; i++) {
        if (i < 0 || j < 0 || i >= size || j >= size) continue;
        const d = Math.hypot(i - u, j - v) / scale;
        const k = (j * size + i) * 4;
        // Overlapping movements must not stack into dark knots.
        data[k] = Math.max(data[k]!, strength * 255 * (1 - MathUtils.smoothstep(d, 0, 0.91)));
        data[k + 1] = Math.max(
          data[k + 1]!,
          strength * 255 * (1 - MathUtils.smoothstep(d, 0.24, 1.65)),
        );
      }
    }
  }
  for (const entry of incoming)
    for (const exit of outgoing) {
      if (exit.index === entry.oppositeEdgeIndex) continue;
      for (const a of entry.lanes) {
        // Nominal NPC Hermite path without temporary dodges or lane changes.
        const b = exit.lanes[Math.min(a.laneIndex, exit.laneCount - 1)]!;
        const turn = wrapAngleRad(b.yawRad - a.yawRad);
        const dx = b.startX - a.endX,
          dz = b.startZ - a.endZ;
        const length = Math.max(
          Math.hypot(dx, dz) * (1 + 0.055 * turn * turn),
          Math.abs(turn) * 2.5,
          0.1,
        );
        // Hand back to the existing wheel bands over their six-metre fade.
        if (Math.abs(turn) < 0.1)
          for (let d = 0; d < 6; d += 1 / scale) {
            for (const w of [-0.808, 0.808]) {
              sweep(a.endX - a.dirX * d + a.rightX * w, a.endZ - a.dirZ * d + a.rightZ * w, 1);
              sweep(b.startX + b.dirX * d + b.rightX * w, b.startZ + b.dirZ * d + b.rightZ * w, 1);
            }
          }
        const count = Math.ceil(length * scale);
        for (let i = 0; i <= count; i++) {
          const t = i / count,
            blend = t * t * (3 - 2 * t);
          const from = t * (1 - t) * (1 - t) * length,
            to = t * t * (t - 1) * length;
          const x = a.endX + dx * blend + a.dirX * from + b.dirX * to;
          const z = a.endZ + dz * blend + a.dirZ * from + b.dirZ * to;
          const yaw = a.yawRad + turn * t;
          for (const offset of [-0.808, 0.808])
            sweep(
              x + Math.cos(yaw) * offset,
              z - Math.sin(yaw) * offset,
              Math.abs(turn) < 0.1 ? 1 : 0.68,
            );
        }
      }
    }
  const arms = [...incoming, ...outgoing];
  for (let j = 0; j < size; j++)
    for (let i = 0; i < size; i++) {
      const x = (i + 0.5 - size / 2) / scale,
        z = (j + 0.5 - size / 2) / scale;
      const k = (j * size + i) * 4;
      let inset = -Infinity;
      for (const e of arms)
        inset = Math.max(inset, e.roadHalfWidthM - Math.abs(x * e.rightX + z * e.rightZ));
      const fade = 1 - MathUtils.smoothstep(Math.max(Math.abs(x), Math.abs(z)), 10.5, 16.5);
      data[k + 2] = Math.round((255 - data[k + 1]!) * (1 - MathUtils.smoothstep(inset, 0, 1.55)));
      data[k + 3] = Math.round(255 * fade);
    }
  const map = new DataTexture(data, size, size);
  map.magFilter = map.minFilter = LinearFilter;
  map.needsUpdate = true;
  return map;
}
