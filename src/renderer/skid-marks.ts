import * as THREE from 'three';
import { MeshBasicNodeMaterial } from 'three/webgpu';
import { attribute, mix, uv } from 'three/tsl';
import { clamp, clamp01, yawFromQuat } from '../shared/math';
import { isSkidding } from '../shared/tire-feedback';
import { skidContact } from '../shared/skid-contact';
import type { VehicleSnapshot } from '../shared/types';

const MAX_MARKS = 600;

function rubberMaterial() {
  const mat = new MeshBasicNodeMaterial({
    color: 0x111317,
    transparent: true,
    depthWrite: false,
  });
  // Per instance: deposited rubber, signed lateral smear and the wheelspin mask.
  const contact = attribute('deposit', 'vec3');
  const x = uv().x.mul(2).sub(1);
  const edge = x.abs();
  // Narrow tread ribs in drag, a softer fan feathering to the trailing
  // side of a sliding tyre. Mirror the brush when the slip changes sign.
  const ribs = x.mul(13).cos().mul(0.18).add(0.82);
  const track = edge.smoothstep(0.77, 1).oneMinus().mul(ribs);
  const across = x.mul(contact.y).negate();
  const shoulder = across.sub(0.42).abs().smoothstep(0.08, 0.45).oneMinus();
  const brush = uv()
    .y.mul(4 * Math.PI)
    .sub(across.mul(6))
    .sin()
    .mul(0.09)
    .add(0.91);
  const smear = edge.smoothstep(0.63, 1).oneMinus().mul(shoulder.mul(0.38).add(0.62)).mul(brush);
  const pattern = mix(track, smear, contact.y.abs());
  mat.opacityNode = mix(pattern, 1, contact.z).mul(contact.x);
  return mat;
}

/** Connect consecutive footprints on the road. An unloaded wheel or a
 * return to grip ends only that trail, leaving the old rubber in place. */
export class SkidMarkPool {
  readonly mesh: THREE.InstancedMesh<THREE.PlaneGeometry, MeshBasicNodeMaterial>;
  private writeIndex = 0;
  private readonly deposit = new THREE.InstancedBufferAttribute(new Float32Array(MAX_MARKS * 3), 3);
  private readonly last = Array.from({ length: 4 }, () => new THREE.Vector3());
  private readonly hasLast = new Uint8Array(4);
  private readonly centre = new THREE.Vector3();
  private readonly back = new THREE.Vector3();
  private readonly right = new THREE.Vector3();
  private readonly up = new THREE.Vector3();
  private readonly matrix = new THREE.Matrix4();

  constructor() {
    const geom = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI * 0.5);
    geom.setAttribute('deposit', this.deposit.setUsage(THREE.DynamicDrawUsage));
    this.mesh = new THREE.InstancedMesh(geom, rubberMaterial(), MAX_MARKS);
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.mesh.frustumCulled = false;
    this.clear();
  }

  clear(): void {
    this.writeIndex = 0;
    this.mesh.count = 0;
    this.hasLast.fill(0);
  }

  update(snapshot: Readonly<VehicleSnapshot>, radius = 0): void {
    const cue = snapshot.tireCue;
    if (!isSkidding(cue)) {
      this.hasLast.fill(0);
      return;
    }
    const spin = cue === 'spin';
    const { centre, back, up, right } = this;
    let dirty = false;
    for (const wheel of snapshot.wheels) {
      const i = wheel.index;
      const pressure = skidContact(cue, wheel);
      if (!pressure || (spin && wheel.gripUtilization < 0.88)) {
        this.hasLast[i] = 0;
        continue;
      }
      const { x, y, z } = wheel.worldPos;
      const previous = this.last[i]!;
      centre.set(x, radius ? y - radius + 0.025 : 0.024, z);
      const distance = this.hasLast[i] ? previous.distanceTo(centre) : 0;
      if (this.hasLast[i] && distance < (spin ? 0.42 : 0.3)) continue;

      // Use the measured wheel path, including the yaw of each axle.
      // A first contact or discontinuity gets a single short imprint.
      const join = distance > 0 && distance <= Math.max(1.35, snapshot.speedMs * 0.06);
      if (join) back.subVectors(previous, centre).normalize();
      else {
        const yaw =
          yawFromQuat(snapshot.rotation) +
          wheel.steerAngleRad -
          Math.sign(snapshot.forwardSpeedMs) * wheel.slipAngleRad;
        back.set(Math.sin(yaw), 0, Math.cos(yaw));
      }
      previous.copy(centre);
      this.hasLast[i] = 1;
      if (join) centre.addScaledVector(back, distance * 0.5);
      if (radius && wheel.contactNormal.y > 0.5) up.copy(wheel.contactNormal);
      else up.set(0, 1, 0);
      right.crossVectors(up, back).normalize();
      back.crossVectors(right, up);

      const lateral = cue === 'slide' ? clamp(wheel.slipAngleRad / 0.19, -1, 1) : 0;
      const width = spin
        ? 0.22 + 0.09 * clamp01((wheel.gripUtilization - 0.86) / 0.35)
        : 0.21 + 0.055 * pressure + 0.29 * Math.abs(lateral);
      const density = spin ? 0.42 : (cue === 'lock' ? 0.78 : 0.92) * Math.sqrt(pressure);
      this.deposit.setXYZ(this.writeIndex, density, lateral, Number(spin));
      this.matrix.makeBasis(
        right.multiplyScalar(width),
        up,
        back.multiplyScalar(join ? distance + 0.01 : 0.24),
      );
      this.mesh.setMatrixAt(this.writeIndex, this.matrix.setPosition(centre));
      this.mesh.count = Math.min(MAX_MARKS, this.mesh.count + 1);
      this.writeIndex = (this.writeIndex + 1) % MAX_MARKS;
      dirty = true;
    }
    if (dirty) {
      this.deposit.needsUpdate = true;
      this.mesh.instanceMatrix.needsUpdate = true;
    }
  }

  dispose(): void {
    this.mesh.geometry.dispose();
    this.mesh.material.dispose();
    this.mesh.dispose();
  }
}
