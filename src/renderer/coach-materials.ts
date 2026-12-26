import * as T from 'three';
import { MeshStandardNodeMaterial, MeshPhysicalNodeMaterial, type Node } from 'three/webgpu';
import {
  dot,
  materialColor,
  max,
  mix,
  normalView,
  output,
  positionViewDirection,
  smoothstep,
  uniform,
  vec3,
  vec4,
} from 'three/tsl';
import type { BuiltVehicleMeshes } from './vehicle-rig';

// Author separate diffuse floors for adjacent trim pieces and low spill
// in the returning faces. Use physical roughness for the hard highlights.
const materials: Record<string, [number, number, number]> = {
  Leather: [0.49, 0.02, 0x292a30],
  Suede: [0.9, 0.01, 0x333238],
  Satin: [0.38, 0.18, 0x262832],
  Ceramic: [0.27, 0.23, 0x13151a],
  Felt: [0.97, 0, 0x101119],
  Enamel: [0.17, 0.26, 0x101214],
  Tyre: [0.88, 0.02, 0x0d0d0e],
  Rubber: [0.73, 0.01, 0x15171c],
  Gasket: [0.63, 0.01, 0x08090e],
  Brightwork: [0.24, 0.78, 0x27262a],
  Forged: [0.33, 0.72, 0x1b1c21],
  LensShell: [0.19, 0.15, 0x320209],
  Optic: [0.13, 0.28, 0x1c2733],
  BlackChrome: [0.26, 0.64, 0x13151a],
};
const flanges = new Set([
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
]);

// Scale all three channels together. Compressing them separately bleaches
// the rear of the leading car when it crosses the centre of the dipped beam.
function shoulder(base: Node<'vec4'>) {
  const peak = max(max(base.r, base.g), base.b);
  return base.rgb.div(peak.sub(0.48).max(0).mul(0.96).add(1));
}

function paint(base: Node<'vec4'>) {
  const color = shoulder(base);
  const peak = max(max(color.r, color.g), color.b);
  const tint = materialColor.rgb.sqrt().mul(0.56).add(0.06);
  return vec4(mix(color, tint, smoothstep(0.45, 1.1, peak).mul(0.55)), base.a);
}

function trim(source: T.MeshStandardMaterial) {
  const cover = new MeshStandardNodeMaterial({
    color: source.color,
    emissive: source.emissive,
    emissiveIntensity: source.emissiveIntensity,
    roughness: source.roughness,
    metalness: source.metalness,
    side: source.side,
    vertexColors: source.vertexColors,
  });
  cover.name = source.name;
  const shade =
    source.name === 'LensShell'
      ? vec3(0.35, 0.021, 0.041)
      : materialColor.rgb.sqrt().mul(0.42).add(0.028);
  cover.outputNode = vec4(shoulder(output).mul(shade), output.a);
  return cover;
}

