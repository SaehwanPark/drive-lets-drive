import { render } from 'preact';
import { battlePanels } from '../../../src/hud/BattleHud';
import { mountainDash } from '../../../src/hud/MountainDash';
import { RouteMap } from '../../../src/hud/RouteMap';
import { CornerGuide } from '../../../src/shared/circuit/guide';
import { guideProfile } from '../../../src/data/guide-profile';
import { STOCK_ASSISTS } from '../../../src/shared/driver-settings';
import type { RendererController } from '../../../src/renderer';
import type { Battle } from '../../../src/core/competition/battle';

// Use the live mountain panels. The measured section is ineligible for
// a full-course clean trophy and never enters a pause or finish dialog.
export function dash(game: Battle, r: RendererController) {
  const { field, judge, progress, route } = game;
  const car = field.cars[0]!,
    v = car.state;
  const guide = (r.guide = new CornerGuide(
    field.track,
    true,
    guideProfile(car.spec, 'Sport', STOCK_ASSISTS),
    'safe',
    () => !judge.racing || progress[0]!.finish >= 0,
  ));
  const root = document.querySelector<HTMLElement>('#hud-root')!;
  const idle = () => {};
  const actions = {
    en: false,
    waitForFinish: true,
    paused: false,
    pad: false,
    music: null,
    series: null,
    temporary: false,
    unlocked: false,
    resume: idle,
    retry: idle,
    retire: idle,
    leave: idle,
  };
  const clocks = new WeakMap<Animation, number>();
  return {
    update() {
      guide.update(car.loc, v.speedMs);
    },
    paint() {
      const panels = battlePanels(
        judge,
        progress,
        route,
        actions,
        car.spec.name,
        field.cars[1]!.spec.name,
      );
      render(
        <div class="ct-live mp-duel">
          <div class="ct-hud ct-clock">{panels.status}</div>
          <div class="ct-banner" role="status">
            {panels.banner}
          </div>
          <div class="mp-hud" data-legend={!!v.track}>
            <RouteMap
              hood={r.closeView}
              loc={car.loc}
              car={v}
              section={route}
              en={false}
              field={field.cars}
            />
            {mountainDash(
              v,
              guide,
              judge.started && progress[0]!.finish < 0,
              route.to - car.loc.s,
              false,
              false,
              r.adviceHeight(),
              null,
              false,
            )}
          </div>
        </div>,
        root,
      );
      for (const animation of root.getAnimations({ subtree: true })) {
        if (!clocks.has(animation)) {
          clocks.set(animation, game.ticks);
          animation.pause();
        }
        animation.currentTime = ((game.ticks - clocks.get(animation)!) * 1000) / 120;
      }
    },
  };
}
