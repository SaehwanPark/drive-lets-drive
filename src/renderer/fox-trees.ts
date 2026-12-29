import * as THREE from 'three';
import { edge } from '../shared/circuit/ribbon';
import { SeededRng } from '../shared/math';
import { offset } from './circuit-location';
import { opaqueCoverage } from './foliage';
import type { Venue } from './venue-kit';
import type { grove, Plant } from './circuit-grove';
import type { foxProfile } from './fox-profile';
import { shoulderAt } from '../shared/circuit/fox-valley';
import type { Track } from '../shared/circuit/track';
import type { relief } from './circuit-relief';

export const wood = ['Leader', 'Beech', 'Spire', 'Bough', 'Stool', 'Hedge'] as const;
type Wood = (typeof wood)[number];
type Stand = ReturnType<typeof grove>;
type Shape = ReturnType<typeof foxProfile>;
type Forest = Pick<Stand, 'spruce' | 'birch' | 'hazel'>;
export const masts = [
  [1232, 1],
  [1306, -1],
  [1404, 1],
  [1465, -1],
  [1522, -1],
] as const;

export function trees(track: Track, field: ReturnType<typeof relief>, extra: Forest) {
  const rng = new SeededRng(18404);
  for (let i = 1198; i < 1540; i++) {
    const p = track.points[i]!;
    for (const side of [-1, 1]) {
      const { height, needles } = shoulderAt(p.s, side);
      const shade = Math.cos(0.069 * p.s + side) + Math.sin(0.134 * p.s - side);
      const space = height < -2 && side > 0;
      const gap = masts.some(([k, n]) => side === n && Math.abs(k - i) < 2);
      const add = (kind: keyof Forest, r: number, h: number, scale: number, gutter: number) => {
        const radius = r * scale;
        const x = edge(p, side * 4) + (gutter + radius) * side;
        const [u, , v] = offset(p, x, 0, rng.range(-1.34, 1.34));
        if (field.closest(u, v).d < radius + 2.3) return;
        const y = field.ground(u, v) - 0.17;
        if (!Number.isFinite(y)) return;
        const color =
          kind === 'spruce'
            ? 0xddeef4
            : shade > 0.62
              ? 0xf6e0a4
              : shade < -0.76
                ? 0xd6ece2
                : 0xf6f2e2;
        // Advance the rotation even in the two new clearings so the
        // downstream forest remains fixed in the Fuchsröhre study.
        const yaw = rng.range(0, Math.PI * 2);
        if (Math.abs(i - 1242) <= 5 || (side > 0 && Math.abs(i - 1279) <= 2)) return;
        extra[kind].push({
          center: [u, y, v],
          size: [radius * 2, h * scale, radius * 2],
          yaw,
          color,
        });
      };
      if (i % 2 === Number(side > 0) && !gap && rng.next() > (space ? 0.46 : 0.14) - shade * 0.08) {
        const pine = rng.next() < needles;
        const scale = rng.range(0.82, 1.24) * (space ? 0.82 : 1);
        const d = rng.range(2.56, 5.82) + (Math.abs(shade) < 0.45 ? 1.7 : 0);
        if (pine) add('spruce', 5.34, 21.3, scale, d);
        else add('birch', 7.24, 18.65, scale, d);
      }
      if (!gap && rng.next() < (space ? 0.27 : 0.59) + 0.22 * shade)
        add('hazel', 3.48, 3.7, rng.range(0.58, 1.43), rng.range(2.45, 4.62));
    }
  }
}

export function woodlot(
  kit: Record<Wood, THREE.BufferGeometry>,
  shape: Shape,
  extra: Forest,
): NonNullable<Venue['landscape']> {
  return (track, field, stands, scene, owned, maps) => {
    for (const kind of ['birch', 'spruce', 'hazel', 'scree'] as const) {
      stands[kind] = stands[kind].filter(({ center: [x, , z] }) => {
        const a = shape.project(x, z);
        if (!a || a.reach < 0.21) return true;
        return a.d > (kind === 'hazel' ? 9 : kind === 'scree' ? 15 : 15 + Math.sin(a.s * 0.07) * 3);
      });
    }
    trees(track, field, extra);
    const timber = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
    owned.push(timber);
    function install(name: Wood, group: Plant[], height: number, map?: THREE.Texture) {
      const geo = kit[name].clone();
      let mat = timber;
      if (map) {
        const uv = geo.getAttribute('uv');
        const pos = geo.getAttribute('position'),
          normal = geo.getAttribute('normal');
        const n = new THREE.Vector3();
        for (let i = 0; i < uv.count; i++) {
          uv.setY(i, 0.131 + 0.866 * uv.getY(i));
          // Let the crown take light as a volume, through both sides of each leaf.
          n.set(pos.getX(i), 0.25 * pos.getY(i) + 0.8, pos.getZ(i)).normalize();
          normal.setXYZ(i, n.x, n.y, n.z);
        }
        mat = new THREE.MeshLambertMaterial({
          vertexColors: true,
          side: THREE.DoubleSide,
          alphaTest: 0.34,
          map,
        });
        opaqueCoverage(mat);
        owned.push(mat);
      }
      const mesh = new THREE.InstancedMesh(geo, mat, group.length);
      mesh.name = 'Foxhole ' + name;
      mesh.castShadow = mesh.receiveShadow = true;
      const m = new THREE.Matrix4(),
        c = new THREE.Color();
      for (const [i, t] of group.entries()) {
        m.makeRotationY(t.yaw)
          .scale(new THREE.Vector3().setScalar(t.size[1] / height))
          .setPosition(...t.center);
        mesh.setMatrixAt(i, m);
        mesh.setColorAt(i, c.setHex(t.color).multiplyScalar(map ? 1.37 : 1));
      }
      scene.add(mesh);
      owned.push(geo, mesh);
    }
    install('Leader', extra.birch, 18.65);
    install('Beech', extra.birch, 18.65, maps.birch);
    install('Spire', extra.spruce, 21.3);
    install('Bough', extra.spruce, 21.3, maps.spruce);
    install('Stool', extra.hazel, 3.7);
    install('Hedge', extra.hazel, 3.7, maps.birch);
  };
}
