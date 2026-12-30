import type { DriverAssists } from '../driver-settings';
import type { DrivingMode, VehiclePreset } from '../presets';
import type { Revision } from './revisions';

interface StockLimits extends Revision {
  trace: string;
  launch: number;
  lateral: readonly number[];
  braking: readonly number[];
  assisted?: readonly (readonly number[])[];
}

// Setup-time compatibility checksum, not authentication. Include the measured
// output as well as the exact car and control inputs. Changing just the P/V
// header or mixing rows from two runs must fail before building a guide.
export function guideBinding(
  preset: Readonly<VehiclePreset>,
  mode: DrivingMode,
  assists: DriverAssists,
  row: StockLimits,
) {
  const data = JSON.stringify(
    [
      preset,
      mode,
      assists.response,
      assists.countersteer,
      assists.stability,
      row.physics,
      row.version,
      row.trace,
      row.launch,
      row.lateral,
      row.braking,
      ...(row.assisted ? [row.assisted] : []),
    ],
    (key, value: unknown) => {
      if (key === 'name' || key === 'description' || key === 'bodyColorHex') return undefined;
      // Resolving static equilibrium on the staged clone can move the final
      // floating point bit relative to the uninstalled stock preset.
      if ((key === 'comOffsetYM' || key === 'comOffsetZM') && typeof value === 'number')
        return Math.round(value * 1e9);
      return value;
    },
  );
  let hash = 2166136261;
  for (let i = 0; i < data.length; i++) hash = Math.imul(hash ^ data.charCodeAt(i), 16777619);
  return (hash >>> 0).toString(16).padStart(8, '0');
}
