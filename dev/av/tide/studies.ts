import * as THREE from 'three';
import { MeshBatch } from '../../../src/renderer/mesh-batch';
import { skillsLayout } from '../../../src/data/skills-course';
type Form = MeshBatch;
function shed(b: Form, first: number, length: number, z: number, d: number) {
  const teal = 0x345564;
  for (let i = 0; i <= length; i++) {
    const x = first + i * 11.5;
    for (const side of [-1, 1]) {
      b.box(teal, [0.53, 8, 0.39], [x, 5, z + side * d]);
      b.box(0x254256, [0.36, 1, 0.45], [x, 1.86, z + side * d]);
      if (i < length) {
        b.add(
          new THREE.BoxGeometry(13.4, 0.38, 0.24)
            .rotateZ((i % 2 ? 1 : -1) * 0.54)
            .translate(x + 5.75, 5.1, z + side * d),
          teal,
        );
        b.box(0x6a8795, [11.5, 0.48, 0.5], [x + 5.75, 8.7, z + side * d]);
      }
    }
    b.box(teal, [0.57, 0.95, d * 2], [x, 8.4, z]);
    if (i < length)
      for (let j = 0; j < 5; j++)
        b.box(0x3b4f60, [0.82, 0.15, d * 1.98], [x + 0.6 + 2.3 * j, 8.84, z]);
  }
}
function lift(b: Form, from: number, n: number, z: number, d: number) {
  const pos = (i: number) => [from + i * 11.5, 7.16 + Math.sin((Math.PI * i) / n) * 6.2] as const;
  for (let i = 0; i <= n; i++) {
    const [x, h] = pos(i);
    for (const k of [-1, 1]) {
      b.box(0x3d454a, [0.31, h - 1, 0.32], [x, 0.5 + h * 0.5, z + k * d]);
      b.box(0xe9a55a, [0.42, 1.62, 0.44], [x, 2.18, z + k * d]);
      if (i === n) continue;
      const dh = pos(i + 1)[1] - h;
      b.add(
        new THREE.BoxGeometry(Math.hypot(11.5, dh), 0.79, 0.52)
          .rotateZ(Math.atan2(dh, 11.5))
          .translate(x + 5.75, h + 0.5 * dh, z + k * d),
        0xc35b39,
      );
      for (let j = 1; j < 5; j++)
        b.box(
          0x27393e,
          [0.12, h - 1 + (dh * j) / 5, 0.12],
          [x + 2.3 * j, (1 + h + (dh * j) / 5) / 2, z + k * d],
        );
    }
    b.box(0x483832, [0.23, 0.32, 2 * d], [x, h - 0.2, z]);
  }
}
export function study(scene: THREE.Scene, plan: string, yard: boolean) {
  if (plan !== 'stripe' && plan !== 'shade') return;
  const b = new MeshBatch(),
    shade = plan === 'shade';
  if (!yard) {
    const cast = shade ? shed : lift;
    cast(b, -786, 8, -210, 8.6);
    cast(b, -728.5, 3, -420, 16.2);
  } else {
    const layout = skillsLayout();
    if (shade) {
      for (let i = -10; i < 10; i++) {
        const x = i * 37;
        b.box(0x3a525b, [35, 16, 36], [x, 8, -409]);
        b.box(0x9aa7a4, [37, 1.5, 37], [x, 16.3, -408]);
        b.box(0x213948, [28, 3, 2], [x, 10, -391]);
        b.box(0x566966, [34, 3, 2], [x, 2, -380]);
      }
      for (const lane of layout.laneMarkers) {
        if (lane.halfWidthX !== 0.17) continue;
        b.add(
          new THREE.PlaneGeometry(12.65, 5.1)
            .rotateX(-Math.PI / 2)
            .rotateY(lane.yawRad)
            .translate(lane.x, 0.005, lane.z),
          0x404344,
        );
      }
    } else {
      for (const c of layout.cones) {
        b.add(
          new THREE.CylinderGeometry(0.119, 0.15, 0.1, 12).translate(c.x, 0.294, c.z),
          0xffffff,
        );
        b.box(0x191821, [0.48, 0.074, 0.48], [c.x, 0.049, c.z]);
      }
      for (const stripe of layout.laneMarkers)
        if (stripe.halfWidthX > 1)
          for (const s of [-1, 1])
            for (let i = 0; i < 5; i++)
              b.add(
                new THREE.PlaneGeometry(0.65, 0.9)
                  .rotateX(-Math.PI / 2)
                  .translate(s * (stripe.halfWidthX + 0.4), 0.024, i * 1.81 + 1)
                  .rotateY(stripe.yawRad)
                  .translate(stripe.x, 0, stripe.z),
                i % 2 ? 0xf06020 : 0x18374d,
              );
    }
  }
  const mesh = new THREE.Mesh(
    b.build(),
    new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide }),
  );
  mesh.castShadow = !yard;
  mesh.receiveShadow = true;
  scene.add(mesh);
  return () => {
    mesh.removeFromParent();
    mesh.material.dispose();
    mesh.geometry.dispose();
  };
}
