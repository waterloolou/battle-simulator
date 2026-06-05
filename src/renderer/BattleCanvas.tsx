import { useEffect, useRef, useMemo } from 'react';
import type { Battle, Side, TerrainFeature } from '../types/battle';
import type { SimState } from '../engine/simulator';
import { getDotOffsets } from '../engine/rng';

interface Props {
  battle: Battle;
  state: SimState;
  width: number;
  height: number;
}

export function BattleCanvas({ battle, state, width, height }: Props) {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  const sideMap = useMemo(() => {
    const m = new Map<string, Side>();
    for (const s of battle.sides) m.set(s.id, s);
    return m;
  }, [battle]);

  const dotOffsetsMap = useMemo(() => {
    const m = new Map<string, [number, number][]>();
    for (const side of battle.sides) {
      for (const unit of side.units) {
        const n = Math.max(5, Math.round(unit.troops / battle.troopsPerDot));
        m.set(unit.id, getDotOffsets(unit.id, n));
      }
    }
    return m;
  }, [battle]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const sx = width / battle.mapBounds.width;
    const sy = height / battle.mapBounds.height;
    const scale = Math.min(sx, sy);

    ctx.clearRect(0, 0, width, height);
    ctx.fillStyle = battle.backgroundColor;
    ctx.fillRect(0, 0, width, height);

    drawTerrain(ctx, battle.terrain, sx, sy, scale);
    drawUnits(ctx, battle, state, sideMap, dotOffsetsMap, sx, sy, scale);
    drawAnnotations(ctx, state, sx, sy, scale);
    drawLegend(ctx, battle, width, height, scale);
    drawDotScale(ctx, battle, width, height, scale);
  }, [battle, state, width, height, sideMap, dotOffsetsMap]);

  return (
    <canvas
      ref={canvasRef}
      width={width}
      height={height}
      style={{ display: 'block', width: '100%', height: '100%' }}
    />
  );
}

function drawTerrain(
  ctx: CanvasRenderingContext2D,
  terrain: TerrainFeature[],
  sx: number,
  sy: number,
  scale: number
) {
  for (const f of terrain) {
    if (f.points.length < 2) continue;

    ctx.beginPath();
    ctx.moveTo(f.points[0][0] * sx, f.points[0][1] * sy);
    for (let i = 1; i < f.points.length; i++) {
      ctx.lineTo(f.points[i][0] * sx, f.points[i][1] * sy);
    }
    if (f.closed) ctx.closePath();

    if (f.fillColor) {
      ctx.fillStyle = f.fillColor;
      ctx.fill();
    }
    if (f.strokeColor) {
      ctx.strokeStyle = f.strokeColor;
      ctx.lineWidth = (f.lineWidth ?? 1) * scale;
      ctx.stroke();
    }

    if (f.label && f.labelX !== undefined && f.labelY !== undefined) {
      const fs = Math.max(9, Math.round(11 * scale));
      ctx.save();
      ctx.font = `italic ${fs}px Georgia, serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.shadowColor = 'rgba(255,255,255,0.8)';
      ctx.shadowBlur = 3;
      ctx.fillStyle = 'rgba(40,28,18,0.85)';
      ctx.fillText(f.label, f.labelX * sx, f.labelY * sy);
      ctx.restore();
    }
  }
}

function drawUnits(
  ctx: CanvasRenderingContext2D,
  battle: Battle,
  state: SimState,
  sideMap: Map<string, Side>,
  dotOffsetsMap: Map<string, [number, number][]>,
  sx: number,
  sy: number,
  scale: number
) {
  const dotR = Math.max(2, 3 * scale);
  const xSize = dotR * 1.3;

  for (const u of state.units) {
    const side = sideMap.get(u.sideId);
    if (!side) continue;

    const totalDots = Math.max(5, Math.round(u.totalTroops / battle.troopsPerDot));
    const aliveDots = Math.max(0, Math.round(u.aliveTroops / battle.troopsPerDot));
    const offsets = dotOffsetsMap.get(u.unitId);
    if (!offsets) continue;

    const cx = u.x * sx;
    const cy = u.y * sy;

    // --- Dead dots (circle + X) ---
    for (let i = aliveDots; i < totalDots && i < offsets.length; i++) {
      const px = cx + offsets[i][0] * scale;
      const py = cy + offsets[i][1] * scale;

      ctx.beginPath();
      ctx.arc(px, py, dotR * 0.85, 0, Math.PI * 2);
      ctx.fillStyle = side.deadColor;
      ctx.fill();

      ctx.strokeStyle = 'rgba(0,0,0,0.65)';
      ctx.lineWidth = Math.max(0.8, scale * 0.8);
      ctx.beginPath();
      ctx.moveTo(px - xSize, py - xSize);
      ctx.lineTo(px + xSize, py + xSize);
      ctx.moveTo(px + xSize, py - xSize);
      ctx.lineTo(px - xSize, py + xSize);
      ctx.stroke();
    }

    // --- Alive dots ---
    ctx.fillStyle = side.color;
    for (let i = 0; i < Math.min(aliveDots, offsets.length); i++) {
      const px = cx + offsets[i][0] * scale;
      const py = cy + offsets[i][1] * scale;
      ctx.beginPath();
      ctx.arc(px, py, dotR, 0, Math.PI * 2);
      ctx.fill();
    }

    // --- Unit label (only if large enough cluster) ---
    if (totalDots > 10 && u.aliveTroops > 0) {
      const clusterR = Math.sqrt(totalDots) * 5 * scale;
      const lx = cx;
      const ly = cy - clusterR - 5 * scale;
      const fs = Math.max(8, Math.round(9 * scale));

      ctx.save();
      ctx.font = `bold ${fs}px 'Segoe UI', sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'bottom';
      ctx.strokeStyle = 'rgba(0,0,0,0.9)';
      ctx.lineWidth = 3 * scale;
      ctx.lineJoin = 'round';
      ctx.strokeText(u.name, lx, ly);
      ctx.fillStyle = '#ffffff';
      ctx.fillText(u.name, lx, ly);
      ctx.restore();
    }
  }
}

