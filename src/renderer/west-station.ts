import type { MeshBatch } from './mesh-batch';

// Looking west from the bridge, negative z runs towards the rail yard.
// Front setbacks are measured from the playable edge. Leave the first
// 35 m to the existing High Line, garage and tower.
export function westStation(batch: MeshBatch, edge: number) {
  const glazing: [number, number, number][] = [];
  const volume = (
    front: number,
    z: number,
    width: number,
    depth: number,
    base: number,
    h: number,
    tint: number,
    finish?: 'window' | 'curtain',
  ) => {
    const start = batch.vertexCount;
    batch.box(tint, [depth, h, width], [-edge - front - depth / 2, base + h / 2, z]);
    if (finish) glazing.push([start, batch.vertexCount, finish === 'window' ? 2 : 3]);
  };

  // Clear-span sheds admit daylight above the working floor. Stagger the
  // raised roof monitors so the hall and its lower annex read separately.
  const hall = (
    z: number,
    front: number,
    width: number,
    h: number,
    wall: number,
    monitor: number,
  ) => {
    volume(front, z, width, 32, 0, h, wall);
    volume(front - 0.6, z, width + 1, 33, h, 0.65, 0x414347);
    volume(front - 0.12, z, width - 3, 0.2, h - 4, 2.7, 0x314450, 'window');
    const spans = Math.round(width / 9);
    for (let i = 0; i <= spans; i++)
      volume(front - 0.65, z - width / 2 + 1 + (i * (width - 2)) / spans, 1.12, 0.8, 0, h, wall);
    if (monitor) {
      volume(front + 6, z + monitor, width * 0.59, 14, h + 0.65, 3.5, 0x526674, 'window');
      volume(front + 5.5, z + monitor, width * 0.59 + 1, 15, h + 4.15, 0.62, 0xb0aba0);
    }
  };
  hall(-368, 63, 76, 17, 0x856150, 9);
  hall(-284, 43, 62, 24, 0xa89b83, 0);
  hall(-212, 58, 73, 15, 0x8b6050, -8);
  hall(-124, 51, 61, 18, 0x847969, 0);
  hall(-24, 69, 94, 23, 0x885741, 13);
  hall(68, 42, 64, 16, 0x977059, 0);
  hall(150, 57, 92, 19, 0x958e81, -13);
  hall(236, 46, 50, 27, 0x805344, 0);

  // A deep brick pier spans several storeys. The darker window wall
  // returns around the ends, behind stone sills and a solid stair core.
  const loft = (z: number, front: number, bays: number, floors: number, brick: number) => {
    const w = bays * 6.4,
      h = 5 + floors * 4.2;
    volume(front, z, w, 34, 0, h, 0x293841, 'window');
    volume(front - 0.55, z, w + 1, 35, 0, 5, brick);
    for (let i = 0; i < floors; i++) volume(front - 0.45, z, w + 0.9, 35, 8 + i * 4.2, 1.2, brick);
    for (let j = 0; j <= bays; j++) volume(front - 1, z - w / 2 + 6.4 * j, 1.57, 1.2, 0, h, brick);
    volume(front - 1.3, z, w + 2.6, 36, h, 1.3, 0xc2b29d);
    volume(front + 5, z - w / 2 + 4, 9, 24, 0, h + 5, brick);
    volume(front + 10, z + 5, w * 0.41, 13, h + 1.3, 3.3, 0x534d48);
  };
  loft(-374, 140, 9, 10, 0x915d49);
  loft(-166, 122, 8, 9, 0xa36d51);
  loft(14, 158, 10, 13, 0x95694f);
  loft(198, 119, 8, 8, 0x93513b);

  // Recess the upper office floors towards one end. Full-height fins
  // frame the blue bays and stop at the roof of each wing.
  const office = (z: number, front: number, w: number, floors: number, step: number) => {
    const h = floors * 3.8;
    volume(front, z, w, 36, 0, h, 0x365468, 'curtain');
    volume(front + 2, z - w / 2 + 5, 11, 37, 0, h + 2, 0x99968e);
    for (let i = 1; i < floors; i++)
      volume(front - 0.14, z, w + 0.4, 36.3, i * 3.8, 0.54, 0x263c4d);
    for (let j = 0; j < w; j += 4.6)
      volume(front - 0.86, z - w / 2 + j, 0.62, 1, 0, h + 0.6, 0xa0b1b5);
    volume(front - 0.9, z, w + 1, 37, h, 0.88, 0x8b999c);
    volume(front + 9, z + step, w * 0.61, 22, h + 0.88, 6.7, 0x495661);
  };
  office(-285, 172, 49, 18, 8);
  office(-245, 145, 29, 11, -4);
  office(-72, 138, 47, 14, -8);
  office(113, 166, 54, 21, 9);
  office(72, 147, 23, 12, -3);
  office(240, 146, 27, 14, 4);
  return glazing;
}
