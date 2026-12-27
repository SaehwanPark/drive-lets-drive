import type { RaceBoard } from './race';
import type { BattleJudge } from './battle';

export type Verdict = 'win' | 'finish' | 'tie' | 'loss' | 'fault';
export type Feedback = Verdict | 'pass' | 'award' | 'handoff';

// Only the official board can declare a place. A tie is exact, even if
// two different finish stamps happen to format to the same millisecond.
export function raceVerdict(board: Readonly<RaceBoard>): Verdict | undefined {
  const own = board.cars[0]!;
  if (own.fault) return 'fault';
  if (own.finish < 0) return;
  const place = board.rank[0]!;
  for (let i = 1; i < board.rank.length; i++) if (board.rank[i] === place) return 'tie';
  return place === 1 ? 'win' : 'finish';
}

export function duelVerdict(
  judge: Pick<BattleJudge, 'winner' | 'decision' | 'over'>,
): Verdict | undefined {
  if (!judge.over) return;
  if (judge.winner === 0) return 'win';
  return judge.decision === 'pass' || judge.decision === 'breakaway' ? 'loss' : 'fault';
}

export function legVerdict(
  result: 'win' | 'loss' | 'draw' | null,
  judge: Pick<BattleJudge, 'winner' | 'decision' | 'over'>,
): Verdict {
  if (result) return result === 'draw' ? 'tie' : result;
  return duelVerdict(judge) ?? (judge.decision === 'both' ? 'fault' : 'tie');
}

// Refreshes and receipt updates can occur with the simulation stopped.
// A receipt belongs to its own finish and can outlive the result panel.
export class FinishSequence {
  private lastPlace = 0;
  private announced = false;
  private receipt = -1;
  private pulse = -Infinity;
  gain = 0;
  restart() {
    this.lastPlace = this.gain = 0;
    this.announced = false;
    this.pulse = -Infinity;
  }
  read(
    verdict: Verdict | undefined,
    place: number,
    now: number,
    first: boolean,
    seq: number,
  ): Feedback | undefined {
    if (verdict) {
      this.gain = 0;
      if (!this.announced) {
        this.announced = true;
        return verdict;
      }
    } else {
      this.announced = false;
      if (!place || place > this.lastPlace || now - this.pulse > 0.95) this.gain = 0;
      const advanced = place > 0 && this.lastPlace > place;
      const previous = this.lastPlace;
      this.lastPlace = place;
      if (advanced) {
        this.gain = previous - place;
        this.pulse = now;
        return 'pass';
      }
    }
    if (first && seq !== this.receipt) {
      this.receipt = seq;
      return 'award';
    }
  }
}
