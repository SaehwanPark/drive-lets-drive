import * as T from 'three';
import { MeshStandardNodeMaterial, MeshPhysicalNodeMaterial } from 'three/webgpu';
import {
  output,
  vec3,
  vec4,
  uniform,
  dot,
  normalView,
  positionViewDirection,
  max,
} from 'three/tsl';
import type { BuiltVehicleMeshes } from '../../../src/renderer/vehicle-rig';

export function reflector(v: BuiltVehicleMeshes, style: string) {
  const power = uniform(0);
  const faces = new Map<T.Mesh, T.Material>();
  const extra = new MeshPhysicalNodeMaterial({
    color: 0xad4414,
    clearcoat: 0.55,
    roughness: 0.225,
  });
  const signal = v.hazardMat;
  if (!(signal instanceof MeshStandardNodeMaterial)) throw Error('Expected node material');
  const base = signal.outputNode;
  if (style === 'guide') {
    const h = max(output.r, max(output.g, output.b));
    const c = output.rgb.div(h.mul(2.2).add(1)).mul(vec3(0.61, 0.44, 0.08));
    signal.outputNode = vec4(c.add(vec3(0.96, 0.37, 0.016).mul(power)), output.a);
    signal.needsUpdate = true;
  } else {
    const rim = dot(normalView, positionViewDirection).abs().oneMinus().pow(2);
    const bronze = vec3(0.48, 0.13, 0.009).mul(rim.mul(0.55).add(0.25));
    const shine = output.rgb.div(output.rgb.add(1)).mul(vec3(0.08, 0.045, 0.011));
    const glow = vec3(0.95, 0.39, 0.017).mul(power).mul(rim.mul(-0.45).add(1));
    extra.outputNode = vec4(bronze.add(shine).add(glow), output.a);
  }
  v.bodyTiltGroup.traverseVisible((m) => {
    if (!(m instanceof T.Mesh) || m.material.name !== 'Amber') return;
    faces.set(m, m.material);
    m.material = style === 'guide' ? signal : extra;
  });
  if (!faces.size) throw Error('No amber glass');
  return {
    switch(on: boolean) {
      power.value = v.hazardMat.emissiveIntensity = on ? 2.8 : 0;
    },
    restore() {
      signal.outputNode = base;
      for (const [m, src] of faces) m.material = src;
      extra.dispose();
    },
  };
}
