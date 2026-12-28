import * as THREE from 'three';
import { MeshBatch } from './mesh-batch';

// The road cars have a continuous flank. Borrow the authored vertices and
// finish, splitting only the index at the front door shut lines. Closed
// cars always use their original buffers (including the shoulder over the tub).
function section(mesh: THREE.Mesh, front: number, rear: number, inside: number) {
  const g = mesh.geometry;
  const p = g.getAttribute('position');
  const index = g.getIndex();
  const panel: number[] = [],
    fixed: number[] = [];
  for (let i = 0; i < (index?.count ?? p.count); i += 3) {
    const a = index?.getX(i) ?? i;
    const b = index?.getX(i + 1) ?? i + 1;
    const c = index?.getX(i + 2) ?? i + 2;
    const z = (p.getZ(a) + p.getZ(b) + p.getZ(c)) / 3;
    if (z < front || z > rear) fixed.push(a, b, c);
    else if ((p.getX(a) + p.getX(b) + p.getX(c)) / 3 > inside) panel.push(a, b, c);
  }
  const part = (triangles: number[]) => {
    const geometry = new THREE.BufferGeometry();
    for (const key of Object.keys(g.attributes)) geometry.setAttribute(key, g.getAttribute(key));
    geometry.setIndex(triangles);
    const out = new THREE.Mesh(geometry, mesh.material);
    out.position.copy(mesh.position);
    out.quaternion.copy(mesh.quaternion);
    out.scale.copy(mesh.scale);
    out.castShadow = out.receiveShadow = true;
    return out;
  };
  return { fixed: part(fixed), panel: part(panel) };
}

export function passengerDoor(body: THREE.Object3D) {
  const bearing = body.getObjectByName('DoorHingeR');
  const pull = bearing?.getObjectByName('PullPointR');
  if (bearing && pull) {
    const latch = new THREE.Vector3();
    // The physical handle is inset 140 mm from the rear shut line.
    body.worldToLocal(pull.getWorldPosition(latch));
    return {
      width: latch.x,
      rear: latch.z + 0.14,
      get handle() {
        return pull.getWorldPosition(latch);
      },
      get angle() {
        return bearing.rotation.y;
      },
      swing(angle: number) {
        bearing.rotation.y = angle;
      },
      dispose() {
        bearing.rotation.y = 0;
      },
    };
  }
  const coach = body.getObjectByName('Coach');
  const seam =
    coach?.getObjectByName('DoorR') ??
    coach?.getObjectByName('ShutR') ??
    coach?.getObjectByName('FrontSeamR');
  const side = coach?.getObjectByName('WingR');
  const top = coach?.getObjectByName('ShoulderR');
  if (
    !coach ||
    !(seam instanceof THREE.Mesh) ||
    !(side instanceof THREE.Mesh) ||
    !(top instanceof THREE.Mesh)
  )
    return;
  // The vertices of the seam are in the coach builder's ground coordinates.
  seam.geometry.computeBoundingBox();
  const { min, max } = seam.geometry.boundingBox!;
  const front = min.z,
    rear = max.z,
    width = max.x;
  const length = rear - front;
  if (length < 0.8 || width < 0.5) return;
  const opening = new THREE.Group();
  const hinge = new THREE.Group();
  const leaf = new THREE.Group();
  hinge.name = 'Passenger door';
  hinge.position.set(width - 0.025, 0, front);
  leaf.position.copy(hinge.position).negate();
  hinge.add(leaf);
  opening.add(hinge);
  const handle = new THREE.Vector3(width + 0.016, 0.677, rear - 0.14);
  const latch = new THREE.Vector3();
  const replaced: THREE.Object3D[] = [];
  const owned: THREE.BufferGeometry[] = [];
  for (const part of coach.children) {
    if (!(part instanceof THREE.Mesh)) continue;
    if (
      part === side ||
      part === top ||
      /^(StripR|LineR|CharacterR|StyleR|ChromeR)$/.test(part.name)
    ) {
      const cut = section(part, front, rear, part === top ? width - 0.105 : 0);
      opening.add(cut.fixed);
      leaf.add(cut.panel);
      owned.push(cut.fixed.geometry, cut.panel.geometry);
    } else if (
      part === seam ||
      /^(ArmR|MirrorFaceR[01]|MirrorShellR|FrameR1[012]|SashEdgeR1|GripR0?|PullR|RecessR|PullWellR|CoveR0|LatchR|SideKeyR|InnerDoorR|DoorCapR|UpperCardR)$/.test(
        part.name,
      )
    ) {
      if (/^(GripR0?|PullR)$/.test(part.name)) {
        part.geometry.computeBoundingBox();
        part.updateMatrix();
        part.geometry.boundingBox!.getCenter(handle).applyMatrix4(part.matrix);
        handle.x += 0.014;
      }
      leaf.add(part.clone(false));
    } else continue;
    replaced.push(part);
  }
  // Reveal a dark padded return and grab rail when looking in from behind.
  const card = new MeshBatch();
  const mid = (rear + front) * 0.5;
  card.box(0x141c29, [0.073, 0.52, length - 0.035], [width - 0.098, 0.48, mid], 0.032);
  card.box(0x324152, [0.035, 0.26, length * 0.81], [width - 0.135, 0.535, mid], 0.017);
  card.box(0x111621, [0.081, 0.057, length * 0.62], [width - 0.16, 0.49, mid + 0.06], 0.023);
  card.box(0xa7b2ba, [0.032, 0.025, 0.17], [width - 0.167, 0.61, mid - 0.19], 0.01);
  const lining = new THREE.Mesh(
    card.build(),
    new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.7 }),
  );
  leaf.add(lining);
  opening.visible = false;
  coach.add(opening);
  function swing(angle: number) {
    hinge.rotation.y = angle;
    if (opening.visible === angle > 0) return;
    opening.visible = angle > 0;
    for (const part of replaced) part.visible = !opening.visible;
  }
  return {
    width,
    rear,
    get handle() {
      return leaf.localToWorld(latch.copy(handle));
    },
    get angle() {
      return hinge.rotation.y;
    },
    swing,
    dispose() {
      swing(0);
      opening.removeFromParent();
      for (const part of owned) part.dispose();
      lining.geometry.dispose();
      lining.material.dispose();
    },
  };
}
export type PassengerDoor = NonNullable<ReturnType<typeof passengerDoor>>;
