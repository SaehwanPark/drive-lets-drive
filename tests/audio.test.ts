import { expect, it } from 'vitest';
import { NearbyTraffic } from '../src/audio/nearby-traffic';
import { createNpcRenderBuffer } from '../src/shared/phase2-types';
import { VOICE_LIMIT } from '../src/audio/audio-engine';
import { brakingIntensity } from '../src/audio/contact-sound';
import {
  rollingBrake,
  rollingDrive,
  skidIntensity,
  scrubIntensity,
} from '../src/audio/drive-sound';

it('excites the brake resonance only when acceleration opposes travel', () => {
  expect(brakingIntensity(-8, -0.6)).toBe(0);
  expect(brakingIntensity(-8, 0.6)).toBeCloseTo(0.6);
  expect(brakingIntensity(8, -0.6)).toBeCloseTo(0.6);
  expect(brakingIntensity(8, 0.6)).toBe(0);
  expect(brakingIntensity(0, -0.6)).toBe(0);
});

it('keeps straight braking audible without pumping between grip samples', () => {
  const wheels = [
    { grounded: true, slipAngleRad: 0.019 },
    { grounded: false, slipAngleRad: -0.07 },
  ];
  for (const tireCue of ['scrub', 'quiet'] as const)
    expect(rollingBrake({ tireCue, brakingLightsOn: true, wheels })).toBe(true);
  for (const tireCue of ['spin', 'slide', 'lock'] as const)
    expect(rollingBrake({ tireCue, brakingLightsOn: true, wheels })).toBe(false);
  expect(rollingBrake({ tireCue: 'scrub', brakingLightsOn: false, wheels })).toBe(false);
  wheels[1]!.grounded = true;
  expect(rollingBrake({ tireCue: 'scrub', brakingLightsOn: true, wheels })).toBe(false);
});

it('softens brief scrub under power at the S while retaining corner, lock and spin warnings', () => {
  const v = {
    brakingLightsOn: false,
    wheels: [{ grounded: true, slipAngleRad: 0.012 }],
    engineLoad: 0.99,
    maxGripUtilization: 1.043,
    tireCue: 'scrub' as const,
  };
  expect(rollingDrive(v)).toBe(true);
  expect(rollingDrive({ ...v, tireCue: 'quiet' })).toBe(true);
  for (const tireCue of ['spin', 'slide', 'lock'] as const)
    expect(rollingDrive({ ...v, tireCue })).toBe(false);
  expect(rollingDrive({ ...v, engineLoad: 0.14 })).toBe(false);
  expect(rollingDrive({ ...v, maxGripUtilization: 1.14 })).toBe(false);
  v.wheels[0]!.slipAngleRad = -0.026;
  expect(rollingDrive(v)).toBe(false);
});

it('keeps a voice on the same car across overtakes and packed buffer changes', () => {
  const cars = createNpcRenderBuffer(6);
  cars.count = 6;
  cars.id.set([0, 1, 2, 3, 4, 5]);
  cars.posX.set([75, 3, -11, 4, 54, 213]);
  const mixer = new NearbyTraffic();
  const playing = () => Array.from(mixer.indices, (i) => cars.id[i] ?? -1);
  mixer.update(0, 0, cars);
  expect(playing()).toEqual([1, 3, 2]);
  expect(mixer.crowd).toBeCloseTo(2 / 14);

  cars.count = 5;
  cars.id.set([4, 3, 1, 0, 2]);
  cars.posX.set([-35, 1, 7, 71, 3]);
  mixer.update(0, 0, cars);
  expect(playing()).toEqual([1, 3, 2]);
  cars.posX[2] = 91;
  mixer.update(0, 0, cars);
  expect(playing()).toEqual([4, 3, 2]);
  mixer.update(1000, 0, cars);
  expect(playing()).toEqual([-1, -1, -1]);
  expect(mixer.crowd).toBe(0);
});

it('reserves at most sixteen sources including radio and every independent cue', () => {
  expect(VOICE_LIMIT).toBeLessThanOrEqual(16);
});

it('lets scrub warn before the skid and fade as the latter takes over', () => {
  expect(scrubIntensity(0.75)).toBe(0);
  expect(scrubIntensity(0.85)).toBeCloseTo(0.5);
  expect(skidIntensity(0.95)).toBe(0);
  expect(scrubIntensity(0.95)).toBeCloseTo(1);
  expect(skidIntensity(1.06)).toBeCloseTo(0.5);
  expect(skidIntensity(1.2)).toBe(1);
  expect(scrubIntensity(1.2)).toBeLessThan(0.2);
});
