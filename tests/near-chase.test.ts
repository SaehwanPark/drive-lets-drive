import { expect, it, vi } from 'vitest';
import { Quaternion, Vector3 } from 'three';
import { HeadlessSimulation } from '../src/core/simulation';
import { WHITEBOX_TEST_TRACK } from '../src/data/whitebox-track';
import { ChaseClearance } from '../src/renderer/chase-clearance';
import { ChaseCameraRig } from '../src/renderer/camera-rig';
import { chasePitch, chaseZoom } from '../src/shared/drive-view';
import { mountainPreset } from '../src/shared/mountain-cars';

it('frames moving cars immediately on restart, including a grade, and reverts to the old spring', async () => {
  const sim = await HeadlessSimulation.create({ layout: WHITEBOX_TEST_TRACK });
  const media = { matches: false };
  vi.stubGlobal('matchMedia', () => media);
  try {
    const q = new Quaternion(),
      pos = new Vector3(0, 1, 0);
    const v = {
      ...sim.getSnapshot(),
      position: pos,
      rotation: q,
      speedKmh: 150,
      speedMs: 150 / 3.6,
      forwardSpeedMs: 150 / 3.6,
      linearVelocity: { x: 0, y: 0, z: -150 / 3.6 },
      groundedWheels: 0,
    };
    const rig = new ChaseCameraRig(1.83, true),
      legacy = new ChaseCameraRig(1.83, true);
    rig.setVehicle(mountainPreset('r32'));
    const step = (hz: number, grade: number) => {
      pos.z -= v.forwardSpeedMs / hz;
      pos.y += (v.forwardSpeedMs / hz) * grade;
      rig.update(v, pos, q, 1 / hz, grade);
    };
    step(60, 0);
    const arm = rig.camera.position.z - pos.z;
    const levelHeight = rig.camera.position.y - pos.y;
    expect(arm).toBeGreaterThan(4.5);
    expect(arm).toBeLessThan(5);
    for (const hz of [20, 60, 120]) {
      for (let i = 0; i < hz; i++) step(hz, 0.1);
      expect(rig.camera.position.z - pos.z).toBeCloseTo(arm, 7);
      // The uphill road behind the car is lower. Follow it while keeping
      // enough clearance to see the car, without a second climb over it.
      const height = rig.camera.position.y - pos.y;
      expect(height).toBeGreaterThan(0.85);
      expect(height).toBeLessThan(levelHeight - 0.3);
    }
    rig.setVehicle(mountainPreset('idr'));
    step(60, 0.1);
    expect(rig.camera.position.z - pos.z).toBeGreaterThan(arm + 0.6);
    media.matches = true;
    rig.resetToSnapshot(v, 0.1);
    expect(rig.camera.fov).toBe(64);
    media.matches = false;
    rig.setFarChase(true);
    for (let i = 0; i < 80; i++) {
      step(60, 0);
      legacy.update(v, pos, q, 1 / 60);
      expect(rig.camera.position.toArray()).toEqual(legacy.camera.position.toArray());
      expect(rig.camera.fov).toBe(legacy.camera.fov);
      expect(rig.camera.quaternion.toArray()).toEqual(legacy.camera.quaternion.toArray());
    }
    rig.setFarChase(false);
    rig.setAspect(1.5);
    step(60, 0);
    expect(rig.camera.position.z - pos.z).toBeGreaterThan(arm);
    expect(rig.camera.fov).toBe(67);
  } finally {
    vi.unstubAllGlobals();
    sim.dispose();
  }
});

