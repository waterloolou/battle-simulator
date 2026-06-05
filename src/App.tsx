import { useState } from 'react';
import { BATTLES } from './data/index';
import { BattleCanvas } from './renderer/BattleCanvas';
import { Controls } from './components/Controls';
import { InfoPanel } from './components/InfoPanel';
import { useSimulation } from './hooks/useSimulation';
import { useCanvasSize } from './hooks/useCanvasSize';

export default function App() {
  const [battleId, setBattleId] = useState(BATTLES[0].id);
  const battle = BATTLES.find(b => b.id === battleId) ?? BATTLES[0];

  const { state, playing, speed, setSpeed, elapsedMs, totalDuration,
    play, pause, reset, seek, goToPhase } = useSimulation(battle);

  const aspectRatio = battle.mapBounds.width / battle.mapBounds.height;
  const { containerRef, width, height } = useCanvasSize(aspectRatio);

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-left">
          <h1 className="app-title">⚔ Battle Simulator</h1>
        </div>
        <div className="header-center">
          <select
            className="battle-select"
            value={battleId}
            onChange={e => setBattleId(e.target.value)}
          >
            {BATTLES.map(b => (
              <option key={b.id} value={b.id}>
                {b.name}
              </option>
            ))}
          </select>
        </div>
        <div className="header-right">
          <span className="battle-meta">{battle.date}</span>
          <span className="battle-meta sep">·</span>
          <span className="battle-meta">{battle.location}</span>
        </div>
      </header>

      <main className="app-main">
        <div className="map-container" ref={containerRef}>
          <BattleCanvas
            battle={battle}
            state={state}
            width={width}
            height={height}
          />
        </div>

        <aside className="sidebar">
          <div className="outcome-banner">
            <h2 className="battle-name">{battle.name}</h2>
            <p className="battle-description">{battle.description}</p>
          </div>
          <InfoPanel battle={battle} state={state} />
        </aside>
      </main>

      <footer className="app-footer">
        <Controls
          battle={battle}
          state={state}
          playing={playing}
          speed={speed}
          elapsedMs={elapsedMs}
          totalDuration={totalDuration}
          onPlay={play}
          onPause={pause}
          onReset={reset}
          onSeek={seek}
          onGoToPhase={goToPhase}
          onSpeedChange={setSpeed}
        />
      </footer>
    </div>
  );
}
