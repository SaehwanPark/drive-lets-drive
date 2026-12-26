import * as T from 'three';
import { MeshStandardNodeMaterial, MeshPhysicalNodeMaterial, type Node } from 'three/webgpu';
import { mix, materialColor, smoothstep, output, vec3, vec4, max } from 'three/tsl';
import type { BuiltVehicleMeshes } from '../../../src/renderer/vehicle-rig';

// Preserve the interior reflectance of lens flanges and black seals, even
// with a spot beam close to the specular axis.
export function casing(v: BuiltVehicleMeshes) {
  const coat = v.bodyMat;
  if (coat instanceof MeshPhysicalNodeMaterial && coat.outputNode) {
    const base = coat.outputNode as Node<'vec4'>;
    const high = max(max(base.r, base.g), base.b);
    const facing = materialColor.rgb.sqrt().mul(0.56).add(0.06);
    const reflect = mix(base.rgb, facing, smoothstep(0.45, 1.1, high).mul(0.55));
    coat.outputNode = vec4(reflect, base.a);
  }
  const seen = new Set<T.Material>();
  v.bodyTiltGroup.traverseVisible((m) => {
    if (!(m instanceof T.Mesh) || !(m.material instanceof MeshStandardNodeMaterial)) return;
    const material = m.material;
    if (seen.has(material)) return;
    seen.add(material);
    if (
      ![
        'Gasket',
        'LensShell',
        'Enamel',
        'BlackChrome',
        'Marker',
        'Rubber',
        'Reflector',
        'Satin',
        'Brightwork',
        'Optic',
        'Indicator',
        'Reverse',
      ].includes(material.name)
    )
      return;
    const shade =
      material.name === 'LensShell'
        ? vec3(0.35, 0.021, 0.041)
        : materialColor.rgb.sqrt().mul(0.42).add(0.028);
    const finish = (material.outputNode ?? output) as Node<'vec4'>;
    material.outputNode = vec4(finish.rgb.mul(shade), finish.a);
  });
}