it('orbits a fixed rear point without coupling zoom to pitch or changing the lens', async () => {
  const sim = await HeadlessSimulation.create({ layout: WHITEBOX_TEST_TRACK });
  try {
    const rig = new ChaseCameraRig(1.6, true);
    const car = mountainPreset('r32');
    rig.setVehicle(car);
    const position = new Vector3(0, 8, 0);
    const v = { ...sim.getSnapshot(), position, rotation: new Quaternion() };
    for (const farChase of [false, true]) {
      const slope = -0.08;
      const pivot = new Vector3(
        0,
        position.y - 0.4 - (farChase ? 0 : slope * car.halfLengthM),
        car.halfLengthM,
      );
      const measure = (chasePitch: number, chaseZoom: number) => {
        rig.setChase({ farChase, chasePitch, chaseZoom });
        rig.resetToSnapshot(v, slope, 1);
        const camera = rig.camera;
        camera.updateMatrixWorld();
        return {
          pitch: (Math.asin(-camera.getWorldDirection(new Vector3()).y) * 180) / Math.PI,
          distance: camera.position.distanceTo(pivot),
          y: pivot.clone().project(camera).y,
          fov: camera.fov,
        };
      };
      const base = measure(0, 100);
      for (const [pitch, zoom] of [
        [chasePitch.min, chaseZoom.min],
        [chasePitch.max, chaseZoom.max],
        [0, 86],
        [4, 100],
      ] as const) {
        const view = measure(pitch, zoom);
        expect(view.pitch).toBeCloseTo(base.pitch + pitch, 7);
        expect(view.distance).toBeCloseTo((base.distance * 100) / zoom, 7);
        expect(view.y).toBeCloseTo(base.y, 7);
        expect(view.fov).toBe(base.fov);
      }
      expect(measure(0, 100)).toEqual(base);
    }
    const clearance = new ChaseClearance({ ...WHITEBOX_TEST_TRACK, walls: [] });
    clearance.add(0, 5, 6, 0.25, 15, 0);
    const blocked = new ChaseCameraRig(1.6, true, clearance);
    blocked.setVehicle(car);
    blocked.setChase({ chasePitch: 4, chaseZoom: 65 });
    blocked.resetToSnapshot(v, 0, 1);
    expect(blocked.camera.position.z).toBeCloseTo(4.35);
    expect(blocked.camera.position.z).toBeGreaterThan(car.halfLengthM);
  } finally {
    sim.dispose();
  }
});

it('keeps the preview offset on the live chase through a climb and crest', async () => {
  const sim = await HeadlessSimulation.create({ layout: WHITEBOX_TEST_TRACK });
  try {
    const car = mountainPreset('r32');
    const base = new ChaseCameraRig(1.6, true);
    const edited = new ChaseCameraRig(1.6, true);
    base.setVehicle(car);
    edited.setVehicle(car);
    const position = new Vector3(0, 8, 0);
    const rotation = new Quaternion();
    const v = { ...sim.getSnapshot(), position, rotation, linearVelocity: new Vector3() };
    const direction = new Vector3();
    const pitch = (rig: ChaseCameraRig) =>
      (Math.asin(-rig.camera.getWorldDirection(direction).y) * 180) / Math.PI;
    const step = (grade: number, speed: number, dt = 1 / 60) => {
      v.speedMs = v.forwardSpeedMs = speed;
      v.speedKmh = speed * 3.6;
      v.linearVelocity.set(0, speed * grade, -speed);
      position.addScaledVector(v.linearVelocity, dt);
      base.update(v, position, rotation, dt, grade);
      edited.update(v, position, rotation, dt, grade);
      return pitch(edited) - pitch(base);
    };

    // Check the displayed angle itself. Matching a moving reference alone
    // missed the dive from the opening straight into the first turn.
    for (let i = 0; i < 90; i++) step(0.014, 30);
    const approach = pitch(base);
    for (let i = 0; i < 120; i++) step(0.075, 40);
    const uphill = pitch(base);
    expect(uphill).toBeLessThan(approach - 1);
    expect(uphill).toBeGreaterThan(approach - 3);
    for (let i = 0; i < 90; i++) step(0.04, 30);
    edited.setChase({ chasePitch: -3 });
    expect(step(0.04, 30, 0)).toBeCloseTo(-3, 6);
    for (let i = 0; i < 180; i++) {
      const grade = i < 60 ? 0.04 : -0.02;
      expect(step(grade, 30 + i / 20)).toBeCloseTo(-3, 6);
      expect(Math.abs(pitch(base) - uphill)).toBeLessThan(4);
    }
    edited.setChase({ chasePitch: -3, chaseZoom: 90 });
    expect(step(-0.02, 39, 0)).toBeCloseTo(-3, 6);
    edited.setChase({});
    expect(step(-0.02, 39, 0)).toBeCloseTo(0, 6);
    expect(edited.camera.position).toEqual(base.camera.position);
    expect(edited.camera.fov).toBe(base.camera.fov);

    base.setFarChase(true);
    edited.setChase({ farChase: true, chasePitch: 8, chaseZoom: 90 });
    for (let i = 0; i < 60; i++) step(-0.02, 39);
    expect(step(-0.02, 39)).toBeCloseTo(8, 6);
    base.setFarChase(false);
    edited.setFarChase(false);
    expect(step(-0.02, 39)).toBeCloseTo(8, 6);
  } finally {
    sim.dispose();
  }
});
