import { Data3DTexture, LinearFilter, Vector3, type BufferGeometry, type Matrix4 } from 'three';
import { TIME_STAGE_META } from '../shared/time-cycle';

// The D15 grid surrounding the hairpin and the following descent, with the
// edge and the upper storey above the highest ground. Data order is X,Z,Y.
const width = 272,
  depth = 320,
  height = 104;
const area = width * depth;
const step = 2,
  rise = 2.5;
export const corner = new Vector3(264, -944, 150);
export const extent = new Vector3(width * step, depth * step, height * rise);

export function emptySky() {
  const map = new Data3DTexture(new Uint8Array(area * height * 4), width, depth, height);
  map.magFilter = map.minFilter = LinearFilter;
  map.unpackAlignment = 1;
  return map;
}

type Patch = { centre: Vector3; area: number };

// Integrate the actual folded leaf surfaces once per Blender form. Nearby
// triangles share a centroid for the coarse transport grid. Alpha holes,
// curling and foliage facing away reduce the effective intercepting area.
function shoots(geometry: BufferGeometry) {
  const bins = new Map<number, Patch>();
  const p = geometry.getAttribute('position'),
    indices = geometry.index!;
  const a = new Vector3(),
    b = new Vector3(),
    c = new Vector3(),
    centre = new Vector3();
  for (let i = 0; i < indices.count; i += 3) {
    a.fromBufferAttribute(p, indices.getX(i));
    b.fromBufferAttribute(p, indices.getX(i + 1));
    c.fromBufferAttribute(p, indices.getX(i + 2));
    centre
      .copy(a)
      .add(b)
      .add(c)
      .multiplyScalar(1 / 3);
    const k =
      Math.round(centre.x * 1.5) +
      64 * Math.round(centre.z * 1.5) +
      4096 * Math.round(centre.y * 1.5);
    const normal = b.sub(a).cross(c.sub(a));
    const weight = 0.5 * (0.58 * Math.abs(normal.y) + 0.42 * normal.length());
    if (!weight) continue;
    let patch = bins.get(k);
    if (!patch) bins.set(k, (patch = { centre: new Vector3(), area: 0 }));
    patch.centre.addScaledVector(centre, weight);
    patch.area += weight;
  }
  const patches = Array.from(bins.values());
  for (const patch of patches) patch.centre.divideScalar(patch.area);
  return patches;
}

export function interception() {
  const mass = new Float32Array(area * height);
  const p = new Vector3();
  function form(geometry: BufferGeometry) {
    const clusters = shoots(geometry);
    return (matrix: Matrix4) => {
      const e = matrix.elements;
      const scale = Math.abs(e[0]! * e[10]! - e[2]! * e[8]!) / (step * step);
      for (const cluster of clusters) {
        p.copy(cluster.centre).applyMatrix4(matrix);
        const x = (p.x - corner.x) / step - 0.5;
        const z = (p.z - corner.y) / step - 0.5;
        const y = (p.y - corner.z) / rise - 0.5;
        const i = Math.floor(x),
          j = Math.floor(z),
          k = Math.floor(y);
        if (i < 0 || j < 0 || k < 0 || i >= width - 1 || j >= depth - 1 || k >= height - 1)
          continue;
        const u = x - i,
          v = z - j,
          w = y - k;
        const index = i + width * j + area * k;
        for (let layer = 0; layer < 2; layer++) {
          const id = index + area * layer;
          const f = scale * cluster.area * (layer ? w : 1 - w);
          mass[id]! += f * (1 - u) * (1 - v);
          mass[id + 1]! += f * u * (1 - v);
          mass[id + width]! += f * (1 - u) * v;
          mass[id + width + 1]! += f * u * v;
        }
      }
    };
  }
  return { form, finish: (map: Data3DTexture) => transmit(mass, map) };
}

// Transport skylight down through the stand. The broad sky loses light
// to its neighbours in every direction. The narrower midday beam travels
// along the existing shadow caster, from 205° azimuth and 42° elevation.
function transmit(mass: Float32Array, map: Data3DTexture) {
  const az = (TIME_STAGE_META.midday.lighting.sunAzimuthDeg * Math.PI) / 180;
  const reach = rise / (step * Math.tan((42 * Math.PI) / 180));
  const x = Math.sin(az) * reach,
    z = Math.cos(az) * reach;
  const dx = Math.floor(x),
    dz = Math.floor(z);
  const u = x - dx,
    v = z - dz;
  const data = map.image.data as Uint8Array;
  data.fill(255);
  const row = width * 4;
  for (let y = height - 2; y >= 0; y--)
    for (let j = 2; j < depth - 2; j++)
      for (let i = 2; i < width - 2; i++) {
        const k = area * y + j * width + i;
        const above = (k + area) * 4;
        const sides = data[above + 4]! + data[above - 4]! + data[above + row]! + data[above - row]!;
        const corners =
          data[above + row + 4]! +
          data[above + row - 4]! +
          data[above - row + 4]! +
          data[above - row - 4]!;
        const diffuse = data[above]! * 0.32 + sides * 0.12 + corners * 0.05;
        const a = above + 4 * dx + row * dz + 1;
        const sun =
          (1 - v) * ((1 - u) * data[a]! + u * data[a + 4]!) +
          v * ((1 - u) * data[a + row]! + u * data[a + row + 4]!);
        // Each folded atlas cell contains several fine, open forks.
        // Their cross-section is smaller than that of the carrier mesh.
        const through = Math.exp(-0.074 * mass[k]!);
        data[k * 4] = Math.round(through * diffuse);
        data[k * 4 + 1] = Math.round(through * sun);
        data[k * 4 + 2] = Math.round(through * 255);
      }
  map.needsUpdate = true;
}
