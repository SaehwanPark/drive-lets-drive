import { clamp01, lerp, smoothstep } from '../shared/math';
import { readMedia } from '../shared/vehicle-media';

type FileInfo = Parameters<typeof readMedia>[0];

export type Profile = {
  y: number;
  wet: number;
  height: number;
  cover: number;
};
export type Survey = {
  sample(x: number, z: number): Profile | undefined;
  contour(x: number, z: number, y: number, clearance: number): number;
};

// Inverse of tools/circuits/rlp.py. Licence and source tiles are documented in
// ASSETS_LICENSE.md and the corresponding courses-416 study. Off-road only.
const header = 20;
async function plane(buffer: ArrayBuffer, stride: number, count: number) {
  const stream = new Blob([buffer.slice(header)])
    .stream()
    .pipeThrough(new DecompressionStream('deflate'));
  const data = new Uint8Array(await new Response(stream).arrayBuffer());
  if (data.length !== stride * count) throw Error('Unexpected survey length');
  return data;
}

export async function decodeSurvey(ground: ArrayBuffer, surface?: ArrayBuffer): Promise<Survey> {
  const meta = new DataView(ground, 0, header);
  if (meta.getUint32(0) !== 0x524c5031) throw Error('Unknown Eifel survey');
  if (surface) {
    const check = new Uint8Array(surface, 0, header);
    if (check.some((v, i) => v !== meta.getUint8(i))) throw Error('Unregistered survey layers');
  }
  const x0 = meta.getInt16(4, true),
    z0 = meta.getInt16(6, true);
  const columns = meta.getUint16(8, true),
    rows = meta.getUint16(10, true);
  const scale = meta.getFloat32(12, true),
    datum = meta.getFloat32(16, true);
  if (!(scale > 0.9 && scale < 1.1 && datum > 0 && datum < 900 && columns > 1 && rows > 1))
    throw Error('Invalid survey transform');
  const count = columns * rows;
  const [bare, above] = await Promise.all([
    plane(ground, 3, count),
    surface && plane(surface, 2, count),
  ]);

  function sample(x: number, z: number): Profile | undefined {
    // Each measurement is at the centre of a square of 8 x 8 m cells.
    const u = (x / scale - x0) / 8 - 0.5,
      v = (z / scale - z0) / 8 - 0.5;
    const i = Math.floor(u),
      j = Math.floor(v);
    if (i < 0 || j < 0 || i >= columns - 1 || j >= rows - 1) return;
    const a = j * columns + i,
      b = a + 1,
      c = a + columns,
      d = c + 1;
    const height = (k: number) => bare[3 * k]! + 256 * bare[3 * k + 1]!;
    const h0 = height(a),
      h1 = height(b),
      h2 = height(c),
      h3 = height(d);
    if (!h0 || !h1 || !h2 || !h3) return;
    const mix = (l: number, m: number, n: number, o: number) =>
      lerp(lerp(l, m, u - i), lerp(n, o, u - i), v - j);
    const channel = (data: Uint8Array, stride: number, k: number) =>
      mix(
        data[stride * a + k]!,
        data[stride * b + k]!,
        data[stride * c + k]!,
        data[stride * d + k]!,
      );
    return {
      y: (0.02 * mix(h0, h1, h2, h3) - datum) * scale,
      wet: channel(bare, 3, 2) / 255,
      height: above ? 0.25 * channel(above, 2, 0) * scale : 0,
      cover: above ? clamp01(channel(above, 2, 1) / 64) : 0,
    };
  }
  function contour(x: number, z: number, y: number, d: number) {
    if (d <= 12) return y;
    const here = sample(x, z);
    if (!here) return y;
    // Retain the engineered shoulders. Never fill a road cutting or expose
    // a bridge under the player while blending back to the real hillside.
    const weight = smoothstep(12, 33, d);
    return lerp(y, here.y, weight);
  }
  return { sample, contour };
}

// An optional survey may fail independently of the existing venue assets.
export async function loadSurvey(ground: FileInfo, surface?: FileInfo) {
  const signal = AbortSignal.timeout(5500);
  const [a, b] = await Promise.all([
    readMedia(ground, signal),
    surface && readMedia(surface, signal),
  ]);
  return decodeSurvey(a, b);
}