// Only the imported pieces belong to this attachment. Restore the rig's
// shared paint, windows and live signals when switching back to a fallback.
export function vehicleFinish(v: BuiltVehicleMeshes, body: T.Object3D) {
  const {
    bodyMat: coat,
    glassMat: glass,
    brakeMat: stop,
    reverseMat: reverse,
    hazardMat: signal,
  } = v;
  const paintState = {
    roughness: coat.roughness,
    metalness: coat.metalness,
    clearcoat: coat.clearcoat,
  };
  const windowState = { roughness: glass.roughness, ior: glass.ior };
  const glassColor = glass.color.clone(),
    stopColor = stop.color.clone(),
    reverseColor = reverse.color.clone();
  const emissive = stop.emissive.clone(),
    metal = stop.metalness;
  const caps = new Map<T.MeshStandardMaterial, MeshStandardNodeMaterial>();
  const originals = new Map<T.Mesh, T.MeshStandardMaterial>();
  const shaders = new Map<MeshStandardNodeMaterial, Node | null>();
  const power = uniform(0),
    amber = uniform(0);
  const nodes = coat instanceof MeshPhysicalNodeMaterial;

  function replace(mat: MeshStandardNodeMaterial, result: Node<'vec4'>) {
    shaders.set(mat, mat.outputNode);
    mat.outputNode = result;
    mat.needsUpdate = true;
  }

  function apply() {
    coat.roughness = 0.264;
    coat.metalness = 0.44;
    coat.clearcoat = 0.93;
    glass.ior = 1.57;
    glass.roughness = 0.126;
    glass.color.setHex(0x1a2b38);
    stop.color.setHex(0x780617);
    stop.metalness = 0.15;
    stop.emissive.setHex(nodes ? 0 : 0xec1722);
    reverse.color.setHex(0x948c89);
    if (coat instanceof MeshPhysicalNodeMaterial)
      replace(coat, paint((coat.outputNode ?? output) as Node<'vec4'>));
    if (glass instanceof MeshPhysicalNodeMaterial) {
      const base = (glass.outputNode ?? output) as Node<'vec4'>;
      replace(glass, vec4(shoulder(base), base.a));
    }
    if (stop instanceof MeshStandardNodeMaterial) {
      const factor = dot(normalView, positionViewDirection).abs().mul(0.27).add(0.73);
      const lens = shoulder(output).mul(vec3(0.22, 0.042, 0.045));
      replace(stop, vec4(lens.add(vec3(0.95, 0.016, 0.021).mul(power).mul(factor)), output.a));
    }
    if (signal instanceof MeshStandardNodeMaterial) {
      const peak = max(output.r, max(output.g, output.b));
      const lens = output.rgb.div(peak.mul(2.2).add(1)).mul(vec3(0.61, 0.44, 0.08));
      replace(signal, vec4(lens.add(vec3(0.96, 0.37, 0.016).mul(amber)), output.a));
    }
    if (reverse instanceof MeshStandardNodeMaterial) {
      const shade = materialColor.rgb.sqrt().mul(0.42).add(0.028);
      replace(reverse, vec4(shoulder(output).mul(shade), output.a));
    }
    for (const group of [body, ...v.wheelPivots]) {
      group.traverseVisible((mesh) => {
        if (!(mesh instanceof T.Mesh) || !(mesh.material instanceof T.MeshStandardMaterial)) return;
        const mat = mesh.material;
        const recipe = materials[mat.name];
        if (recipe) {
          mat.roughness = recipe[0];
          mat.metalness = recipe[1];
          mat.emissive.setHex(recipe[2]);
          if (['Satin', 'Leather', 'Suede', 'Felt'].includes(mat.name))
            shadeReturns(mesh.geometry, mat);
        }
        if (!nodes || group !== body) return;
        // The amber guide is in front of its light source. Leaving it
        // passive hides the flash and reflects the following headlights.
        if (mat.name === 'Amber') {
          originals.set(mesh, mat);
          mesh.material = signal;
          return;
        }
        if (!flanges.has(mat.name)) return;
        if (!caps.has(mat)) caps.set(mat, trim(mat));
        originals.set(mesh, mat);
        mesh.material = caps.get(mat)!;
      });
    }
  }
  return {
    apply,
    update() {
      power.value = stop.emissiveIntensity;
      amber.value = signal.emissiveIntensity;
    },
    dispose() {
      for (const [mesh, material] of originals) mesh.material = material;
      for (const material of caps.values()) material.dispose();
      for (const [mat, node] of shaders) {
        mat.outputNode = node;
        mat.needsUpdate = true;
      }
      Object.assign(coat, paintState);
      Object.assign(glass, windowState);
      glass.color.copy(glassColor);
      stop.color.copy(stopColor);
      reverse.color.copy(reverseColor);
      stop.emissive.copy(emissive);
      stop.metalness = metal;
    },
  };
}

function shadeReturns(geometry: T.BufferGeometry, mat: T.MeshStandardMaterial) {
  if (geometry.hasAttribute('color')) return;
  const normal = geometry.getAttribute('normal');
  if (!normal) return;
  const values = new T.BufferAttribute(new Float32Array(normal.count * 3), 3);
  for (let i = 0; i < normal.count; i++) {
    const value = 0.81 + 0.19 * normal.getY(i);
    values.setXYZ(i, value, value, value);
  }
  geometry.setAttribute('color', values);
  mat.vertexColors = true;
}
