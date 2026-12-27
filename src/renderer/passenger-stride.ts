import * as THREE from 'three';
import { sidewalk } from '../shared/street-border';
import type { Point } from './mesh-batch';

export const waist: Point = [0, 0.914, 0];
const { smoothstep, lerp, clamp } = THREE.MathUtils;

export function legJoints(side: number) {
  const toe: Point = [side * 0.137, 0.041, side * 0.079 + 0.052];
  const ankle: Point = [toe[0], 0.125, toe[2] - 0.064];
  const knee: Point = [side * 0.115, 0.527, 0.03 + side * 0.069];
  const hip: Point = [side * 0.096, waist[1], 0];
  return { toe, ankle, knee, hip };
}

export function joint(parent: THREE.Object3D, center: Point, origin: Point = [0, 0, 0]) {
  const bone = new THREE.Bone();
  bone.position.set(center[0] - origin[0], center[1] - origin[1], center[2] - origin[2]);
  parent.add(bone);
  return bone;
}

// Solve the knee in the walking plane. The stance foot travels back as
// the hips advance. The other toe lifts over the kerb before touching down.
export function stride(parent: THREE.Object3D, side: number) {
  const { hip, knee, ankle } = legJoints(side);
  const thigh = joint(parent, hip),
    shin = joint(thigh, knee, hip),
    shoe = joint(shin, ankle, knee);
  const a = Math.hypot(hip[1] - knee[1], knee[2]);
  const b = Math.hypot(knee[1] - ankle[1], ankle[2] - knee[2]);
  const upper = Math.atan2(knee[2], hip[1] - knee[1]);
  const lower = Math.atan2(ankle[2] - knee[2], knee[1] - ankle[1]);
  return {
    bones: [thigh, shin, shoe],
    pose(walk: number, step: number, ground: number, curb: number, seat: number) {
      if (walk === 0) {
        thigh.rotation.x = shin.rotation.x = shoe.rotation.x = 0;
        return;
      }
      const phase = 4 * Math.PI * walk;
      const reach = side * Math.sin(phase) * step;
      const lift =
        Math.max(0, side * Math.cos(phase)) *
        smoothstep(walk, 0, 0.08) *
        (1 - smoothstep(walk, 0.92, 1));
      const ahead = lerp(ankle[2] + reach, 0.48, seat);
      const edge = curb - reach;
      const floor =
        sidewalk.height * smoothstep(edge, -0.32, -0.08) +
        0.038 * (1 - smoothstep(Math.abs(edge - 0.15), 0.24, 0.47));
      const height = lerp(floor + lift * 0.14, 0.2, seat);
      const down = hip[1] + ground - ankle[1] - height;
      const flex = Math.acos(
        clamp((down * down + ahead * ahead - a * a - b * b) / (2 * a * b), -1, 1),
      );
      const angle =
        Math.atan2(ahead, down) + Math.atan2(b * Math.sin(flex), a + b * Math.cos(flex));
      thigh.rotation.x = upper - angle;
      shin.rotation.x = lower - angle + flex - thigh.rotation.x;
      shoe.rotation.x = -thigh.rotation.x - shin.rotation.x;
    },
  };
}
