import { clamp, clamp01, yawFromQuat } from '../shared/math';
import type { VehicleSnapshot } from '../shared/types';
import type { NpcRenderBuffer } from '../shared/phase2-types';
import { evaluateSignalAspect, type RoadGraph } from '../shared/road-graph';
import type { SignalMast } from '../shared/street-layout';
import { deckCover, type Span } from '../shared/river-span';
export type CitySpace = {
  readonly graph: RoadGraph;
  readonly masts: readonly SignalMast[];
  readonly spans?: readonly Span[];
  readonly fountain?: { readonly x: number; readonly z: number } | undefined;
};

// Reflect once from the closest point of the actual facade on each side.
// The unoccluded street and the gaps between buildings remain quiet.
export class StreetPosition {
  readonly range = new Float64Array(2);
  readonly level = new Float64Array(2);
  readonly side = new Float64Array(2);
  deck = 0;
  rib = 0;
  pass = 0;
  pan = 0;
  speed = 0;
  click = 0;
  switchSide = 0;
  mast = '';
  private last = -1;
  reset() {
    this.last = -1;
    this.deck = this.rib = this.pass = this.click = 0;
    this.mast = '';
    this.level.fill(0);
  }
  follow(
    space: CitySpace,
    v: Readonly<
      Pick<VehicleSnapshot, 'position' | 'rotation' | 'linearVelocity' | 'poles' | 'simTimeSec'>
    >,
    cars?: Readonly<NpcRenderBuffer>,
    back = false,
  ) {
    const { graph, masts } = space;
    const yaw = yawFromQuat(v.rotation),
      x = v.position.x,
      z = v.position.z;
    const right = Math.cos(yaw),
      fore = -Math.sin(yaw);
    // Keep each delay on the same physical wall when the camera turns.
    const ear = back ? -1 : 1;
    this.range.fill(33);
    this.level.fill(0);
    this.side.fill(0);
    for (let i = 0; i < graph.buildings.length; i++) {
      const b = graph.buildings[i]!,
        u = b.centerX - x,
        w = b.centerZ - z;
      if (
        Math.abs(u) > b.halfWidthX + b.halfLengthZ + 35 ||
        Math.abs(w) > b.halfWidthX + b.halfLengthZ + 35
      )
        continue;
      const a = b.yawRad ?? 0,
        c = Math.cos(a),
        s = Math.sin(a);
      const bx = clamp(w * s - u * c, -b.halfWidthX, b.halfWidthX),
        bz = clamp(-u * s - w * c, -b.halfLengthZ, b.halfLengthZ);
      const dx = u + c * bx + s * bz,
        dz = w - s * bx + c * bz;
      const d = Math.hypot(dx, dz);
      if (d < 0.32 || d >= 33) continue;
      const pan = (dx * right + dz * fore) / d;
      const k = pan > 0 ? 1 : 0;
      const strength =
        ((0.16 + 0.84 * Math.abs(pan)) * clamp01(b.heightM / 16) * clamp01((33 - d) / 19) * 16) /
        (10 + d);
      if (strength > this.level[k]!) {
        this.level[k] = strength;
        this.range[k] = d;
        this.side[k] = ear * pan;
      }
    }
    this.deck = this.rib = 0;
    if (space.spans)
      for (let i = 0; i < space.spans.length; i++) {
        const span = space.spans[i]!;
        const deck = deckCover(span, x, z);
        if (!deck) continue;
        this.deck = deck;
        this.rib = 0.5 + 0.5 * Math.cos(((x - span.west) * 2 * Math.PI) / span.pitch);
        for (let s = -1; s <= 1; s += 2) {
          const distance = Math.max(0.5, span.half - s * (z - span.z));
          const pan = s * fore;
          const amount = (deck * (0.23 + 0.44 * this.rib) * 19) / (distance + 12);
          const k = pan >= 0 ? 1 : 0;
          if (amount > this.level[k]!) {
            this.range[k] = distance;
            this.side[k] = ear * pan;
            this.level[k] = amount;
          }
        }
        break;
      }
    this.pass = this.pan = this.speed = 0;
    if (cars)
      for (let j = 0; j < cars.count; j++) {
        const dx = cars.posX[j]! - x,
          dz = cars.posZ[j]! - z,
          d = Math.max(1, Math.hypot(dx, dz));
        if (d >= 28) continue;
        const a = cars.yawRad[j]!,
          m = cars.speedMs[j]!;
        const rx = v.linearVelocity.x + m * Math.sin(a),
          rz = v.linearVelocity.z + m * Math.cos(a);
        const cross = Math.abs(rx * dz - rz * dx) / d;
        const whoosh = clamp01(m / 9) * clamp01(cross / 18) * clamp01((28 - d) / 23) ** 2;
        if (whoosh > this.pass) {
          this.pan = (ear * (dx * right + dz * fore)) / d;
          this.speed = cross;
          this.pass = whoosh;
        }
      }
    const t = v.simTimeSec;
    this.click = 0;
    this.mast = '';
    if (t > this.last && this.last >= 0 && t - this.last < 0.24) {
      const fallen = v.poles?.fallen;
      for (let i = 0; i < masts.length; i++) {
        const m = masts[i]!,
          dx = m.centerX - x,
          dz = m.centerZ - z;
        const d = Math.hypot(dx, dz);
        if (d >= 54) continue;
        const e = graph.edges[m.edgeIndex]!,
          node = graph.nodes[e.toNodeIndex]!;
        const aspect = evaluateSignalAspect(node, e, t);
        if (evaluateSignalAspect(node, e, this.last) === aspect) continue;
        let off = false;
        if (fallen) for (let j = 0; j < fallen.length; j++) if (fallen[j]!.id === m.id) off = true;
        const strength = Math.min(1, 9 / (3 + d)) * clamp01((54 - d) / 13);
        if (off || strength <= this.click) continue;
        this.click = strength;
        this.switchSide = (ear * (dx * right + dz * fore)) / Math.max(1, d);
        this.mast = m.id;
      }
    }
    this.last = t;
  }
}
