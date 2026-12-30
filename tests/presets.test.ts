import { describe, expect, it } from 'vitest';
import { guideProfile } from '../src/data/guide-profile';
import { STOCK_ASSISTS } from '../src/shared/driver-settings';
import { parseReplayDocument } from '../src/core/replay';
import {
  VEHICLE_PRESET_ORDER,
  VEHICLE_PRESETS,
  cloneVehiclePreset,
  parseVehiclePreset,
} from '../src/shared/presets';

describe('preset & replay schema guards', () => {
  it('accepts every built-in preset after JSON round-trip', () => {
    for (const id of VEHICLE_PRESET_ORDER) {
      const raw: unknown = JSON.parse(JSON.stringify(VEHICLE_PRESETS[id]));
      const parsed = parseVehiclePreset(raw);
      expect(parsed).not.toBeNull();
      expect(parsed?.id).toBe(id);
    }
  });

  it.each(['ff_exec', 'rr_targa', 'awd_hatch', 'awd_rally'] as const)(
    'round-trips %s six-speed coast selection independently of the five-speed model',
    (id) => {
      const legacy = cloneVehiclePreset(VEHICLE_PRESETS[id]);
      delete legacy.drivetrain.coastBraking;
      expect(parseVehiclePreset(JSON.parse(JSON.stringify(legacy)))).toEqual(legacy);
      const drive = { ...legacy.drivetrain, coastBraking: 'driven' as const };
      const read = (overrides: object) =>
        parseVehiclePreset({
          ...legacy,
          drivetrain: Object.fromEntries(Object.entries({ ...drive, ...overrides }).reverse()),
        });
      const imported = read({})!;
      expect(imported).toEqual({ ...legacy, drivetrain: drive });
      expect(JSON.stringify(parseVehiclePreset(JSON.parse(JSON.stringify(imported))))).toBe(
        JSON.stringify(imported),
      );
      expect(guideProfile(imported, 'Sport', STOCK_ASSISTS).launch).toBeGreaterThan(0);
      expect(() => guideProfile(legacy, 'Sport', STOCK_ASSISTS)).toThrow(/out of date/);
      for (const bad of [
        { coastBraking: 'rear' },
        { coastBraking: null },
        { coastBraking: undefined },
        { frontTorqueSplit: 0.5 },
        { type: drive.type === 'AWD' ? 'FR' : 'AWD' },
        { activeCenter: true },
        { rearVectoring: 'yaw-demand' },
        { overrunCc: 2400 },
        { tractionFeedback: 'axle' },
        { gearRatios: drive.gearRatios.slice(0, 5) },
      ])
        expect(read(bad)).toBeNull();
      expect(
        parseVehiclePreset({
          ...legacy,
          drivetrain: drive,
          tire: { ...legacy.tire, combinedDemand: 'contact' },
        }),
      ).toBeNull();
    },
  );

  it('keeps the standalone coast option out of other six-speed donors', () => {
    const donor = cloneVehiclePreset(VEHICLE_PRESETS.fr_coupe);
    donor.drivetrain.coastBraking = 'driven';
    expect(parseVehiclePreset(donor)).toBeNull();
  });

  it('rejects malformed presets and inverted slip plateaus', () => {
    const bad = cloneVehiclePreset(VEHICLE_PRESETS.ff_compact);
    bad.tire.slipAnglePlateauEndRad = 0.01;
    bad.tire.slipAnglePlateauStartRad = 0.2;
    expect(parseVehiclePreset(bad)).toBeNull();

    expect(parseVehiclePreset({ id: 'unknown' })).toBeNull();
    expect(parseVehiclePreset(null)).toBeNull();
  });

  it('validates replay documents strictly', () => {
    expect(parseReplayDocument({ schemaVersion: 2 })).toBeNull();
    const valid = parseReplayDocument({
      schemaVersion: 1,
      seed: 42,
      presetId: 'fr_coupe',
      drivingMode: 'Sport',
      dtSec: 1 / 120,
      totalTicks: 10,
      samples: [{ tick: 0, throttle: 1, brake: 0, steer: 0, handbrake: 0, isDigitalSteer: true }],
    });
    expect(valid?.samples).toHaveLength(1);
    const response = (keyboardResponse: unknown) =>
      parseReplayDocument({
        ...valid,
        samples: [{ ...valid?.samples[0], keyboardResponse }],
      });
    expect(response(70)?.samples[0]?.keyboardResponse).toBe(70);
    expect(response(151)).toBeNull();
    expect(response('100')).toBeNull();
    const levels = { response: 120, countersteer: 50, stability: 0 };
    const withAssists = (assists: unknown) =>
      parseReplayDocument({ ...valid, samples: [{ ...valid?.samples[0], assists }] });
    expect(withAssists(levels)?.samples[0]?.assists).toEqual(levels);
    for (const invalid of [
      {},
      null,
      { ...levels, response: 49 },
      { ...levels, countersteer: 1.5 },
      { ...levels, stability: 101 },
    ])
      expect(withAssists(invalid)).toBeNull();
  });
});
