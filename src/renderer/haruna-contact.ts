import type { Mesh } from 'three';
import { MeshBasicNodeMaterial, type Node } from 'three/webgpu';
import { max, min, mix, reference, smoothstep, texture, uv, vec2 } from 'three/tsl';
import type { BuiltVehicleMeshes } from './vehicle-rig';

// UVs belong to the clipped, graded road triangles in CircuitShadow.
// Model the broad shadow of the floor and the short, much closer returns
// along the skirts and valances. The four steered contact patches remain
// independent and only exist while a wheel can reach the surface.
export function sillShadow({ blobShadow }: BuiltVehicleMeshes, level: Node<'float'>) {
  const mesh: Mesh = blobShadow;
  const source = blobShadow.material;
  const base = texture(source.map!).a;
  const reach = uv().sub(0.5).mul(vec2(blobShadow.scale.x, blobShadow.scale.z)).abs();
  const d = reach.sub(vec2(0.517, 1.842));
  const contour = d
    .max(0)
    .length()
    .add(min(max(d.x, d.y), 0))
    .sub(0.297);
  const outer = smoothstep(-0.479, 0.418, contour).oneMinus();
  const inside = smoothstep(-0.196, 0.109, contour).oneMinus();
  const central = smoothstep(0.839, 1.232, reach.x).oneMinus();
  const cover = outer.mul(0.63).add(inside.mul(0.37)).mul(central);
  const opacity = reference('opacity', 'float', source);
  const shade = new MeshBasicNodeMaterial({ color: 0, transparent: true, depthWrite: false });
  shade.opacityNode = mix(base, max(base, cover.mul(0.993)), level)
    .mul(opacity)
    .min(0.981);
  mesh.material = shade;
  return () => {
    mesh.material = source;
    shade.dispose();
  };
}
