import { useState, useEffect, useRef, useCallback } from 'react';
import type { Battle } from '../types/battle';
import type { SimState } from '../engine/simulator';
import { computeState, getTotalDuration } from '../engine/simulator';

export function useSimulation(battle: Battle) {
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [elapsedMs, setElapsedMs] = useState(0);

  const speedRef = useRef(speed);
  const elapsedRef = useRef(elapsedMs);
  speedRef.current = speed;
  elapsedRef.current = elapsedMs;

  const totalDuration = getTotalDuration(battle);

  useEffect(() => {
    setElapsedMs(0);
    setPlaying(false);
  }, [battle.id]);

  useEffect(() => {
    if (!playing) return;

    let lastTs: number | null = null;
    let rafId: number;

    const tick = (ts: number) => {
      if (lastTs !== null) {
        const dt = (ts - lastTs) * speedRef.current;
        const next = elapsedRef.current + dt;
        if (next >= totalDuration) {
          setElapsedMs(totalDuration);
          setPlaying(false);
          return;
        }
        setElapsedMs(next);
      }
      lastTs = ts;
      rafId = requestAnimationFrame(tick);
    };

    rafId = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(rafId);
  }, [playing, totalDuration]);

  const state: SimState = computeState(battle, elapsedMs);

  const play = useCallback(() => setPlaying(true), []);
  const pause = useCallback(() => setPlaying(false), []);
  const reset = useCallback(() => { setElapsedMs(0); setPlaying(false); }, []);

  const seek = useCallback(
    (ms: number) => setElapsedMs(Math.max(0, Math.min(ms, totalDuration))),
    [totalDuration]
  );

  const goToPhase = useCallback(
    (idx: number) => {
      let ms = 0;
      for (let i = 0; i < idx && i < battle.phases.length; i++) {
        ms += battle.phases[i].durationMs;
      }
      setElapsedMs(Math.max(0, Math.min(ms, totalDuration)));
    },
    [battle, totalDuration]
  );

  return { state, playing, speed, setSpeed, elapsedMs, totalDuration, play, pause, reset, seek, goToPhase };
}
