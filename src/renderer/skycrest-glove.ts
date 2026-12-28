import { Float32BufferAttribute, MathUtils, Mesh, type Object3D } from 'three';

// The shipped gloves are in shaft coordinates. Each section of a curled
// finger sits on a different tangent to the 178 mm rim (grasp.py).
// Rotate the distal parts away from the leather while the heel stays put.
// The thumb opens the other way so that a spoke can pass between them.
export function relaxGlove(grip: Object3D) {
  const targets: number[][] = [];
  for (const mesh of grip.children) {
    if (!(mesh instanceof Mesh)) continue;
    const name = mesh.material.name;
    if (name !== 'Glove back' && name !== 'Palm' && name !== 'Glove piping') continue;
    const g = mesh.geometry;
    const p = g.getAttribute('position'),
      n = g.getAttribute('normal');
    const offset = new Float32BufferAttribute(new Float32Array(3 * p.count), 3);
    const tilt = new Float32BufferAttribute(new Float32Array(3 * p.count), 3);
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i),
        y = p.getY(i),
        z = p.getZ(i);
      const distance = Math.hypot(x, y);
      const u = x / distance,
        v = y / distance;
      const r = distance - 0.178;
      // The two thumb seams end in front of the curled fingertips.
      // Keep each complete tube on the same side of the knuckle.
      const thumb = name === 'Palm' || (name === 'Glove piping' && r < 0.008 && z > -0.009);
      const angle = thumb
        ? -1.02 * (1 - MathUtils.smoothstep(z, 0.008, 0.046))
        : 0.72 * (1 - MathUtils.smoothstep(z, -0.009, 0.023));
      const c = Math.cos(angle) - 1,
        s = Math.sin(angle);
      const a = r - (thumb ? -0.012 : 0.026);
      const b = z - (thumb ? 0.033 : 0.004);
      const dr = c * a - s * b;
      offset.setXYZ(i, u * dr, v * dr, s * a + c * b);
      const normal = n.getX(i) * u + n.getY(i) * v;
      const dn = c * normal - s * n.getZ(i);
      tilt.setXYZ(i, u * dn, v * dn, s * normal + c * n.getZ(i));
    }
    g.morphTargetsRelative = true;
    g.morphAttributes.position = [offset];
    g.morphAttributes.normal = [tilt];
    mesh.updateMorphTargets();
    targets.push(mesh.morphTargetInfluences!);
  }
  return (opening: number) => {
    for (const target of targets) target[0] = opening;
  };
}
