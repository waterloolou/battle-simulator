import type { Battle, Unit } from '../types/battle';

export interface UnitState {
  unitId: string;
  sideId: string;
  name: string;
  type: Unit['type'];
  x: number;
  y: number;
  totalTroops: number;
  aliveTroops: number;
}

export interface Annotation {
  id: string;
  text: string;
  x: number;
  y: number;
  opacity: number;
}

export interface SimState {
  phaseIndex: number;
  phaseProgress: number;
  totalProgress: number;
  units: UnitState[];
  annotations: Annotation[];
  finished: boolean;
}

export function getTotalDuration(battle: Battle): number {
  return battle.phases.reduce((s, p) => s + p.durationMs, 0);
}

function easeInOut(t: number): number {
  return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
}

export function computeState(battle: Battle, elapsedMs: number): SimState {
  const total = getTotalDuration(battle);
  let remaining = Math.max(0, Math.min(elapsedMs, total));
  let phaseIndex = 0;

  for (let i = 0; i < battle.phases.length; i++) {
    if (remaining <= battle.phases[i].durationMs) {
      phaseIndex = i;
      break;
    }
    remaining -= battle.phases[i].durationMs;
    phaseIndex = i + 1;
  }

  const finished = phaseIndex >= battle.phases.length;
  if (finished) phaseIndex = battle.phases.length - 1;

  const currentPhase = battle.phases[phaseIndex];
  const phaseProgress = finished
    ? 1
    : Math.min(1, remaining / currentPhase.durationMs);

  const units: UnitState[] = [];

  for (const side of battle.sides) {
    for (const unit of side.units) {
      let startX = unit.x;
      let startY = unit.y;

      for (let p = 0; p < phaseIndex; p++) {
        const mv = battle.phases[p].movements.find(m => m.unitId === unit.id);
        if (mv) { startX = mv.targetX; startY = mv.targetY; }
      }

      const curMv = currentPhase.movements.find(m => m.unitId === unit.id);
      const endX = curMv ? curMv.targetX : startX;
      const endY = curMv ? curMv.targetY : startY;
      const t = easeInOut(phaseProgress);

      let casualties = 0;
      for (let p = 0; p < phaseIndex; p++) {
        for (const ev of battle.phases[p].events) {
          if (ev.unitId === unit.id) casualties += ev.casualties;
        }
      }
      for (const ev of currentPhase.events) {
        if (ev.unitId === unit.id && ev.time <= phaseProgress) {
          casualties += ev.casualties;
        }
      }

      units.push({
        unitId: unit.id,
        sideId: side.id,
        name: unit.name,
        type: unit.type,
        x: startX + (endX - startX) * t,
        y: startY + (endY - startY) * t,
        totalTroops: unit.troops,
        aliveTroops: Math.max(0, unit.troops - casualties),
      });
    }
  }

  const annotations: Annotation[] = [];
  for (const ev of currentPhase.events) {
    if (ev.annotation && ev.annotationX !== undefined && ev.annotationY !== undefined) {
      const elapsed = (phaseProgress - ev.time) * currentPhase.durationMs;
      if (elapsed >= 0 && elapsed <= 4000) {
        annotations.push({
          id: `${phaseIndex}-${ev.unitId}-${ev.time}`,
          text: ev.annotation,
          x: ev.annotationX,
          y: ev.annotationY,
          opacity: Math.max(0, 1 - elapsed / 4000),
        });
      }
    }
  }

  return {
    phaseIndex,
    phaseProgress,
    totalProgress: Math.min(1, elapsedMs / total),
    units,
    annotations,
    finished,
  };
}
