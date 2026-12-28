import type { HudActions } from './App';
import { cameraViews, cockpitFov, type ViewPreferences } from '../shared/drive-view';
import { ChaseSettings } from './ChaseSettings';
import { viewLabel } from './view-notice';

export function CameraSettings({
  view,
  change,
  en,
}: {
  view: ViewPreferences;
  change: HudActions['onChangeView'];
  en: boolean;
}) {
  const fovLabel = en ? 'Cockpit field of view' : '운전석 시야각';
  return (
    <div class="camera-settings">
      <fieldset>
        <legend>{en ? 'Driving camera' : '주행 시점'}</legend>
        <div class="menu-options is-compact">
          {cameraViews.map((mode) => (
            <label key={mode}>
              <input
                type="radio"
                name="camera-mode"
                value={mode}
                checked={mode === (view.mode ?? 'chase')}
                onChange={() => change({ mode })}
              />
              <b>{viewLabel(mode, en)}</b>
            </label>
          ))}
        </div>
      </fieldset>
      <p class="scheme-help">
        {en
          ? 'V / LB changes the camera. Hold Z / L3 to look back.'
          : 'V 또는 LB로 전환합니다. Z 또는 왼쪽 스틱 버튼을 누르고 있으면 뒤를 봅니다.'}
      </p>
      <fieldset>
        <legend>{en ? 'Chase distance' : '추적 거리'}</legend>
        <div class="menu-options is-compact chase-distances">
          {(['near', 'far'] as const).map((distance) => (
            <label key={distance}>
              <input
                type="radio"
                name="chase-distance"
                value={distance}
                checked={(distance === 'far') === !!view.farChase}
                onChange={() => change({ farChase: distance === 'far' })}
              />
              <b>{distance === 'near' ? (en ? 'Near' : '근접') : en ? 'Far' : '원거리'}</b>
            </label>
          ))}
        </div>
      </fieldset>
      <ChaseSettings view={view} change={change} en={en} />
      <p class="scheme-help">
        {en
          ? 'Raise pitch to look down from higher up. Zoom in to move closer to the car. Adjust both from pause, too.'
          : '상하각을 높이면 위에서 내려다봅니다. 줌을 키우면 차에 가까워집니다. 일시정지에서도 조절할 수 있습니다.'}
      </p>
      <label class="menu-slider">
        <span>{fovLabel}</span>
        <input
          type="range"
          aria-label={fovLabel}
          aria-valuetext={view.fov + '°'}
          name="camera-fov"
          min={cockpitFov.min}
          max={cockpitFov.max}
          step={1}
          value={view.fov}
          onInput={(e) => change({ fov: e.currentTarget.valueAsNumber })}
        />
        <output>{view.fov}°</output>
      </label>
      <p class="scheme-help">
        {en
          ? 'In the cockpit, press [ or ] to adjust the vertical angle. Press \\ to reset to 64°.'
          : '운전석에서 [ 또는 ]로 수직 시야각을 조절하세요. \\ 키로 기본값 64°로 돌아갑니다.'}
      </p>
      <div class="camera-options">
        <label class="menu-check">
          <input
            type="checkbox"
            name="driving-meter"
            checked={!view.hideMeter}
            onChange={() => change({ hideMeter: !view.hideMeter })}
          />
          {en ? 'Show on-screen instruments' : '화면 하단 계기 표시'}{' '}
          <kbd aria-hidden="true">I</kbd>
        </label>
        <label class="menu-check">
          <input
            type="checkbox"
            name="reduce-motion"
            checked={!!view.reduceMotion}
            onChange={() => change({ reduceMotion: !view.reduceMotion })}
          />
          {en ? 'Reduce camera motion' : '카메라 움직임 줄이기'}
        </label>
      </div>
    </div>
  );
}
