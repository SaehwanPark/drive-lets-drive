import { chasePitch, chaseZoom, type ChasePreferences } from '../shared/drive-view';

export interface ChaseSettingsProps {
  view: ChasePreferences;
  change(patch: ChasePreferences): void;
}
export interface PauseChase extends ChaseSettingsProps {
  temporary: boolean;
  canPreview: boolean;
  resume(): void;
}

export function ChaseSettings({ view, change, en }: ChaseSettingsProps & { en: boolean }) {
  const pitch = view.chasePitch ?? chasePitch.default;
  const zoom = view.chaseZoom ?? chaseZoom.default;
  const angle = (pitch > 0 ? '+' : '') + pitch + '°';
  const pitchLabel = en ? 'Chase pitch' : '추적 상하각';
  const zoomLabel = en ? 'Chase zoom' : '추적 거리 줌';
  return (
    <div class="chase-controls">
      <label class="menu-slider">
        <span>{pitchLabel}</span>
        <input
          type="range"
          name="chase-pitch"
          aria-label={pitchLabel}
          aria-valuetext={angle}
          min={chasePitch.min}
          max={chasePitch.max}
          value={pitch}
          onInput={(e) => change({ chasePitch: e.currentTarget.valueAsNumber })}
        />
        <output>{angle}</output>
      </label>
      <label class="menu-slider">
        <span>{zoomLabel}</span>
        <input
          type="range"
          name="chase-zoom"
          aria-label={zoomLabel}
          aria-valuetext={zoom + '%'}
          min={chaseZoom.min}
          max={chaseZoom.max}
          data-pad-step="5"
          value={zoom}
          onInput={(e) => change({ chaseZoom: e.currentTarget.valueAsNumber })}
        />
        <output>{zoom}%</output>
      </label>
    </div>
  );
}
