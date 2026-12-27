import * as THREE from 'three';

// Keep the elbow below the shoulder while the fingertips follow the
// handle through the first part of its arc. Release before full extension.
export function reachForHandle(arm: THREE.Bone, forearm: THREE.Bone, hand: THREE.Bone) {
  const upper = forearm.position.clone().normalize();
  const lower = hand.position.clone().normalize();
  const a = forearm.position.length(),
    b = hand.position.length() + 0.124;
  const target = new THREE.Vector3(),
    bend = new THREE.Vector3();
  const shoulder = new THREE.Quaternion(),
    elbow = new THREE.Quaternion();
  return (handle: THREE.Vector3, amount: number) => {
    const torso = arm.parent!;
    torso.worldToLocal(target.copy(handle)).sub(arm.position);
    const distance = THREE.MathUtils.clamp(target.length(), Math.abs(a - b) + 0.001, a + b - 0.001);
    const along = (distance * distance + a * a - b * b) / (2 * distance);
    target.normalize();
    bend.set(-0.43, -1, -0.35);
    bend
      .addScaledVector(target, -bend.dot(target))
      .setLength(Math.sqrt(Math.max(0, a * a - along * along)));
    bend.addScaledVector(target, along);
    target.multiplyScalar(distance).sub(bend);
    shoulder.setFromUnitVectors(upper, bend.normalize());
    arm.quaternion.slerp(shoulder, amount);
    target.applyQuaternion(shoulder.invert());
    elbow.setFromUnitVectors(lower, target.normalize());
    forearm.quaternion.slerp(elbow, amount);
    // The hand is modelled fingers up, while the forearm is angled out.
    hand.quaternion.slerp(
      elbow.setFromUnitVectors(bend.set(-0.01, 0.126, 0.005).normalize(), lower),
      amount,
    );
  };
}
