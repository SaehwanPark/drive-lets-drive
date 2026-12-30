import * as T from 'three';
import type { Disposable, Point } from './mesh-batch';
import type { Placement } from './haruna-feeders';

export const waysideNames = [
  'CableShoe',
  'CableEye',
  'Upright',
  'Oblong',
  'Sedge0',
  'Sedge1',
  'Susuki0',
  'Susuki1',
  'Sasa0',
  'Sasa1',
  'Talus0',
  'Talus1',
  'Batter0',
  'Batter1',
  'Ditch',
  'Balcony',
  'Shoji',
  'Lamps',
  'Rails',
  'Stairs',
  'Runlet',
  'StepLight',
] as const;
export type WaysideKit = Record<(typeof waysideNames)[number], T.BufferGeometry>;

// A straight footing or room is rigid. Describe its local basis with
// actual points in space. The long panels between footings follow the
// two separate station sections instead, via RoadLayer.
type Mount = { matrix: T.Matrix4; tint: T.Color };
type Piece = { name: string; origin: T.BufferGeometry; cells: Map<number, Mount[]> };

export function repeat(scene: T.Scene, resources: Disposable[]) {
  const parts = new Map<T.Material, Map<T.BufferGeometry, Piece>>();
  function place(
    name: string,
    origin: T.BufferGeometry,
    material: T.Material,
    at: Placement,
    tint = 0xffffff,
    value = 1,
  ) {
    const [x, y, z] = at(0, 0, 0);
    const axis = ([a, b, c]: Point) => new T.Vector3(a - x, b - y, c - z);
    const matrix = new T.Matrix4()
      .makeBasis(axis(at(1, 0, 0)), axis(at(0, 1, 0)), axis(at(0, 0, 1)))
      .setPosition(x, y, z);
    if (!parts.has(material)) parts.set(material, new Map());
    const pieces = parts.get(material)!;
    if (!pieces.has(origin)) pieces.set(origin, { name, origin, cells: new Map() });
    const bins = pieces.get(origin)!.cells;
    const key = Math.floor(x / 128) * 4096 + Math.floor(z / 128);
    if (!bins.has(key)) bins.set(key, []);
    bins.get(key)!.push({ matrix, tint: new T.Color(tint).multiplyScalar(value) });
  }
  function finish() {
    for (const [material, pieces] of parts)
      for (const { name, origin, cells } of pieces.values())
        for (const group of cells.values()) {
          const mesh = new T.InstancedMesh(origin, material, group.length);
          mesh.name = 'Haruna · ' + name;
          mesh.castShadow = !(material instanceof T.MeshBasicMaterial);
          mesh.receiveShadow = mesh.castShadow;
          for (const [j, item] of group.entries()) {
            mesh.setMatrixAt(j, item.matrix);
            mesh.setColorAt(j, item.tint);
          }
          scene.add(mesh);
          resources.push(mesh);
        }
  }
  return { place, finish };
}
export type Repeated = ReturnType<typeof repeat>;
