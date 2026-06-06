from __future__ import annotations
import math
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from battles import Battle


@dataclass
class UnitState:
    unit_id: str
    side_id: str
    name: str
    x: float
    y: float
    total_troops: int
    alive_troops: int


@dataclass
class Annotation:
    id: str
    text: str
    x: float
    y: float
    opacity: float


@dataclass
class SimState:
    phase_index: int
    phase_progress: float
    total_progress: float
    units: list[UnitState]
    annotations: list[Annotation]


def get_total_duration(battle: "Battle") -> int:
    return sum(p.duration_ms for p in battle.phases)


def _ease(t: float) -> float:
    return 2 * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 2 / 2


def compute_state(battle: "Battle", elapsed_ms: float) -> SimState:
    total = get_total_duration(battle)
    remaining = max(0.0, min(float(elapsed_ms), float(total)))

    phase_index = 0
    for i, phase in enumerate(battle.phases):
        if remaining <= phase.duration_ms:
            phase_index = i
            break
        remaining -= phase.duration_ms
        phase_index = i + 1

    if phase_index >= len(battle.phases):
        phase_index = len(battle.phases) - 1

    cur = battle.phases[phase_index]
    progress = 1.0 if cur.duration_ms == 0 else min(1.0, remaining / cur.duration_ms)

    units: list[UnitState] = []
    for side in battle.sides:
        for unit in side.units:
            sx, sy = unit.x, unit.y
            for p in range(phase_index):
                mv = next((m for m in battle.phases[p].movements if m.unit_id == unit.id), None)
                if mv:
                    sx, sy = mv.target_x, mv.target_y

            mv = next((m for m in cur.movements if m.unit_id == unit.id), None)
            ex, ey = (mv.target_x, mv.target_y) if mv else (sx, sy)

            t = _ease(progress)
            x = sx + (ex - sx) * t
            y = sy + (ey - sy) * t

            casualties = 0
            for p in range(phase_index):
                for ev in battle.phases[p].events:
                    if ev.unit_id == unit.id:
                        casualties += ev.casualties
            for ev in cur.events:
                if ev.unit_id == unit.id and ev.time <= progress:
                    casualties += ev.casualties

            units.append(UnitState(
                unit_id=unit.id, side_id=side.id, name=unit.name,
                x=x, y=y,
                total_troops=unit.troops,
                alive_troops=max(0, unit.troops - casualties),
            ))

    annotations: list[Annotation] = []
    for ev in cur.events:
        if ev.annotation and ev.annotation_x is not None and ev.annotation_y is not None:
            elapsed = (progress - ev.time) * cur.duration_ms
            if 0 <= elapsed <= 4000:
                annotations.append(Annotation(
                    id=f"{phase_index}-{ev.unit_id}-{ev.time}",
                    text=ev.annotation,
                    x=ev.annotation_x,
                    y=ev.annotation_y,
                    opacity=max(0.0, 1.0 - elapsed / 4000),
                ))

    return SimState(
        phase_index=phase_index,
        phase_progress=progress,
        total_progress=min(1.0, elapsed_ms / total) if total > 0 else 0.0,
        units=units,
        annotations=annotations,
    )
