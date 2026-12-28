import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import {
  Group,
  Mesh,
  MeshBasicMaterial,
  MeshStandardMaterial,
  OneFactor,
  PlaneGeometry,
  Scene,
  SpotLight,
  Vector3,
  ZeroFactor,
} from 'three';
import { float, vec4 } from 'three/tsl';
import { dippedPattern, projectors } from '../src/renderer/haruna-projectors';
import { bendExposure } from '../src/renderer/haruna-reflection';
import { dielectric } from '../src/renderer/skycrest-surfaces';
import { parseTrack, reverseRoute } from '../src/shared/circuit/track';
import { cutFirst, cutLast } from '../src/shared/haruna-section';

it('keeps both transition regions inside the same surveyed road on the return', () => {
  const down = parseTrack(
    JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')),
    'haruna',
  );
  const up = reverseRoute(down);
  const enter = down.points[cutFirst]!.s;
  const exit = down.points[cutLast]!.s;
  const toward = bendExposure(down);
  const back = bendExposure(up);
  for (const s of [
    enter - 1,
    enter,
    enter + 14.5,
    enter + 29,
    exit - 29,
    exit - 14.5,
    exit,
    exit + 1,
  ]) {
    expect(toward(s)).toBeCloseTo(back(down.length - s), 7);
  }
  expect(
    [enter - 1, enter, enter + 14.5, enter + 29, exit - 29, exit - 14.5, exit, exit + 1].map(
      toward,
    ),
  ).toEqual([0, 0, 0.5, 1, 1, 0.5, 0, 0]);
});

it('dips on the right and preserves the rear lens framebuffer coverage', () => {
  // Both samples sit 38 mm/m above the optical axis.
  expect(dippedPattern(-0.139, 0.038)).toBeGreaterThan(dippedPattern(0.139, 0.038));
  expect(dippedPattern(-0.72, -0.106)).toBeGreaterThan(2 * dippedPattern(0.72, -0.106));
  expect(dippedPattern(-0.72, 0.082)).toBeLessThan(0.01);
  expect(dippedPattern(0, 0.074)).toBeLessThan(dippedPattern(0, 0));
  const source = new MeshStandardMaterial({ opacity: 0.36 });
  source.userData = { ior: 1.5, transmission: 0.88, specular: 0.44 };
  for (const colour of ['Amber', 'Ruby']) {
    source.name = colour;
    const lens = dielectric(source, vec4(0, 0, 0, 1), float(0));
    expect([lens.blendSrcAlpha, lens.blendDstAlpha]).toEqual([ZeroFactor, OneFactor]);
    lens.dispose();
  }
  source.dispose();
});

it('fades the same dipped projectors through the night cut without lighting the rest of the pass', () => {
  const scene = new Scene();
  const blobShadow = new Mesh(new PlaneGeometry(), new MeshBasicMaterial());
  const root = new Group();
  root.position.set(716, 238, -384);
  root.rotation.set(-0.05, -0.84, -0.02);
  blobShadow.quaternion.copy(root.quaternion);
  const centre = new Vector3();
  const up = new Vector3();
  let spillPower = -1;
  const headlights = projectors(
    scene,
    { root, bodyTiltGroup: new Group(), blobShadow },
    (point, axis, power) => {
      centre.copy(point);
      up.set(0, 1, 0).applyQuaternion(axis);
      spillPower = power;
    },
  );
  const active = () =>
    scene.children.filter((o): o is SpotLight => o instanceof SpotLight && o.visible);
  headlights.update(0, 1);
  const pair = active();
  expect(pair).toHaveLength(2);
  for (const amount of [0, 0.125, 1, 0.25, 0]) {
    headlights.update(amount, 1);
    const visible = active();
    expect(visible).toHaveLength(2);
    // The return on the shoulder follows the same pair on a banked turn.
    const middle = visible[0]!.position.clone().lerp(visible[1]!.position, 0.5);
    expect(centre.distanceTo(middle)).toBeLessThan(1e-9);
    expect(spillPower).toBe(amount);
    for (const [i, lamp] of visible.entries()) {
      expect(up.distanceTo(lamp.shadow.camera.up)).toBeLessThan(1e-9);
      expect(lamp).toBe(pair[i]);
      expect(lamp.intensity).toBe(267 * amount);
      expect(lamp.shadow.autoUpdate).toBe(amount > 0);
      expect(lamp.target.position.z).toBeLessThan(lamp.position.z);
    }
  }
  headlights.update(1, 0);
  expect(spillPower).toBe(0);
  expect(active()).toHaveLength(0);
  headlights.dispose();
  expect(scene.children).toHaveLength(0);
  blobShadow.geometry.dispose();
  blobShadow.material.dispose();
});
