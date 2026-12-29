import { MathUtils, Vector3, type Object3D } from 'three';

// Sleeves are two rigid links, each authored along +Z. The outboard
// vector selects a point on the intersection circle of the two spheres.
const forward = new Vector3(0, 0, 1);
export function elbow(upper: Object3D, forearm: Object3D, outboard: Vector3) {
  const a = Number(upper.userData.span),
    b = Number(forearm.userData.span);
  if (!(a > 0 && b > 0)) throw Error('Missing arm lengths on ' + upper.name);
  const direction = new Vector3(),
    pole = new Vector3(),
    fromJoint = new Vector3();
  return (wrist: Vector3) => {
    direction.subVectors(wrist, upper.position);
    const d = MathUtils.clamp(direction.length(), Math.abs(a - b) + 1e-6, a + b - 1e-6);
    direction.normalize();
    const along = (d * d + a * a - b * b) / (2 * d);
    pole.copy(outboard).addScaledVector(direction, -direction.dot(outboard)).normalize();
    forearm.position
      .copy(upper.position)
      .addScaledVector(direction, along)
      .addScaledVector(pole, Math.sqrt(Math.max(0, a * a - along * along)));
    upper.quaternion.setFromUnitVectors(
      forward,
      fromJoint.subVectors(forearm.position, upper.position).normalize(),
    );
    forearm.quaternion.setFromUnitVectors(
      forward,
      fromJoint.subVectors(wrist, forearm.position).normalize(),
    );
  };
}
