import type { Revision } from './circuit/revisions';
import type { ControlScheme, DriverAssists } from './driver-settings';
import type { DrivingMode } from './presets';
import type { TrophyPlace } from './trophies';
import type { UpgradeLoadout } from './upgrades';

// A summary cannot be passed to a clock, a medal calculation or replay playback.
export interface RecordConditions extends TrophyPlace, Revision {
  readonly courseVersion: number;
  readonly roundTrip: boolean;
  readonly mode: DrivingMode;
  readonly parts: UpgradeLoadout | null;
  readonly assists: DriverAssists | null;
  readonly scheme: ControlScheme;
  readonly keyboard: number;
  readonly mouse: number;
}

export type PreviousRun = RecordConditions &
  (
    | { readonly check: 'bound' | 'unbound'; readonly seconds: number; readonly hasReplay: boolean }
    | { readonly check: 'trip'; readonly seconds: number }
    | { readonly check: 'unverified'; readonly seconds: null }
  );

export interface RecordHistory {
  readonly runs: readonly PreviousRun[];
  readonly incomplete: boolean;
}
