import * as THREE from 'three';
import { designBlocks, shopBays } from '../../../src/renderer/block-design';
import { stores } from '../../../src/renderer/retail-atlas';
import { waitingPlaces } from '../../../src/renderer/boarding';
import { PHILLY_GRAPH as graph, PHILLY_WORLD_LAYOUT as city } from '../../../src/data/philly-city';

export function studies(root: THREE.Scene, plan: string) {
  const near = plan === 'stool';
  if (!near && plan !== 'display') return;
  const rows: { matrix: THREE.Matrix4; c: number }[] = [];
  function box(
    x: number,
    y: number,
    z: number,
    yaw: number,
    c: number,
    w: number,
    h: number,
    d: number,
  ) {
    rows.push({
      matrix: new THREE.Matrix4()
        .makeRotationY(yaw)
        .scale(new THREE.Vector3(w, h, d))
        .setPosition(x, y, z),
      c,
    });
  }
  if (near) {
    for (const p of waitingPlaces(graph, city)) {
      const a = p.anchor;
      function set(
        u: number,
        h: number,
        r: number,
        c: number,
        w: number,
        height: number,
        length: number,
      ) {
        box(
          p.x + u * a.dirX + r * a.rightX,
          h,
          p.z + u * a.dirZ + r * a.rightZ,
          a.yawRad,
          c,
          w,
          height,
          length,
        );
      }
      for (let j = -13; j < 14; j++)
        set(j * 0.34, 0.168, -0.81, j % 4 === 0 ? 0xefa84e : 0xe5d9bc, 0.29, 0.012, 0.26);
      set(1.46, 0.63, 0.32, 0x204951, 0.21, 1.02, 0.57);
      set(1.46, 0.93, 0.32, 0xf3cc61, 0.24, 0.141, 0.59);
      set(1.49, 1.4, 0.32, 0x432916, 0.084, 1, 0.09);
      set(1.49, 1.87, 0.32, 0xf5e7c6, 0.7, 0.41, 0.08);
    }
  } else {
    for (const b of designBlocks(graph)) {
      if (
        Math.min(
          Math.hypot(b.centerX, b.centerZ + 367),
          Math.hypot(b.centerX - 837, b.centerZ + 157),
        ) > 126
      )
        continue;
      for (let side = 0; side < 4; side++) {
        const yaw = (b.yawRad ?? 0) + side * Math.PI * 0.5;
        for (const shop of shopBays(b, side, stores.length)) {
          const pos = (
            a: number,
            y: number,
            d: number,
            c: number,
            w: number,
            h: number,
            l: number,
          ) => {
            const depth = (side % 2 ? b.halfWidthX : b.halfLengthZ) + d;
            const u = shop.offset + a;
            box(
              b.centerX + Math.cos(yaw) * u + Math.sin(yaw) * depth,
              y,
              b.centerZ - Math.sin(yaw) * u + Math.cos(yaw) * depth,
              yaw,
              c,
              w,
              h,
              l,
            );
          };
          const metal = shop.sign % 2 ? 0x7e4c2d : 0x175060;
          for (const sign of [-1, 1]) {
            pos(shop.door + sign * 0.83, 1.47, 0.18, metal, 0.17, 2.78, 0.37);
            pos(sign * (shop.width / 2 - 0.18), 2.08, 0.15, 0xd3bc98, 0.36, 4.14, 0.326);
          }
          pos(0, 0.368, 0.134, metal, shop.width, 0.297, 0.27);
          pos(shop.door, 2.7, 0.42, 0xffd78c, 2.25, 0.21, 0.94);
          pos(shop.door, 2.86, 0.466, metal, 2.51, 0.11, 1.01);
        }
      }
    }
  }
  const g = new THREE.BoxGeometry(),
    m = new THREE.MeshStandardMaterial({ roughness: 0.62 });
  const obj = new THREE.InstancedMesh(g, m, rows.length);
  for (const [i, row] of rows.entries()) {
    obj.setMatrixAt(i, row.matrix);
    obj.setColorAt(i, new THREE.Color(row.c));
  }
  obj.castShadow = obj.receiveShadow = true;
  root.add(obj);
  return () => {
    obj.removeFromParent();
    obj.dispose();
    g.dispose();
    m.dispose();
  };
}
