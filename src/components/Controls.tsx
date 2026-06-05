import type { Battle } from '../types/battle';
import type { SimState } from '../engine/simulator';

interface Props {
  battle: Battle;
  state: SimState;
  playing: boolean;
  speed: number;
  elapsedMs: number;
  totalDuration: number;
  onPlay: () => void;
  onPause: () => void;
  onReset: () => void;
  onSeek: (ms: number) => void;
  onGoToPhase: (idx: number) => void;
  onSpeedChange: (s: number) => void;
}

const SPEEDS = [0.25, 0.5, 1, 2, 5, 10];

export function Controls({
  battle, state, playing, speed, elapsedMs, totalDuration,
  onPlay, onPause, onReset, onSeek, onGoToPhase, onSpeedChange,
}: Props) {
  const phaseTimes: number[] = [];
  let acc = 0;
  for (const p of battle.phases) {
    phaseTimes.push(acc);
    acc += p.durationMs;
  }

  const progressPct = totalDuration > 0 ? (elapsedMs / totalDuration) * 100 : 0;

  return (
    <div className="controls-root">
      {/* Timeline scrubber with phase markers */}
      <div className="timeline-wrap">
        <div className="phase-labels">
          {battle.phases.map((p, i) => {
            const leftPct = totalDuration > 0 ? (phaseTimes[i] / totalDuration) * 100 : 0;
            return (
              <button
                key={i}
                className={`phase-btn ${state.phaseIndex === i ? 'active' : ''}`}
                style={{ left: `${leftPct}%` }}
                onClick={() => onGoToPhase(i)}
                title={p.name}
              >
                <span className="phase-tick" />
                <span className="phase-name-tip">{p.name}</span>
              </button>
            );
          })}
        </div>

        <div
          className="scrubber-track"
          onClick={e => {
            const rect = (e.currentTarget as HTMLElement).getBoundingClientRect();
            const pct = (e.clientX - rect.left) / rect.width;
            onSeek(pct * totalDuration);
          }}
        >
          <div className="scrubber-fill" style={{ width: `${progressPct}%` }} />
          {/* Phase dividers */}
          {phaseTimes.slice(1).map((t, i) => (
            <div
              key={i}
              className="phase-divider"
              style={{ left: `${(t / totalDuration) * 100}%` }}
            />
          ))}
        </div>
      </div>

      {/* Playback buttons + speed */}
      <div className="controls-bar">
        <div className="playback-btns">
          <button className="ctrl-btn" onClick={onReset} title="Reset">
            ⏮
          </button>
          <button
            className="ctrl-btn play-btn"
            onClick={playing ? onPause : onPlay}
            title={playing ? 'Pause' : 'Play'}
          >
            {playing ? '⏸' : '▶'}
          </button>
        </div>

        <div className="speed-group">
          <span className="speed-label">Speed</span>
          {SPEEDS.map(s => (
            <button
              key={s}
              className={`speed-btn ${speed === s ? 'active' : ''}`}
              onClick={() => onSpeedChange(s)}
            >
              {s}×
            </button>
          ))}
        </div>

        <div className="phase-info-inline">
          <span className="phase-counter">
            Phase {state.phaseIndex + 1}/{battle.phases.length}
          </span>
          <span className="phase-name-inline">{battle.phases[state.phaseIndex].name}</span>
        </div>

        <div className="phase-nav">
          <button
            className="ctrl-btn"
            disabled={state.phaseIndex === 0}
            onClick={() => onGoToPhase(state.phaseIndex - 1)}
            title="Previous phase"
          >
            ‹
          </button>
          <button
            className="ctrl-btn"
            disabled={state.phaseIndex === battle.phases.length - 1}
            onClick={() => onGoToPhase(state.phaseIndex + 1)}
            title="Next phase"
          >
            ›
          </button>
        </div>
      </div>
    </div>
  );
}
