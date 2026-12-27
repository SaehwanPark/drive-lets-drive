import { expect, it } from 'vitest';
import { motorSpec } from '../src/audio/motor/spec';
import { hasInstallation } from '../src/audio/motor/anchors';
import { VEHICLE_PRESET_ORDER } from '../src/shared/presets';
import { streetEngines, firingHz } from '../src/shared/street-engines';
import { mountainPreset } from '../src/shared/mountain-cars';

it('uses the acoustic layout of each street engine for both player and rival', () => {
  const six = ['fr_grand', 'rr_targa', 'rr_classic'];
  for (const presetId of VEHICLE_PRESET_ORDER) {
    const spec = motorSpec(undefined, undefined, presetId);
    expect(spec).toBe(streetEngines[presetId]);
    expect(hasInstallation(spec)).toBe(true);
    expect(firingHz({ presetId, engineRpm: 3600 })).toBe(six.includes(presetId) ? 180 : 120);
  }
  // A mountain car or Legend always owns its sound, even on a donor chassis.
  const skyline = mountainPreset('r32');
  expect(motorSpec(undefined, skyline.mountain, skyline.id)?.id).toBe('r32');
  expect(firingHz({ presetId: skyline.id, mountain: skyline.mountain, engineRpm: 3600 })).toBe(180);
  expect(motorSpec('gt3', undefined, 'rr_classic')?.id).toBe('gt3');
  expect(motorSpec('idr', undefined, 'awd_hatch')).toBeUndefined();
});
