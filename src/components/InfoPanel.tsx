import type { Battle } from '../types/battle';
import type { SimState } from '../engine/simulator';

interface Props {
  battle: Battle;
  state: SimState;
}

export function InfoPanel({ battle, state }: Props) {
  const phase = battle.phases[state.phaseIndex];

  const sideTotals = battle.sides.map(side => {
    let alive = 0;
    let total = 0;
    for (const u of state.units) {
      if (u.sideId === side.id) {
        alive += u.aliveTroops;
        total += u.totalTroops;
      }
    }
    const casualties = total - alive;
    return { side, alive, total, casualties };
  });

  return (
    <div className="info-panel">
      {/* Phase description */}
      <div className="phase-desc">
        <div className="phase-time-label">{phase.timeLabel}</div>
        <p className="phase-description">{phase.description}</p>
      </div>

      {/* Casualty counters */}
      <div className="casualty-row">
        {sideTotals.map(({ side, alive, total, casualties }) => (
          <div key={side.id} className="side-stats">
            <div className="side-header" style={{ borderLeftColor: side.color }}>
              <span className="side-dot" style={{ background: side.color }} />
              <span className="side-name">{side.name}</span>
            </div>
            <div className="stat-grid">
              <div className="stat">
                <span className="stat-val">{total.toLocaleString()}</span>
                <span className="stat-lbl">Start</span>
              </div>
              <div className="stat">
                <span className="stat-val alive">{alive.toLocaleString()}</span>
                <span className="stat-lbl">Alive</span>
              </div>
              <div className="stat">
                <span className="stat-val dead">{casualties.toLocaleString()}</span>
                <span className="stat-lbl">Casualties</span>
              </div>
              <div className="stat">
                <span className="stat-val pct">
                  {total > 0 ? Math.round((alive / total) * 100) : 0}%
                </span>
                <span className="stat-lbl">Remaining</span>
              </div>
            </div>
            <div className="strength-bar-wrap">
              <div
                className="strength-bar"
                style={{
                  width: total > 0 ? `${(alive / total) * 100}%` : '0%',
                  background: side.color,
                }}
              />
            </div>
          </div>
        ))}
      </div>

      {/* Sources */}
      <div className="sources">
        <span className="sources-label">Sources: </span>
        {battle.sources.map((src, i) => (
          <span key={i}>
            <a href={src.url} target="_blank" rel="noopener noreferrer" className="source-link">
              {src.name}
            </a>
            {i < battle.sources.length - 1 && ' · '}
          </span>
        ))}
      </div>
    </div>
  );
}