function drawAnnotations(
  ctx: CanvasRenderingContext2D,
  state: SimState,
  sx: number,
  sy: number,
  scale: number
) {
  for (const ann of state.annotations) {
    const x = ann.x * sx;
    const y = ann.y * sy;
    const fs = Math.max(10, Math.round(12 * scale));
    const alpha = ann.opacity;

    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.font = `bold ${fs}px 'Segoe UI', sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    const metrics = ctx.measureText(ann.text);
    const pad = 6 * scale;
    const bw = metrics.width + pad * 2;
    const bh = fs + pad * 1.5;
    const bx = x - bw / 2;
    const by = y - bh / 2;

    ctx.fillStyle = 'rgba(10,10,20,0.82)';
    roundRect(ctx, bx, by, bw, bh, 4 * scale);
    ctx.fill();

    ctx.strokeStyle = 'rgba(220,190,100,0.9)';
    ctx.lineWidth = 1.5 * scale;
    roundRect(ctx, bx, by, bw, bh, 4 * scale);
    ctx.stroke();

    ctx.fillStyle = '#f0e0a0';
    ctx.fillText(ann.text, x, y);
    ctx.restore();
  }
}

function drawLegend(
  ctx: CanvasRenderingContext2D,
  battle: Battle,
  width: number,
  height: number,
  scale: number
) {
  const fs = Math.max(9, Math.round(10 * scale));
  const dotR = Math.max(2, 3 * scale);
  const lineH = Math.max(14, 16 * scale);
  const pad = Math.max(6, 8 * scale);
  const totalSides = battle.sides.length;
  const boxH = pad * 2 + totalSides * lineH + 4;
  const boxW = Math.max(140, 160 * scale);
  const bx = width - boxW - pad;
  const by = height - boxH - pad;

  ctx.save();
  ctx.fillStyle = 'rgba(10,10,20,0.75)';
  roundRect(ctx, bx, by, boxW, boxH, 5 * scale);
  ctx.fill();
  ctx.strokeStyle = 'rgba(180,160,80,0.6)';
  ctx.lineWidth = 1;
  roundRect(ctx, bx, by, boxW, boxH, 5 * scale);
  ctx.stroke();

  ctx.font = `bold ${fs}px 'Segoe UI', sans-serif`;
  ctx.textBaseline = 'middle';

  for (let i = 0; i < battle.sides.length; i++) {
    const side = battle.sides[i];
    const lx = bx + pad;
    const ly = by + pad + i * lineH + lineH / 2;

    ctx.beginPath();
    ctx.arc(lx + dotR, ly, dotR, 0, Math.PI * 2);
    ctx.fillStyle = side.color;
    ctx.fill();

    ctx.fillStyle = '#e8e0d0';
    ctx.textAlign = 'left';
    ctx.fillText(side.name, lx + dotR * 2 + 4, ly);
  }
  ctx.restore();
}

function drawDotScale(
  ctx: CanvasRenderingContext2D,
  battle: Battle,
  _width: number,
  height: number,
  scale: number
) {
  const fs = Math.max(8, Math.round(9 * scale));
  const pad = Math.max(6, 8 * scale);
  const text = `1 dot ≈ ${battle.troopsPerDot.toLocaleString()} troops`;
  const bx = pad;
  const by = height - pad - Math.max(18, 20 * scale);

  ctx.save();
  ctx.font = `${fs}px 'Segoe UI', sans-serif`;
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = 'rgba(10,10,20,0.72)';
  const mw = ctx.measureText(text).width;
  roundRect(ctx, bx - 4, by - 2, mw + 10, Math.max(16, 18 * scale), 3);
  ctx.fill();
  ctx.fillStyle = '#c8b880';
  ctx.fillText(text, bx, by + Math.max(8, 9 * scale));
  ctx.restore();
}

function roundRect(
  ctx: CanvasRenderingContext2D,
  x: number, y: number, w: number, h: number, r: number
) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.lineTo(x + w - r, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  ctx.lineTo(x + w, y + h - r);
  ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  ctx.lineTo(x + r, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - r);
  ctx.lineTo(x, y + r);
  ctx.quadraticCurveTo(x, y, x + r, y);
  ctx.closePath();
}
